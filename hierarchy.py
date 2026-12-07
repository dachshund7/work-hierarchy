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
  work. Works performed whole are looked up too, for their keys and their
  other names ("Trout Quintet"), which also say which words of a track's
  title are the work's rather than a section's (see _without_work). So are
  the works that numbered parts arrange, to tell whether those parts are
  works of their own (see _work_index).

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
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass, field, replace
from functools import lru_cache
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

#: The tags apply_tags adds inherited credits to, and never takes any from
#: (see apply_composer_tags, apply_writer_tags and apply_lyricist_tags), in
#: groups whose values go together: the nth composer has the nth sort name
#: and the nth ID.
CREDIT_TAGS = (
    ("composer", "composersort", "musicbrainz_composerid"),
    ("writer", "~writersort"),
    ("lyricist", "~lyricistsort"),
)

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
#: The separators after a work's title that introduce another work, as in
#: "Yesterday / Michelle", and not a section of it, as the ": " in "Boléro:
#: Part 1", the dash in "Bolero - Conclusion" or the comma in "Sonata in B
#: Minor, Part 1: Lento assai" do.
_LIST_SEPARATORS = ("/", ";")
#: A list separator anywhere in a title (see _without_work). A "/" with no
#: space beside it joins catalogue numbers instead, as in "S178/R21".
_LIST_SEPARATOR_RE = re.compile(r";|\s/|/\s")
_LEADING_SEPARATORS_RE = re.compile(rf"^[\s{re.escape(_SEPARATORS)}]+")
#: What can come between a parent's last word and the separator: anything
#: but words and separators, such as the closing quotes, brackets and "!"
#: in "Symphony no. 9, op. 125 “Choral”: I. Allegro", 'Kantate, BWV 214
#: "Tönet, ihr Pauken! Erschallet, Trompeten!": I. Coro' or "Kantate, BWV
#: 4 „Christ lag in Todesbanden“: I. Sinfonia", in any quoting style.
_BEFORE_SEPARATOR_RE = re.compile(rf"^[^\w{re.escape(_SEPARATORS)}]*")
#: A movement title in MusicBrainz style, "<Work>: <Roman numeral>. <Movement>".
_TITLE_MOVEMENT_RE = re.compile(r"^(?P<work>.+):\s+(?P<num>[IVXLCDM]+)\.\s+(?P<movement>\S.*)$")
#: A part number, matched at the start of a name ("V. Passepied I") or
#: searched for after other words ("Sonate en Si Mineur 1. Lento Assai").
_NUMERAL_RE = re.compile(r"(?<!\S)(?P<num>[IVXLCDM]+|\d+)\.\s+(?=\S)")
#: A part number at the start of a name, followed by a space ("V. Passepied I")
#: or a range/list separator ("I., II. Dies irae", "I./II. Dies irae").
_LEADING_NUMERAL_RE = re.compile(r"^(?P<num>[IVXLCDM]+|\d+)\.(?:\s+|[,/–—-]\s*)(?=\S)")
#: What can come between a number of the parent's and the part's own number,
#: as the ". " in "Requiem: I. III. Sequentia" (see _parent_prefix).
_BEFORE_OWN_NUMBER_RE = re.compile(r"^[\s.:]+")
_OPENING_BRACKETS = "([{"
_CLOSING_BRACKETS = ")]}"
_OPENING_BRACKET_RE = re.compile(f"[{re.escape(_OPENING_BRACKETS)}]")
_CONTINUATION_RE = re.compile(r"\s+[-–—]+$")
_ROMAN_RE = re.compile(r"^M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$")
_ROMAN_VALUES = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}

#: The catalogues of composers' works, as written before the numbers, as in
#: "BWV 846", "op. 2 no. 4", "K. 331" or "TWV 40:18".
_CATALOGUES = frozenset({
    "anh", "b", "bb", "buxwv", "bwv", "cw", "d", "fp", "fwv", "gwv", "h", "hob", "hwv", "jw", "k",
    "kv", "l", "lwv", "m", "mwv", "op", "rv", "s", "sv", "swv", "sz", "trv", "twv", "w", "wab",
    "wd", "woo", "wq", "wwv", "z", "zwv",
})  # fmt: skip
#: Catalogues that number their groups in Roman numerals, as in "Hob. XVI:52".
_ROMAN_CATALOGUES = frozenset({"hob", "jw"})
#: How a number in a set is introduced, as in "op. 2 no. 4".
_NUMBER_IN_SET = frozenset({"no", "nr", "nº", "n°"})
#: The words after which a number is the work's, not a part's (see
#: _has_part_number).
_WORK_NUMBER_WORDS = _NUMBER_IN_SET | _CATALOGUES
#: The numeric part of a catalogue number ("846", "374a/359", "40:18",
#: "825–830"), or a Roman group number for _ROMAN_CATALOGUES ("XVI:52",
#: "VIII/17"), without accepting words joined after an unspaced separator
#: ("28:Epilog", "28–Epilog"). A number after the separator can start with
#: a few letters: a key's, as in Telemann's "TWV 51:D7" or Haydn's "Hob.
#: XVI:G1", or another catalogue's, as Raabe's in Liszt's "S178/R21".
_CATALOGUE_NUM_RE = re.compile(r"^\d+[a-z]*(?:[/:.\-–][a-z]{0,3}\d+[a-z]*)*$", re.IGNORECASE)
_ROMAN_CATALOGUE_NUM_RE = re.compile(r"^[IVX]+[a-z]*(?:[/:.\-–][A-Za-z]{0,3}\d+[a-z]*)*$")
_NAME_SEPARATORS_RE = re.compile(r"[\s,;()\[\]\"“”„]+")
#: Words that say a track has part of a work without saying which part, in
#: the languages of real titles: "Boléro - extrait", "On the Beautiful,
#: Blue Danube: Excerpt". Alone after the work's title, they name no
#: section (see _names_a_part).
_EXCERPT_WORDS = frozenset({"excerpt", "extract", "extrait", "auszug", "ausschnitt"})
#: A level of a work named by a word and its number, either way round:
#: "Akt II", "Act 2", "II. Akt" (see _without_level).
_NUMBERED_LEVEL_RE = re.compile(
    r"(?:(?P<word>[^\W\d_]+)\.?\s+(?P<num>[IVXLCDM]+|\d+)\b"
    r"|(?P<num_first>[IVXLCDM]+|\d+)\.\s*(?P<word_after>[^\W\d_]+))"
)
#: A word alone in brackets at the end of a text (see _ends_as_excerpt)
_EXCERPT_BRACKET_RE = re.compile(r"[(\[{]\s*(\w+)\s*[)\]}]\s*$")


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
#: tags should have them, their punctuation converted if Picard converts
#: its own (see apply_tags).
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
    #: Dry" has eight COMPASS IDs, so there can be several. None when
    #: they're not known, as in the works of a release (see performances).
    keys: tuple[str, ...] | None = ()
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
    #: Attributes of the relationship to the parent, e.g. "act" or "movement".
    part_attributes: tuple[str, ...]
    #: Part number to display: the position, or a number parsed from the title.
    number: int | None
    #: The numeral removed from the start of the name, as the title writes
    #: it ("III" for "III. Sequentia"), or None.
    numeral: str | None
    #: The work, with its credits, keys and parts, or None when it was not
    #: looked up and only the link to it from its part is known. The
    #: performed work always has one, from the release.
    info: WorkInfo | None = None

    def to_json(self) -> dict[str, Any]:
        # What only the work's lookup gives is None when it was not looked up
        info = self.info
        arranged = info.arrangement_of if info else None
        return {
            "id": self.id,
            "title": self.title,
            "name": self.name,
            "type": self.type,
            "position": self.position,
            "number": self.number,
            "numeral": self.numeral,
            "part_total": info.part_total if info else None,
            "part_attributes": list(self.part_attributes),
            "collections": [
                {"id": link.id, "title": link.title, "position": link.position}
                for link in (info.collections if info else ())
            ],
            "composers": [_artist_json(artist) for artist in info.composers] if info else None,
            # As composers are: Picard writes no IDs for writers, and without
            # them a song credited to its writer can't be told from a work
            # that credits no one for its music, which takes the composers of
            # a work above it (see inherited_composers)
            "writers": [_artist_json(artist) for artist in info.writers] if info else None,
            "arrangers": [
                {**_artist_json(artist), "instruments": list(artist.instruments)}
                for artist in info.arrangers
            ]
            if info
            else None,
            "disambiguation": info.disambiguation if info else None,
            "arrangement_of": None
            if arranged is None
            else {"id": arranged.id, "title": arranged.title},
            "aliases": None if info is None or info.aliases is None else list(info.aliases),
            "keys": None if info is None or info.keys is None else list(info.keys),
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
    #: looked up: the works of a release have no aliases or keys. The work's
    #: names are what a search would look for, and they tell which words of
    #: a track's title are the work's rather than a section's.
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
    """The works a recording node is a performance of, in web service order.

    Their keys are unknown: MusicBrainz gives the works a recording
    performs with no attributes, even "Sonata for Piano in B minor, S.
    178", whose own lookup has the key "B minor".
    """
    result = []
    for rel in recording.get("relations") or ():
        if rel.get("target-type") != "work" or rel.get("type") != "performance":
            continue
        work = rel.get("work") or {}
        if work.get("id"):
            work_info = replace(WorkInfo.from_json(work, name_artist), keys=None)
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
    that was looked up too is taken from ``works``, for its aliases and
    keys; once the works arranged are known, one performed whole that
    wasn't is in ``Resolution.whole``.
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
    parent = None if section else first_movement.path[-2].info
    return StandardTags(
        work=tuple(works.values()),
        movement=" / ".join(_movement_text(group) for group in movements.values()),
        movementnumber=None if section else first_movement.performed.number,
        movementtotal=None if parent is None else parent.part_total,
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

    A recording of part of such a movement is named after its own title,
    the way it would be if MusicBrainz linked the movement to the work (see
    with_excerpts): "Suite no. 1 in G major, BWV 1007: I. Prélude: Coda"
    gives the movement "Prélude: Coda", number 1, and "Symphony no. 4 in
    B-flat major, op. 60: I. Adagio", part of "…: I. Adagio – Allegro
    vivace", gives "Adagio".

    Several movements are named in the order the segments are in, the
    first one's being the movementnumber: apply_tags puts them in the order
    of their numbers (see _in_title_order).
    """
    if segments:
        if not _unlinked(segments):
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
        read = _title_movement(title)
        if read is None:
            return None
        works.add(read.work)
        if number is None:
            number = read.number
        if read.movement not in movements:
            movements.append(read.movement)
    if len(works) != 1:
        return None
    work = works.pop()
    movement = " / ".join(movements)
    if len(segments) == 1 and PARTIAL_ATTRIBUTE in segments[0].attributes and recording_title:
        # Read against the work, not the movement, so that "I. Prélude (Part
        # 1)", the section the title names of "…: I. Prélude", gives
        # "Prélude (Part 1)". Not only when the segment has an excerpt: that
        # is read against the movement's own title, of which "I. Adagio"
        # names no section, having only its words.
        movement = _excerpt(recording_title, work, number, movement) or movement
    return StandardTags(
        work=(work,),
        movement=movement,
        movementnumber=number,
    )


def _unlinked(segments: Sequence[Segment]) -> bool:
    """Whether the performed works have no parent and aren't in a collection (see title_tags)."""
    return not any(len(segment.path) > 1 or _collections(segment.performed) for segment in segments)


def _collections(node: Node) -> tuple[WorkLink, ...]:
    return node.info.collections if node.info else ()


class _TitleMovement(NamedTuple):
    work: str
    number: int
    movement: str


def _title_movement(title: str) -> _TitleMovement | None:
    """A title read as "<Work>: <Roman numeral>. <Movement>": the work, number and movement."""
    match = _TITLE_MOVEMENT_RE.match(_without_continuation(title.strip()))
    value = _numeral_value(match.group("num")) if match else None
    if match is None or value is None:
        return None
    return _TitleMovement(match.group("work"), value, match.group("movement"))


def _in_title_order(segments: Sequence[Segment]) -> list[Segment]:
    """Movements linked to works of their own, in the order of the numbers in their titles.

    MusicBrainz gives the works a recording performs in no particular
    order: a track of "Ouvertüre nach französischer Art h-Moll, BWV 831:
    VIII. Bourree I" and "…: IX. Bourree II" has the second first. resolve
    orders the parts of a work by their positions, as those are, but
    movements linked to works of their own, which title_tags reads, have
    none but in their titles. Other segments are left in their order, as
    are movements of different works, whose numbers don't order them.
    """
    if len(segments) < 2 or not _unlinked(segments):
        return list(segments)
    numbered = []
    for segment in segments:
        read = _title_movement(segment.performed.title)
        if read is None:
            return list(segments)
        numbered.append((read, segment))
    if len({read.work for read, _ in numbered}) != 1:
        return list(segments)
    return [segment for _, segment in sorted(numbered, key=lambda item: item[0].number)]


def to_json(segments: Sequence[Segment], convert: Callable[[str], str] | None = None) -> str:
    """The work_hierarchy tag of some segments, every string in it passed
    through ``convert``, if given (see apply_tags)."""
    document = {
        "version": FORMAT_VERSION,
        "segments": [segment.to_json() for segment in segments],
    }
    if convert is not None:
        document = _convert_strings(document, convert)
    return json.dumps(document, ensure_ascii=False, separators=(",", ":"))


def _convert_strings(value: Any, convert: Callable[[str], str]) -> Any:
    """A JSON value with its strings, but not its keys, passed through ``convert``."""
    if isinstance(value, str):
        return convert(value)
    if isinstance(value, dict):
        return {key: _convert_strings(item, convert) for key, item in value.items()}
    if isinstance(value, list):
        return [_convert_strings(item, convert) for item in value]
    return value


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
    work = segment.performed.info
    composers: tuple[Artist, ...] = ()
    writers: tuple[Artist, ...] = ()
    lyricists: tuple[Artist, ...] = ()
    music = _nearest(segment, _credits_music)
    words = _nearest(segment, _credits_words)
    if music is not None and music is not work:
        composers = music.composers
        # Writers credit the words too, so the nearest work crediting the
        # words is theirs, unless one nearer credits them to someone else.
        if words is music:
            writers = music.writers
        else:
            composers += music.writers
    if words is not None and words is not work and _sung(segment):
        # Its writers too, unless it credits the music, as they were taken
        # as writers then
        lyricists = words.lyricists + (() if words is music else words.writers)
    return _Credits(composers, writers, lyricists)


def _credits_music(work: WorkInfo) -> bool:
    """Whether a work credits its music, to composers or to writers (for words and music)."""
    return bool(work.composers or work.writers)


def _credits_words(work: WorkInfo) -> bool:
    """Whether a work credits its words, to librettists, lyricists or writers."""
    return bool(work.lyricists or work.writers)


def _sung(segment: Segment) -> bool:
    """Whether a performance has words: a language not NO_WORDS_LANGUAGE, and not instrumental."""
    info = segment.performed.info
    languages = info.languages if info else ()
    has_words = any(language != NO_WORDS_LANGUAGE for language in languages)
    return has_words and INSTRUMENTAL_ATTRIBUTE not in segment.attributes


def _nearest(segment: Segment, credits: Callable[[WorkInfo], bool]) -> WorkInfo | None:
    """The nearest work of the path that ``credits`` its music or words, if any.

    The performed work itself first, then its ancestors, of those looked up.
    """
    looked_up = (node.info for node in reversed(segment.path) if node.info)
    return next((work for work in looked_up if credits(work)), None)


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
    tagged = [artist for performance in performed for artist in performance.work.writers]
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
        for artist in performance.work.lyricists
    ]
    inherited = inherited_lyricists(segments)
    _add_artists_by_name(metadata, "lyricist", "~lyricistsort", inherited, tagged)


def apply_tags(
    metadata: MetadataLike,
    segments: Sequence[Segment],
    recording_title: str | None = None,
    *,
    performed: Sequence[Performance],
    convert: Callable[[str], str] | None = None,
) -> None:
    """Write the work, movement and work_hierarchy tags, and inherited credits.

    Tags that do not apply are deleted so stale values are removed from files.
    The work_hierarchy tag only describes the works MusicBrainz links, so a
    work and movement read from titles instead (see title_tags) only go in
    the standard tags, and the work has no ID for the _workid variable.
    Composers, writers and lyricists are added as apply_composer_tags,
    apply_writer_tags and apply_lyricist_tags describe, ``performed`` being
    the recording's performances that ``segments`` were resolved from.
    Movements read from titles are given in the order of their numbers
    there too (see _in_title_order).

    ``convert``, if given, converts the text of the work, movement and
    work_hierarchy tags, for Picard's "Convert Unicode punctuation
    characters to ASCII": Picard converts its own tags before the plugin
    writes these, so the section of "Piano Sonata in B minor, S. 178" a
    title names would otherwise keep its dash, as "II. Grandioso –
    Recitativo". The work_hierarchy tag's titles are converted too, so they
    still match the work and movement tags, and its JSON stays valid where a
    quote becomes '"'. Artists come named with their punctuation converted
    (see ArtistNamer), so an inherited one is still added once by name.
    """
    segments = _in_title_order(with_excerpts(segments, recording_title))
    tags = title_tags(segments, recording_title) or (standard_tags(segments) if segments else None)
    if tags is not None and convert is not None:
        movement = tags.movement and convert(tags.movement)
        tags = replace(tags, work=tuple(map(convert, tags.work)), movement=movement)
    _write_standard_tags(metadata, tags)
    if segments:
        metadata[JSON_TAG] = to_json(segments, convert)
    else:
        metadata.delete(JSON_TAG)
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
    title: str,
    parent_title: str | None,
    position: int | None,
    above: Sequence[str] = (),
    keys: Sequence[str] = (),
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
    ``above`` has the titles of the levels above the parent, from the top
    down, which decide where the name starts when the parent's title lists
    its parts, and ``keys`` the parent's keys, which the part's title can
    add to the parent's (see _own_start). A level above the part that its
    title names again in other words, as "Act 2." names "Akt II", is left
    out too (see _without_levels).
    """
    if parent_title is None:
        return title, None, None
    _, name, number, numeral = _own_name(title, (*above, parent_title), keys, position)
    return name or title, number, numeral


def _own_name(
    title: str, above: Sequence[str], keys: Sequence[str], position: int | None
) -> tuple[int, str, int | None, str | None]:
    """Where a part's own name starts in its title, the name, and the number taken from it.

    ``above`` and ``keys`` are as for _own_start. The name can be empty, as
    for a title that is only its parent's; display_name then keeps the
    whole title, and _is_own_title finds it isn't the part's own.
    """
    start = _own_start(title, above, keys)
    name, number, numeral = _without_numeral(title[start:], position)
    return start, _without_levels(name, above), number, numeral


def _without_levels(name: str, above: Sequence[str]) -> str:
    """A part's name without a level above it that the part's title names again in other words.

    ``above`` has the titles of the levels above the part, from the
    top-level work down to its parent. The parts of a scene of Die Walküre
    name its act in English after the opera's shortened title: "Die
    Walküre: Act 2. “Der alte Sturm, die alte Müh! … So ist es denn aus”
    (Wotan, Fricka)" is a part of "Die Walküre, WWV 86B: Akt II, Scene I
    "Nun zäume dein Roß, reisige Maid"". Only "Die Walküre" is found of
    its parent's title, so the name starts "Act 2.", and the movement
    would name the act twice. A level below the top-level work that is
    named by a word and its number, as "Akt II" is, is that level again
    when the name starts with a word and the same number, before a
    separator (see _without_level). The part's own number is taken off
    first (see display_name), so "Requiem v B-moll, op. 89, B. 165: I.
    oddíl: I. Introitus: Requiem aeternam", part I of "Requiem v B-moll,
    op. 89, B. 165: I. oddíl", keeps "Introitus", though "I. Introitus"
    has the shape and the number of "I. oddíl".
    """
    for index in range(1, len(above)):
        level = above[index][_own_start(above[index], above[:index]) :]
        without = _without_level(name, level)
        if without != name:
            return without
    return name


def _own_start(title: str, above: Sequence[str], keys: Sequence[str] = ()) -> int:
    """Where a part's own name starts in its title, given the titles of the levels above it.

    ``above`` runs from the top-level work down to the part's parent, and
    ``keys`` are the parent's keys. The name starts after the parent's
    title (see _parent_prefix), which can have the parent's key added (see
    _parent_end), unless the
    parent's title lists its own parts, as the numbers of the
    Matthäus-Passion do: "Matthäus-Passion, BWV 244: Teil I, IVa. "Da
    versammelten sich die Hohenpriester" (Evangelista) - IVb. Cori "Ja nicht
    auf das Fest" - …". A part's title then quotes its parent's past where
    the parent's own name starts, so it's read against its grandparent's
    title too. The name starts after the grandparent's title when the
    parent's reaches no further: "… Teil I, IVa. "Da versammelten sich die
    Hohenpriester" (Evangelista)" is the start of its parent's title, and
    is named "IVa. …" after "Matthäus-Passion, BWV 244: Teil I". And it
    does when what follows the grandparent's title isn't where the parent's
    own name starts, so the parent's title reached into the part's own
    words: "… Teil II, XXXVIb. "Er ist des Todes schuldig" (Chori)" is
    named "XXXVIb. …", as its parent's own name starts with "XXXVIa".
    Otherwise the name starts after the parent's title: "Die Zauberflöte:
    Akt I. No. 1 Introduktion", under "Die Zauberflöte, K. 620: Akt I",
    goes on after "Die Zauberflöte" with "Akt", as its parent's own name
    does, and is named "No. 1 Introduktion".
    """
    if not above:
        return 0
    end = _parent_end(title, above[-1], keys)
    if len(above) < 2:
        return end
    grandparent_end = _parent_prefix_end(title, above[-2])
    if not grandparent_end:
        return end
    if grandparent_end >= end:
        return grandparent_end
    parent = above[-1]
    parents_own = parent[_own_start(parent, above[:-1]) :]
    if _folded_words(title[grandparent_end:])[:1] != _folded_words(parents_own)[:1]:
        return grandparent_end
    return end


def _parent_end(title: str, parent: str, keys: Sequence[str]) -> int:
    """Where the parent's title ends in a part's, which can add the parent's key to it.

    Mahler's symphonies are titled without their keys, and their movements
    with them: "Symphony no. 5 in C-sharp minor: IV. Adagietto. Sehr
    langsam" is a part of "Symphony no. 5", whose key is C-sharp minor. When
    the parent's title isn't found at the start of the part's (see
    _parent_prefix), it's looked for again without "in" and one of the
    parent's keys, as MusicBrainz gives them, never a word that only looks
    like a key, and that has to be inside the parent's title as the part's
    quotes it.
    """
    end = _parent_prefix_end(title, parent)
    if end:
        return end
    for key in keys:
        match = re.search(rf"\s+in\s+{re.escape(key)}(?!\w)", title, re.IGNORECASE)
        if match is None:
            continue
        end = _parent_prefix_end(title[: match.start()] + title[match.end() :], parent)
        if end > match.start():
            return end + match.end() - match.start()
    return 0


def _without_numeral(name: str, position: int | None) -> tuple[str, int | None, str | None]:
    """A part's name without a leading number matching ``position``, and the number taken."""
    match = _NUMERAL_RE.match(name)
    if match:
        value = _numeral_value(match.group("num"))
        if value is not None and (position is None or value == position):
            return name[match.end() :].strip(), value, match.group("num")
    return name.strip(), None, None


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
    # A performed work looked up as well gives only its aliases and keys,
    # which the release's works lack: its composers stay named as Picard
    # named them
    looked_up = works.get(work.id)
    if looked_up is not None:
        work = replace(
            work,
            aliases=looked_up.aliases if work.aliases is None else work.aliases,
            keys=looked_up.keys if work.keys is None else work.keys,
        )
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
        # The relationship to the level above was recorded on this level.
        position = parent_link.position if parent_link else None
        name, number, numeral = display_name(
            level.title,
            parent.title if parent else None,
            position,
            tuple(node.title for node in nodes[:-1]),
            _keys(parent) if parent else (),
        )
        node = Node(
            id=level.id,
            title=level.title,
            name=name,
            type=level.type,
            position=position,
            part_attributes=parent_link.attributes if parent_link else (),
            number=position if position is not None else number,
            numeral=numeral,
            info=level if isinstance(level, WorkInfo) else None,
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
    the parent's, is read as "<Work>: <Part>" or "<Work> - <Part>" (see
    _without_work), with the parent's aliases, which it has from the lookup
    that found its own parent. A track of several works, such as the end of
    the Ouverture and the Bourrée after it, is titled for all of them, so
    its title names no part of any one.

    A title can name the parent again in its own words, when the parent is
    a level of a work named by its number: "Die Zauberflöte, K. 620: Act
    II. "Du also bist mein Bräutigam?"", of a number of "Die Zauberflöte,
    K. 620: Akt II", names the part '"Du also bist mein Bräutigam?"' (see
    _without_level).

    A title that is the part's own, read as the part's title is for its name
    (see _own_start), names no excerpt: a recording of "Matthäus-Passion,
    BWV 244: Teil II, LVIIIa. "Und da sie an die Stätte kamen"
    (Evangelista)" titled as the part is the part, though its title read
    against its parent's alone keeps "Teil II, ".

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
    elif _is_own_title(recording_title, segment):
        excerpt = None
    else:
        performed = segment.performed
        parent = segment.path[-2]
        excerpt = _excerpt(
            recording_title,
            parent.title,
            performed.position,
            performed.name,
            _aliases(parent),
            parent.name if len(segment.path) > 2 else None,
        )
    return [replace(segment, excerpt=excerpt) if excerpt else segment]


def _is_own_title(title: str, segment: Segment) -> bool:
    """Whether a recording's title is its performed part's own, read as the part's title is.

    That is, its name after the titles of the levels above it (see
    _own_start), when they're found at its start, without a number that's
    its position, or a level above it named again (see _without_levels).
    """
    title = _without_continuation(title.strip())
    above = segment.path[:-1]
    titles = [node.title for node in above]
    start, own, _, _ = _own_name(title, titles, _keys(above[-1]), segment.performed.position)
    return bool(start) and own == segment.performed.name


def _excerpt(
    title: str,
    parent: str,
    position: int | None,
    name: str,
    aliases: Sequence[str] = (),
    level: str | None = None,
) -> str | None:
    """The name a recording's title gives part of a part, or None if it's the part's own name.

    The part is given by its parent's title, its position in the parent and
    its name, as display_name gives it, and the parent's ``aliases`` if it
    was looked up (see _without_work). ``level`` is the parent's own name
    when the parent is a level of a work above it, as "Akt II" is of
    "Die Zauberflöte, K. 620" (see _without_level). None too if the title
    names only the parent, or another work after a "/" or ";".
    """
    excerpt, whole = _part_after_work(title, parent, aliases)
    if not excerpt:
        return None
    excerpt, _, _ = _without_numeral(excerpt, position)
    if level is not None:
        excerpt = _without_level(excerpt, level)
    return excerpt if _names_a_part(excerpt, name, parent, whole) else None


def _level_number(name: str) -> int | None:
    """The number of a level named by a word and a number alone: 2 for "Akt II".

    None for a number in a set or a catalogue number, as "No. 2" and "K.
    620" are.
    """
    match = _NUMBERED_LEVEL_RE.fullmatch(name.strip())
    if match is None:
        return None
    word = match.group("word") or match.group("word_after")
    if _fold(word) in _WORK_NUMBER_WORDS:
        return None
    return _numeral_value(match.group("num") or match.group("num_first"))


def _without_level(excerpt: str, level: str) -> str:
    """What a title names after the parent level, when it names that first in its own words.

    The parent is a level named by a word and its number, as each act of
    Die Zauberflöte is ("Akt II"), and the title names it again its own
    way, by a word and the same number, either way round, before a
    separator: "Act II. "Du also bist mein Bräutigam?"", "Act 2 - "Du also
    bist mein Bräutigam"" and "II. Akt, 27. Auftritt (Pamina, Die drei
    Knaben)" are each what follows "Die Zauberflöte" in a title of part of
    a number of "Die Zauberflöte, K. 620: Akt II". Those words don't
    follow the parent's title, so they're left when it's taken off (see
    _part_after_work). The part's number is taken off only straight after
    that, before the level (see _excerpt): "27. Auftritt" numbers the
    scene, though the number is the act's 27th part too.
    """
    number = _level_number(level)
    match = _NUMBERED_LEVEL_RE.match(excerpt)
    if number is None or match is None or _level_number(match.group()) != number:
        return excerpt
    rest = excerpt[match.end() :].lstrip()
    if not rest or rest[0] not in _SEPARATORS:
        return excerpt
    return _LEADING_SEPARATORS_RE.sub("", rest)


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
    ("Boléro, M. 81", "Boléro - M. 81"): what follows the work's title then
    has no word of its own but those of catalogue numbers. After a comma,
    such a number is the work's before a section too (see
    _without_catalogue_numbers): "Till Eulenspiegels lustige Streiche, op.
    28: Epilog" names the "Epilog". At the end, but for brackets, it's the
    work's too, with any words before it: "An der schönen, blauen Donau,
    Walzer, Op. 314 [Excerpt]" names none.
    After the whole of the work's title, any other word names a section,
    though the title has it too: "Introduction and Allegro: Allegro" names
    the Allegro.

    A title that doesn't start with the work's is read from where it
    quotes it, or as "<Work>: <Section>" (see _without_work), but not when
    it's the work that follows the separator, by its title or one of its
    aliases: "Liszt: Piano Sonata in B minor", "Fantasia 2000: The
    Sorcerer's Apprentice (excerpt)". The work can be followed by a section
    there too ("Liszt: Sonata for Piano in B minor, S. 178: Andante
    sostenuto").

    Wherever the work's title is, what follows it after a "/" or ";" is
    another work: "Michelle" in "Yesterday / Michelle", or "Hey Jude" in
    "Medley: Yesterday / Hey Jude", is no section of "Yesterday". What's
    only in brackets after the separator names one, as in "Piano Sonata in B
    minor, S. 178: [Recapitulation]", though "Yesterday: (live)" then names
    the version "(live)".
    """
    name, whole = _part_after_work(title, work.title, _aliases(work))
    return name if _names_a_part(name, work.name, work.title, whole) else None


def _aliases(node: Node) -> tuple[str, ...]:
    """A work's other names on MusicBrainz, if they're known (see WorkInfo.aliases)."""
    return (node.info.aliases if node.info else None) or ()


def _keys(node: Node) -> tuple[str, ...]:
    """A work's keys, if they're known (see WorkInfo.keys)."""
    return (node.info.keys if node.info else None) or ()


def _names_a_part(name: str, own_name: str, work_title: str, whole: bool) -> bool:
    """Whether what a title has after a work's title (see _part_after_work) names a part of it.

    It doesn't when it's empty, the name the part already has, or has no
    word but those of the work's title and catalogue numbers (see
    _names_only). The work's title's words do name a part after the whole
    of it (``whole``), but a catalogue number alone never does, whatever
    separates it from the title: "M. 81" in "Boléro - M. 81". What's only
    in brackets names one, as it follows a separator: "[Recapitulation]" in
    "Piano Sonata in B minor, S. 178: [Recapitulation]".

    Nor does a word alone that says the track is an excerpt, in brackets or
    not: "extrait" in "Boléro - extrait", or "Excerpt" in "On the
    Beautiful, Blue Danube: Excerpt". It's the one word list the rules
    read, as other words after the work's title can't be told from a
    section by their shape: "Bolero - Conclusion" names a section,
    "Yesterday - Remastered 2009" the version. Only the word alone: with
    others, it can be part of a section's name.
    """
    words = _folded_words(name)
    if len(words) == 1 and words[0] in _EXCERPT_WORDS:
        return False
    return bool(name and name != own_name and not _names_only(name, "" if whole else work_title))


def _part_after_work(title: str, work_title: str, aliases: Sequence[str]) -> tuple[str, bool]:
    """What a recording's title names after a work's title, and whether it quoted the whole title.

    Strips any trailing continuation dash and, when a comma ends the work's
    title, any leading catalogue numbers the work's title lacks (see
    _without_catalogue_numbers). Returns ("", False) if the title is the
    work's own, can't be read as naming a part of it (see _without_work,
    which reads ``aliases`` too), or introduces another work with a "/" or
    ";".
    """
    title = _without_continuation(title.strip())
    if _fold(title) == _fold(work_title):
        return "", False
    end, whole = _parent_prefix(title, work_title)
    if not end:
        title = _without_work(title, work_title, aliases)
        if not title:
            return "", False
        end, whole = _parent_prefix(title, work_title)
    if end and title[:end].rstrip().endswith(_LIST_SEPARATORS):
        return "", False
    rest = title[end:].strip()
    if end and title[:end].rstrip().endswith(","):
        rest = _without_catalogue_numbers(rest)
    return rest, whole


def _without_catalogue_numbers(name: str) -> str:
    """What follows a work's title after a comma, without the catalogue numbers it starts with.

    The numbers are the work's, in a title that has them where
    MusicBrainz's doesn't, and the section comes after them: "op. 28, TrV
    171: I. Es war einmal ein Schalksnarr", after "Till Eulenspiegels
    lustige Streiche", is "I. Es war einmal ein Schalksnarr". A bracketed
    note like a year between the numbers and ": " is skipped too: "op. 28
    (1895): Epilog" is "Epilog". The section's own number stays, though the
    numbers have it too: "op. 2 no. 1: 1. Allegro" is "1. Allegro" (see
    _is_catalogue_numbers).

    Nothing is left of "M. 81 (excerpt)", after "Boléro": what's in
    brackets after the numbers names no section, as it doesn't after the
    title. Nor of "M. 81 (live) - 2009 Remaster" or "M. 81 (live) – 2009
    Remaster", with a dash after a bracket, nor of "M. 81 / La Valse": what
    follows a "/" or ";" is another work, after the numbers as after the
    title. Nor of "Walzer, Op. 314 [Excerpt]", after "An der schönen,
    blauen Donau": numbers at the end, but for brackets, are the work's
    too, and close its title, so the words before them are part of it.
    Unless the text starts with the work's numbers: its title ends there,
    and numbers at the end are the section's. "op. 28: Epilog, m. 600–657"
    is "Epilog, m. 600–657", its bars, though "m." is also Marnat's
    catalogue of Ravel.
    """
    rest = name
    numbered = False
    for match in _WORD_RE.finditer(name):
        if not _is_catalogue_numbers(name[: match.end()]):
            continue
        numbered = True
        after = name[match.end() :]
        following = _BEFORE_SEPARATOR_RE.sub("", after)
        if following.startswith(_LIST_SEPARATORS):
            # Unless the numbers go on after it, as in "op. 2/3", which a
            # longer prefix then reads
            rest = ""
        elif following[:1] and following[0] in _SEPARATORS:
            rest = _LEADING_SEPARATORS_RE.sub("", following)
        elif after.lstrip().startswith(tuple(_OPENING_BRACKETS)):
            after_brackets = _after_brackets(after)
            if after_brackets.startswith(": "):
                rest = after_brackets[len(": ") :].strip()
            elif not _WORD_RE.search(after_brackets) or after_brackets.startswith((
                "- ",
                "– ",
                "— ",
                *_LIST_SEPARATORS,
            )):
                rest = ""
        elif not _WORD_RE.search(after):
            rest = ""
    if not numbered and _ends_with_catalogue_numbers(name):
        return ""
    return rest


def _ends_with_catalogue_numbers(text: str) -> bool:
    """Whether a text ends with catalogue numbers after a comma, but for what's in brackets.

    As "Walzer, Op. 314 [Excerpt]" does.
    """
    head, comma, tail = _outside_brackets(text).rpartition(",")
    return bool(comma and _WORD_RE.search(head)) and _is_catalogue_numbers(tail)


def _after_brackets(text: str) -> str:
    """A text without any bracketed groups it starts with, or "" if one isn't closed."""
    while text.lstrip().startswith(tuple(_OPENING_BRACKETS)):
        end = next(
            (
                i
                for i, (char, depth) in enumerate(_bracket_depths(text))
                if char in _CLOSING_BRACKETS and not depth
            ),
            None,
        )
        if end is None:
            return ""
        text = text[end + 1 :]
    return text.lstrip()


def _names_only(name: str, work_title: str) -> bool:
    """Whether a name has no word but those of a work's title and of catalogue numbers.

    "op. 105" and "Dur" are in "Sinfonie Nr. 7 C-Dur, op. 105"; "M. 81" is
    a catalogue number, however it's written: "M81" or "M 81", and "op.
    2/3" as well as "op. 2 no. 3", "op. 2 Nr. 3" or "op. 2 n° 3": the words
    of catalogue numbers are those _catalogue_number_words reads as them.
    """
    theirs = set(_folded_words(work_title))
    words = _name_words(name)
    numbers = _catalogue_number_indexes(words)
    return all(
        word in theirs
        for i, name_word in enumerate(words)
        if i not in numbers
        for word in _folded_words(name_word)
    )


def _without_work(title: str, work_title: str, aliases: Sequence[str]) -> str:
    """A title read as "<Work>: <Part>" or "<Work> - <Part>", without the work.

    For a title that doesn't start with the work's title as MusicBrainz
    has it. What's before the separator is taken for the work, titled
    another way ("Klaviersonate h-Moll - Andante sostenuto"), or for the
    composer, when the work's title comes straight after it ("Liszt: Sonata
    for Piano in B minor, S. 178: Andante sostenuto"): then it's still
    there for the caller to remove. The work's other names on MusicBrainz,
    ``aliases``, which a work performed whole and the parent of a part
    performed have once they're looked up, say more of what is the work:
    in "Fantasia 2000: The Sorcerer's Apprentice (excerpt)", "L'Apprenti
    sorcier" follows the separator by its English name, rather than a
    section of it.

    A title that quotes the work's after words of its own in another order
    (see _quoting) needs no separator to be found: "Piano Sonata in B minor
    S 178, Andante sostenuto - Quasi Adagio" is returned from "Sonata" on,
    so the comma ends the work's title there, not the dash, which joins two
    tempos of the section.

    Only a separator outside brackets counts: "Yesterday (live, 1965-08-15:
    Shea Stadium)" names no part. And nothing is left, as the title can't
    be read this way, when:

    - a dash follows a bracket. It then adds to what the bracket says of
      the track, its performer or its version, as in "Music for the Royal
      Fireworks (excerpt) - Handel" or "Yesterday (Live) - 2009 Remaster". A
      colon still introduces a part there: "Klaviersonate (Liszt): Andante
      sostenuto".
    - a number comes before the first dash (see _has_part_number). The
      section may start at the number, the dash joining two of its tempos,
      as in "Sonate en Si Mineur 1. Lento Assai - Allegro energico", or
      follow the dash, as in "Sonate h-Moll, Konzert am 15. Mai - Andante",
      where the number is a date's, and the title doesn't say which.
    - a ";" or spaced "/" comes before the separator. What follows it may
      be the start of the section, the dash joining two of its tempos, as
      in "Symphony No. 7 in C major Op. 105; Vivacissimo - Adagio -", or
      another work, as in "Yesterday / Michelle - Live" or "Yesterday /
      Michelle: Live" for "Michelle".
    - what follows the separator is the work's title, whatever it has in
      brackets (see _is_title): "Opening: Bohemian Rhapsody (stage intro)"
      or "Ten - Bolero (short version)". Or one of its aliases: "Fantasia
      2000: The Sorcerer's Apprentice (excerpt)", or "Dukas: The Sorcerer's
      Apprentice: Part 1", with another separator after it (see
      _starts_with_name). The work's own title there is read as "<Work>:
      <Part>" instead, but only the work's title is taken off the front of
      a section, and an alias would be left in it. But not the alias
      before the separator, if it's one: after it, as after the work's own
      title, its words name a section, as "Till's Pranks" in "Till
      Eulenspiegel's Merry Pranks: Till's Pranks".
    - what follows the separator is a list, with a ";" or spaced "/", and
      what's before it isn't the work's title or one of its aliases (see
      _is_name_of). The list is the works of a medley, as in "Viennese
      Waltz Medley: Blue Danube / Vienna Blood / …", for "An der schönen
      blauen Donau, op. 314". After the work, it's the tempos of a section:
      "Symphony no. 7 in C, op. 105: II. Vivacissimo; Adagio" names
      "II. Vivacissimo; Adagio" of Sibelius's "Sinfonia nro 7 C-duuri, op.
      105", which has the alias "Symphony no. 7 in C major, op. 105".
    - what follows the separator is only in brackets (see _only_brackets),
      as in "Beatles - (live)" or "Beatles - (Yesterday: Live at Shea
      Stadium)". With nothing but the separator to say where the work's
      title ends, it says something of the track, not which part it is.
      After the work's own title it does name a part (see _names_a_part).
    - the work's title or an alias only comes further on (see
      _has_further_on): what follows the separator isn't all part of the
      work, as in "2001: The Beautiful Blue Danube Waltz (excerpt)", with
      the alias "Blue Danube Waltz".
    - what follows the separator ends in brackets that say the track is an
      excerpt (see _ends_as_excerpt). It's the work that's excerpted, by a
      name the plugin may not know: a lookup that failed leaves the work
      without aliases, and "Fantasia 2000: The Sorcerer's Apprentice
      (excerpt)" would name the section "The Sorcerer's Apprentice
      (excerpt)".
    """
    quoting = _quoting(title, work_title)
    if quoting:
        return quoting
    i = _find_outside_brackets(title, ": ")
    if i != -1:
        before, rest = title[:i], title[i + len(": ") :].strip()
    else:
        i = _find_outside_brackets(title, " - ")
        if i == -1:
            return ""
        before, rest = title[:i], title[i + len(" - ") :].strip()
        if before.rstrip().endswith(tuple(_CLOSING_BRACKETS)) or _has_part_number(before):
            return ""
    if _LIST_SEPARATOR_RE.search(_outside_brackets(before)):
        return ""
    if _quoting(rest, work_title) or _starts_with_title_before_bracket(rest, work_title):
        return _without_work(rest, work_title, aliases)
    # The aliases that what's before the separator is, shortened or not
    named_before = [alias for alias in aliases if _is_name_of(before, alias)]
    if (
        not named_before
        and not _is_name_of(before, work_title)
        and _LIST_SEPARATOR_RE.search(_outside_brackets(rest))
    ):
        return ""
    names = [work_title, *(alias for alias in aliases if alias not in named_before)]
    named = (
        _only_brackets(rest)
        or _ends_as_excerpt(rest)
        or any(
            _is_title(rest, name) or _starts_with_name(rest, name) or _has_further_on(rest, name)
            for name in names
        )
    )
    return "" if named else rest


def _ends_as_excerpt(text: str) -> bool:
    """Whether a text ends in brackets with only a word that says it's an excerpt.

    As "Waltz: On the Beautiful Blue Danube (excerpt)" or "An der schönen,
    blauen Donau, Walzer, Op. 314 [Excerpt]" do (see _EXCERPT_WORDS).
    """
    match = _EXCERPT_BRACKET_RE.search(text)
    return match is not None and _fold(match.group(1)) in _EXCERPT_WORDS


def _find_outside_brackets(text: str, separator: str) -> int:
    """Where a separator first comes in a text outside brackets, or -1."""
    i = text.find(separator)
    while i != -1 and _bracket_depth(text[:i]):
        i = text.find(separator, i + 1)
    return i


def _starts_with_title_before_bracket(text: str, work_title: str) -> bool:
    """Whether a text starts with a work's title before a bracket.

    As in "Yesterday (Live) - 2009 Remaster" or "Sonata for Piano in B
    minor (1853): Andante sostenuto", after a composer or prefix has been
    removed: the work's title is still there, and must be read on its own.
    """
    bracket = _OPENING_BRACKET_RE.search(text)
    return (
        bracket is not None
        and bracket.start() > 0
        and _is_title(text[: bracket.start()], work_title)
    )


def _has_part_number(text: str) -> bool:
    """Whether a text has a number like a part's after other words.

    The "1." of "Sonate en Si Mineur 1. Lento Assai", or the "I." of
    "Wohltemperiertes Klavier I. Präludium". Not a number of the work's,
    which follows "Nr." or a catalogue ("Sonate op. 1. Andante"), nor one in
    brackets.
    """
    for match in _NUMERAL_RE.finditer(text):
        before = text[: match.start()].split()
        if (
            before
            and _numeral_value(match.group("num")) is not None
            and _fold(before[-1].rstrip(".")) not in _WORK_NUMBER_WORDS
            and not _bracket_depth(text[: match.start()])
        ):
            return True
    return False


def _quoting(text: str, work_title: str) -> str:
    """A text from where it quotes a work's title, or "" if it doesn't at its start.

    It quotes it as a part's title quotes its parent's (see
    _parent_prefix), from its first word, or after words of the work's
    title in another order: "Piano Sonata in B minor: Andante sostenuto"
    quotes "Sonata for Piano in B minor, S. 178" from "Sonata" on. After
    any other word it doesn't: "Cello Suite no. 1 - Prelude" isn't taken
    to quote "Suite no. 1 in G major, BWV 1007". Nothing quotes a title
    without a word, such as "?", and nothing quotes one in brackets, where
    separators don't count: "(Yesterday: Live at Shea Stadium)" doesn't
    quote "Yesterday" to name a part "Live at Shea Stadium" (see
    _has_further_on).
    """
    title_words = _folded_words(work_title)
    if not title_words:
        return ""
    for match in _WORD_RE.finditer(text):
        word = _fold(match.group())
        if _bracket_depth(text[: match.start()]):
            break
        if word == title_words[0]:
            rest = text[match.start() :]
            return rest if _parent_prefix_end(rest, work_title) else ""
        if word not in title_words:
            break
    return ""


def _is_title(text: str, work_title: str) -> bool:
    """Whether a text, without what it has in brackets, is a work's title.

    It is when it includes the title's first word and has no word but the
    title's and those of catalogue numbers (see _names_only): "Bolero
    (short version)" is "Boléro", and "Piano Sonata in B minor (excerpt)"
    is "Sonata for Piano in B minor, S. 178". "Prélude (Teil 1)" isn't the
    movement "Suite no. 1 in G major, BWV 1007: I. Prélude", though it has
    only its words: it lacks the title's first word, and names a part of
    the movement.
    """
    outside = _outside_brackets(text)
    title_words = _folded_words(work_title)
    return (
        bool(title_words)
        and title_words[0] in _folded_words(outside)
        and _names_only(outside, work_title)
    )


def _is_name_of(text: str, name: str) -> bool:
    """Whether a text is a work's title or another name of it, shortened or not.

    As _is_title reads it, but a single word of a longer name isn't one,
    as "I. Prelude" isn't taken to quote "Prelude and Fugue in C major, BWV
    846" (see _has_further_on). In a medley's "Strauss: Wiener Blut /
    Kaiserwalzer / Rosen aus dem Süden", "Strauss" is the composer, not the
    alias "Strauss - Blue Danube Waltz" of "An der schönen blauen Donau,
    op. 314".
    """
    return _is_title(text, name) and (
        len(_folded_words(name)) == 1 or len(_folded_words(_outside_brackets(text))) >= 2
    )


def _outside_brackets(text: str) -> str:
    """A text without what it has in brackets: "Boléro " for "Boléro (short version)"."""
    return "".join(
        char for char, depth in _bracket_depths(text) if not depth and char not in _CLOSING_BRACKETS
    )


def _only_brackets(text: str) -> bool:
    """Whether a text has no word outside brackets, as "(live)" or "[Live at Shea Stadium]".

    What's in brackets says something of the track, as its version or where
    it was recorded, rather than which part of the work it is, straight
    after the work's title and its catalogue numbers, "Boléro, M. 81
    (excerpt)" (see _without_catalogue_numbers), and after a separator that
    only a guess takes for the end of the work's title, "Beatles - (live)"
    (see _without_work).
    """
    return not _WORD_RE.search(_outside_brackets(text))


def _starts_with_name(text: str, name: str) -> bool:
    """Whether a text starts with a work's name, whole or shortened, before a separator.

    As a part's title quotes its parent's (see _parent_prefix): "The
    Sorcerer's Apprentice - Excerpt" starts with the alias "The Sorcerer's
    Apprentice" of "L'Apprenti sorcier". A single word of a longer name
    doesn't count, as it doesn't further on (see _has_further_on): "Blue -
    Excerpt" doesn't start with "Blue Danube Waltz".
    """
    end, whole = _parent_prefix(text, name)
    return bool(end) and (whole or len(_WORD_RE.findall(text[:end])) >= 2)


def _has_further_on(text: str, work_title: str) -> bool:
    """Whether a text has a work's title after its first word.

    Either quoted before a separator, as a part's title quotes its parent's
    (see _parent_prefix): "Bach: Cello Suite no. 1 - Prelude - part 1"
    quotes "Suite no. 1 in G major, BWV 1007" from "Suite" on, after the
    composer and a word that isn't the work's (see _quoting). Or at the
    end, whatever it has in brackets (see _is_title), as one of the works a
    track is titled for: "Hey Jude" in "Medley: Yesterday / Hey Jude" or
    "Medley: Yesterday / Hey Jude (live)".

    Words inside brackets don't count: "Klavierkonzert Nr. 1: I. Allegro
    (Piano, Orchestra)" doesn't quote "Piano Concerto no. 1". And a single
    word of a longer title doesn't either, so "I. Prelude - part 1" isn't
    taken to quote "Prelude and Fugue in C major, BWV 846", nor "Act I.
    Prologue" to quote "I Pagliacci".
    """
    for i, match in enumerate(_WORD_RE.finditer(text)):
        if not i or _bracket_depth(text[: match.start()]):
            continue
        tail = text[match.start() :]
        if _starts_with_name(tail, work_title) or _is_name_of(tail, work_title):
            return True
    return False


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
        info = node.info
        if not any(index == len(path) - 1 for path in paths) or (info and info.part_total):
            return index, original
        arranges = info.arrangement_of if info else None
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
    return [number for number, _ in _catalogue_number_words(_name_words(name))]


def _is_catalogue_numbers(text: str) -> bool:
    """Whether a text has no word but those of catalogue numbers, each read once.

    "op. 28, TrV 171" or "op. 2 no. 1" is. "op. 2 no. 1: 1" isn't, though
    each of its words is one of the number's: the last "1" is no part of
    the number, but the number of a section after it.
    """
    words = _name_words(text)
    taken = _catalogue_number_indexes(words)
    return bool(taken) and all(
        i in taken or not _WORD_RE.search(word) for i, word in enumerate(words)
    )


def _catalogue_number_indexes(words: Sequence[str]) -> set[int]:
    """Which of a name's words (see _name_words) are those of catalogue numbers."""
    return {i for _, span in _catalogue_number_words(words) for i in span}


def _name_words(name: str) -> list[str]:
    """A name's words, as _catalogue_numbers reads them: "op.", "2" and "no." in "op. 2 no. 4"."""
    return [word for word in _NAME_SEPARATORS_RE.split(name) if word]


def _catalogue_number_words(words: Sequence[str]) -> list[tuple[str, range]]:
    """The catalogue numbers in a name's words (see _name_words), with the words each takes up.

    The numbers are given as _catalogue_numbers gives them.
    """

    def catalogue(word: str) -> str | None:
        word = word.removesuffix(".").lower()
        return word if word in _CATALOGUES else None

    def is_number(catalogue: str, number: str) -> bool:
        number = number.rstrip(".:")
        return bool(
            _CATALOGUE_NUM_RE.match(number)
            or (catalogue in _ROMAN_CATALOGUES and _ROMAN_CATALOGUE_NUM_RE.match(number))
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
            no, set_number = words[after], words[after + 1].rstrip(".:")
            if no.rstrip(".").lower() in _NUMBER_IN_SET and is_number("", set_number):
                result += f" no {set_number.lower()}"
                after += 2
        numbers.append((result, range(i, after)))
    return numbers


def _parent_prefix_end(child: str, parent: str) -> int:
    """Where the child's own title starts after a prefix from the parent's (see _parent_prefix)."""
    return _parent_prefix(child, parent)[0]


@lru_cache(maxsize=4096)
def _parent_prefix(child: str, parent: str) -> tuple[int, bool]:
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
    oddíl". And it's the parent's when the part's own number follows it:
    "Requiem: I. III. Sequentia" shortens the parent's title to its
    number. A separator in brackets doesn't count: "Piano Sonata (op. 1 -
    live)" under "Piano Sonata, op. 1" has no title of its own. Nor does a
    hyphen inside a word, which joins it: "Prélude à l'après-midi d'un
    faune (extrait)" has no title of its own from "midi" on, and nor does
    "Große Fuge B-dur, op. 133" from "dur" on, under "Große Fuge for String
    Quartet in B-flat major, op. 133".

    Returns where the child's own title starts, 0 when there is no prefix,
    and whether the prefix quotes the whole of the parent's title, every
    word of it, as "Introduction and Allegro: Allegro" does "Introduction
    and Allegro". Then what follows can only be the child's, though it
    repeats the parent's words. A prefix that reaches the parent's last
    word by skipping some doesn't: "Symphony No. 7, Op. 105 - C major"
    leaves out the "in C major" of "Symphony no. 7 in C major, op. 105", so
    its "C major" is still the work's.

    Cached, as each part's name is read against every level above it, for
    each of its siblings and again in each round of lookups.
    """
    parent_words = _folded_words(parent)
    if not parent_words:
        return 0, False
    end = 0
    whole = False
    skipped_any = False
    index = 0
    for count, match in enumerate(_WORD_RE.finditer(child)):
        word = _fold(match.group())
        if count == 0:
            if word != parent_words[0]:
                return 0, False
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
                if not quoted and not _starts_with_number(
                    _BEFORE_OWN_NUMBER_RE.sub("", child[match.end() :])
                ):
                    break
            skipped_any = skipped_any or skipped
            index += 1
        after = child[match.end() :]
        if after[:1] == "-" and after[1:2].isalnum():
            continue
        rest = _BEFORE_SEPARATOR_RE.sub("", after)
        separator = rest[:1]
        if not separator or separator not in _SEPARATORS:
            continue
        if _bracket_depth(child[: len(child) - len(rest)]):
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
        whole = index == len(parent_words) and not skipped_any
    return end, whole


def _bracket_depth(text: str) -> int:
    """How many brackets are still open at the end of a text: 1 in "Yesterday (live, 1965"."""
    depths = [depth for _, depth in _bracket_depths(text)]
    return depths[-1] if depths else 0


def _bracket_depths(text: str) -> Iterator[tuple[str, int]]:
    """Each character of a text, with how many brackets are open after it.

    A closing bracket without an opening one is ignored.
    """
    depth = 0
    for char in text:
        if char in _OPENING_BRACKETS:
            depth += 1
        elif char in _CLOSING_BRACKETS:
            depth = max(depth - 1, 0)
        yield char, depth


def _starts_with_number(title: str) -> bool:
    """Whether a title starts with a part number, as "V. Passepied I" or "I., II. Dies irae"."""
    match = _LEADING_NUMERAL_RE.match(title)
    return match is not None and _numeral_value(match.group("num")) is not None


@lru_cache(maxsize=4096)
def _folded_words(text: str) -> tuple[str, ...]:
    """A text's words as titles are compared (see _fold).

    Cached, as a work's title is read again for each word of a track's.
    """
    return tuple(_fold(word) for word in _WORD_RE.findall(text))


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
