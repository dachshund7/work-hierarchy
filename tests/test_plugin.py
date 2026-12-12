"""The plugin running inside Picard's real album and track loading code."""

import gc
import json
import logging
import weakref
from functools import partial
from unittest.mock import MagicMock

import pytest
from picard.album import AlbumStatus, NatAlbum
from picard.coverart.image import CoverArtImage
from picard.coverart.setters import CoverArtSetter, CoverArtSetterMode
from picard.file import File
from picard.metadata import Metadata, track_metadata_processors
from picard.session.session_loader import AlbumManager
from picard.track import NonAlbumTrack
from picard.ui.metadatabox import apply_tag_values
from picard.util.imagelist import ImageList
from PyQt6 import QtNetwork
from support import (
    finished_reply,
    load_fixture,
    load_work,
    request_url,
    start_album_load,
    without_credits,
)
from support import recording as fixture_recording

BWV_831 = "13c7fae5-83ee-4a34-be2f-efbf7a0e6639"
ZAUBERFLOETE = "e208c5f5-5d37-3dfc-ac0b-999f207c9e46"
AKT_I = "5adc213f-700a-4435-9e95-831ed720f348"
AKT_II = "a2e62eb9-6b1d-4a98-aa60-7e09dcb2ae48"
BV_B_27 = "049c7f6c-f16f-4f4f-ba8a-e626aebb6971"
BV_B_27_2 = "4d11e286-273a-3a80-b8a6-386272c3bbbc"
BV_B_27_3 = "0596a71a-8239-48c9-89ce-76f70dfaee15"
BWV_645 = "d729ebbf-c2d5-3193-a698-96ef50541fa6"
BWV_659_2 = "937fff7e-a992-3606-8fd6-5a402f581d9e"
# Bach Nostalghia's other works: those looked up as parents, and those
# performed whole
BWV_552 = "c4bcc1b8-43de-4cc0-b761-44471d7f316a"
BWV_971 = "97a2c256-65d3-4da7-a633-6624261a7cf4"
KOMMST_DU_NUN = "325faba8-c37b-48dd-9a08-9f54acc43e30"
SICILIANO = "c58e3082-2ca6-3b3c-bec4-fea34c9b320b"
TOCCATA = "d34155e2-4a26-434f-89a9-60b857922c16"


def track(album, disc, number):
    return next(
        t
        for t in album.tracks
        if t.metadata["discnumber"] == str(disc) and t.metadata["tracknumber"] == str(number)
    )


def tags(t, *names):
    return {name: t.metadata.getall(name) for name in names}


def plugin_errors(caplog):
    return [
        record.getMessage()
        for record in caplog.records
        if record.name.startswith("main.plugin.work_hierarchy_") and record.levelno >= logging.ERROR
    ]


def enable_script(settings, script):
    settings["enable_tagger_scripts"] = True
    settings["list_of_scripts"] = [(0, "test", True, script)]


def zauberfloete_recording():
    """The recording of track 1/2, "Akt I: No. 1 Introduktion", a fresh copy each call."""
    return fixture_recording("zauberfloete", 1, 2)


def standalone_track(picard_env, recording):
    """A standalone recording's track in Picard's "Standalone recordings", not loaded yet."""
    picard_env.tagger.nats = NatAlbum()
    t = NonAlbumTrack(recording["id"])
    picard_env.tagger.nats.tracks.append(t)
    return t


def load_standalone(picard_env, recording):
    """A standalone recording with one file, loaded the way Picard does."""
    t = standalone_track(picard_env, recording)
    file = MagicMock()
    file.metadata = Metadata()
    file.orig_metadata = Metadata()
    t.files.append(file)
    t._parse_recording(recording)
    return t, file


def load_standalone_with_file(picard_env, recording, path, tags=None):
    """A standalone recording with a real file, which has ``tags``, attached as it loads.

    Picard copies the track's tags to its files once it has loaded, and
    again when the plugin updates the track: File.copy_metadata, which
    keeps the tags deleted the first time deleted (see
    _update_standalone_track). The file needn't exist.
    """
    t = standalone_track(picard_env, recording)
    file = File(str(path))
    for name, value in (tags or {}).items():
        file.orig_metadata[name] = value
        file.metadata[name] = value
    t.files.append(file)
    t._recording_request_finished(recording, None, None)
    return t, file


def cover(color):
    """A cover of one pixel: Picard tells images apart by their data."""
    palette = bytes([color] * 3) + b"\xff\xff\xff"
    pixel = b",\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;"
    return CoverArtImage(data=b"GIF89a\x01\x00\x01\x00\x80\x00\x00" + palette + pixel)


def load_standalone_with_covers(picard_env, recording, tmp_path):
    """A standalone recording with two files, each with its own cover, and the covers.

    The files are attached once the track has loaded, as Picard attaches
    them (Tagger.move_file_to_nat). The track's original metadata then
    has the covers of all its files, in no order, and the track and the
    files none to save, which leaves each file the cover it has.
    """
    t = standalone_track(picard_env, recording)
    t._recording_request_finished(recording, None, None)
    covers = [cover(0), cover(1)]
    files = []
    for name, image in zip(("a.flac", "b.flac"), covers, strict=True):
        file = File(str(tmp_path / name))
        file.orig_metadata.images = ImageList([image])
        file.metadata.images = ImageList([image])
        t.add_file(file)
        files.append(file)
    assert set(t.orig_metadata.images) == set(covers)
    return t, files, covers


def test_album_waits_for_work_lookups(picard_env):
    web = picard_env.web
    album = start_album_load(load_fixture("bach_keyboard_suites"))

    assert not album.loaded
    assert album.has_critical_tasks()

    web.serve()

    assert album.loaded
    assert not album.has_critical_tasks()
    assert album.errors == []


def test_one_lookup_per_parent_work(picard_env):
    web = picard_env.web
    start_album_load(load_fixture("bach_keyboard_suites"))
    web.serve()

    # Twenty tracks, three suites; their collections are not looked up.
    assert sorted(web.requested) == sorted([
        BWV_831,
        "ddd67114-e7d5-4b79-bffc-38d6e9ea4ca9",
        "eb3a7cf5-a796-4d88-acd3-beac6f43b657",
    ])
    assert all(
        call["unencoded_queryargs"] == {"inc": "artist-rels+work-rels+aliases"}
        for call in web.calls
    )


def test_track_with_two_movements(picard_env):
    web = picard_env.web
    album = start_album_load(load_fixture("bach_keyboard_suites"))
    web.serve()

    t = track(album, 1, 4)
    assert tags(t, "work", "movement", "movementnumber", "movementtotal", "showmovement") == {
        "work": ["Ouvertüre nach französischer Art h-Moll, BWV 831"],
        "movement": ["Passepied I / Passepied II"],
        "movementnumber": ["5"],
        "movementtotal": ["11"],
        "showmovement": ["1"],
    }
    document = json.loads(t.metadata["work_hierarchy"])
    assert [segment["path"][-1]["name"] for segment in document["segments"]] == [
        "Passepied I",
        "Passepied II",
    ]
    # Picard's own work tags are still available to scripts.
    assert t.metadata.getall("~recording_work") == [
        "Ouvertüre nach französischer Art h-Moll, BWV 831: V. Passepied I",
        "Ouvertüre nach französischer Art h-Moll, BWV 831: VI. Passepied II",
    ]
    assert len(t.metadata.getall("musicbrainz_workid")) == 2
    # Picard 3's musicbrainz_composerid holds the performed works' composers,
    # the same IDs as the JSON's.
    assert t.metadata.getall("musicbrainz_composerid") == [
        composer["id"] for composer in document["segments"][0]["path"][-1]["composers"]
    ]


def test_original_metadata_has_the_final_tags(picard_env):
    web = picard_env.web
    album = start_album_load(load_fixture("bach_keyboard_suites"))
    web.serve()

    t = track(album, 1, 4)
    assert t.orig_metadata["movement"] == "Passepied I / Passepied II"
    assert t.orig_metadata["work_hierarchy"] == t.metadata["work_hierarchy"]


def test_tracks_get_their_recording_date(picard_env):
    web = picard_env.web
    album = start_album_load(load_fixture("zauberfloete"))
    web.serve()
    assert track(album, 1, 4).metadata["recordingdate"] == "1937-11-08/1938-03-08"

    album = start_album_load(load_fixture("bach_keyboard_suites"))
    web.serve()
    assert "recordingdate" not in track(album, 1, 4).metadata


def test_opera_three_levels(picard_env):
    web = picard_env.web
    album = start_album_load(load_fixture("zauberfloete"))
    web.serve()

    assert album.loaded
    assert sorted(web.requested) == sorted([ZAUBERFLOETE, AKT_I, AKT_II])

    t = track(album, 1, 2)
    assert t.metadata["work"] == "Die Zauberflöte, K. 620"
    assert t.metadata["movement"] == (
        "Akt I: No. 1 Introduktion „Zu Hilfe! Zu Hilfe!” (Tamino, Damen)"
    )
    path = json.loads(t.metadata["work_hierarchy"])["segments"][0]["path"]
    assert [node["name"] for node in path] == [
        "Die Zauberflöte, K. 620",
        "Akt I",
        "No. 1 Introduktion „Zu Hilfe! Zu Hilfe!” (Tamino, Damen)",
    ]
    assert path[0]["type"] == "Opera"
    assert path[1]["part_attributes"] == ["act"]

    t = track(album, 2, 20)
    assert t.metadata["movement"] == (
        "Akt II: „Die Strahlen der Sonne vertreiben die Nacht” (Sarastro)"
        " / „Heil sei euch Geweihten” (Chor)"
    )


def test_pregap_and_data_tracks_are_looked_up(picard_env):
    release = load_fixture("zauberfloete")
    first, second = release["media"]
    # Only these two tracks are left, so only they need the acts and opera.
    first["pregap"] = first["tracks"][1]
    second["data-tracks"] = [second["tracks"][0]]
    for medium in release["media"]:
        medium["tracks"], medium["track-count"] = [], 0
    album = start_album_load(release)
    picard_env.web.serve()

    assert album.loaded
    assert [t.metadata["work"] for t in album.tracks] == ["Die Zauberflöte, K. 620"] * 2
    assert sorted(picard_env.web.requested) == sorted([ZAUBERFLOETE, AKT_I, AKT_II])


def test_part_of_a_number_is_named_after_its_recording(picard_env):
    web = picard_env.web
    album = start_album_load(load_fixture("zauberfloete"))
    web.serve()

    # The recording, "Die Zauberflöte: Akt I. „O ew’ge Nacht“ (Tamino,
    # Priester)", is of only part of a long number.
    t = track(album, 1, 11)
    [segment] = json.loads(t.metadata["work_hierarchy"])["segments"]
    assert segment["attributes"] == ["partial"]
    assert segment["excerpt"] == "„O ew’ge Nacht“ (Tamino, Priester)"
    assert t.metadata["movement"] == "Akt I: „O ew’ge Nacht“ (Tamino, Priester)"
    assert segment["path"][-1]["name"].startswith("„Zurück!” … „Zurück?”")


def test_section_of_a_work_without_parts_is_named_after_its_recording(picard_env):
    album = start_album_load(load_fixture("liszt_recital"))
    picard_env.web.serve()

    # The recording, "Piano Sonata in B minor, S. 178: II. Grandioso –
    # Recitativo –", is of part of the sonata, which has no parts on
    # MusicBrainz.
    assert tags(track(album, 1, 2), "work", "movement", "movementnumber", "showmovement") == {
        "work": ["Sonata for Piano in B minor, S. 178"],
        "movement": ["II. Grandioso – Recitativo"],
        "movementnumber": [],
        "showmovement": ["1"],
    }


MOZART_ID = "b972f589-fb0e-474e-b64a-803b0364fa75"


def hyphenated_mozart(work):
    """Mozart's name with a Unicode hyphen, U+2010, as MusicBrainz writes
    Rimsky-Korsakov's."""
    for rel in work.get("relations", ()):
        artist = rel.get("artist")
        if artist and artist.get("id") == MOZART_ID:
            artist["name"] = "Wolfgang\u2010Amadeus Mozart"
            artist["sort-name"] = "Mozart, Wolfgang\u2010Amadeus"


def test_punctuation_is_converted_as_picard_converts_its_own(picard_env):
    picard_env.settings["convert_punctuation"] = True
    album = start_album_load(load_fixture("liszt_recital"))
    picard_env.web.serve()

    # The section the title names, "II. Grandioso – Recitativo"
    t = track(album, 1, 2)
    assert t.metadata["movement"] == "II. Grandioso - Recitativo"
    [segment] = json.loads(t.metadata["work_hierarchy"])["segments"]
    assert segment["excerpt"] == "II. Grandioso - Recitativo"

    # The composer inherited from the opera, named as Picard names one it
    # tags itself
    album = start_album_load(zauberfloete_with_unlinked_composer())
    picard_env.web.serve(edit=hyphenated_mozart)
    assert tags(track(album, 1, 2), "work", "movement", "composer", "composersort") == {
        "work": ["Die Zauberflöte, K. 620"],
        "movement": ['Akt I: No. 1 Introduktion "Zu Hilfe! Zu Hilfe!" (Tamino, Damen)'],
        "composer": ["Wolfgang-Amadeus Mozart"],
        "composersort": ["Mozart, Wolfgang-Amadeus"],
    }
    document = track(album, 1, 2).metadata["work_hierarchy"]
    assert not {"„", "“", "”", "\u2010"} & set(document)
    json.loads(document)


def zauberfloete_with_unlinked_composer(credits=("composer",)):
    """The release, with the composer, or other ``credits``, of track 1/2's number removed."""
    release = load_fixture("zauberfloete")
    without_credits(release["media"][0]["tracks"][1]["recording"], credits)
    return release


def test_composer_is_inherited_from_the_parent_work(picard_env):
    web = picard_env.web
    album = start_album_load(zauberfloete_with_unlinked_composer())
    web.serve()

    assert tags(track(album, 1, 2), "composer", "composersort", "musicbrainz_composerid") == {
        "composer": ["Wolfgang Amadeus Mozart"],
        "composersort": ["Mozart, Wolfgang Amadeus"],
        "musicbrainz_composerid": [MOZART_ID],
    }
    # Tracks with their own composer are as Picard tagged them.
    assert track(album, 1, 3).metadata.getall("musicbrainz_composerid") == [MOZART_ID]


def composer_as_writer(work):
    """Mozart credited as the writer of the works above track 1/2's number."""
    for rel in work.get("relations", ()):
        if rel.get("type") == "composer":
            rel["type"] = "writer"


def test_writer_is_inherited_from_the_parent_work(picard_env):
    # As for a verse of a song credited to its writer, which credits no one:
    # the number without its librettist too
    web = picard_env.web
    album = start_album_load(zauberfloete_with_unlinked_composer(("composer", "librettist")))
    web.serve(edit=composer_as_writer)

    # Named and sorted as Picard writes a work's own writers
    assert tags(track(album, 1, 2), "composer", "writer", "~writersort") == {
        "composer": [],
        "writer": ["Wolfgang Amadeus Mozart"],
        "~writersort": ["Mozart, Wolfgang Amadeus"],
    }
    # Tracks with their own composer get no writer.
    assert tags(track(album, 1, 3), "writer") == {"writer": []}
    # The work_hierarchy tag gives the opera and the act their writer, with
    # the ID that Picard's writer tags lack. None of the three has a composer.
    path = json.loads(track(album, 1, 2).metadata["work_hierarchy"])["segments"][0]["path"]
    assert [node["composers"] for node in path] == [[], [], []]
    assert [[writer["id"] for writer in node["writers"]] for node in path] == [
        [MOZART_ID],
        [MOZART_ID],
        [],
    ]


def test_writer_of_the_music_alone_is_inherited_as_composer(picard_env):
    # The number credits Schikaneder for its words, so Mozart, credited as
    # writer above it, wrote only its music
    album = start_album_load(zauberfloete_with_unlinked_composer())
    picard_env.web.serve(edit=composer_as_writer)

    assert tags(track(album, 1, 2), "composer", "musicbrainz_composerid", "writer") == {
        "composer": ["Wolfgang Amadeus Mozart"],
        "musicbrainz_composerid": [MOZART_ID],
        "writer": [],
    }


def cyrillic_mozart(work):
    """Mozart's name in Cyrillic, as for a composer whose main name on
    MusicBrainz is in another script."""
    for rel in work.get("relations", ()):
        artist = rel.get("artist")
        if artist and artist.get("id") == MOZART_ID:
            artist["name"] = "Вольфганг Амадей Моцарт"


def test_inherited_composers_are_named_as_picard_names_composers(picard_env):
    # Without "Translate artist names", MusicBrainz's main name, as Picard
    # writes for the composers it finds itself
    album = start_album_load(zauberfloete_with_unlinked_composer())
    picard_env.web.serve(edit=cyrillic_mozart)
    assert track(album, 1, 2).metadata.getall("composer") == ["Вольфганг Амадей Моцарт"]

    # With it and "Use artist sort name for translation", the sort name
    # turned around, as work lookups give no aliases of their composers
    picard_env.settings["translate_artist_names"] = True
    picard_env.settings["translate_from_sortname"] = True
    album = start_album_load(zauberfloete_with_unlinked_composer())
    picard_env.web.serve(edit=cyrillic_mozart)
    assert tags(track(album, 1, 2), "composer", "composersort") == {
        "composer": ["Wolfgang Amadeus Mozart"],
        "composersort": ["Mozart, Wolfgang Amadeus"],
    }
    hierarchy = json.loads(track(album, 1, 2).metadata["work_hierarchy"])
    names = {
        (composer["name"], composer["sort_name"])
        for segment in hierarchy["segments"]
        for node in segment["path"]
        for composer in node["composers"]
    }
    assert names == {("Wolfgang Amadeus Mozart", "Mozart, Wolfgang Amadeus")}


def _changed_translate_artist_node(artist):
    raise TypeError("changed")


# As a later Picard could change its internal function, or lose it
@pytest.mark.parametrize("translate", [_changed_translate_artist_node, None])
def test_artists_get_their_main_names_if_picard_cannot_name_them(
    picard_env, monkeypatch, caplog, translate
):
    monkeypatch.setattr(picard_env.module, "_translate_artist_node", translate)
    album = start_album_load(zauberfloete_with_unlinked_composer())
    picard_env.web.serve(edit=cyrillic_mozart)

    assert track(album, 1, 2).metadata.getall("composer") == ["Вольфганг Амадей Моцарт"]
    # Logged once, though it failed for every artist
    failures = [r for r in caplog.records if "Could not name artists" in r.getMessage()]
    assert len(failures) == 1
    assert plugin_errors(caplog) == []


def test_lyricist_is_inherited_by_sung_works(picard_env):
    album = start_album_load(load_fixture("zauberfloete"))
    picard_env.web.serve()

    schikaneder = {"lyricist": ["Emanuel Schikaneder"], "~lyricistsort": ["Schikaneder, Emanuel"]}
    # „Tamino mein! O welch Glück!”, which credits no librettist
    assert tags(track(album, 2, 15), "lyricist", "~lyricistsort") == schikaneder
    # As Picard tagged it, from the number's own credit
    assert tags(track(album, 1, 2), "lyricist", "~lyricistsort") == schikaneder
    # One number crediting him and one not
    assert tags(track(album, 2, 20), "lyricist", "~lyricistsort") == schikaneder
    # The Ouvertüre and "Marsch der Priester", which have no words
    for disc in (1, 2):
        assert tags(track(album, disc, 1), "lyricist", "~lyricistsort") == {
            "lyricist": [],
            "~lyricistsort": [],
        }


def test_later_processors_see_the_complete_tags(picard_env):
    seen = {}

    def later_processor(track, metadata, track_node, release_node=None):
        if (metadata["discnumber"], metadata["tracknumber"]) == ("1", "2"):
            seen.update({name: metadata.getall(name) for name in ("work", "movement", "composer")})
        metadata.add("composer", "Arranger")
        metadata.add("musicbrainz_composerid", "arranger-id")

    # Lower priority: runs after the plugin's processor.
    track_metadata_processors.register(later_processor.__module__, later_processor, -10)
    try:
        album = start_album_load(zauberfloete_with_unlinked_composer())
        picard_env.web.serve()
    finally:
        track_metadata_processors.functions.unregister(
            later_processor.__module__, lambda function: function is later_processor
        )

    assert seen == {
        "work": ["Die Zauberflöte, K. 620"],
        "movement": ["Akt I: No. 1 Introduktion „Zu Hilfe! Zu Hilfe!” (Tamino, Damen)"],
        "composer": ["Wolfgang Amadeus Mozart"],
    }
    # What they change stays.
    assert tags(track(album, 1, 2), "composer", "musicbrainz_composerid") == {
        "composer": ["Wolfgang Amadeus Mozart", "Arranger"],
        "musicbrainz_composerid": [MOZART_ID, "arranger-id"],
    }


def test_tagger_scripts_see_the_new_tags(picard_env):
    web = picard_env.web
    enable_script(picard_env.settings, "$set(comment,%work% | %movement% | %_workid%)")
    album = start_album_load(load_fixture("bach_keyboard_suites"))
    web.serve()

    assert track(album, 1, 4).metadata["comment"] == (
        f"Ouvertüre nach französischer Art h-Moll, BWV 831 | Passepied I / Passepied II | {BWV_831}"
    )


def test_stopped_lookups_do_not_block_later_albums(picard_env, caplog):
    web = picard_env.web
    first = start_album_load(load_fixture("zauberfloete"))
    # Stopped before the lookups start
    web.stop(albums=[first])
    web.requested.clear()

    second = start_album_load(load_fixture("zauberfloete"))
    web.serve()

    assert sorted(web.requested) == sorted([ZAUBERFLOETE, AKT_I, AKT_II])
    assert second.loaded
    assert track(second, 1, 2).metadata["work"] == "Die Zauberflöte, K. 620"
    assert plugin_errors(caplog) == []


def zauberfloete_by_acts():
    """The release without the numbers that are parts of the opera itself.

    The rest are parts of an act, so the opera is only looked up once an
    act has arrived.
    """
    release = load_fixture("zauberfloete")
    for medium in release["media"]:
        medium["tracks"] = [
            track
            for track in medium["tracks"]
            if not any(
                rel.get("type") == "parts"
                and rel.get("direction") == "backward"
                and rel["work"]["id"] == ZAUBERFLOETE
                for performance in track["recording"]["relations"]
                if performance.get("type") == "performance"
                for rel in performance["work"].get("relations", [])
            )
        ]
    return release


def test_removed_album_is_not_finished(picard_env, caplog):
    web = picard_env.web
    album = start_album_load(zauberfloete_by_acts())
    assert sorted(web.requested) == sorted([AKT_I, AKT_II])
    # What Picard does when an album is removed.
    album.cancel_tasks()
    web.serve()

    assert not album.loaded
    # The acts' lookups were already queued; the opera isn't looked up.
    assert sorted(web.requested) == sorted([AKT_I, AKT_II])
    assert plugin_errors(caplog) == []


def test_lookups_are_requested_a_few_at_a_time(picard_env, monkeypatch):
    web = picard_env.web
    monkeypatch.setattr(picard_env.module, "WINDOW", 1)
    album = start_album_load(load_fixture("zauberfloete"))

    # The opera and its two acts, one at a time, each answer bringing the
    # next
    for work_id in (AKT_I, AKT_II, ZAUBERFLOETE):
        assert [queued for queued, _ in web.queue] == [work_id]
        web.answer(work_id)

    assert album.loaded
    assert track(album, 1, 2).metadata["movementtotal"] == "31"


def test_each_answer_brings_the_next_lookup(picard_env, monkeypatch):
    web = picard_env.web
    monkeypatch.setattr(picard_env.module, "WINDOW", 2)
    start_album_load(load_fixture("zauberfloete"))
    assert [queued for queued, _ in web.queue] == [AKT_I, AKT_II]

    web.answer(AKT_I)

    # The opera is requested without waiting for Act II.
    assert [queued for queued, _ in web.queue] == [AKT_II, ZAUBERFLOETE]


@pytest.mark.parametrize("window", [1, 2])
def test_lookups_find_the_same_works_a_few_at_a_time(picard_env, monkeypatch, window):
    # The Liszt recital's first round has four works.
    web, module = picard_env.web, picard_env.module

    def load():
        module._store._works.clear()
        web.requested.clear()
        album = start_album_load(load_fixture("liszt_recital"))
        web.serve()
        assert album.loaded
        return sorted(web.requested), [dict(t.metadata.rawitems()) for t in album.tracks]

    expected = load()
    monkeypatch.setattr(module, "WINDOW", window)
    assert load() == expected


def test_removed_album_leaves_only_its_window_of_lookups(picard_env, caplog, monkeypatch):
    web = picard_env.web
    monkeypatch.setattr(picard_env.module, "WINDOW", 1)
    album = start_album_load(zauberfloete_by_acts())
    album.cancel_tasks()
    web.serve()

    assert not album.loaded
    # Act II was still to be requested, and isn't.
    assert web.requested == [AKT_I]
    assert plugin_errors(caplog) == []


def test_stopped_album_requests_nothing_more(picard_env, caplog, monkeypatch):
    web = picard_env.web
    monkeypatch.setattr(picard_env.module, "WINDOW", 1)
    album = start_album_load(load_fixture("zauberfloete"))
    # Stopped before the lookup starts
    web.stop(albums=[album])
    web.serve()

    assert web.requested == [AKT_I]
    assert plugin_errors(caplog) == []


def test_album_whose_lookup_got_no_response_requests_the_next(picard_env, monkeypatch):
    web = picard_env.web
    monkeypatch.setattr(picard_env.module, "WINDOW", 1)
    album = start_album_load(load_fixture("zauberfloete"))
    # Dropped without its handler being called, though the album wasn't
    # stopped
    web.queue.clear()
    web.pending_requests_changed.emit()

    assert web.requested == [AKT_I, AKT_II]
    web.serve()
    assert album.loaded
    assert track(album, 1, 2).metadata["movementtotal"] == ""
    assert track(album, 2, 1).metadata["work"] == "Die Zauberflöte, K. 620"


def test_album_requests_its_next_work_though_another_albums_lookup_of_it_got_no_response(
    picard_env, monkeypatch
):
    web, module = picard_env.web, picard_env.module
    monkeypatch.setattr(module, "WINDOW", 1)
    album = start_album_load(load_fixture("zauberfloete"))
    # Another album is waiting for Act II, which this one requests next.
    answers = []
    module._store.request(AKT_II, lambda *args: answers.append(args))
    # Both dropped without their handlers being called
    web.queue.clear()
    web.pending_requests_changed.emit()

    assert answers == [(AKT_II, None, module.DROPPED)]
    assert web.requested == [AKT_I, AKT_II, AKT_II]
    web.serve()
    assert album.loaded
    assert track(album, 2, 20).metadata["work"] == "Die Zauberflöte, K. 620"


def test_works_looked_up_meanwhile_are_taken_from_the_cache(picard_env, monkeypatch):
    web, module = picard_env.web, picard_env.module
    monkeypatch.setattr(module, "WINDOW", 1)
    album = start_album_load(load_fixture("zauberfloete"))
    web.answer(AKT_I)
    # Another album looks up the opera while Act II's lookup is waiting.
    module._store.request(ZAUBERFLOETE, lambda *args: None)
    web.answer(ZAUBERFLOETE)
    web.answer(AKT_II)

    # The opera, last of the album's works, isn't requested again, and
    # nothing is left to wait for.
    assert web.requested == [AKT_I, AKT_II, ZAUBERFLOETE]
    assert album.loaded
    assert track(album, 2, 1).metadata["work"] == "Die Zauberflöte, K. 620"


def test_last_request_that_fails_to_send_still_finishes_the_album(picard_env, monkeypatch):
    web = picard_env.web
    monkeypatch.setattr(picard_env.module, "WINDOW", 1)
    get_url = web.get_url

    def get_url_failing_for_the_opera(url, handler, **kwargs):
        if url.path().endswith(ZAUBERFLOETE):
            raise RuntimeError("broken")
        return get_url(url, handler, **kwargs)

    monkeypatch.setattr(web, "get_url", get_url_failing_for_the_opera)
    album = start_album_load(load_fixture("zauberfloete"))
    web.serve()

    assert web.requested == [AKT_I, AKT_II]
    assert album.loaded
    assert not album.has_critical_tasks()
    # The opera is known from its acts, but how many parts it has only from
    # its own lookup.
    overture = track(album, 1, 1)
    assert (overture.metadata["work"], overture.metadata["movementtotal"]) == (
        "Die Zauberflöte, K. 620",
        "",
    )
    assert track(album, 1, 2).metadata["movementtotal"] == "31"


def test_error_while_requesting_the_next_works_still_loads_the_album(
    picard_env, monkeypatch, caplog
):
    web, store = picard_env.web, picard_env.module._store
    monkeypatch.setattr(picard_env.module, "WINDOW", 1)
    request = store.request

    def broken_after_the_first(work_id, callback):
        if web.requested:
            raise RuntimeError("broken")
        return request(work_id, callback)

    monkeypatch.setattr(store, "request", broken_after_the_first)
    album = start_album_load(load_fixture("zauberfloete"))
    web.serve()

    assert web.requested == [AKT_I]
    assert album.loaded
    assert not album.has_critical_tasks()
    assert any("broken" in error for error in plugin_errors(caplog))


def test_stop_aborts_albums_with_lookups_in_progress(picard_env, caplog):
    web = picard_env.web
    album = start_album_load(load_fixture("zauberfloete"))
    web.stop(albums=[album], in_progress=len(web.queue))

    # Shown as stopped, not as loaded with the hierarchy tags incomplete.
    assert album.status == AlbumStatus.ERROR
    assert plugin_errors(caplog) == []


def test_stop_answers_each_lookup_in_progress_once(picard_env):
    web, store = picard_env.web, picard_env.module._store
    answers = []
    store.request(AKT_I, lambda *args: answers.append(args))
    # Picard calls the handler with the cancellation, then the network
    # manager says the canceled reply finished.
    web.stop(in_progress=1)

    assert answers == [(AKT_I, None, picard_env.module.STOPPED)]


def test_lookup_canceled_without_an_answer_fails(picard_env, caplog):
    web = picard_env.web
    album = start_album_load(load_fixture("zauberfloete"))
    # Act I's transfer times out, on Qt 6.9 or earlier, while the other
    # lookups are still queued: Picard isn't idle, so only the network
    # manager says it ended.
    web.time_out(AKT_I)
    web.serve()

    assert album.loaded
    t = track(album, 1, 2)
    assert (t.metadata["work"], t.metadata["movementtotal"]) == (
        "Die Zauberflöte, K. 620: Akt I",
        "",
    )
    assert any("canceled without an answer" in record.getMessage() for record in caplog.records)
    assert plugin_errors(caplog) == []


def test_lookup_canceled_without_an_answer_fails_for_every_album(picard_env):
    web = picard_env.web
    albums = [start_album_load(load_fixture("zauberfloete")) for _ in range(2)]
    web.time_out(AKT_I)
    web.serve()

    assert web.requested == [AKT_I, AKT_II, ZAUBERFLOETE]
    for album in albums:
        assert album.loaded
        assert track(album, 1, 2).metadata["movementtotal"] == ""


def test_lookup_being_retried_is_not_failed(picard_env):
    web = picard_env.web
    album = start_album_load(load_fixture("zauberfloete"))
    # MusicBrainz is busy, so Picard queues Act I's request again.
    unavailable = QtNetwork.QNetworkReply.NetworkError.ServiceUnavailableError
    web.manager.finished.emit(finished_reply(f"/ws/2/work/{AKT_I}", unavailable))
    web.serve()

    assert track(album, 1, 2).metadata["movementtotal"] == "31"


def test_canceled_release_request_is_left_alone(picard_env, caplog):
    web = picard_env.web
    album = start_album_load(load_fixture("zauberfloete"))
    # Picard cancels the release request of an album removed while loading.
    web.manager.finished.emit(finished_reply("/ws/2/release/" + album.id))
    web.serve()

    assert track(album, 1, 2).metadata["movementtotal"] == "31"
    assert plugin_errors(caplog) == []


def test_another_plugins_canceled_lookup_of_the_work_is_left_alone(picard_env, caplog):
    web = picard_env.web
    album = start_album_load(load_fixture("zauberfloete"))
    requested = list(web.requested)
    # Another plugin's lookup of Act I, asking for other includes, is
    # canceled while the plugin's own is still queued.
    url = request_url(f"/work/{AKT_I}", unencoded_queryargs={"inc": "work-rels"})
    web.manager.finished.emit(finished_reply(url))

    # Still waiting for its own, so nothing more is requested.
    assert web.requested == requested
    assert not album.loaded
    web.serve()
    assert track(album, 1, 2).metadata["movementtotal"] == "31"
    assert plugin_errors(caplog) == []


def test_lookups_canceled_as_picard_exits_are_left_alone(picard_env, caplog):
    web = picard_env.web
    album = start_album_load(load_fixture("zauberfloete"))
    # Picard cancels every reply as it exits, without calling its handler.
    picard_env.tagger.stopping = True
    web.manager.finished.emit(finished_reply(f"/ws/2/work/{AKT_I}"))

    # Still waiting for it, so nothing more is requested.
    assert not album.loaded
    web.serve()
    assert track(album, 1, 2).metadata["movementtotal"] == "31"
    assert plugin_errors(caplog) == []


def test_disabling_the_plugin_finishes_loading_albums_without_the_network_manager(
    picard_env, monkeypatch
):
    web, module = picard_env.web, picard_env.module
    # As in a Picard whose web service no longer has it
    module._store.unwatch()
    monkeypatch.delattr(web, "manager")
    module._store.watch(picard_env.api)
    album = start_album_load(load_fixture("zauberfloete"))

    module.disable()

    assert album.loaded
    assert not album.has_critical_tasks()


def test_disabling_the_plugin_finishes_loading_albums_if_picard_keeps_the_slots(
    picard_env, monkeypatch, caplog
):
    web = picard_env.web
    album = start_album_load(load_fixture("zauberfloete"))
    # A network manager the plugin never watched, so it can't let go of it
    monkeypatch.setattr(web, "manager", type(web.manager)())

    picard_env.module.disable()

    assert album.loaded
    assert not album.has_critical_tasks()
    assert any("Could not stop watching" in record.getMessage() for record in caplog.records)


def test_disabling_the_plugin_lets_go_of_the_network_manager_if_picard_keeps_the_other_slot(
    picard_env, monkeypatch
):
    web = picard_env.web
    # A signal the plugin never connected to, so it can't let go of it
    other = type(web)()
    monkeypatch.setattr(web, "pending_requests_changed", other.pending_requests_changed)
    assert web.manager.receivers(web.manager.finished) == 1

    picard_env.module.disable()

    # Or enabled again, the plugin would be called twice for each reply
    assert web.manager.receivers(web.manager.finished) == 0


def test_removed_album_that_is_gone(picard_env, caplog):
    album = start_album_load(load_fixture("zauberfloete"))
    album.cancel_tasks()
    removed = weakref.ref(album)
    del album
    gc.collect()
    assert removed() is None
    picard_env.web.serve()

    assert plugin_errors(caplog) == []


def test_request_that_fails_to_send_still_finishes_the_album(picard_env, monkeypatch):
    web = picard_env.web
    get_url = web.get_url
    failed = []

    def get_url_failing_once(url, handler, **kwargs):
        if not failed:
            failed.append(url.path().split("/")[-1])
            raise RuntimeError("broken")
        return get_url(url, handler, **kwargs)

    monkeypatch.setattr(web, "get_url", get_url_failing_once)
    album = start_album_load(load_fixture("zauberfloete"))
    web.serve()

    assert failed == [AKT_I]
    assert album.loaded
    assert not album.has_critical_tasks()
    # The other works were still looked up.
    assert sorted(web.requested) == sorted([AKT_II, ZAUBERFLOETE])
    assert track(album, 1, 2).metadata["work"] == "Die Zauberflöte, K. 620: Akt I"
    assert track(album, 2, 1).metadata["work"] == "Die Zauberflöte, K. 620"

    # It isn't left pending, so the next album looks it up.
    web.requested.clear()
    start_album_load(load_fixture("zauberfloete"))
    assert web.requested == [AKT_I]


def test_lookups_outlasting_the_cache_are_not_repeated(picard_env, monkeypatch):
    web, module = picard_env.web, picard_env.module
    now = [0.0]
    store = module.WorkStore(clock=lambda: now[0])
    store.watch(picard_env.api)
    monkeypatch.setattr(module, "_store", store)
    album = start_album_load(zauberfloete_by_acts())

    # The acts arrive, then the opera after the cache has expired them,
    # as when a long queue of lookups is ahead of it.
    acts, web.queue = web.queue, []
    assert sorted(work_id for work_id, _ in acts) == sorted([AKT_I, AKT_II])
    for work_id, handler in acts:
        handler(load_work(work_id), MagicMock(), None)
    now[0] = 700.0
    web.serve()

    assert sorted(web.requested) == sorted([AKT_I, AKT_II, ZAUBERFLOETE])
    assert album.loaded
    assert all(t.metadata["work"] == "Die Zauberflöte, K. 620" for t in album.tracks)


def test_error_while_requesting_still_loads_the_album(picard_env, monkeypatch):
    def broken_request(*args, **kwargs):
        raise RuntimeError("broken")

    monkeypatch.setattr(picard_env.module._store, "request", broken_request)
    album = start_album_load(load_fixture("zauberfloete"))

    assert album.loaded
    assert not album.has_critical_tasks()
    assert album.errors == []


def test_failed_lookup_still_finishes_the_album(picard_env):
    web = picard_env.web
    album = start_album_load(load_fixture("zauberfloete"))
    web.serve(fail=frozenset([AKT_I]))

    assert album.loaded
    assert not album.has_critical_tasks()
    # Without Act I's own data its numbers stop at the act, which is known
    # from the numbers' relationships.
    t = track(album, 1, 2)
    assert t.metadata["work"] == "Die Zauberflöte, K. 620: Akt I"
    assert t.metadata["movementnumber"] == "1"
    assert t.metadata["movementtotal"] == ""
    # Act II is unaffected.
    assert track(album, 2, 1).metadata["work"] == "Die Zauberflöte, K. 620"


def test_cached_works_are_not_looked_up_again(picard_env):
    web = picard_env.web
    start_album_load(load_fixture("bach_keyboard_suites"))
    web.serve()
    web.requested.clear()

    album = start_album_load(load_fixture("bach_keyboard_suites"))

    assert web.requested == []
    assert album.loaded
    assert track(album, 1, 4).metadata["movement"] == "Passepied I / Passepied II"


def restore_album(picard_env, release, requests):
    """Restore an album from a session that saved its release, as Picard does.

    ``requests`` is whether Picard makes MusicBrainz requests on restore,
    as it does with "Do not make MusicBrainz requests on restore" off.
    """
    settings = picard_env.settings
    settings["session_include_mb_data"] = True
    settings["session_no_mb_requests_on_load"] = not requests
    # Picard adds the album to its albums, which start_album_load doesn't,
    # and only then requests its cover art, which the fake doesn't serve
    settings["save_images_to_tags"] = settings["save_images_to_files"] = False
    albums = AlbumManager(picard_env.tagger, MagicMock())
    albums.configure(suppress_network=not requests, saved_expanded_albums=None)
    return albums.load_album_with_strategy(release["id"], release)


def test_album_restored_from_a_session_is_loaded_again(picard_env):
    web, mb_api = picard_env.web, picard_env.tagger.mb_api
    album = restore_album(picard_env, load_fixture("zauberfloete"), requests=True)

    # Built from the release the session saved, with the works in the
    # cache, none, and then loaded again from MusicBrainz
    assert web.requested == []
    mb_api.get_release_by_id.assert_called_once()
    assert mb_api.get_release_by_id.call_args.args[0] == album.id

    album._release_request_finished(load_fixture("zauberfloete"), None, None)
    assert web.requested
    web.serve()

    assert album.loaded
    assert track(album, 1, 2).metadata["work"] == "Die Zauberflöte, K. 620"


def test_album_restored_from_a_session_is_tagged_from_the_cache(picard_env):
    web = picard_env.web
    start_album_load(load_fixture("zauberfloete"))
    web.serve()
    web.requested.clear()

    album = restore_album(picard_env, load_fixture("zauberfloete"), requests=True)

    assert web.requested == []
    picard_env.tagger.mb_api.get_release_by_id.assert_called_once()
    # The tracks built from the session's release, until it's loaded again
    assert track(album, 1, 2).metadata["work"] == "Die Zauberflöte, K. 620"


def test_album_restored_without_requests_still_looks_up_its_works(picard_env):
    web = picard_env.web
    album = restore_album(picard_env, load_fixture("zauberfloete"), requests=False)

    # The session saves the release, but not the works above its acts
    picard_env.tagger.mb_api.get_release_by_id.assert_not_called()
    assert AKT_I in web.requested
    assert not album.loaded
    web.serve()

    assert album.loaded
    assert track(album, 1, 2).metadata["work"] == "Die Zauberflöte, K. 620"


def test_albums_read_only_their_own_works_from_the_cache(picard_env, monkeypatch):
    # The cache holds the works of every album loaded lately, which the
    # next album's lookups needn't read, however often they climb.
    web, module = picard_env.web, picard_env.module
    start_album_load(load_fixture("zauberfloete"))
    web.serve()
    zauberfloete_works = set(web.requested)

    read = []
    from_json = module.WorkInfo.from_json

    def reading(node, name_artist=module.main_names):
        read.append(node["id"])
        return from_json(node, name_artist)

    monkeypatch.setattr(module.WorkInfo, "from_json", reading)
    album = start_album_load(load_fixture("bach_keyboard_suites"))
    web.serve()

    assert album.loaded
    assert BWV_831 in read
    assert zauberfloete_works.isdisjoint(read)


def test_without_track_relationships_tags_are_left_alone(picard_env):
    web, settings = picard_env.web, picard_env.settings
    settings["track_ars"] = False
    release = load_fixture("bach_keyboard_suites")
    for medium in release["media"]:
        for t in medium["tracks"]:
            del t["recording"]["relations"]
    album = start_album_load(release)

    assert album.loaded
    assert web.requested == []
    t = track(album, 1, 4)
    assert "work_hierarchy" not in t.metadata
    assert "movement" not in t.metadata.deleted_tags


def test_recording_without_works_clears_stale_tags(picard_env):
    web = picard_env.web
    release = load_fixture("bach_keyboard_suites")
    recording = release["media"][0]["tracks"][3]["recording"]
    recording["relations"] = []
    recording["title"] = "Passepied I/II"
    album = start_album_load(release)
    web.serve()

    t = track(album, 1, 4)
    assert "work_hierarchy" in t.metadata.deleted_tags
    assert "movement" in t.metadata.deleted_tags


def test_recording_without_works_is_tagged_from_its_title(picard_env):
    web = picard_env.web
    release = load_fixture("bach_keyboard_suites")
    release["media"][0]["tracks"][3]["recording"]["relations"] = []
    album = start_album_load(release)
    web.serve()

    t = track(album, 1, 4)
    assert tags(t, "work", "movement", "movementnumber", "showmovement") == {
        "work": ["French Overture in B-minor, BWV 831"],
        "movement": ["Passepied I/II"],
        "movementnumber": ["4"],
        "showmovement": ["1"],
    }
    assert "movementtotal" in t.metadata.deleted_tags
    assert "work_hierarchy" in t.metadata.deleted_tags


def test_standalone_recording(picard_env):
    web = picard_env.web
    recording = zauberfloete_recording()
    t, file = load_standalone(picard_env, recording)

    # Picard considers the track loaded straight away, with the act known
    # from the recording's own data.
    assert t.loaded
    assert t.metadata["work"] == "Die Zauberflöte, K. 620: Akt I"

    web.serve()

    assert t.metadata["work"] == "Die Zauberflöte, K. 620"
    assert t.metadata["movement"].startswith("Akt I: No. 1 Introduktion")
    assert t.orig_metadata["movement"] == t.metadata["movement"]
    # The track's file gets the tags too.
    [file_metadata] = file.copy_metadata.call_args.args
    assert file_metadata["work"] == "Die Zauberflöte, K. 620"
    assert file_metadata["movement"] == t.metadata["movement"]


def test_a_work_performed_whole_is_looked_up_for_its_aliases_and_keys(picard_env):
    web = picard_env.web
    song = {"id": "e0000000-0000-0000-0000-000000000328", "title": "Erlkönig, D. 328"}
    recording = zauberfloete_recording()
    recording["relations"] = [
        {
            "type": "performance",
            "target-type": "work",
            "direction": "forward",
            "attributes": [],
            # As a recording gives its works, without their attributes
            "work": {**song, "relations": [], "attributes": []},
        }
    ]
    t, _ = load_standalone(picard_env, recording)

    # Tagged at once, with its keys not yet known
    [segment] = json.loads(t.metadata["work_hierarchy"])["segments"]
    assert segment["path"][0]["keys"] is None

    # Not an ancestor, but looked up for its other names and its keys
    assert web.requested == [song["id"]]
    _, handler = web.queue.pop(0)
    looked_up = {
        **song,
        "relations": [],
        "aliases": [{"name": "The Erl-King"}],
        "attributes": [{"type": "Key", "value": "G minor"}],
    }
    handler(looked_up, MagicMock(), None)

    [segment] = json.loads(t.metadata["work_hierarchy"])["segments"]
    assert (segment["path"][0]["aliases"], segment["path"][0]["keys"]) == (
        ["The Erl-King"],
        ["G minor"],
    )


def test_a_part_that_arranges_a_whole_work_is_looked_up_as_the_work(picard_env):
    web = picard_env.web
    t, _ = load_standalone(picard_env, fixture_recording("bach_nostalghia", 1, 2))
    assert web.requested == [BV_B_27]

    web.serve()

    # Then the chorale it arranges, a whole work, so the part is the work,
    # looked up for its other names
    assert web.requested == [BV_B_27, BWV_659_2, BV_B_27_3]
    assert t.metadata["work"] == "Nun komm' der Heiden Heiland, BWV 659, BV B 27/3"
    assert t.metadata["movement"] == ""
    [segment] = json.loads(t.metadata["work_hierarchy"])["segments"]
    assert segment["work_index"] == 1


def test_each_track_of_an_album_is_resolved_on_its_own(picard_env):
    web = picard_env.web
    album = start_album_load(load_fixture("bach_nostalghia"))
    web.serve()

    # The works performed whole in other tracks are looked up with the
    # parents, while the parts of Busoni's set wait for the chorales they
    # arrange, which tell whether they're works
    assert web.requested == [
        *(BV_B_27, KOMMST_DU_NUN, BWV_971, BWV_552, SICILIANO, TOCCATA),
        *(BWV_659_2, BWV_645),
        *(BV_B_27_3, BV_B_27_2),
    ]
    assert album.loaded
    # Together, neither part would be the work, but they're in tracks of
    # their own
    for number, work in (
        (2, "Nun komm' der Heiden Heiland, BWV 659, BV B 27/3"),
        (3, "Wachet auf, ruft uns die Stimme, BWV 645, BV B 27/2"),
    ):
        t = track(album, 1, number)
        assert (t.metadata["work"], t.metadata["movement"]) == (work, "")
        [segment] = json.loads(t.metadata["work_hierarchy"])["segments"]
        assert segment["work_index"] == 1
    # The rest are movements, or works performed whole
    assert [
        (t.metadata["work"], t.metadata["movement"])
        for t in (track(album, 1, 1), track(album, 1, 9))
    ] == [
        ("Präludium und Fuge Es-Dur, BWV 552, BV B 22", "Präludium"),
        ("Toccata, BV 287", ""),
    ]


def test_error_while_tagging_still_finishes_the_album(picard_env, monkeypatch):
    web = picard_env.web
    album = start_album_load(load_fixture("zauberfloete"))

    def broken_apply_tags(*args, **kwargs):
        raise RuntimeError("broken")

    monkeypatch.setattr(picard_env.module, "apply_tags", broken_apply_tags)
    web.serve()

    assert album.loaded
    assert not album.has_critical_tasks()


def test_standalone_recording_runs_scripts_on_the_new_tags(picard_env):
    enable_script(picard_env.settings, "$set(work,$upper(%work%))$set(composer,$upper(%composer%))")
    release = zauberfloete_with_unlinked_composer()
    t, file = load_standalone(picard_env, release["media"][0]["tracks"][1]["recording"])
    assert t.metadata["work"] == "DIE ZAUBERFLÖTE, K. 620: AKT I"

    picard_env.web.serve()

    assert t.metadata["work"] == "DIE ZAUBERFLÖTE, K. 620"
    assert t.metadata["composer"] == "WOLFGANG AMADEUS MOZART"
    # The original metadata is unscripted, as Picard keeps it.
    assert t.orig_metadata["work"] == "Die Zauberflöte, K. 620"
    [file_metadata] = file.copy_metadata.call_args.args
    assert file_metadata["work"] == "DIE ZAUBERFLÖTE, K. 620"


def test_standalone_recording_keeps_the_whitespace_scripts_leave(picard_env):
    """Picard 3.0.6 keeps the whitespace a script leaves, and so must the rerun.

    Were it stripped, the work tag Picard loaded, "…: Akt I " with its space,
    would look changed in Picard, and that change would be kept.
    """
    enable_script(picard_env.settings, "$set(work,%work% )")
    recording = zauberfloete_recording()
    t, _ = load_standalone(picard_env, recording)
    assert t.metadata["work"] == "Die Zauberflöte, K. 620: Akt I "

    picard_env.web.serve()

    assert t.metadata["work"] == "Die Zauberflöte, K. 620 "


def test_standalone_recording_strips_whitespace_as_picard_3_0_5_does(picard_env, monkeypatch):
    """Picard 3.0.5 and earlier strip whitespace after the scripts on loading.

    Their run_scripts takes strip_whitespace, which 3.0.6 dropped, so it is
    faked here around the real one.
    """
    run_scripts = NonAlbumTrack.run_scripts
    stripped = []

    def run_scripts_3_0_5(metadata, strip_whitespace=False):
        stripped.append(strip_whitespace)
        run_scripts(metadata)
        if strip_whitespace:
            metadata.strip_whitespace()

    monkeypatch.setattr(NonAlbumTrack, "run_scripts", staticmethod(run_scripts_3_0_5))
    recording = zauberfloete_recording()
    t, _ = load_standalone(picard_env, recording)
    stripped.clear()

    picard_env.web.serve()

    # Picard runs them for the file, to tell its edits, then they run again
    # on the new tags, and Picard runs them for the file again. It doesn't
    # strip the file's.
    assert stripped == [False, True, False]
    assert t.metadata["work"] == "Die Zauberflöte, K. 620"


def test_standalone_recording_is_left_alone_when_lookups_find_nothing(picard_env):
    recording = zauberfloete_recording()
    t, file = load_standalone(picard_env, recording)
    t.metadata["comment"] = "Edited in Picard"

    picard_env.web.serve(fail=frozenset([AKT_I]))

    assert t.metadata["work"] == "Die Zauberflöte, K. 620: Akt I"
    assert t.metadata["comment"] == "Edited in Picard"
    file.copy_metadata.assert_not_called()


def test_stopped_standalone_recording_is_left_alone(picard_env):
    web = picard_env.web
    recording = zauberfloete_recording()
    t, file = load_standalone(picard_env, recording)
    t.metadata["comment"] = "Edited in Picard"

    web.stop(in_progress=len(web.queue))

    assert t.metadata["comment"] == "Edited in Picard"
    file.copy_metadata.assert_not_called()


@pytest.mark.parametrize("says_when_scripts_ran", [True, False])
def test_standalone_recording_keeps_changes_made_while_looking_up(
    picard_env, monkeypatch, says_when_scripts_ran
):
    if not says_when_scripts_ran:
        # As in a Picard that doesn't call the track's callback once its
        # scripts have run: the tags they left are found by running them
        # again.
        monkeypatch.setattr(picard_env.module, "_when_scripts_ran", lambda track, func: None)
    recording = zauberfloete_recording()
    t, file = load_standalone(picard_env, recording)
    t.metadata["comment"] = "Edited in Picard"
    t.metadata.delete("title")

    picard_env.web.serve()

    assert t.metadata["work"] == "Die Zauberflöte, K. 620"
    assert t.metadata["comment"] == "Edited in Picard"
    assert "title" in t.metadata.deleted_tags
    [file_metadata] = file.copy_metadata.call_args.args
    assert file_metadata["comment"] == "Edited in Picard"


def test_standalone_recording_takes_a_script_changed_while_looking_up(picard_env):
    enable_script(picard_env.settings, "$set(comment,first)")
    t, _ = load_standalone(picard_env, zauberfloete_recording())
    assert t.metadata["comment"] == "first"

    # Changed in Options before the lookups end: what the old script gave
    # isn't an edit made in Picard.
    enable_script(picard_env.settings, "$set(comment,second)")
    picard_env.web.serve()

    assert t.metadata["work"] == "Die Zauberflöte, K. 620"
    assert t.metadata["comment"] == "second"


def test_standalone_recording_runs_the_callback_picard_set_before_loading(picard_env):
    recording = zauberfloete_recording()
    t = standalone_track(picard_env, recording)
    works = []

    def loaded():
        works.append(t.metadata["work"])
        # As a processor of the file it adds to the track may
        t.metadata["comment"] = "Set as a file was added"

    t.run_when_loaded(loaded)
    t._parse_recording(recording)
    picard_env.web.serve()

    # Once, as the track loaded, and after the scripts' tags were noted:
    # what it set isn't theirs.
    assert works == ["Die Zauberflöte, K. 620: Akt I"]
    assert t.metadata["work"] == "Die Zauberflöte, K. 620"
    assert t.metadata["comment"] == "Set as a file was added"


def test_standalone_recording_loads_if_the_tags_its_scripts_left_cannot_be_noted(
    picard_env, monkeypatch, caplog, tmp_path
):
    class Uncopyable(Metadata):
        def copy(self, other, copy_images=True):
            raise RuntimeError("broken")

    monkeypatch.setattr(picard_env.module, "Metadata", Uncopyable)
    recording = zauberfloete_recording()
    t = standalone_track(picard_env, recording)
    file = File(str(tmp_path / "a.flac"))
    t.run_when_loaded(partial(t.add_file, file))
    t._recording_request_finished(recording, None, None)

    # Loaded all the same, with its file
    assert (t.loaded, t.status, t.errors) == (True, None, [])
    assert t.files == [file]
    assert any("broken" in error for error in plugin_errors(caplog))

    t.metadata["comment"] = "Edited in Picard"
    picard_env.web.serve()

    # The scripts were run again for the tags they left.
    assert t.metadata["work"] == "Die Zauberflöte, K. 620"
    assert t.metadata["comment"] == "Edited in Picard"


def test_file_moved_to_a_standalone_recording_loading_gets_the_tags_its_lookups_find(
    picard_env, tmp_path
):
    recording = zauberfloete_recording()
    t = standalone_track(picard_env, recording)
    file = File(str(tmp_path / "a.flac"))
    file.orig_metadata["movementtotal"] = "99"
    file.metadata["movementtotal"] = "99"
    # As Tagger.move_file_to_nat attaches a file while its recording loads
    t.run_when_loaded(partial(t.add_file, file))
    t._recording_request_finished(recording, None, None)
    assert t.files == [file]
    assert "movementtotal" in file.metadata.deleted_tags

    picard_env.web.serve()

    assert file.metadata["work"] == "Die Zauberflöte, K. 620"
    assert file.metadata["movementtotal"] == "31"


def act_without_credits_in_an_opera_credited_to_a_writer(work):
    """Akt I crediting no one, and Die Zauberflöte crediting Mozart as its writer."""
    if work["id"] == AKT_I:
        work["relations"] = [r for r in work["relations"] if r.get("target-type") != "artist"]
    elif work["id"] == ZAUBERFLOETE:
        composer_as_writer(work)


def load_act_and_part_of_its_number(picard_env, path, file_tags):
    """A recording of Akt I and of a part of its first number, crediting the
    number's composer and librettist, loaded standalone with a file.

    Until the number is looked up, the act is a segment of its own, and
    inherits the opera's writer, cached from a recording of the act loaded
    before. Then the act is part of the number's segment, which inherits no
    writer. Returns the track, its file and the lookups' ``serve``.
    """
    edit = act_without_credits_in_an_opera_credited_to_a_writer
    act_work = load_work(AKT_I)
    edit(act_work)
    # As a release gives it: its parent, but not its parts
    act_work["relations"] = [rel for rel in act_work["relations"] if rel["direction"] == "backward"]
    act = {"type": "performance", "target-type": "work", "attributes": [], "work": act_work}
    act_recording = {**zauberfloete_recording(), "id": "00000000-0000-0000-0000-000000000002"}
    load_standalone(picard_env, {**act_recording, "relations": [act]})
    picard_env.web.serve(edit=edit)

    recording = zauberfloete_recording()
    [performance] = [rel for rel in recording["relations"] if rel.get("type") == "performance"]
    number = performance["work"]
    [act_link] = [rel for rel in number["relations"] if rel["type"] == "parts"]
    credits = [rel for rel in number["relations"] if rel["type"] != "parts"]
    number_link = {
        **act_link,
        "work": {**act_link["work"], "id": number["id"], "title": number["title"]},
    }
    part_id = "00000000-0000-0000-0000-000000000003"
    performance["work"] = {
        **number,
        "id": part_id,
        "title": f"{number['title']}: Zu Hilfe!",
        "relations": [*credits, number_link],
    }
    recording["relations"].append(act)
    t, file = load_standalone_with_file(picard_env, recording, path, file_tags)
    assert tags(t, "writer", "~writersort") == {
        "writer": ["Wolfgang Amadeus Mozart"],
        "~writersort": ["Mozart, Wolfgang Amadeus"],
    }
    return t, file, partial(picard_env.web.serve, fail=frozenset({part_id}), edit=edit)


@pytest.mark.parametrize("file_writer", [[], ["Emanuel Schikaneder"]])
@pytest.mark.parametrize("clear_existing_tags", [False, True])
def test_standalone_recording_loses_the_credits_its_lookups_take_back(
    picard_env, tmp_path, clear_existing_tags, file_writer
):
    picard_env.settings["clear_existing_tags"] = clear_existing_tags
    file_tags = {"writer": file_writer} if file_writer else {}
    t, file, serve = load_act_and_part_of_its_number(picard_env, tmp_path / "track.flac", file_tags)
    assert file.metadata.getall("writer") == ["Wolfgang Amadeus Mozart"]

    serve()

    assert tags(t, "writer", "~writersort") == {"writer": [], "~writersort": []}
    # Taken back, not deleted: a file keeps its own writer, as on an album,
    # unless Picard clears the existing tags
    assert file.metadata.getall("writer") == ([] if clear_existing_tags else file_writer)
    assert "writer" not in file.metadata.deleted_tags
    assert "writer" not in t.orig_metadata.deleted_tags


@pytest.mark.parametrize("file_writer", [[], ["Emanuel Schikaneder"]])
def test_standalone_recording_keeps_a_credit_deleted_from_a_file_while_looking_up(
    picard_env, tmp_path, file_writer
):
    file_tags = {"writer": file_writer} if file_writer else {}
    t, file, serve = load_act_and_part_of_its_number(picard_env, tmp_path / "track.flac", file_tags)
    # Deleted from the file alone, as when it's selected in Picard
    file.metadata.delete("writer")

    serve()

    assert tags(t, "writer") == {"writer": []}
    # Picard keeps it deleted when it updates the file, so it's saved without it
    assert file.metadata.getall("writer") == []
    assert "writer" in file.metadata.deleted_tags


def test_standalone_recording_keeps_credits_another_plugin_changed_with_their_sort_names(
    picard_env, tmp_path
):
    t, _, serve = load_act_and_part_of_its_number(picard_env, tmp_path / "track.flac", {})
    # As another plugin's track processor, run after this one, would leave
    # it: the names changed, but not their sort names
    for metadata in (t.metadata, t.orig_metadata):
        metadata["writer"] = ["W. A. Mozart"]

    serve()

    # The sort name stays with the name it sorts
    assert tags(t, "writer", "~writersort") == {
        "writer": ["W. A. Mozart"],
        "~writersort": ["Mozart, Wolfgang Amadeus"],
    }


def test_standalone_recording_is_tagged_when_its_first_tagging_failed(picard_env, monkeypatch):
    apply_tags = picard_env.module.apply_tags
    calls = []

    def apply_tags_failing_first(*args, **kwargs):
        calls.append(args)
        if len(calls) == 1:
            raise RuntimeError("broken")
        apply_tags(*args, **kwargs)

    monkeypatch.setattr(picard_env.module, "apply_tags", apply_tags_failing_first)
    t, _ = load_standalone(picard_env, zauberfloete_recording())
    assert t.loaded

    picard_env.web.serve()

    assert t.metadata["work"] == "Die Zauberflöte, K. 620"


@pytest.mark.parametrize("clear_existing_tags", [False, True])
def test_standalone_recording_files_get_the_tags_its_lookups_find(
    picard_env, tmp_path, clear_existing_tags
):
    picard_env.settings["clear_existing_tags"] = clear_existing_tags
    recording = zauberfloete_recording()
    t, file = load_standalone_with_file(
        picard_env, recording, tmp_path / "track.flac", {"movementtotal": "99"}
    )
    # Not known until the act is looked up, so deleted from the track and
    # the file when the track loaded
    assert "movementtotal" in file.metadata.deleted_tags
    t.metadata.delete("title")

    picard_env.web.serve()

    assert t.metadata["movementtotal"] == "31"
    assert file.metadata["movementtotal"] == "31"
    assert "movementtotal" not in file.metadata.deleted_tags
    # A tag deleted in Picard meanwhile stays deleted
    assert "title" in file.metadata.deleted_tags


@pytest.mark.parametrize("clear_existing_tags", [False, True])
def test_standalone_recording_files_get_the_section_its_lookups_find(
    picard_env, tmp_path, clear_existing_tags
):
    picard_env.settings["clear_existing_tags"] = clear_existing_tags
    sibelius = load_work("d9d35627-5442-4bff-8a29-b1b67a3ab021")
    # A release's works have no aliases, and without the English one the
    # title names no section
    del sibelius["aliases"]
    recording = {
        "id": "00000000-0000-0000-0000-000000000001",
        "title": "Symphony no. 7 in C, op. 105: II. Vivacissimo; Adagio",
        "length": 1000,
        "artist-credit": [],
        "relations": [
            {
                "type": "performance",
                "target-type": "work",
                "direction": "forward",
                "attributes": ["partial"],
                "work": sibelius,
            }
        ],
    }
    t, file = load_standalone_with_file(picard_env, recording, tmp_path / "track.flac")
    assert "movement" in file.metadata.deleted_tags

    picard_env.web.serve()

    assert t.metadata["movement"] == "II. Vivacissimo; Adagio"
    assert file.metadata["movement"] == "II. Vivacissimo; Adagio"
    assert file.metadata["showmovement"] == "1"
    assert not {"movement", "showmovement"} & file.metadata.deleted_tags


def test_standalone_recording_files_keep_their_own_covers(picard_env, tmp_path):
    t, files, covers = load_standalone_with_covers(picard_env, zauberfloete_recording(), tmp_path)
    assert not t.metadata.images

    picard_env.web.serve()

    assert t.metadata["movementtotal"] == "31"
    # Not each other's, which the track's original metadata has together
    assert not t.metadata.images
    assert [list(file.metadata.images) for file in files] == [[], []]
    assert set(t.orig_metadata.images) == set(covers)


@pytest.mark.parametrize("clear_existing_tags", [False, True])
def test_standalone_recording_files_keep_their_own_edits(picard_env, tmp_path, clear_existing_tags):
    picard_env.settings["clear_existing_tags"] = clear_existing_tags
    t, files, covers = load_standalone_with_covers(picard_env, zauberfloete_recording(), tmp_path)
    title, artist = t.metadata["title"], t.metadata["artist"]
    assert artist
    # Edited on one file alone, as when it's selected in Picard, not the track
    list(apply_tag_values([files[0]], "title", ["Zu Hilfe! Zu Hilfe!"]))
    list(apply_tag_values([files[1]], "artist", []))
    # Edited on the track, which Picard's metadata box changes with its files
    list(apply_tag_values([t, *files], "comment", ["Edited in Picard"]))

    picard_env.web.serve()

    assert t.metadata["title"] == title
    assert [file.metadata["title"] for file in files] == ["Zu Hilfe! Zu Hilfe!", title]
    assert [file.metadata["artist"] for file in files] == [artist, ""]
    assert "artist" in files[1].metadata.deleted_tags
    for item in (t, *files):
        assert item.metadata["movementtotal"] == "31"
        assert item.metadata["comment"] == "Edited in Picard"
    assert [list(file.metadata.images) for file in files] == [[], []]
    assert set(t.orig_metadata.images) == set(covers)


@pytest.mark.parametrize(
    ("own", "edited", "expected"),
    [
        (None, None, ""),
        ("From the file", None, "From the file"),
        (None, "Edited in Picard", "Edited in Picard"),
    ],
)
def test_standalone_recording_files_lose_tags_scripts_set_for_want_of_its_lookups(
    picard_env, tmp_path, own, edited, expected
):
    # Picard updates a file from the tags it has, not its own
    picard_env.settings["clear_existing_tags"] = False
    enable_script(picard_env.settings, "$if($not(%movementtotal%),$set(comment,incomplete))")
    t, file = load_standalone_with_file(
        picard_env, zauberfloete_recording(), tmp_path / "track.flac", own and {"comment": own}
    )
    assert file.metadata["comment"] == "incomplete"
    if edited:
        list(apply_tag_values([file], "comment", [edited]))

    picard_env.web.serve()

    assert (t.metadata["movementtotal"], t.metadata["comment"]) == ("31", "")
    assert file.metadata["comment"] == expected


def test_standalone_recording_keeps_the_cover_added_while_looking_up(picard_env, tmp_path):
    t, files, covers = load_standalone_with_covers(picard_env, zauberfloete_recording(), tmp_path)
    new = cover(2)
    assert CoverArtSetter(CoverArtSetterMode.REPLACE, new, t).set_coverart()
    assert list(t.metadata.images) == [new]

    picard_env.web.serve()

    assert t.metadata["movementtotal"] == "31"
    assert list(t.metadata.images) == [new]
    assert [list(file.metadata.images) for file in files] == [[new], [new]]
    assert set(t.orig_metadata.images) == set(covers)


def test_stopped_standalone_recording_keeps_the_levels_found(picard_env):
    web = picard_env.web
    recording = zauberfloete_recording()
    t, _ = load_standalone(picard_env, recording)
    # The act arrives, so the opera is looked up next.
    [(act, _)] = web.queue
    web.answer(act)
    assert [work_id for work_id, _ in web.queue] == [ZAUBERFLOETE]
    t.metadata["comment"] = "Edited in Picard"

    # Stopped before the opera's lookup starts: it's dropped without its
    # handler being called.
    web.stop()

    # The opera is known from the act's own relationships.
    assert t.metadata["work"] == "Die Zauberflöte, K. 620"
    assert t.metadata["movementtotal"] == "31"
    assert t.metadata["comment"] == "Edited in Picard"


def test_stopped_standalone_recording_keeps_the_levels_found_while_in_progress(picard_env):
    web = picard_env.web
    t, _ = load_standalone(picard_env, zauberfloete_recording())
    web.answer(AKT_I)
    assert t.metadata["movementtotal"] == ""

    # Stopped while the opera's lookup is in progress
    web.stop(in_progress=1)

    assert t.metadata["work"] == "Die Zauberflöte, K. 620"
    assert t.metadata["movementtotal"] == "31"


def test_stopped_standalone_recording_requests_nothing_more(picard_env, caplog):
    web = picard_env.web
    # Busoni's "Nun komm' der Heiden Heiland, BV B 27/3": its set is looked
    # up first, then the chorale it arranges.
    t, file = load_standalone(picard_env, fixture_recording("bach_nostalghia", 1, 2))
    tagged = dict(t.metadata.rawitems())

    # Stopped before the set's lookup starts
    web.stop()
    web.serve()

    assert web.requested == [BV_B_27]
    assert dict(t.metadata.rawitems()) == tagged
    file.copy_metadata.assert_not_called()
    assert plugin_errors(caplog) == []


def test_standalone_recording_goes_on_after_a_lookup_times_out(picard_env):
    web = picard_env.web
    load_standalone(picard_env, fixture_recording("bach_nostalghia", 1, 2))

    web.time_out(BV_B_27)

    # A failure, not Stop: the chorale it arranges is looked up next.
    assert web.requested == [BV_B_27, BWV_659_2]


def test_standalone_recording_refreshed_when_stopped_is_left_to_its_refresh(picard_env):
    web = picard_env.web
    recording = zauberfloete_recording()
    t, _ = load_standalone(picard_env, recording)
    web.answer(AKT_I)

    loaded = dict(t.orig_metadata.rawitems())

    # Refreshed, then stopped while the earlier lookup of the opera is in
    # progress
    t.load()
    web.stop(in_progress=1)

    # Picard shows the refresh as stopped: the earlier lookups don't tag
    # the track with the act they found.
    assert "work_hierarchy" not in t.metadata
    assert dict(t.orig_metadata.rawitems()) == loaded


def test_stop_ends_an_album_and_a_standalone_recording_waiting_for_the_same_work(picard_env):
    web = picard_env.web
    album = start_album_load(load_fixture("zauberfloete"))
    t, _ = load_standalone(picard_env, zauberfloete_recording())
    # The act arrives for both, and the recording now waits for the opera
    # too.
    web.answer(AKT_I)
    assert web.requested == [AKT_I, AKT_II, ZAUBERFLOETE]

    web.stop(albums=[album], in_progress=len(web.queue))

    assert album.status == AlbumStatus.ERROR
    assert t.metadata["movementtotal"] == "31"


def test_standalone_recording_refreshed_without_relationships_is_left_alone(picard_env):
    recording = zauberfloete_recording()
    t, _ = load_standalone(picard_env, recording)

    # Refreshed meanwhile, with "Use track relationships" turned off.
    t.load()
    t._parse_recording({key: value for key, value in recording.items() if key != "relations"})
    picard_env.web.serve()

    assert "work_hierarchy" not in t.metadata


@pytest.mark.parametrize("window", [1, 4])
def test_disabling_the_plugin_finishes_loading_albums(picard_env, monkeypatch, window):
    # With a window of one, Act II and the opera are still to be requested.
    monkeypatch.setattr(picard_env.module, "WINDOW", window)
    album = start_album_load(load_fixture("zauberfloete"))
    assert album.has_critical_tasks()

    picard_env.module.disable()

    assert album.loaded
    assert not album.has_critical_tasks()


def test_refreshed_standalone_recording_keeps_its_new_tags(picard_env):
    web = picard_env.web
    recording = zauberfloete_recording()
    t, _ = load_standalone(picard_env, recording)
    assert web.queue  # The act's lookup is waiting.

    # Refreshed meanwhile, after its work was unlinked on MusicBrainz.
    t.load()
    t._parse_recording({**recording, "relations": []})
    assert "work_hierarchy" not in t.metadata
    web.serve()

    # The earlier lookups don't bring the old work back.
    assert "work_hierarchy" not in t.metadata
    assert "work_hierarchy" not in t.orig_metadata
