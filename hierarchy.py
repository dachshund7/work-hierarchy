"""Work hierarchy resolution and tagging.

This module has no dependency on Picard so it can be tested on its own. It
works on the JSON documents returned by the MusicBrainz web service:

* the recording node of a release lookup made with ``work-rels`` and
  ``work-level-rels`` (what Picard requests when "Use track relationships" is
  enabled), which contains the works the recording is a performance of, plus
  each work's own work relationships (so its immediate parent is known) and,
  as ``artist-rels`` is requested too, its composers, lyricists and
  arrangers, and the artists who made the recording, with the dates of
  their sessions;
* work lookups made with ``inc=work-rels+artist-rels+aliases``, used to
  climb from a parent to its own parent, and so on up to the top-level
  work. Works performed whole are looked up too, for their other names
  ("Trout Quintet"), and so are the works that numbered parts arrange, to
  tell whether those parts are works of their own (see _work_index).

MusicBrainz does not record where in a recording each work starts, so nothing
here deals with timing: a track is described by the ordered list of works it
contains, and nothing more.

Composers, lyricists and arrangers are named by MusicBrainz's main name and
sort name unless a function is given to name them (see ArtistNamer), which
the plugin uses to follow Picard's options for translating them: "Artist
names", under "Translate names when available:", and "Use artist sort name
for translation".
"""

from __future__ import annotations

import json
import re
import unicodedata
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from typing import TYPE_CHECKING, Any, NamedTuple

if TYPE_CHECKING:
    from typing import Protocol

    class MetadataLike(Protocol):
        """The subset of picard.metadata.Metadata used for writing tags."""

        def getall(self, name: str) -> list[str]: ...

        def __setitem__(self, name: str, values: Any) -> None: ...

        def delete(self, name: str) -> None: ...


FORMAT_VERSION = 1

#: Tag holding the machine-readable description of the track's works.
JSON_TAG = "work_hierarchy"

MOVEMENT_TAGS = ("movement", "movementnumber", "movementtotal", "showmovement")

#: Script variable, "%_workid%" in tagger scripts, holding the MusicBrainz
#: IDs of the works the work tag names, by which tracks are grouped (see
#: _work_index). musicbrainz_workid has the performed works' instead: for a
#: number of "Die Zauberflöte, K. 620", the number's, not the opera's.
WORK_ID_VARIABLE = "~workid"

#: Tag holding when the recording was made, e.g. "1937-11-08/1938-03-08".
RECORDING_DATE_TAG = "recordingdate"

#: The relationships of a recording to artists whose dates are when it was
#: made: those of the players, singers and conductors, and of the engineers
#: who work at the sessions, the recording, balance and sound engineers.
#: Classical recordings often credit a balance engineer, the one at the
#: desk who sets the balance of the microphones, rather than a recording
#: engineer. Other dates can be later, like a mix, or about the release,
#: like the phonographic copyright.
_SESSION_ARTIST_TYPES = frozenset({
    "balance", "chorus master", "concertmaster", "conductor", "instrument", "performer",
    "performing orchestra", "recording", "sound", "vocal",
})  # fmt: skip

#: Attribute of the "parts" relationship that marks a grouping of separate
#: works (e.g. "6 Partitas, BWV 825-830") rather than a work and its parts.
COLLECTION_ATTRIBUTE = "part of collection"

#: Type of the work that is a film's music, which MusicBrainz also gives
#: the lists of the songs a film uses (see _uses_others_song).
SOUNDTRACK_TYPE = "Soundtrack"

#: Attribute of the "performance" relationship of a recording that contains
#: only part of the work, such as one of the tracks a movement is split into.
PARTIAL_ATTRIBUTE = "partial"

#: Attribute of the "performance" relationship of a recording that leaves
#: out the words of the work, as an instrumental version of a song. Picard
#: writes no lyricists for it.
INSTRUMENTAL_ATTRIBUTE = "instrumental"

#: The language MusicBrainz gives a work without words, as "Die
#: Zauberflöte: Ouvertüre", shown as "[No lyrics]": ISO 639's code for no
#: linguistic content.
NO_WORDS_LANGUAGE = "zxx"

#: The credits of works read here, by MusicBrainz relationship type, and
#: the tag Picard writes each to: the words, an opera's librettist or a
#: song's lyricist, go in lyricist, the words and music together, as many
#: songs credit them, in writer, and every kind of arrangement, for
#: instruments, orchestra or voices, in arranger.
_CREDIT_TAGS = {
    "composer": "composer",
    "librettist": "lyricist",
    "lyricist": "lyricist",
    "writer": "writer",
    "arranger": "arranger",
    "instrument arranger": "arranger",
    "orchestrator": "arranger",
    "vocal arranger": "arranger",
}

#: The attributes MusicBrainz allows on an "instrument arranger" credit
#: that say how the artist took part, as in "additional piano co-arranger".
#: Its other attributes name the instruments, as "piano" for Busoni's.
_CREDIT_ROLE_ATTRIBUTES = frozenset({"additional", "associate", "co"})

#: Type of the work attribute that gives its key, in English whatever the
#: language of the title: "B minor" for "Ouvertüre nach französischer Art
#: h-Moll, BWV 831".
KEY_ATTRIBUTE = "Key"

#: Guard against runaway climbs through bad data.
MAX_DEPTH = 12

_WORD_RE = re.compile(r"\w+")
_SEPARATORS = ":.,;/|-–—"
_LEADING_SEPARATORS_RE = re.compile(rf"^[\s{re.escape(_SEPARATORS)}]+")
#: What can come between a parent's last word and the separator: anything
#: but words and separators, such as the closing quotes, brackets and "!"
#: in "Symphony no. 9, op. 125 “Choral”: I. Allegro", 'Kantate, BWV 214
#: "Tönet, ihr Pauken! Erschallet, Trompeten!": I. Coro' or "Kantate, BWV
#: 4 „Christ lag in Todesbanden“: I. Sinfonia", in any quoting style.
_BEFORE_SEPARATOR_RE = re.compile(rf"^[^\w{re.escape(_SEPARATORS)}]*")
#: A movement title in MusicBrainz style, "<Work>: <Roman numeral>. <Movement>".
_TITLE_MOVEMENT_RE = re.compile(r"^(?P<work>.+):\s+(?P<num>[IVXLCDM]+)\.\s+(?P<movement>\S.*)$")
_NUMERAL_RE = re.compile(r"^(?P<num>[IVXLCDM]+|\d+)\.\s+(?=\S)")
_CONTINUATION_RE = re.compile(r"\s+[-–—]+$")
_ROMAN_RE = re.compile(r"^M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$")
_ROMAN_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}

#: The catalogues of composers' works, as written before the numbers, as in
#: "BWV 846", "op. 2 no. 4", "K. 331" or "TWV 40:18".
_CATALOGUES = frozenset({
    "anh", "b", "bb", "buxwv", "bwv", "cw", "d", "fp", "fwv", "gwv", "h", "hob", "hwv", "jw", "k",
    "kv", "l", "lwv", "m", "mwv", "op", "rv", "s", "sv", "swv", "sz", "trv", "twv", "w", "wab",
    "wd", "woo", "wq", "z", "zwv",
})  # fmt: skip
#: Catalogues that number their groups in Roman numerals, as in "Hob. XVI:52".
_ROMAN_CATALOGUES = frozenset({"hob", "jw"})
#: How a number in a set is introduced, as in "op. 2 no. 4".
_NUMBER_IN_SET = frozenset({"no", "nr", "nº", "n°"})
_NAME_SEPARATORS_RE = re.compile(r"[\s,;()\[\]\"“”„]+")


@dataclass(frozen=True)
class WorkLink:
    """One side of a "parts" relationship: a work's parent or one of its parts.

    Also the work an arrangement arranges.
    """

    id: str
    title: str
    type: str | None
    #: The part's position in its parent (the relationship's ordering key).
    position: int | None
    attributes: tuple[str, ...]
    #: The comment that tells works with the same title apart, as in
    #: "for two pianos, Busoni".
    disambiguation: str = ""

    @property
    def is_collection(self) -> bool:
        return COLLECTION_ATTRIBUTE in self.attributes


#: Hyphens and dashes, U+2010 to U+2015, as well as "-", and spaces.
_HYPHENS_RE = re.compile(r"[-\u2010-\u2015\s]+")


def is_catch_all(disambiguation: str) -> bool:
    """Whether a work's disambiguation marks it as the "catch-all for
    arrangements" work that MusicBrainz keeps for the arrangements of a work
    that have no work of their own.

    Editors spell it "catch-all", "catch all" and with other hyphens.
    """
    text = _HYPHENS_RE.sub(" ", disambiguation.casefold())
    return "catch all" in text and "arrangement" in text


#: Names an artist node of the web service: its name and sort name, as the
#: tags should have them.
ArtistNamer = Callable[[Mapping[str, Any]], "tuple[str, str]"]


def main_names(artist: Mapping[str, Any]) -> tuple[str, str]:
    """An artist's main name and sort name on MusicBrainz."""
    return artist.get("name") or "", artist.get("sort-name") or ""


@dataclass(frozen=True)
class Artist:
    id: str
    name: str
    sort_name: str = field(default="", compare=False)
    #: When MusicBrainz dates the artist's credit, as for the work it wrote
    #: or arranged, written as _date_span writes it: "1726/1731" for Bach,
    #: composer of the Partita no. 1, BWV 825. None when it gives no date.
    date: str | None = field(default=None, compare=False)
    #: For an arranger, the instruments MusicBrainz credits it with
    #: arranging the work for, named as MusicBrainz names them: "piano" for
    #: Busoni, arranger of "Nun komm' der Heiden Heiland, BWV 659, BV B
    #: 27/3". Empty for other credits, and for arrangements not credited to
    #: instruments, such as an orchestration.
    instruments: tuple[str, ...] = field(default=(), compare=False)

    @property
    def sorted_as(self) -> str:
        """The sort name, or for an artist without one the name, as in composersort."""
        return self.sort_name or self.name


def _alias_names(node: Mapping[str, Any]) -> tuple[str, ...] | None:
    """The names of a work node's aliases, once each, without its title.

    None if the node has no aliases at all, as a work only has them when
    they're asked for.
    """
    if "aliases" not in node:
        return None
    title = node.get("title") or ""
    names = (alias.get("name") or "" for alias in node.get("aliases") or ())
    return tuple(dict.fromkeys(name for name in names if name and name != title))


@dataclass(frozen=True)
class WorkInfo:
    """A work, its "parts" relationships and its composers."""

    id: str
    title: str
    type: str | None
    parents: tuple[WorkLink, ...]
    parts: tuple[WorkLink, ...]
    composers: tuple[Artist, ...] = ()
    disambiguation: str = ""
    #: The works this one is linked to as an arrangement of; see
    #: arrangement_of.
    arranges: tuple[WorkLink, ...] = ()
    #: Its other names on MusicBrainz, in any language, as in "Trout
    #: Quintet" for "Quintett A-Dur, D. 667 „Forellenquintett“"; None when
    #: they weren't asked for, as in the works of a release.
    aliases: tuple[str, ...] | None = None
    #: The artists credited as its writers, MusicBrainz's credit for words
    #: and music together, which many songs have instead of composers and
    #: lyricists. Used to tell a soundtrack's songs from its cues (see
    #: _uses_others_song), for the writers, composers or lyricists of its
    #: parts that don't credit their music or words (see
    #: _inherited_credits), and so that a work credited to writers inherits
    #: no composers or lyricists.
    writers: tuple[Artist, ...] = ()
    #: Its keys, usually one, such as "B minor" (see KEY_ATTRIBUTE).
    #: MusicBrainz lets a work have an attribute more than once, as "High and
    #: Dry" has eight COMPASS IDs, so there can be several.
    keys: tuple[str, ...] = ()
    #: The artists credited with its words, as its librettists or lyricists.
    lyricists: tuple[Artist, ...] = ()
    #: The artists credited with arranging it, of any kind (see
    #: _CREDIT_TAGS): Busoni, for "Nun komm' der Heiden Heiland, BWV 659,
    #: BV B 27/3", his arrangement for piano.
    arrangers: tuple[Artist, ...] = ()
    #: The languages of its words, as ISO 639-3 codes such as "deu", or
    #: NO_WORDS_LANGUAGE when it has none; empty when MusicBrainz doesn't
    #: say.
    languages: tuple[str, ...] = ()

    @classmethod
    def from_json(cls, node: Mapping[str, Any], name_artist: ArtistNamer = main_names) -> WorkInfo:
        """A work node of the web service, its artists named by ``name_artist``.

        An artist credited more than once the same way, as composer, as
        lyricist, as writer or as arranger, is read once, with the dates of
        all its credits.
        """
        parents = []
        parts = []
        arranges = []
        # By tag and then artist ID, the relationships crediting the artist
        credits: dict[str, dict[str, list[Mapping[str, Any]]]] = {
            tag: {} for tag in _CREDIT_TAGS.values()
        }
        for rel in node.get("relations") or ():
            kind = rel.get("type")
            if rel.get("target-type") == "artist":
                artist_id = (rel.get("artist") or {}).get("id")
                if kind in _CREDIT_TAGS and artist_id:
                    credits[_CREDIT_TAGS[kind]].setdefault(artist_id, []).append(rel)
                continue
            if rel.get("target-type") != "work" or kind not in ("parts", "arrangement"):
                continue
            target = rel.get("work") or {}
            if not target.get("id"):
                continue
            link = WorkLink(
                id=target["id"],
                title=target.get("title") or "",
                type=target.get("type"),
                position=_int_or_none(rel.get("ordering-key")),
                attributes=tuple(rel.get("attributes") or ()),
                disambiguation=target.get("disambiguation") or "",
            )
            backward = rel.get("direction") == "backward"
            if kind == "arrangement":
                # Forward, the works that arrange this one, which don't
                # matter here
                if backward:
                    arranges.append(link)
            elif backward:
                parents.append(link)
            else:
                parts.append(link)
        return cls(
            id=node["id"],
            title=node.get("title") or "",
            type=node.get("type"),
            parents=tuple(parents),
            parts=tuple(parts),
            composers=_credited(credits["composer"], name_artist),
            disambiguation=node.get("disambiguation") or "",
            arranges=tuple(arranges),
            aliases=_alias_names(node),
            writers=_credited(credits["writer"], name_artist),
            keys=tuple(
                dict.fromkeys(
                    attribute["value"]
                    for attribute in node.get("attributes") or ()
                    if attribute.get("type") == KEY_ATTRIBUTE and attribute.get("value")
                )
            ),
            lyricists=_credited(credits["lyricist"], name_artist),
            arrangers=_credited(credits["arranger"], name_artist),
            # As Picard reads them, from "languages" if it's there
            languages=tuple(node.get("languages") or filter(None, [node.get("language")])),
        )

    @property
    def arrangement_of(self) -> WorkLink | None:
        """The work this one arranges, if it's an arrangement.

        An arrangement is linked backward to the work it arranges. Some
        originals are linked backward to their own catch-all for arrangements
        too, the wrong way round, so a catch-all is never taken for the work
        arranged.
        """
        return next((link for link in self.arranges if not is_catch_all(link.disambiguation)), None)

    @property
    def part_total(self) -> int:
        """The highest part position, or the number of parts if none have one.

        Positions are not always contiguous, so counting the numbered parts
        could give a total lower than some part's position. Unnumbered parts
        are ignored when there are numbered ones: MusicBrainz often lists
        appendix items or alternative versions that way.
        """
        positions = [part.position for part in self.parts if part.position is not None]
        return max(positions) if positions else len(self.parts)

    @property
    def collections(self) -> tuple[WorkLink, ...]:
        return tuple(parent for parent in self.parents if parent.is_collection)

    def parent(self) -> WorkLink | None:
        """The parent work in the hierarchy, or None for a top-level work.

        Collections are not followed. If a work has several parents, the one
        whose title the work's own title extends wins (MusicBrainz style is
        "Parent: Part"), then one that gives the work a position.
        """
        candidates = [link for link in self.parents if not link.is_collection]
        if len(candidates) <= 1:
            return candidates[0] if candidates else None
        ranked = sorted(
            enumerate(candidates),
            key=lambda item: (
                -_parent_prefix_end(self.title, item[1].title),
                item[1].position is None,
                item[0],
            ),
        )
        return ranked[0][1]


@dataclass(frozen=True)
class Performance:
    """A recording-to-work "performance" relationship."""

    work: WorkInfo
    #: Relationship attributes such as "partial", "live" or "medley".
    attributes: tuple[str, ...]


@dataclass(frozen=True)
class Node:
    """One level of a work's path from its top-level work."""

    id: str
    title: str
    #: The title with the parent's title and a matching part number removed.
    name: str
    type: str | None
    #: Position in the parent work; None for top-level works or when unknown.
    position: int | None
    #: See WorkInfo.part_total; None when the work was not looked up.
    part_total: int | None
    #: Attributes of the relationship to the parent, e.g. "act" or "movement".
    part_attributes: tuple[str, ...]
    collections: tuple[WorkLink, ...]
    #: None when the work was not looked up, like part_total.
    composers: tuple[Artist, ...] | None
    #: Part number to display: the position, or a number parsed from the title.
    number: int | None
    #: The numeral removed from the start of the name, as the title writes
    #: it ("III" for "III. Sequentia"), or None.
    numeral: str | None
    #: None when the work was not looked up, like part_total.
    disambiguation: str | None = None
    #: The work this one arranges (see WorkInfo.arrangement_of); also None
    #: when the work was not looked up.
    arrangement_of: WorkLink | None = None
    #: See WorkInfo.aliases; None when they weren't asked for.
    aliases: tuple[str, ...] | None = None
    #: See WorkInfo.keys; None when the work was not looked up.
    keys: tuple[str, ...] | None = None
    #: See WorkInfo.lyricists and WorkInfo.languages, used for the lyricist
    #: tags (see inherited_lyricists) but not in the JSON; None when the
    #: work was not looked up.
    lyricists: tuple[Artist, ...] | None = None
    languages: tuple[str, ...] | None = None
    #: See WorkInfo.arrangers; None when the work was not looked up.
    arrangers: tuple[Artist, ...] | None = None
    #: See WorkInfo.writers, used for the composer, writer and lyricist tags
    #: but not in the JSON; None when the work was not looked up.
    writers: tuple[Artist, ...] | None = None

    def to_json(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "name": self.name,
            "type": self.type,
            "position": self.position,
            "number": self.number,
            "numeral": self.numeral,
            "part_total": self.part_total,
            "part_attributes": list(self.part_attributes),
            "collections": [
                {"id": link.id, "title": link.title, "position": link.position}
                for link in self.collections
            ],
            "composers": None
            if self.composers is None
            else [_artist_json(artist) for artist in self.composers],
            "arrangers": None
            if self.arrangers is None
            else [
                {**_artist_json(artist), "instruments": list(artist.instruments)}
                for artist in self.arrangers
            ],
            "disambiguation": self.disambiguation,
            "arrangement_of": None
            if self.arrangement_of is None
            else {"id": self.arrangement_of.id, "title": self.arrangement_of.title},
            "aliases": None if self.aliases is None else list(self.aliases),
            "keys": None if self.keys is None else list(self.keys),
        }


def _artist_json(artist: Artist) -> dict[str, Any]:
    # Named as the composer tags are, the sort name as in composersort
    return {
        "id": artist.id,
        "name": artist.name,
        "sort_name": artist.sorted_as,
        "date": artist.date,
    }


@dataclass(frozen=True)
class Segment:
    """One work performed in a track, with its path from the top-level work."""

    #: Top-level work first, the work the recording performs last.
    path: tuple[Node, ...]
    attributes: tuple[str, ...]
    #: Which node of the path is the work, rather than a part of one (see
    #: _work_index).
    work_index: int = 0
    #: For a recording of only part of the performed work, the name its title
    #: gives that part, when that isn't the performed work's own name (see
    #: with_excerpts).
    excerpt: str | None = None

    @property
    def performed(self) -> Node:
        return self.path[-1]

    @property
    def performed_is_work(self) -> bool:
        """Whether the performed work is the work, rather than a part of it."""
        return self.work_index == len(self.path) - 1

    def to_json(self) -> dict[str, Any]:
        return {
            "path": [node.to_json() for node in self.path],
            "work_index": self.work_index,
            "attributes": list(self.attributes),
            "excerpt": self.excerpt,
        }


@dataclass(frozen=True)
class Resolution:
    """The works in a track, in performance order."""

    segments: tuple[Segment, ...]
    #: IDs of ancestor works that must be looked up to complete the paths.
    unknown: frozenset[str]
    #: IDs of works performed whole, the work of their segment, that weren't
    #: looked up: the works of a release have no aliases, and the work's
    #: names are what a search would look for.
    whole: frozenset[str] = frozenset()
    #: IDs of the works that performed parts arrange, that weren't looked
    #: up: a part with a catalogue number of its own is the work if it
    #: arranges a whole work, which only that work's lookup tells (see
    #: _work_index).
    arranged: frozenset[str] = frozenset()


@dataclass(frozen=True)
class StandardTags:
    work: tuple[str, ...]
    movement: str | None = None
    movementnumber: int | None = None
    movementtotal: int | None = None
    #: The IDs of the works in ``work``; none for a work read from titles,
    #: which isn't one on MusicBrainz (see title_tags).
    work_ids: tuple[str, ...] = ()


def performances(
    recording: Mapping[str, Any], name_artist: ArtistNamer = main_names
) -> list[Performance]:
    """The works a recording node is a performance of, in web service order."""
    result = []
    for rel in recording.get("relations") or ():
        if rel.get("target-type") != "work" or rel.get("type") != "performance":
            continue
        work = rel.get("work") or {}
        if work.get("id"):
            work_info = WorkInfo.from_json(work, name_artist)
            result.append(Performance(work_info, tuple(rel.get("attributes") or ())))
    return result


def recording_date(recording: Mapping[str, Any]) -> str | None:
    """When a recording node was made, from the dates of its relationships.

    The dates are those MusicBrainz gives the performance of its works and
    the sessions of its artists (see _SESSION_ARTIST_TYPES), which Picard
    loads with "Use track relationships". The result runs from the earliest
    to the latest of them, as an ISO 8601 interval, "1937-11-08/1938-03-08",
    or is a single date when they're all the same. Dates can be partial,
    such as "2011-12" or "1992". A partial date that contains a more exact
    one of another relationship is left out: a conductor's "2011-12",
    beside players' sessions on 2011-12-05 to 2011-12-07, is the same
    sessions given less precisely, not a sign they began earlier. A
    relationship's own begin and end are the two ends of a range, though:
    a performance from "2011-12" to "2011-12-07" began some time in
    December (see _date_span). None when no relationship has a date.
    """
    spans = []
    for rel in recording.get("relations") or ():
        target, kind = rel.get("target-type"), rel.get("type")
        if (target, kind) != ("work", "performance") and not (
            target == "artist" and kind in _SESSION_ARTIST_TYPES
        ):
            continue
        span = _span(rel)
        if span is not None:
            spans.append(span)
    return _date_span(spans)


def _span(rel: Mapping[str, Any]) -> tuple[str, str] | None:
    """When a relationship began and ended, or None when it has no dates.

    A relationship with only one of them began and ended then, as a
    conductor's "2011-12" or a singer's "ended 1992" does.
    """
    begin: str = rel.get("begin") or ""
    end: str = rel.get("end") or ""
    if not begin and not end:
        return None
    return begin or end, end or begin


def _date_span(spans: Iterable[tuple[str, str]]) -> str | None:
    """From the earliest begin of some relationships to the latest end, as an ISO 8601 interval.

    "1937-11-08/1938-03-08", or a single date when they're all the same.
    Dates can be partial, such as "2011-12" or "1992". A partial begin that
    contains a more exact begin of another relationship is left out, as the
    same sessions given less precisely (see recording_date), and so is such
    an end, but only when the more exact date is in the partial date's own
    range: a relationship from "1990" to "1990-02" ended before one on
    "1990-05-03", so the two give "1990/1990-05-03". The more exact date
    must be kept itself, too: beside one from "1990-02" to "1990-03" and a
    "1990-02-10", a relationship from "1990" to "1990-02-01" keeps its
    "1990", as the "1990-02" gives way to the "1990-02-10", which is after
    that relationship ended. A relationship's own begin and
    end are never compared: a composer credit from "1791" to "1791-09-28"
    gives "1791/1791-09-28", not a single day. None when there are no
    dates.
    """
    # Unique first: each player credited with the same sessions repeats them.
    unique = set(spans)
    if not unique:
        return None
    # The most exact dates first, so each partial one is only left out for
    # one that is kept. Otherwise "1990-02" could stand in for the "1990"
    # of the relationship ending on 1990-02-01 and then give way to
    # "1990-02-10" itself, and the range would begin after that
    # relationship ended.
    begins: list[str] = []
    for begin, end in sorted(unique, key=lambda span: -len(span[0])):
        if not any(_within(other, begin) and other <= _last_day(end) for other in begins):
            begins.append(begin)
    ends: list[str] = []
    for begin, end in sorted(unique, key=lambda span: -len(span[1])):
        if not any(_within(other, end) and _last_day(other) >= begin for other in ends):
            ends.append(end)
    # A partial date sorts before the dates within it, as it starts with
    # them, but ends after them
    first, last = min(begins), max(ends, key=_last_day)
    return first if first == last else f"{first}/{last}"


def _within(date: str, partial: str) -> bool:
    """Whether a date is a more exact one within a partial date: "2011-12-05" in "2011-12"."""
    return date.startswith(f"{partial}-")


def _last_day(date: str) -> str:
    """A date with the month and day it lacks sorting last, as "2011-12-99" for "2011-12"."""
    return (date + "-99-99")[:10]


def _credited(
    credits: Mapping[str, Sequence[Mapping[str, Any]]], name_artist: ArtistNamer
) -> tuple[Artist, ...]:
    """Artists credited with a work, from the relationships crediting each.

    Each has the dates of all its credits, and the instruments of its
    "instrument arranger" credits.
    """
    return tuple(
        Artist(
            artist_id,
            *name_artist(rels[0]["artist"]),
            date=_date_span([span for rel in rels if (span := _span(rel)) is not None]),
            instruments=tuple(
                dict.fromkeys(
                    attribute
                    for rel in rels
                    if rel.get("type") == "instrument arranger"
                    for attribute in rel.get("attributes") or ()
                    if attribute not in _CREDIT_ROLE_ATTRIBUTES
                )
            ),
        )
        for artist_id, rels in credits.items()
    )


def apply_recording_date(metadata: MetadataLike, recording: Mapping[str, Any]) -> None:
    """Write the recordingdate tag, or delete it when MusicBrainz has no date."""
    date = recording_date(recording)
    if date is None:
        metadata.delete(RECORDING_DATE_TAG)
    else:
        metadata[RECORDING_DATE_TAG] = date


def resolve(
    performed: Sequence[Performance],
    works: Mapping[str, WorkInfo],
    failed: Iterable[str] = (),
) -> Resolution:
    """Build each performed work's path to its top-level work.

    ``works`` holds ancestor works that have been looked up. A path stops at
    the first ancestor that is missing from ``works``; that ancestor is still
    included, using what the child's relationship says about it, and its ID
    is reported in ``Resolution.unknown`` unless it is listed in ``failed``.
    Once the paths are complete, a work that a performed part arranges, and
    that wasn't looked up, is in ``Resolution.arranged``. A performed work
    that was looked up too is taken from ``works``, for its aliases; once
    the works arranged are known, one performed whole that wasn't is in
    ``Resolution.whole``.
    """
    skip = frozenset(failed)
    unknown = set()
    segments = []
    seen = set()
    for performance in performed:
        if performance.work.id in seen:
            continue
        seen.add(performance.work.id)
        path, missing = _climb(performance.work, works)
        if missing is not None and missing not in skip:
            unknown.add(missing)
        segments.append(Segment(path, performance.attributes))

    # A recording linked to both a work and one of its parts (an editing
    # mistake that does occur) is a performance of the part.
    ancestors = {node.id for segment in segments for node in segment.path[:-1]}
    segments = [segment for segment in segments if segment.performed.id not in ancestors]

    # The recording-work relationships are unordered, so order by position in
    # the parent works, keeping separate top-level works in web service order.
    by_root: dict[str, list[Segment]] = {}
    for segment in segments:
        by_root.setdefault(segment.path[0].id, []).append(segment)
    ordered: list[Segment] = []
    arranged = set()
    for group in by_root.values():
        group.sort(key=lambda segment: [_position_key(node) for node in segment.path[1:]])
        work_index, original = _work_index([segment.path for segment in group], works)
        if original is not None:
            arranged.add(original)
        ordered.extend(replace(segment, work_index=work_index) for segment in group)

    # Only once the paths are complete, as which work is the work depends
    # on all of them, and a part's number on all the works above it. The
    # works performed whole only once the works arranged are known too, as
    # a part is the work if it arranges a whole one.
    arranged = set() if unknown else arranged - skip
    whole = set()
    if not unknown and not arranged:
        for segment in ordered:
            work = segment.performed
            if segment.performed_is_work and work.id not in works:
                whole.add(work.id)
    return Resolution(
        tuple(ordered), frozenset(unknown), frozenset(whole - skip), frozenset(arranged)
    )


def standard_tags(segments: Sequence[Segment]) -> StandardTags:
    """Values for Picard's standard work and movement tags.

    The work tag is the work, usually the top-level one (see _work_index).
    The movement names the levels below it, numbered as their titles number
    them ("Akt I: No. 1 Introduktion", "I. oddíl: III. Sequentia: Quid sum
    miser"), the performed work last, by its excerpt if it has one. Several
    works in one track are combined ("Passepied I / Passepied II"). The
    movement number is the first one's, and left out of the movement tag.
    When the performed work is the work, its excerpt, a section the
    recording's title names (see _section), is the movement, with no
    movement number or total, as MusicBrainz gives sections none.

    Each work is named once, with its ID, so the IDs match the names one for
    one: two works with one title, such as Gounod's "Ave Maria" and
    Vavilov's in a medley, are both named.
    """
    works: dict[str, str] = {}
    movements: dict[str, list[tuple[tuple[Node, ...], str]]] = {}
    first_movement: Segment | None = None
    for segment in segments:
        work = segment.path[segment.work_index]
        works.setdefault(work.id, work.title)
        if not segment.performed_is_work or segment.excerpt:
            # No levels for a section of the work
            levels = segment.path[segment.work_index + 1 : -1]
            name = segment.excerpt or segment.performed.name
            movements.setdefault(work.id, []).append((levels, name))
            if first_movement is None:
                first_movement = segment

    if first_movement is None:
        return StandardTags(tuple(works.values()), work_ids=tuple(works))
    section = first_movement.performed_is_work
    return StandardTags(
        work=tuple(works.values()),
        movement=" / ".join(_movement_text(group) for group in movements.values()),
        movementnumber=None if section else first_movement.performed.number,
        movementtotal=None if section else first_movement.path[-2].part_total,
        work_ids=tuple(works),
    )


def title_tags(segments: Sequence[Segment], recording_title: str | None) -> StandardTags | None:
    """Work and movement tags read from titles, when MusicBrainz doesn't link them.

    Many movements are linked to a work of their own, titled "Suite no. 1 in
    G major, BWV 1007: I. Prélude", that isn't a part of the suite, and
    many recordings aren't linked to works at all. If the performed works
    have no parent and aren't in a collection, or if there are none, their
    titles, or the recording's, are read as "<Work>: <Roman numeral>.
    <Movement>", the way the Work & Movement plugin does, without the dash
    of a movement running on into the next track: "Symphony no. 5 in C
    minor, op. 67: III. Allegro –" gives the movement "Allegro". Returns
    None if the titles don't all name movements of the same work.
    """
    if segments:
        if any(len(segment.path) > 1 or segment.performed.collections for segment in segments):
            return None
        titles = [segment.performed.title for segment in segments]
    elif recording_title:
        titles = [recording_title]
    else:
        return None

    movements: list[str] = []
    works = set()
    number = None
    for title in titles:
        match = _TITLE_MOVEMENT_RE.match(_without_continuation(title.strip()))
        value = _numeral_value(match.group("num")) if match else None
        if match is None or value is None:
            return None
        works.add(match.group("work"))
        if number is None:
            number = value
        if match.group("movement") not in movements:
            movements.append(match.group("movement"))
    if len(works) != 1:
        return None
    return StandardTags(
        work=(works.pop(),),
        movement=" / ".join(movements),
        movementnumber=number,
        movementtotal=None,
    )


def to_json(segments: Sequence[Segment]) -> str:
    document = {
        "version": FORMAT_VERSION,
        "segments": [segment.to_json() for segment in segments],
    }
    return json.dumps(document, ensure_ascii=False, separators=(",", ":"))


def inherited_composers(segments: Sequence[Segment]) -> tuple[Artist, ...]:
    """Composers of ancestor works, for performed works that credit no one for their music.

    MusicBrainz often links a composer to a work but not to its parts. Each
    performed work that credits no one for its music takes the composers of
    its nearest ancestor that does (see _credits_music). A work credited to
    writers, MusicBrainz's credit for words and music together, as many
    songs are, credits its music already, so it takes none, even when the
    musical it's in credits a composer. When the nearest ancestor is
    credited to writers, its parts take its writers instead (see
    inherited_writers): a verse of a song by its writer takes none of the
    musical's composers. A part that credits its words, to a lyricist of
    its own, takes them as composers, as they wrote only its music, and so
    does one whose words a work between them credits: a verse of a song
    that credits only its lyricist, in a show credited to its writer, takes
    the show's writer.
    """
    return _each_once(_inherited_credits(segment).composers for segment in segments)


def inherited_writers(segments: Sequence[Segment]) -> tuple[Artist, ...]:
    """Writers of ancestor works, for performed works that credit no one for their music or words.

    The works that would take composers (see inherited_composers), when
    their nearest ancestor that credits its music credits writers: a verse
    of a song credited to its writer, which credits no one, takes the
    song's writer. The writers wrote its words too, but they're taken
    whether the work has words or not, as Picard writes writers for a
    performance marked INSTRUMENTAL_ATTRIBUTE as well. A part that credits
    its music or its words itself, or whose music or words a work between
    them credits, takes them as lyricists or composers instead, for the
    side it doesn't credit.
    """
    return _each_once(_inherited_credits(segment).writers for segment in segments)


def inherited_lyricists(segments: Sequence[Segment]) -> tuple[Artist, ...]:
    """Librettists and lyricists of ancestor works, for performed works with words but no credit.

    MusicBrainz often credits an opera's librettist to the opera and its
    acts, but not to all of its numbers: "Die Zauberflöte: Akt II. „Tamino
    mein! O welch Glück!”" credits no one, though the numbers around it
    credit Emanuel Schikaneder. Each performed work that credits no one for
    its words takes the librettists and lyricists of its nearest ancestor
    that does (see _credits_words), but only when MusicBrainz gives it a
    language, and one other than NO_WORDS_LANGUAGE: "Die Zauberflöte:
    Ouvertüre" has no words, and neither does a performance marked
    INSTRUMENTAL_ATTRIBUTE, for which Picard writes no lyricists either.

    A work credited to writers credits its words already. When the nearest
    ancestor is credited to writers, a part that credits no one takes them
    as writers (see inherited_writers), but a part that credits its own
    composer, or whose music a work between them credits, takes them as
    lyricists, as they wrote only its words.
    """
    return _each_once(_inherited_credits(segment).lyricists for segment in segments)


class _Credits(NamedTuple):
    composers: tuple[Artist, ...]
    writers: tuple[Artist, ...]
    lyricists: tuple[Artist, ...]


def _inherited_credits(segment: Segment) -> _Credits:
    """The composers, writers and lyricists a performed work takes from its ancestors.

    A writer's credit is one for music and for words, so it fills
    whichever the work doesn't credit itself, from the nearest ancestor
    crediting each. The writer of a song is the writer of a verse of it
    that credits no one, the lyricist of a verse that credits its own
    composer, and the composer of one that credits its own lyricist. A work
    in between counts as the verse's own credit does: the writer of a show
    is the composer of a verse of a song that credits only its lyricist,
    and the lyricist of one of a song that credits only its composer.
    """
    work = segment.performed
    composers: tuple[Artist, ...] = ()
    writers: tuple[Artist, ...] = ()
    lyricists: tuple[Artist, ...] = ()
    music = _nearest(segment, _credits_music)
    words = _nearest(segment, _credits_words)
    if music is not None and music is not work:
        composers = music.composers or ()
        # Writers credit the words too, so the nearest work crediting the
        # words is theirs, unless one nearer credits them to someone else.
        if words is music:
            writers = music.writers or ()
        else:
            composers += music.writers or ()
    if words is not None and words is not work and _sung(segment):
        # Its writers too, unless it credits the music, as they were taken
        # as writers then
        lyricists = (words.lyricists or ()) + (() if words is music else words.writers or ())
    return _Credits(composers, writers, lyricists)


def _credits_music(node: Node) -> bool:
    """Whether a work credits its music, to composers or to writers (for words and music)."""
    return bool(node.composers or node.writers)


def _credits_words(node: Node) -> bool:
    """Whether a work credits its words, to librettists, lyricists or writers."""
    return bool(node.lyricists or node.writers)


def _sung(segment: Segment) -> bool:
    """Whether a performance has words: a language not NO_WORDS_LANGUAGE, and not instrumental."""
    languages = segment.performed.languages or ()
    has_words = any(language != NO_WORDS_LANGUAGE for language in languages)
    return has_words and INSTRUMENTAL_ATTRIBUTE not in segment.attributes


def _nearest(segment: Segment, credits: Callable[[Node], bool]) -> Node | None:
    """The nearest work of the path that ``credits`` its music or words, if any.

    The performed work itself first, then its ancestors.
    """
    return next((node for node in reversed(segment.path) if credits(node)), None)


def _each_once(groups: Iterable[tuple[Artist, ...]]) -> tuple[Artist, ...]:
    """Each artist once, by ID, in order: Schikaneder once for a track of two
    numbers of "Die Zauberflöte" that credit no one."""
    result: dict[str, Artist] = {}
    for artists in groups:
        for artist in artists:
            result.setdefault(artist.id, artist)
    return tuple(result.values())


def _add_artists(
    metadata: MetadataLike, name_tag: str, sort_tag: str, artists: Sequence[Artist]
) -> None:
    """Add artists after the values of a tag of names and a tag of sort names.

    An artist without a sort name is sorted by its name, as in composersort.
    """
    metadata[name_tag] = [*metadata.getall(name_tag), *(artist.name for artist in artists)]
    metadata[sort_tag] = [
        *metadata.getall(sort_tag),
        *(artist.sorted_as for artist in artists),
    ]


def _add_artists_by_name(
    metadata: MetadataLike,
    name_tag: str,
    sort_tag: str,
    artists: Iterable[Artist],
    tagged: Iterable[Artist],
) -> None:
    """Add artists as _add_artists does, each once by name, and not when the tag has it already.

    For the tags Picard writes no IDs with, those of lyricists and writers:
    a track of two numbers, only one crediting Schikaneder, has him once,
    and tags written again get nothing twice. Other values are left as
    they are.

    The artists Picard tagged itself (``tagged``), for the works the
    recording is linked to that credit them, aren't added either, whatever
    it named them. It names them by their alias in the user's language, or
    as the relationship credits them. One inherited from a parent work is
    named from that work's lookup, which has no aliases, and never as a
    relationship credits it: a number of "Iolanta" crediting "Modest
    Tchaikovsky" doesn't get "Modest Ilyich Tchaikovsky" too, for the
    number after it in the same track.
    """
    present = set(metadata.getall(name_tag))
    tagged_ids = {artist.id for artist in tagged}
    extra = []
    for artist in artists:
        if artist.id not in tagged_ids and artist.name not in present:
            present.add(artist.name)
            extra.append(artist)
    if extra:
        _add_artists(metadata, name_tag, sort_tag, extra)


def apply_composer_tags(metadata: MetadataLike, segments: Sequence[Segment]) -> None:
    """Add inherited composers (see inherited_composers) to the composer tags.

    Composers already in the tags, by ID, are not added again, so a track
    with linked and unlinked works keeps Picard's names for the linked ones,
    and tags written again, as for a standalone recording once its lookups
    have finished, get nothing twice. Other values are left as they are.
    """
    present = set(metadata.getall("musicbrainz_composerid"))
    extra = [artist for artist in inherited_composers(segments) if artist.id not in present]
    if not extra:
        return
    _add_artists(metadata, "composer", "composersort", extra)
    metadata["musicbrainz_composerid"] = [
        *metadata.getall("musicbrainz_composerid"),
        *(artist.id for artist in extra),
    ]


def apply_writer_tags(
    metadata: MetadataLike, segments: Sequence[Segment], performed: Sequence[Performance]
) -> None:
    """Add inherited writers (see inherited_writers) to writer and _writersort.

    By name, as Picard writes no IDs for writers (see _add_artists_by_name),
    and not the writers Picard has tagged: those of the works the recording
    is linked to, its ``performed`` works. The segments can't tell them all:
    a recording linked to a song and to a verse of it has a segment for the
    verse alone (see resolve), but Picard tags the song's writer too.
    """
    tagged = [artist for performance in performed for artist in performance.work.writers or ()]
    _add_artists_by_name(metadata, "writer", "~writersort", inherited_writers(segments), tagged)


def apply_lyricist_tags(
    metadata: MetadataLike, segments: Sequence[Segment], performed: Sequence[Performance]
) -> None:
    """Add inherited lyricists (see inherited_lyricists) to lyricist and _lyricistsort.

    By name, as Picard writes no IDs for lyricists (see _add_artists_by_name),
    and not the lyricists Picard has tagged: those of the works the
    recording is linked to, its ``performed`` works, as for writers (see
    apply_writer_tags), but not of a performance marked
    INSTRUMENTAL_ATTRIBUTE, for which Picard writes no lyricists.
    """
    tagged = [
        artist
        for performance in performed
        if INSTRUMENTAL_ATTRIBUTE not in performance.attributes
        for artist in performance.work.lyricists or ()
    ]
    inherited = inherited_lyricists(segments)
    _add_artists_by_name(metadata, "lyricist", "~lyricistsort", inherited, tagged)


def apply_tags(
    metadata: MetadataLike,
    segments: Sequence[Segment],
    recording_title: str | None = None,
    *,
    performed: Sequence[Performance],
) -> None:
    """Write the work, movement and work_hierarchy tags, and inherited credits.

    Tags that do not apply are deleted so stale values are removed from files.
    The work_hierarchy tag only describes the works MusicBrainz links, so a
    work and movement read from titles instead (see title_tags) only go in
    the standard tags, and the work has no ID for the _workid variable.
    Composers, writers and lyricists are added as apply_composer_tags,
    apply_writer_tags and apply_lyricist_tags describe, ``performed`` being
    the recording's performances that ``segments`` were resolved from.
    """
    segments = with_excerpts(segments, recording_title)
    from_titles = title_tags(segments, recording_title)
    if segments:
        _write_standard_tags(metadata, from_titles or standard_tags(segments))
        metadata[JSON_TAG] = to_json(segments)
    else:
        metadata.delete(JSON_TAG)
        _write_standard_tags(metadata, from_titles)
    apply_composer_tags(metadata, segments)
    apply_writer_tags(metadata, segments, performed)
    apply_lyricist_tags(metadata, segments, performed)


def _write_standard_tags(metadata: MetadataLike, tags: StandardTags | None) -> None:
    """Write the work and movement tags and the _workid variable.

    None, for a recording with no works and no title to read them from,
    deletes the movement tags and the variable, and leaves work as it is.
    """
    if tags is None:
        for name in (*MOVEMENT_TAGS, WORK_ID_VARIABLE):
            metadata.delete(name)
        return
    metadata["work"] = list(tags.work)
    if tags.work_ids:
        metadata[WORK_ID_VARIABLE] = list(tags.work_ids)
    else:
        metadata.delete(WORK_ID_VARIABLE)
    values = {
        "movement": tags.movement,
        "movementnumber": tags.movementnumber,
        "movementtotal": tags.movementtotal,
        "showmovement": 1 if tags.movement else None,
    }
    for name, value in values.items():
        if value is None:
            metadata.delete(name)
        else:
            metadata[name] = str(value)


def display_name(
    title: str, parent_title: str | None, position: int | None
) -> tuple[str, int | None, str | None]:
    """A part's name without its parent's title, and the number taken from it.

    "Symphony no. 5 in C minor, op. 67: I. Allegro con brio" under "Symphony
    no. 5 in C minor, op. 67" at position 1 gives ("Allegro con brio", 1,
    "I"): the name, the number and the numeral it was written as. The
    parent prefix does not need to match exactly; parts are often titled with
    a shortened form of their parent's title, as in "Die Zauberflöte: Akt I.
    No. 1 Introduktion" under "Die Zauberflöte, K. 620: Akt I". A leading
    number is only removed when it agrees with the position, so information
    is not lost when MusicBrainz's numbering and ordering disagree.
    """
    if parent_title is None:
        return title, None, None
    name = title[_parent_prefix_end(title, parent_title) :]
    number = numeral = None
    match = _NUMERAL_RE.match(name)
    if match:
        value = _numeral_value(match.group("num"))
        if value is not None and (position is None or value == position):
            name = name[match.end() :]
            number, numeral = value, match.group("num")
    return name.strip() or title, number, numeral


def _climb(work: WorkInfo, works: Mapping[str, WorkInfo]) -> tuple[tuple[Node, ...], str | None]:
    """The path from ``work``'s top-level work down to ``work``.

    Returns the path and the ID of the ancestor that stopped the climb because
    it has not been looked up, if any. A song that a soundtrack uses is a
    work of its own, so the path stops below the soundtrack (see
    _uses_others_song).
    """
    # Each level is a work (or just a link, if not looked up) together with
    # the link from it up to the next level.
    levels: list[tuple[WorkInfo | WorkLink, WorkLink | None]] = []
    # A performed work looked up as well gives only its aliases, which the
    # release's works lack: its composers stay named as Picard named them
    looked_up = works.get(work.id)
    if looked_up is not None and work.aliases is None:
        work = replace(work, aliases=looked_up.aliases)
    current: WorkInfo | WorkLink = work
    seen = {work.id}
    missing = None
    while True:
        if not isinstance(current, WorkInfo):
            levels.append((current, None))
            missing = current.id
            break
        link = current.parent()
        if link is None or link.id in seen or len(levels) + 1 >= MAX_DEPTH:
            levels.append((current, None))
            break
        above = works.get(link.id) or link
        if _uses_others_song(above, current):
            levels.append((current, None))
            break
        levels.append((current, link))
        seen.add(link.id)
        current = above

    levels.reverse()
    nodes = []
    parent: Node | None = None
    for level, parent_link in levels:
        info = level if isinstance(level, WorkInfo) else None
        # The relationship to the level above was recorded on this level.
        position = parent_link.position if parent_link else None
        name, number, numeral = display_name(
            level.title, parent.title if parent else None, position
        )
        node = Node(
            id=level.id,
            title=level.title,
            name=name,
            type=level.type,
            position=position,
            part_total=info.part_total if info else None,
            part_attributes=parent_link.attributes if parent_link else (),
            collections=info.collections if info else (),
            composers=info.composers if info else None,
            number=position if position is not None else number,
            numeral=numeral,
            disambiguation=info.disambiguation if info else None,
            arrangement_of=info.arrangement_of if info else None,
            aliases=info.aliases if info else None,
            keys=info.keys if info else None,
            lyricists=info.lyricists if info else None,
            languages=info.languages if info else None,
            arrangers=info.arrangers if info else None,
            writers=info.writers if info else None,
        )
        nodes.append(node)
        parent = node
    return tuple(nodes), missing


def _uses_others_song(parent: WorkInfo | WorkLink, part: WorkInfo) -> bool:
    """Whether ``part`` is a song that the soundtrack ``parent`` uses, not one of its cues.

    MusicBrainz lists the songs a film uses as the parts of its soundtrack:
    "50/50" (2011) lists Pearl Jam's "Yellow Ledbetter" and Radiohead's
    "High and Dry". A part credits its music to composers, or to writers,
    as many songs do; a part that credits someone, but none of the people
    the soundtrack credits, is someone else's song, and a work of its own.
    A cue by the score's composer stays a part. So does a part that credits
    no one, which can't be told from a cue: two of the songs of "50/50" do
    that. A cue credited only to a composer the soundtrack doesn't credit,
    such as one who wrote additional music, is taken for a song. The
    soundtrack's composers are only known once it's looked up, so until
    then it's followed as any parent is.
    """
    if not isinstance(parent, WorkInfo) or parent.type != SOUNDTRACK_TYPE:
        return False
    credited = {artist.id for artist in (*part.composers, *part.writers)}
    theirs = {artist.id for artist in (*parent.composers, *parent.writers)}
    return bool(credited) and credited.isdisjoint(theirs)


def _movement_text(movements: Sequence[tuple[tuple[Node, ...], str]]) -> str:
    """Join movements below a work, naming the levels they share only once.

    Each movement is the levels between the work and the performed work, and
    the performed work's name.
    """
    shortest = min(len(levels) for levels, _ in movements)
    common = 0
    while common < shortest and len({levels[common].id for levels, _ in movements}) == 1:
        common += 1
    rests: list[str] = []
    for levels, name in movements:
        rest = ": ".join([*map(_level_name, levels[common:]), name])
        if rest not in rests:
            rests.append(rest)
    shared = movements[0][0][:common]
    return ": ".join([*map(_level_name, shared), " / ".join(rests)])


def _level_name(node: Node) -> str:
    """A level's name with the number its title gives it, as in "III. Sequentia"."""
    return f"{node.numeral}. {node.name}" if node.numeral else node.name


def with_excerpts(segments: Sequence[Segment], recording_title: str | None) -> list[Segment]:
    """The segments, with the excerpts the recording's title names.

    MusicBrainz links each recording of part of a work, such as the tracks a
    movement is split into, to the whole work, which names them all the
    same ("Ouverture"). The recording's title names the part: "Music for the
    Royal Fireworks, HWV 351: Ia. Overture – Adagio" is read as the title of
    a part of the performed work's parent would be (see display_name), giving
    "Ia. Overture – Adagio". A title in another language, not starting with
    the parent's, is read as "<Work>: <Part>" or "<Work> - <Part>". A
    track of several works, such as the end of the Ouverture and the
    Bourrée after it, is titled for all of them, so its title names no
    part of any one.

    When the performed work is the work, the title is read against the
    work's own title instead (see _section): Liszt's "Sonata for Piano in B
    minor, S. 178" has no parts on MusicBrainz, and its recordings in
    several tracks are linked to it as partial.
    """
    if len(segments) != 1:
        return list(segments)
    segment = segments[0]
    if not recording_title or PARTIAL_ATTRIBUTE not in segment.attributes:
        return [segment]
    if segment.performed_is_work:
        excerpt = _section(recording_title, segment.performed)
    else:
        excerpt = _excerpt(recording_title, segment.path[-2], segment.performed)
    return [replace(segment, excerpt=excerpt) if excerpt else segment]


def _excerpt(title: str, parent: Node, performed: Node) -> str | None:
    if not _parent_prefix_end(title, parent.title):
        title = _without_work(title)
        if not title:
            return None
    name = _without_continuation(display_name(title, parent.title, performed.position)[0])
    return None if name == performed.name else name


def _section(title: str, work: Node) -> str | None:
    """The section of a work that a recording's title names, with its number.

    "Piano Sonata in B minor, S. 178: II. Grandioso – Recitativo –" gives
    "II. Grandioso – Recitativo". The number stays in the name, as
    MusicBrainz doesn't number the sections, and releases divide a work
    differently: one track has "IV. Allegro energico (Fugato) – V. Andante
    sostenuto – Lento assai".

    None if the title names only the work. It can be the work's own title,
    or a shortened form of it ("Sinfonie Nr. 7 C-Dur" for "Sinfonie Nr. 7
    C-Dur, op. 105"), or add a catalogue number MusicBrainz's title lacks
    ("Boléro, M. 81"): what follows the work's title then has no word of
    its own but those of catalogue numbers. A title that doesn't start
    with the work's is read as "<Work>: <Section>", but not when it's the
    work that follows the separator: "Liszt: Piano Sonata in B minor" or
    "Medley: Yesterday / Hey Jude".
    """
    title = _without_continuation(title.strip())
    if _fold(title) == _fold(work.title):
        return None
    end = _parent_prefix_end(title, work.title)
    if end:
        name = title[end:].strip()
    else:
        name = _without_work(title)
        if _parent_prefix_end(name, work.title):
            return None
    if not name or name == work.name or _names_only(name, work.title):
        return None
    return name


def _names_only(name: str, work_title: str) -> bool:
    """Whether a name has no word but those of a work's title and of catalogue numbers.

    "op. 105" and "Dur" are in "Sinfonie Nr. 7 C-Dur, op. 105"; "M. 81" is
    a catalogue number.
    """
    theirs = {_fold(word) for word in _WORD_RE.findall(work_title)}
    theirs.update(word for number in _catalogue_numbers(name) for word in number.split())
    return all(_fold(word) in theirs for word in _WORD_RE.findall(name))


def _without_work(title: str) -> str:
    """A title read as "<Work>: <Part>" or "<Work> - <Part>", without the work.

    Only a separator outside brackets counts: "Yesterday (live, 1965-08-15:
    Shea Stadium)" names no part.
    """
    for separator in (": ", " - "):
        depth = 0
        for i, char in enumerate(title):
            if char in "([{":
                depth += 1
            elif char in ")]}":
                depth = max(depth - 1, 0)
            elif depth == 0 and title.startswith(separator, i):
                return title[i + len(separator) :].strip()
    return ""


def _without_continuation(name: str) -> str:
    """A name without the dash at its end that marks a part running on into the next track.

    As in "Piano Sonata in B minor, S. 178: III. Andante sostenuto –".
    """
    return _CONTINUATION_RE.sub("", name)


def _work_index(
    paths: Sequence[tuple[Node, ...]], works: Mapping[str, WorkInfo]
) -> tuple[int, str | None]:
    """Which level of the paths, all from one top-level work, is the work.

    The top-level work, unless a part of it has a catalogue number of its
    own, one the works above it don't have, as each Prelude and Fugue of The
    Well-Tempered Clavier (BWV 846 and on) does but its books, or the acts of
    an opera, don't: the work is then the deepest such part, if every path
    goes through it. The names of movements often repeat their work's
    number, or give it another one ("K359: Variation I" in "12 Variations, K.
    374a/359"), so the performed work only counts if it has parts, like a
    whole Prelude and Fugue in one track, or if it arranges a whole work,
    one that's no part of another: each of Busoni's "10 Choral Preludes, BV
    B 27" has the BWV number of the chorale it arranges.

    Also returns the ID of the work the performed work arranges, if that
    has to be looked up to tell; until it is, the performed work doesn't
    count. ``works`` holds the works looked up.
    """
    first = paths[0]
    original = None
    for index in range(len(first) - 1, 0, -1):
        node = first[index]
        if not _has_own_catalogue_number(node, first[:index]) or not all(
            index < len(path) and path[index].id == node.id for path in paths
        ):
            continue
        if not any(index == len(path) - 1 for path in paths) or node.part_total:
            return index, original
        arranges = node.arrangement_of
        if arranges is None:
            continue
        if arranges.id not in works:
            original = arranges.id
        # Collections aren't parents, so a chorale in one is a whole work
        elif works[arranges.id].parent() is None:
            return index, original
    return 0, original


def _has_own_catalogue_number(node: Node, above: Sequence[Node]) -> bool:
    theirs = {number for work in above for number in _catalogue_numbers(work.name)}
    return any(number not in theirs for number in _catalogue_numbers(node.name))


def _catalogue_numbers(name: str) -> list[str]:
    """The catalogue numbers in a work's name, lowercase and without dots.

    "bwv 846" in "Prelude and Fugue no. 1 in C major, BWV 846", or "op 2 no
    4" in "Sonata da camera a trè in E minor, op. 2 no. 4"; none in "Book I"
    or "Act II".
    """
    words = [word for word in _NAME_SEPARATORS_RE.split(name) if word]

    def catalogue(word: str) -> str | None:
        word = word.removesuffix(".").lower()
        return word if word in _CATALOGUES else None

    def is_number(catalogue: str, number: str) -> bool:
        return _starts_with_digit(number) or (
            catalogue in _ROMAN_CATALOGUES and number[:1] in ("I", "V", "X")
        )

    numbers = []
    for i, word in enumerate(words):
        following = words[i + 1] if i + 1 < len(words) else ""
        found = catalogue(word)
        if found and is_number(found, following):
            number, after = following, i + 2
        else:
            # Written as one word, as in "op.2" or "W389".
            split = next((j for j, char in enumerate(word) if not char.isalpha()), len(word))
            found, number = catalogue(word[:split]), word[split:].removeprefix(".")
            if not found or not is_number(found, number):
                continue
            after = i + 1
        result = f"{found} {number.rstrip('.:').lower()}"
        # A number in a set, as in "op. 2 no. 4", unless the name of a part
        # follows a colon, as in "op. 90, D. 899: No. 1".
        if not number.endswith(":") and after + 1 < len(words):
            no, set_number = words[after : after + 2]
            if no.rstrip(".").lower() in _NUMBER_IN_SET and _starts_with_digit(set_number):
                result += f" no {set_number.rstrip('.:').lower()}"
        numbers.append(result)
    return numbers


def _starts_with_digit(text: str) -> bool:
    return "0" <= text[:1] <= "9"


def _parent_prefix_end(child: str, parent: str) -> int:
    """Where the child's own title starts after a prefix taken from the parent's.

    The prefix must start with the parent's first word, consist of words
    found in order in the parent's title (case and accent insensitive; parent
    words may be skipped, as in "Die Zauberflöte" for "Die Zauberflöte, K.
    620") and be followed by a separator, possibly after closing quotes,
    brackets or other punctuation. A comma or period followed by the
    parent's next word is the parent's own, as in "no. 14" or "K. 620", so
    the child is still quoting it there. A part number straight after a
    separator, which the parent's title has only further on, past words the
    child skipped, is the child's own: "I." in "Die Zauberflöte: I.
    Ouvertüre" under "Die Zauberflöte, K. 620: Akt I" isn't the "I" of "Akt
    I". It's the parent's when the parent's next word follows it, though,
    as the parent's level is numbered too: "Requiem: I. oddíl: III.
    Sequentia" under "Requiem, op. 89, B. 165: I. oddíl" quotes it to "I.
    oddíl". Returns 0 when there is no prefix.
    """
    parent_words = [_fold(word) for word in _WORD_RE.findall(parent)]
    if not parent_words:
        return 0
    end = 0
    index = 0
    for count, match in enumerate(_WORD_RE.finditer(child)):
        word = _fold(match.group())
        if count == 0:
            if word != parent_words[0]:
                return 0
            index = 1
        else:
            searched_from = index
            while index < len(parent_words) and parent_words[index] != word:
                index += 1
            if index == len(parent_words):
                break
            skipped = index > searched_from
            if skipped and match.start() == end and _starts_with_number(child[end:]):
                following = _WORD_RE.search(child, match.end())
                quoted = (
                    following is not None
                    and index + 1 < len(parent_words)
                    and _fold(following.group()) == parent_words[index + 1]
                )
                if not quoted:
                    break
            index += 1
        rest = _BEFORE_SEPARATOR_RE.sub("", child[match.end() :])
        separator = rest[:1]
        if not separator or separator not in _SEPARATORS:
            continue
        remainder = _LEADING_SEPARATORS_RE.sub("", rest)
        next_word = _WORD_RE.search(remainder)
        if next_word is None:
            continue
        if (
            separator in ".,"
            and index < len(parent_words)
            and _fold(next_word.group()) == parent_words[index]
        ):
            continue
        end = len(child) - len(remainder)
    return end


def _starts_with_number(title: str) -> bool:
    """Whether a title starts with a part number, as "V. Passepied I" does."""
    match = _NUMERAL_RE.match(title)
    return match is not None and _numeral_value(match.group("num")) is not None


def _fold(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(char for char in decomposed if not unicodedata.combining(char)).casefold()


def _numeral_value(numeral: str) -> int | None:
    if numeral.isdigit():
        return int(numeral)
    # A single C, D, L or M is a letter, as in "C. Credo", or the catalogue
    # in Schubert's "D. 899" or Scarlatti's "L. 413", not 100, 500, 50 or 1000.
    if numeral in ("C", "D", "L", "M") or not _ROMAN_RE.match(numeral):
        return None
    total = 0
    for char, following in zip(numeral, numeral[1:] + " ", strict=False):
        value = _ROMAN_VALUES[char]
        total += -value if value < _ROMAN_VALUES.get(following, 0) else value
    return total


def _position_key(node: Node) -> tuple[int, int]:
    return (0, node.position) if node.position is not None else (1, 0)


def _int_or_none(value: Any) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None
