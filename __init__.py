import inspect
import time
import traceback
import uuid
import weakref
from functools import partial

from picard.album_requests import TaskType
from picard.config import get_config
from picard.metadata import Metadata
from picard.plugin3.api import PluginApi
from picard.track import NonAlbumTrack
from picard.util.textencoding import asciipunct
from PyQt6.QtCore import QUrl, QUrlQuery
from PyQt6.QtNetwork import QNetworkReply

from .hierarchy import (
    CREDIT_TAGS,
    WorkInfo,
    apply_recording_date,
    apply_tags,
    main_names,
    performances,
    release_recordings,
    resolve,
)

try:
    from picard.mbjson import _translate_artist_node
except ImportError:
    # Internal to Picard, so a later version could lose it (see picard_names).
    _translate_artist_node = None

#: How long looked-up works are reused before being requested again, so
#: corrections made on MusicBrainz show up when an album is refreshed.
CACHE_SECONDS = 10 * 60

#: Why a lookup ended without an answer, as WorkStore tells its callbacks:
#: the user stopped network requests while it was in progress, or the web
#: service dropped it without calling its handler, which Stop does to the
#: requests it hasn't started. A failure, a timeout included, is neither.
STOPPED = "stopped"
DROPPED = "dropped"

#: How many of its works a lookup has requested and not had answered at a
#: time. Picard sends one a second, so four keep it busy unless answers take
#: over three seconds, and an album removed while its lookups are queued
#: leaves no more than four behind it, not the hundreds a box set of songs
#: requests at once.
WINDOW = 4

#: What a work's lookup includes: the aliases of the work only, as those of
#: its composers don't come with them. A canceled reply asking for other
#: includes is another plugin's (see WorkStore._reply_finished).
WORK_INC = "artist-rels+work-rels+aliases"


def picard_names(artist):
    """An artist's name and sort name as Picard tags the artists of works it finds itself.

    That follows "Artist names", under "Translate names when available:",
    and "Use artist sort name for translation", in Options > Metadata. The
    web service only gives the aliases of related artists in some lookups,
    and never in work lookups, so a composer with a name in another script
    is often only translated from its sort name ("Tchaikovsky, Pyotr
    Ilyich"). Picard's function is internal, so a later Picard could lose
    or change it. Either way naming fails, and WorkStore.name_artist logs
    that once and uses the main names: had a lost function quietly given
    them, every name would be untranslated with nothing in the log to say
    why.
    """
    if _translate_artist_node is None:
        raise ImportError("This Picard has no picard.mbjson._translate_artist_node")
    alias = _translate_artist_node(artist)
    return alias.name, alias.sort_name


def picard_punctuation():
    """How Picard converts the punctuation of its tags: asciipunct with
    "Convert Unicode punctuation characters to ASCII" on, else None."""
    return asciipunct if get_config().setting["convert_punctuation"] else None


class WorkStore:
    """Looks up works on MusicBrainz, sharing results between lookups.

    Concurrent requests for the same work (albums of the same opera, say)
    are merged into one, and results are cached for a while. The cache keeps
    the responses, and their artists are named each time they're read, so
    a change to Picard's options for translating names applies right away,
    and so does one to its option for converting punctuation, given by
    ``punctuation`` as picard_punctuation gives it.
    """

    def __init__(
        self,
        cache_seconds=CACHE_SECONDS,
        clock=time.monotonic,
        name_artist=main_names,
        punctuation=lambda: None,
    ):
        self._cache_seconds = cache_seconds
        self._clock = clock
        self._name_artist = name_artist
        self._punctuation = punctuation
        self._works = {}  # work ID -> (time fetched, response)
        self._pending = {}  # work ID -> callbacks waiting for it
        self._api = None
        # Whether _reply_finished is connected to Picard's network manager
        self._watching_replies = False
        # Whether name_artist has logged a failure: once is enough, as it
        # then fails for every artist
        self._naming_failure_logged = False

    def name_artist(self, artist):
        """An artist's names as the store's namer gives them, or its main names if it fails.

        The failure is logged the first time, as the namer, picard_names,
        relies on Picard's internals, and every name would then be
        untranslated. Their punctuation is converted as Picard converts its
        tags', so an artist the plugin adds, such as a composer inherited
        from a parent work, is named as Picard names one it tags itself.
        """
        try:
            names = self._name_artist(artist)
        except Exception:
            api = self._api
            if not self._naming_failure_logged and api is not None:
                self._naming_failure_logged = True
                api.logger.warning(
                    "Could not name artists as Picard does, so their main names are used: %s",
                    traceback.format_exc(),
                )
            names = main_names(artist)
        convert = self._punctuation()
        return names if convert is None else (convert(names[0]), convert(names[1]))

    def works(self, work_ids):
        """The cached works among some IDs, as a mapping from ID to WorkInfo.

        Only those are read from their responses: the cache holds every work
        looked up in the last ten minutes, as many as a box set of songs has,
        and an album needs only its own, a few at a time as its lookups
        climb.
        """
        now = self._clock()
        expired = [
            work_id
            for work_id, (fetched, _) in self._works.items()
            if now - fetched > self._cache_seconds
        ]
        for work_id in expired:
            del self._works[work_id]
        return {
            work_id: WorkInfo.from_json(self._works[work_id][1], self.name_artist)
            for work_id in work_ids
            if work_id in self._works
        }

    def watch(self, api):
        """Start looking up works, and noticing lookups the web service drops.

        Noticing canceled ones at once relies on Picard's network manager,
        which is internal: without it they're noticed later, by
        _requests_changed.
        """
        self._api = api
        web_service = api.web_service
        web_service.pending_requests_changed.connect(self._requests_changed)
        try:
            web_service.manager.finished.connect(self._reply_finished)
            self._watching_replies = True
        except Exception:
            api.logger.warning(
                "Lookups canceled without an answer will be noticed late: %s",
                traceback.format_exc(),
            )

    def unwatch(self):
        """Stop, failing the lookups still pending.

        Nothing would notice them dropped any more, so albums waiting for
        them could wait forever: they're failed even if Picard won't let go
        of the slots, which then do nothing, as the store has no API. Each
        slot is let go of on its own: one Picard keeps mustn't keep the
        other, which enabling the plugin again would connect twice.
        """
        api = self._api
        if api is None:
            return
        self._api = None
        web_service = api.web_service
        try:
            web_service.pending_requests_changed.disconnect(self._requests_changed)
        except Exception:
            api.logger.warning(
                "Could not stop watching Picard's requests: %s", traceback.format_exc()
            )
        if self._watching_replies:
            self._watching_replies = False
            try:
                web_service.manager.finished.disconnect(self._reply_finished)
            except Exception:
                api.logger.warning(
                    "Could not stop watching Picard's replies: %s", traceback.format_exc()
                )
        for work_id, callbacks in self._take_pending():
            self._call(api, callbacks, work_id, None)

    def request(self, work_id, callback):
        """Look up a work, then call ``callback(work_id, work, interrupted)``.

        ``work`` is the WorkInfo, or None if the lookup failed.
        ``interrupted`` is STOPPED or DROPPED if the lookup ended without an
        answer, and None otherwise. Returns False, and won't call
        ``callback``, if the request couldn't be sent.
        """
        if work_id in self._pending:
            self._pending[work_id].append(callback)
            return True
        api = self._api
        if api is None:
            # The plugin was disabled.
            return False
        self._pending[work_id] = [callback]
        try:
            api.mb_api.get(
                f"/work/{work_id}",
                partial(self._received, api, work_id),
                unencoded_queryargs={"inc": WORK_INC},
                priority=True,
                important=False,
            )
        except Exception:
            # Nothing will answer, so later lookups mustn't wait for it.
            del self._pending[work_id]
            api.logger.error("Could not request work %s: %s", work_id, traceback.format_exc())
            return False
        return True

    def _received(self, api, work_id, response, reply, error):
        work = None
        interrupted = None
        if error == QNetworkReply.NetworkError.OperationCanceledError:
            # Picard only reports canceled requests to their handlers when
            # the user stops network requests.
            api.logger.info("Lookup of work %s was stopped", work_id)
            interrupted = STOPPED
        elif error:
            api.logger.warning("Could not load work %s: %s", work_id, error)
        else:
            try:
                work = WorkInfo.from_json(response, self.name_artist)
                self._works[work_id] = (self._clock(), response)
            except Exception:
                api.logger.error("Could not read work %s: %s", work_id, traceback.format_exc())
        self._notify(api, work_id, work, interrupted)

    def _reply_finished(self, reply):
        """Fail a lookup whose reply was canceled without its handler being called.

        Qt 6.9 and earlier cancel a reply when its transfer times out (30
        seconds without data, by default), and Picard drops canceled
        replies without calling their handlers, unless the user stopped
        network requests. Picard's own slot runs first, so a lookup still
        pending here got no answer, and would otherwise wait until Picard's
        whole queue is idle (see _requests_changed), behind every other
        album's requests. Qt 6.10 and later report a TimeoutError, which
        reaches the handler. Picard cancels every reply as it exits, too:
        those are left alone, so nothing is requested or finished during
        shutdown.

        Only a reply asking for the work with the store's includes is taken
        for its own: another plugin's lookup of the same work, canceled,
        leaves the store's waiting for its answer. Picard keeps which
        request a reply was for to itself, so one identical to the store's
        can't be told apart.

        Every reply Picard gets comes here, so it returns at once unless the
        reply was canceled. It never raises, as Picard ends on an exception
        in a slot.
        """
        api = self._api
        if api is None:
            return
        try:
            if reply.error() != QNetworkReply.NetworkError.OperationCanceledError:
                return
            if getattr(api.tagger, "stopping", False):
                return
            url = reply.request().url()
            entity, _, work_id = url.path().rpartition("/")
            if not entity.endswith("/work") or work_id not in self._pending:
                return
            # Picard sends the includes percent-encoded ("%2B" for "+").
            inc = QUrlQuery(url).queryItemValue("inc", QUrl.ComponentFormattingOption.FullyDecoded)
            if inc != WORK_INC:
                return
            api.logger.warning("Lookup of work %s was canceled without an answer", work_id)
            self._notify(api, work_id, None)
        except Exception:
            api.logger.error("%s", traceback.format_exc())

    def _requests_changed(self):
        """Fail lookups the web service no longer has.

        Picard drops queued requests without calling their handlers when the
        user stops network requests. Without this, the lookups would stay
        pending, and every later album needing those works would wait for
        them forever. A lookup counts as a pending request until its handler
        is called, so if the web service has none while lookups are pending,
        they were dropped. That also catches any other drop, late: a
        transfer timeout on Qt 6.9 and earlier, which Picard drops too, if
        _reply_finished can't watch for it.
        """
        api = self._api
        if api is None or not self._pending or api.web_service.num_pending_web_requests:
            return
        for work_id, callbacks in self._take_pending():
            api.logger.warning("Lookup of work %s got no response", work_id)
            self._call(api, callbacks, work_id, None, DROPPED)

    def _take_pending(self):
        """Take every pending lookup from the store, to fail them all.

        All of them before any is failed, as failing one can have an album
        request the work it needs next, which another album may be waiting
        for. An album of Die Zauberflöte waits for "Die Zauberflöte, K. 620:
        Akt I", with Akt II to request next, while another album waits for
        Akt II. When both lookups are dropped, failing Akt I has the first
        album request Akt II. Had it joined the dropped lookup, still
        pending, Akt II would have failed for that album too, without ever
        being requested for it.
        """
        pending, self._pending = self._pending, {}
        return pending.items()

    def _notify(self, api, work_id, work, interrupted=None):
        self._call(api, self._pending.pop(work_id, []), work_id, work, interrupted)

    def _call(self, api, callbacks, work_id, work, interrupted=None):
        for callback in callbacks:
            try:
                callback(work_id, work, interrupted)
            except Exception:
                api.logger.error("%s", traceback.format_exc())


_store = WorkStore(name_artist=picard_names, punctuation=picard_punctuation)


class AncestorLookup:
    """Looks up the ancestors of performed works until every path is complete.

    A work only names its parent, so the climb goes a level at a time, and
    through the store's cache as far as it can before requesting anything.
    Then the works that performed parts arrange, and then the works
    performed whole (see _advance). If it had to wait for lookups,
    ``finished()`` is called once the paths are as complete as they can be,
    unless ``abandoned()`` is true by then, or the user stopped network
    requests while an album was loading.

    ``loaded`` says the recordings have finished loading already, as a
    standalone recording has. When the user stops network requests, or a
    lookup is dropped without an answer, its lookups then end, and
    ``finished()`` is called with the works found.

    Without ``requests``, it climbs through the cache alone, and a work
    missing from it counts as failed.
    """

    def __init__(self, api, store, recordings, finished, abandoned, loaded=False, requests=True):
        self.api = api
        self.store = store
        self.requests = requests
        #: The performances of each recording. Each is resolved on its own,
        #: as which work is the work depends on the others in its track.
        self.recordings = recordings
        self.finished = finished
        self.abandoned = abandoned
        self.loaded = loaded
        #: The ancestors received, or found in the cache. Kept here as well,
        #: as the cache can expire them during a long queue of lookups.
        self.works = {}
        self.failed = set()
        #: The works requested and not yet answered, WINDOW at most.
        self.waiting = set()
        #: The rest of the round's works, to request as answers come, last
        #: first.
        self.queued = []
        self.done = False

    def start(self):
        """Request the ancestors that aren't known; return whether there are none."""
        return self._advance_safely()

    def _advance_safely(self):
        try:
            self.done = self._advance()
        except Exception:
            self.api.logger.error("%s", traceback.format_exc())
            # Better the levels known so far than an album that never loads.
            self.done = True
        return self.done

    def _advance(self):
        """Request the next ancestors; return whether there are none to wait for.

        Then the works that performed parts arrange, to tell whether those
        parts are works, and then the works performed whole, which aren't
        ancestors, for the aliases and keys the release doesn't give. The
        aliases also say which words of a track's title are the work's
        rather than a section's.

        It goes in rounds: resolve() says which works are missing, and only
        once all of them have answered is it asked again. A round's works
        are requested WINDOW at a time, each answer bringing the next, and
        each is first sought in the cache, which another album's lookups
        may have filled meanwhile. A lookup that isn't done always waits for
        a work the store will answer: nothing else would advance it, and its
        album would never finish loading.
        """
        while True:
            while self.queued and len(self.waiting) < WINDOW:
                work_id = self.queued.pop()
                found = self.store.works((work_id,))
                if found:
                    self.works.update(found)
                elif self.requests and self.store.request(work_id, self._received):
                    self.waiting.add(work_id)
                else:
                    self.failed.add(work_id)
            if self.waiting:
                return False
            resolutions = [
                resolve(performed, self.works, self.failed) for performed in self.recordings
            ]
            unknown = frozenset().union(*(r.unknown | r.arranged | r.whole for r in resolutions))
            if not unknown:
                return True
            found = self.store.works(unknown)
            if found:
                self.works.update(found)
                continue
            self.queued = sorted(unknown, reverse=True)

    def _received(self, work_id, work, interrupted):
        if self.done:
            # A lookup still in flight when the climb ended.
            return
        if self.abandoned():
            self.done = True
            return
        if interrupted is not None and self.loaded:
            # Nothing more is requested after Stop, and the recording is
            # tagged with the works found, which needs no more requests.
            # Dropped some other way, it's tagged with those too: it has
            # loaded already, so nothing waits for its lookups.
            self.done = True
            self.finished()
            return
        if interrupted == STOPPED:
            # Picard then aborts the albums still loading, rather than have
            # them shown as loaded with tags missing. Its lookups that
            # hadn't started are dropped, and the album abandoned by then.
            self.done = True
            return
        # A lookup dropped other than by Stop counts as failed: the album
        # must go on, or it would never finish loading.
        if work is None:
            self.failed.add(work_id)
        else:
            self.works[work_id] = work
        self.waiting.discard(work_id)
        # Requesting the next works can fail too, which must still end the
        # lookup.
        if self._advance_safely():
            self.finished()


#: The works looked up for each album, for its tracks.
_album_works = weakref.WeakKeyDictionary()

#: The latest lookup of each standalone recording, so earlier ones can tell
#: it was reloaded. Tokens rather than lookups, as a lookup holds its track.
_standalone_lookups = weakref.WeakKeyDictionary()


def process_album(api, album, metadata, release_node):
    """Look up the parent works of the whole release before its tracks load.

    Picard creates an album's tracks, running the track processors, once
    the album has no critical tasks left, so each track is tagged once, with
    every level known, before later processors and the tagger scripts run.
    """
    recordings = [
        performances(recording, _store.name_artist)
        for recording in release_recordings(release_node)
    ]
    task_id = f"{api.plugin_id}_works_{uuid.uuid4().hex}"
    album_ref = weakref.ref(album)

    def abandoned():
        # The album no longer has the task if it was removed, stopped or
        # reloaded while the lookups were running.
        current = album_ref()
        return current is None or task_id not in current._pending_tasks

    def finished():
        current = album_ref()
        if current is not None:
            current.complete_task(task_id)
            # Picard only finishes loading an album when one of its own
            # requests ends, so a plugin's task has to do it.
            current._finalize_loading(None)

    # An album Picard restores from a session and then loads again is
    # tagged from the cache, and its works looked up when it's loaded again.
    requests = not _reloaded_after_restore(album)
    lookup = AncestorLookup(api, _store, recordings, finished, abandoned, requests=requests)
    _album_works[album] = lookup.works
    if not lookup.start():
        # Added directly rather than with api.add_album_task(), which gives
        # blocking tasks a 30 second timeout. Lookups queue behind the web
        # service's rate limit, so a box set with many works can take
        # longer, and an album finished early would miss tags. Failed or
        # stopped lookups still end the task.
        album.add_task(
            task_id,
            TaskType.CRITICAL,
            f"[{api.plugin_id}] Looking up parent works",
            plugin_id=api.plugin_id,
        )


def _reloaded_after_restore(album):
    """Whether Picard is restoring the album from a session, and will load it again after.

    Picard builds an album from the release a session saved while the
    album has its "session_restore" task. It then loads the album again
    from MusicBrainz, unless "Do not make MusicBrainz requests on restore"
    is on (SessionLoader._build_context), but not while the album has a
    task like the lookups', which would leave the album as the session
    saved it. With the option on, the works are looked up all the same:
    the session doesn't save them, and without them a number of Die
    Zauberflöte would lose every level above "Die Zauberflöte, K. 620: Akt
    I", the act the release gives as its parent.
    """
    if "session_restore" not in album._pending_tasks:
        return False
    setting = get_config().setting
    return not (setting["session_include_mb_data"] and setting["session_no_mb_requests_on_load"])


def process_track(api, track, metadata, track_node, release_node=None):
    # A standalone recording loaded again mustn't be tagged by earlier lookups.
    _standalone_lookups.pop(track, None)
    recording = track_node.get("recording", track_node)
    if "relations" not in recording:
        # "Use track relationships" is off: there is nothing to go on, so
        # leave existing tags alone.
        return
    metadata["~recording_work"] = metadata.getall("work")
    metadata["~recording_workid"] = metadata.getall("musicbrainz_workid")
    # It needs no lookups
    apply_recording_date(metadata, recording)
    performed = performances(recording, _store.name_artist)
    write_tags = partial(
        apply_tags,
        recording_title=recording.get("title"),
        performed=performed,
        convert=picard_punctuation(),
    )
    if isinstance(track, NonAlbumTrack):
        _tag_standalone(api, track, metadata, performed, write_tags)
    else:
        # The album's lookups have finished by now (see process_album).
        works = _album_works.get(track.album, {})
        write_tags(metadata, resolve(performed, works).segments)


def _tag_standalone(api, track, metadata, performed, write_tags):
    """Tag a standalone recording with what is known, and again if its lookups find more."""
    token = object()
    _standalone_lookups[track] = token
    # The tags as the tagger scripts left them when the track loaded, to
    # tell the tags changed in Picard since (see _update_standalone_track).
    # Kept here, so a load that fails before the scripts run leaves the
    # callback writing to a lookup that is abandoned.
    scripted = None

    def scripts_ran():
        nonlocal scripted
        try:
            loaded = Metadata()
            loaded.copy(track.metadata, copy_images=False)
        except Exception:
            # Picard runs this unguarded, as it loads the track. The scripts
            # are run again for the tags they left instead.
            api.logger.error("%s", traceback.format_exc())
        else:
            scripted = loaded

    _when_scripts_ran(track, scripts_ran)

    def abandoned():
        # Being reloaded, or reloaded since, or removed.
        album = track.album
        return (
            _standalone_lookups.get(track) is not token
            or not track.loaded
            or album is None
            or track not in album.tracks
        )

    def finished():
        segments = resolve(performed, lookup.works).segments
        # Nothing new if the lookups failed, so the track is left alone.
        if segments != tagged:
            _update_standalone_track(track, write_tags, segments, credits, scripted)

    lookup = AncestorLookup(api, _store, [performed], finished, abandoned, loaded=True)
    lookup.start()
    tagged = resolve(performed, lookup.works).segments
    before = _credits(metadata)
    try:
        write_tags(metadata, tagged)
    finally:
        # Even if tagging failed partway, so the lookups can still tag the
        # track, taking back what it added
        credits = (before, _credits(metadata))


def _when_scripts_ran(track, func):
    """Call ``func`` once Picard has run the tagger scripts on a standalone recording loading.

    Picard calls the track's callback right after the scripts, as it
    finishes loading, and keeps only one. One it set already, to move a
    file to the track (Tagger.move_file_to_nat), is called after ``func``,
    as that changes the track's tags, and whatever ``func`` does, so the
    file always gets there.
    """
    previous = getattr(track, "callback", None)

    def scripts_ran():
        try:
            func()
        finally:
            if previous is not None:
                previous()

    track.callback = scripts_ran


def _credits(metadata):
    return [[metadata.getall(name) for name in group] for group in CREDIT_TAGS]


def _update_standalone_track(track, write_tags, segments, credits, scripted):
    """Tag a standalone recording whose lookups finished after it loaded.

    Picard finishes loading a standalone recording as soon as the track
    processors return: it copies the metadata to the track's original
    metadata, then runs the tagger scripts on the metadata. The tags are
    written to the original metadata and those steps repeated, so the
    scripts see them, and the files updated. Tags changed in Picard since
    the track loaded are kept: those that differ from the tags as the
    scripts left them then, ``scripted``. Running the scripts again
    instead would take, for an edit, the output of a script changed
    meanwhile, or of one whose output differs from run to run, such as
    one that sets the date it ran. That is still done if Picard didn't
    say when the scripts ran (``scripted`` is None).

    Each file starts again from its own tags, as when it's added to the
    track, gets the track's, and keeps the tags changed in Picard on that
    file alone (see _file_edits). Updated from the tags it has, as Picard
    updates a file with "Clear existing tags" off, it would keep a tag a
    script set only for want of what the lookups found: with
    "$if($not(%movementtotal%),$set(comment,incomplete))", a file of Die
    Zauberflöte's "Akt I: No. 1 Introduktion" would be saved "incomplete".
    It would keep the tags deleted then too, as Picard deletes a file's
    deleted tags again whenever it updates the file, so it would never get
    its movementtotal, and one that had one would lose it when saved. One
    of those deleted from a file in Picard meanwhile can't be told from the
    others, and comes back.

    The credits inherited when the track loaded are taken back first (see
    _take_back_credits).

    The track keeps its cover art, which the original metadata doesn't
    have: Picard gathers there the covers of all the track's files. Copied
    with the tags, they would be given to every file, so two files of
    "Akt I: No. 1 Introduktion" with a cover each would both be saved with
    both, and a cover added to the track in Picard meanwhile would be lost.
    """
    if scripted is None:
        scripted = Metadata(track.orig_metadata)
        _run_scripts(track, scripted)
    changes = track.metadata.diff(scripted)
    changed = {*changes.keys(), *changes.deleted_tags}
    edits = [(file, _file_edits(track, file, changed)) for file in track.files]
    _take_back_credits(track, credits)
    write_tags(track.orig_metadata, segments)
    images = track.metadata.images
    track.metadata.copy(track.orig_metadata, copy_images=False)
    track.metadata.images = images
    _run_scripts(track, track.metadata)
    track.metadata.update(changes)
    for file, file_edits in edits:
        _reset_file(file)
        track.update_file_metadata(file)
        file.metadata.update(file_edits)
        file.update(signal=False)
    track.update()
    album = track.album
    if album is not None:
        album.update(update_tracks=False)


def _file_edits(track, file, changed):
    """The tags changed in Picard on one file of a standalone recording alone.

    They're those that differ from the tags Picard would give the file were
    it added to the track now. Picard's metadata box changes a track's
    files with the track, so a title edited on the track is in its files
    too, and only one edited on a file alone differs. Picard gives a
    standalone recording's files all the track's tags whenever it updates
    them, so a title edited on one of two files of "Akt I: No. 1
    Introduktion" would otherwise give way to the track's. The tags
    ``changed`` on the track in Picard are left out: Picard gives the
    track's change to every file, and a file without it, as when another
    plugin changed the track alone, would otherwise keep its old value.

    The file is left with the tags Picard would give it.
    """
    edited = Metadata(file.metadata)
    _reset_file(file)
    track.update_file_metadata(file)
    edits = edited.diff(file.metadata)
    for name in changed:
        _remove(edits, name)
    return edits


def _reset_file(file):
    """Give a file its own tags again, as Picard does when it leaves a track (Track.remove_file).

    Its covers stay as they are, as the track gives them to it right after.
    """
    original = Metadata(file.orig_metadata)
    original.images = file.metadata.images
    file.copy_metadata(original, preserve_deleted=False)


def _take_back_credits(track, credits):
    """Take back from a standalone recording the credits it inherited when it loaded.

    ``credits`` are its credit tags before and after it was tagged then.
    They're taken back as the tags only ever have credits added. One
    inherited from a work known then may not be now: a recording of a song
    and of a verse two levels below it has a segment for the song, which
    inherits its show's writer, until the lookups find the level between
    them, and then one for the verse alone, which credits its own writer.
    Credits another plugin has changed since are left as they are, each
    group of CREDIT_TAGS together: had its track processor renamed the
    composers, the IDs and sort names taken back alone would leave the
    inherited composer's name with no ID, and it would be added again. A
    tag the track didn't have is removed, not deleted, so its files keep
    their own, as they would on an album, where credits are never deleted:
    with "Clear existing tags" off, a file of that recording with a writer
    would otherwise lose it when saved, and so would any file added to the
    track later. The files start again from their own tags (see
    _update_standalone_track), so the credit Picard copied over theirs is
    gone from them too, unless it was deleted from one of them in Picard
    meanwhile, an edit that file keeps (see _file_edits).
    """
    now = _credits(track.orig_metadata)
    for group, old, new, current in zip(CREDIT_TAGS, *credits, now, strict=True):
        if old == new or current != new:
            continue
        for name, values in zip(group, old, strict=True):
            if values:
                track.orig_metadata[name] = values
            else:
                _remove(track.orig_metadata, name)


def _remove(metadata, name):
    """Remove a tag without deleting it: Picard deletes a deleted tag from the files too."""
    metadata.delete(name)
    metadata.deleted_tags.discard(name)


def _run_scripts(track, metadata):
    """Run the tagger scripts as this Picard does when a recording loads.

    Picard 3.0.5 and earlier strip the whitespace from the tags after the
    scripts, with run_scripts(metadata, strip_whitespace=True). Picard 3.0.6
    no longer strips it and run_scripts takes no strip_whitespace, so the
    old call fails there. The scripts must run as Picard ran them when the
    track loaded, so the tags are those Picard would give it: a script's
    "$set(work,%work% )" leaves a space that 3.0.6 keeps. Where the tags as
    the scripts left them then are rebuilt by running the scripts again,
    stripping it would also count as a change made in Picard.
    """
    if "strip_whitespace" in inspect.signature(track.run_scripts).parameters:
        track.run_scripts(metadata, strip_whitespace=True)
    else:
        track.run_scripts(metadata)


def enable(api: PluginApi) -> None:
    api.register_album_metadata_processor(process_album)
    api.register_track_metadata_processor(process_track)
    _store.watch(api)


def disable() -> None:
    _store.unwatch()
