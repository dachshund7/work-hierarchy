"""Download test fixtures from the MusicBrainz web service.

Fetches each release the way Picard 3 does with "Use track relationships"
enabled, plus every work the plugin would look up for it, and saves them
under tests/fixtures/, without the parts neither Picard nor the plugin needs.

    uv run scripts/fetch_fixtures.py
"""

import http.client
import importlib.util
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from collections.abc import Iterable
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Load the module from its file: it doesn't need Picard, unlike the plugin's
# __init__.py.
_spec = importlib.util.spec_from_file_location("hierarchy", ROOT / "hierarchy.py")
assert _spec and _spec.loader
hierarchy = importlib.util.module_from_spec(_spec)
sys.modules["hierarchy"] = hierarchy
_spec.loader.exec_module(hierarchy)
WorkInfo = hierarchy.WorkInfo
WorkLink = hierarchy.WorkLink
performances = hierarchy.performances
resolve = hierarchy.resolve

RELEASES = {
    # J.S. Bach, Keyboard Suites (2016): several tracks contain two movements.
    "bach_keyboard_suites": "9706c884-fede-44d6-879d-cf19cd75a92e",
    # Mozart, Die Zauberflöte (1989): opera -> act -> number.
    "zauberfloete": "571f466c-c2fc-4f82-bacc-16e68389e608",
    # Bach Nostalghia (2021): two of Busoni's 10 Choral Preludes, BV B 27,
    # each an arrangement of a whole chorale.
    "bach_nostalghia": "fcf1a95f-fe1a-4c6b-a228-a2d4d7f1c075",
    # A Liszt Recital: the Piano Sonata in B minor, S. 178, which has no parts
    # on MusicBrainz, in tracks that each perform part of it.
    "liszt_recital": "361e0fc4-8e7d-4976-869f-2df09dd105ca",
}

# Works fetched on their own, which no release here has the plugin look
# up: "50/50" (2011), a soundtrack that lists the songs the film uses, and
# three of those songs, credited to composers, to writers and to no one.
# Then Die Zauberflöte's first number, looked up for its act as the parent
# of a part of it, which a test builds.
WORKS = [
    "0833c785-e98e-4df4-896a-4c3a5532042c",  # 50/50
    "192334a0-9459-47b0-8108-04ebfa8379e3",  # Yellow Ledbetter
    "cd9694f3-ade2-3ad6-a6e3-34edeb338928",  # High and Dry
    "c990f0f6-6dc4-4172-bfaa-cbdfe4cdbce7",  # Bricks or Coconuts
    "a18ad05c-98c1-386a-a7ef-8ee99a126bf3",  # Die Zauberflöte: Akt I. No. 1 Introduktion
]

# Works whose recordings in several tracks are linked to them as partial,
# most with no parts on MusicBrainz. Each is fetched as the plugin looks it
# up, with its aliases, and its partial recordings are saved to
# tests/fixtures/titles/, with the works each performs, for
# tests/test_real_titles.py to read sections from their titles. Liszt's
# sonata is also the work of the tracks of A Liszt Recital. Till
# Eulenspiegel's titles add catalogue numbers its title lacks ("op. 28:
# Epilog"), and Introduction et allegro's title names its own sections. Most
# partial recordings of Boléro and Bohemian Rhapsody are excerpts and live
# versions, whose titles name no section ("Boléro (excerpt)", "Bohemian
# Rhapsody (reprise)"), and medleys, linked to each of their works, whose
# titles aren't read at all ("Queen Medley: Bohemian Rhapsody / Killer
# Queen / …"). Those of An der schönen
# blauen Donau, L'Apprenti sorcier and Le Sacre du printemps are often
# titled in another language than the work, or for the film or compilation
# they're from: "Der Zauberlehrling: Hilferufe", "Fantasia 2000: The
# Sorcerer's Apprentice (excerpt)". Le Sacre has two parts, but some
# recordings are linked to the whole work. Last, three numbers of Die
# Zauberflöte's finales, parts of its acts, whose sections are read as a
# part's are, after the act ("Akt I: „O ew’ge Nacht“"): the plugin
# doesn't look a part up, so only their recordings are saved, and the act
# and opera they need are looked up for them. Then two parts of numbers of
# the Matthäus-Passion, a level further down, whose titles start their
# number's, the only ones of its 48 with partial recordings: one is titled
# exactly as the part, and names no section.
TITLE_WORKS = [
    "df6d181d-989e-3aa7-a1e5-63cfd6b9f048",  # Sonata for Piano in B minor, S. 178
    "d9d35627-5442-4bff-8a29-b1b67a3ab021",  # Sibelius: Sinfonia nro 7 C-duuri, op. 105
    "a4c3bb91-929f-3daf-9b6b-171678700358",  # Till Eulenspiegels lustige Streiche
    "d1f7dfed-b50b-4e9d-8a2f-c0220669a697",  # Introduction et allegro pour harpe, flûte, …
    "487527b9-a525-33f4-b948-ea41b9a2672f",  # Boléro
    "41c94a08-a551-3c86-bb17-d9a52e3a618b",  # Bohemian Rhapsody
    "6763c20d-f2df-3347-8a0e-7abad42a5a56",  # An der schönen blauen Donau, op. 314
    "39c69a8c-9279-320e-b90e-c3ff4217c293",  # L’Apprenti sorcier
    "54dacada-b00c-34b6-bbbb-e89855c7219f",  # Le Sacre du printemps
    "b660bb4b-bce2-3f82-ae6e-6f1f75e7304c",  # Die Zauberflöte: Akt I. No. 8 Finale „Zum Ziele …”
    "c75b9ad8-afbe-367f-b8e5-9fc859427927",  # Die Zauberflöte: Akt I. „Zurück!” … „O ewige Nacht”
    "41ede35c-c4bd-3ca2-98bb-3931fe674747",  # Die Zauberflöte: Akt II. No. 21 Finale „Bald prangt”
    "125a2a0d-1569-3975-bb27-7069bb6f5039",  # Matthäus-Passion: Teil II, XLVa. "Auf das Fest …"
    "f7c2153d-5ad8-32dc-ab9e-aca3cea28708",  # Matthäus-Passion: Teil II, LVIIIa. "Und da sie an …"
]

# Works whose parts' names are tested: each is saved to tests/fixtures/part_names/
# with the levels above it and every level below it that has parts (see
# save_parts), from which the plugin names each part without its parent's
# title (see hierarchy._climb), for tests/test_part_names.py. Operas, by act
# and number, and in Die Walküre by scene; oratorios and Passions, whose
# numbers' titles list their own parts ("Teil I, IVa. … - IVb. Cori …"),
# or name a part the work doesn't have ("Teil I, I. Coro" in the
# Weihnachts-Oratorium); works in parts, numbered and lettered, such as the
# Requiems; Mahler's 2nd, 5th and 8th, whose movements add the key their
# symphony's title lacks; sets of sets, such as The Well-Tempered Clavier
# and Années de pèlerinage; and simpler ones.
PART_WORKS = [
    "e208c5f5-5d37-3dfc-ac0b-999f207c9e46",  # Die Zauberflöte, K. 620
    "765c54af-eff4-40ce-8f86-d8aa1c8138d4",  # La bohème
    "e0cc93c7-3ebb-41f7-8586-5c0188cccca8",  # Symphony no. 8 “Symphony of a Thousand”
    "13a54c2c-4075-47a4-aba8-ed399e1c2578",  # Requiem v B-moll, op. 89, B. 165
    "5ba9868e-f053-4520-8957-6a9fedb2455a",  # Requiem in D minor, K. 626
    "426b7e1c-68e7-42cf-9cae-4ba34feddf67",  # Messiah, HWV 56
    "45afb3b2-18ac-4187-bc72-beb1b1c194ba",  # Matthäus-Passion, BWV 244
    "bd511c33-29d3-332d-b2b7-7753d3cf42af",  # The Well-Tempered Clavier
    "1d51e560-2a59-4e97-8943-13052b6adc03",  # Goldberg-Variationen, BWV 988
    "29954628-3a98-41f9-87a1-14dc00bcfbe6",  # Années de pèlerinage
    "54dacada-b00c-34b6-bbbb-e89855c7219f",  # Le Sacre du printemps
    "273fea50-59bf-4711-81c8-035502b40c24",  # Symphony no. 4 in B-flat major, op. 60
    "13c7fae5-83ee-4a34-be2f-efbf7a0e6639",  # Ouvertüre nach französischer Art h-Moll, BWV 831
    "049c7f6c-f16f-4f4f-ba8a-e626aebb6971",  # 10 Choral Preludes, BV B 27
    "ad8df966-dba7-43d0-8d0e-91e69df5b5ef",  # Symphony no. 2 “Resurrection”
    "adcdc472-8b19-4e6f-aa4e-be8c6aea5f8a",  # Symphony no. 5
    "a87e8996-da9e-49a8-80f2-c5d8342b67e6",  # Die Walküre, WWV 86B
    "2fc5f337-e5f6-41d0-9c91-95d42908f2ba",  # Weihnachts-Oratorium, BWV 248
    "b16e5420-5d26-4760-9491-0fdb5ca2bcf2",  # Johannes-Passion, BWV 245
]

# The inc parameters Picard 3.0 uses for a release lookup with track
# relationships enabled (see Album.load in picard/album.py).
RELEASE_INC = [
    "aliases", "annotation", "artist-credits", "artists", "collections", "discids", "isrcs",
    "labels", "media", "recordings", "release-groups", "artist-rels", "label-rels",
    "recording-rels", "release-group-level-rels", "release-rels", "series-rels", "url-rels",
    "work-rels",
    "recording-level-rels", "work-level-rels",
]  # fmt: skip

# The plugin's, from its manifest: ty checks this script as Python 3.10,
# which has no tomllib.
_version = re.search(
    r'^version = "([^"]+)"$', (ROOT / "MANIFEST.toml").read_text(encoding="utf-8"), re.MULTILINE
)
assert _version
VERSION = _version.group(1)
USER_AGENT = (
    f"picard-work-hierarchy-fixtures/{VERSION} ( https://github.com/dachshund7/work-hierarchy )"
)
FIXTURES = ROOT / "tests" / "fixtures"
WORKS_DIR = FIXTURES / "works"
TITLES_DIR = FIXTURES / "titles"
PARTS_DIR = FIXTURES / "part_names"

_last_request = 0.0


def get(path: str, inc: list[str], **query: str | int) -> dict:
    global _last_request
    params = {"fmt": "json", "inc": "+".join(inc), **query}
    url = f"https://musicbrainz.org/ws/2/{path}?{urllib.parse.urlencode(params, safe='+')}"
    for attempt in range(5):
        time.sleep(max(0.0, _last_request + 1.1 - time.monotonic()))
        _last_request = time.monotonic()
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(request) as response:
                return json.load(response)
        except (OSError, http.client.HTTPException) as error:
            # When MusicBrainz is busy it answers 503, or drops the
            # connection: a URLError or a ConnectionError, which like an
            # HTTPError are an OSError, or, partway through the answer, an
            # IncompleteRead, which is an HTTPException.
            refused = isinstance(error, urllib.error.HTTPError) and error.code != 503
            if refused or attempt == 4:
                raise
            time.sleep(2 * (attempt + 1))
    raise AssertionError("unreachable")


# Optional keys that Picard checks for before reading, and which the plugin
# does not use. Dropping them keeps the fixtures small.
OPTIONAL_KEYS = {
    "aliases", "annotation", "collections", "discs", "genres", "isrcs", "label-info", "tags",
}  # fmt: skip


#: The credits of works the plugin reads: for the music, the words, both
#: together ("writer"), and the arrangement.
CREDITS = set(hierarchy._CREDIT_TAGS)


def trim(node):
    """Drop optional keys and every relationship but to works and the credits of works."""
    if isinstance(node, list):
        return [trim(item) for item in node]
    if not isinstance(node, dict):
        return node
    trimmed = {key: trim(value) for key, value in node.items() if key not in OPTIONAL_KEYS}
    if "relations" in trimmed:
        trimmed["relations"] = [
            rel
            for rel in trimmed["relations"]
            if rel.get("target-type") == "work" or rel.get("type") in CREDITS
        ]
    return trimmed


def save(path: Path, document: dict) -> None:
    path.write_text(
        json.dumps(document, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8"
    )


def save_lines(path: Path, items: Iterable[dict]) -> None:
    """Save a list one item a line, so that a fetch's diff shows each item that changed."""
    lines = ",\n".join(json.dumps(item, ensure_ascii=False) for item in items)
    path.write_text(f"[\n{lines}\n]\n", encoding="utf-8")


def file_name(work_id: str) -> str:
    """The name of a work's fixture, once its ID is known to be one.

    The ID comes from MusicBrainz's answers, as the target of a
    relationship, so it's checked before it names a file. It must be as
    MusicBrainz writes IDs, which is how the tests ask for them.
    """
    try:
        valid = str(uuid.UUID(work_id)) == work_id
    except ValueError:
        valid = False
    if not valid:
        raise ValueError(f"Not a MusicBrainz ID: {work_id!r}")
    return f"{work_id}.json"


def fetch_work(work_id: str, aliases: bool = False) -> WorkInfo:
    """Look up a work, save it, and return it as the plugin reads it.

    Without its aliases unless asked, which the plugin's lookups have:
    tests of aliases build their works inline. With them, only their
    names, which are all the plugin reads of them.
    """
    path = WORKS_DIR / file_name(work_id)
    inc = ["work-rels", "artist-rels", *(["aliases"] if aliases else [])]
    work = get(f"work/{work_id}", inc)
    saved = trim(work)
    if aliases:
        saved["aliases"] = [{"name": alias["name"]} for alias in work.get("aliases") or ()]
    save(path, saved)
    print(f"  work {work['title']}")
    return WorkInfo.from_json(saved)


def look_up(recordings: Iterable[dict], works: dict[str, WorkInfo]) -> None:
    """Fetch every work the plugin looks up to tag the recordings, into ``works``.

    resolve() says which are missing, as it does for the plugin: the
    ancestors of the works performed, then the works their parts arrange,
    then the works performed whole. Each recording is resolved on its own,
    as in Picard. Bach Nostalghia's "Nun komm der Heiden Heiland, BWV 659"
    needs all three: Busoni's set it's a part of, the chorale the part
    arranges, which makes the part the work, and then the part, performed
    whole.
    """
    recordings = list(recordings)
    while True:
        missing: set[str] = set()
        for recording in recordings:
            resolution = resolve(performances(recording), works)
            missing |= resolution.unknown | resolution.arranged | resolution.whole
        if not missing:
            return
        for work_id in sorted(missing):
            works[work_id] = fetch_work(work_id)


def recordings_of(work_id: str) -> list[dict]:
    """Every recording of a work, with the works each performs and their parents.

    A work lookup gives its recordings, but not the other works they
    perform, and Picard reads no section from the title of a recording of
    several works: "Wien - Medley" is linked to "An der schönen blauen
    Donau, op. 314" and five songs. Browsed a hundred at a time.
    """
    recordings: list[dict] = []
    while True:
        page = get(
            "recording",
            ["work-rels", "work-level-rels"],
            work=work_id,
            limit=100,
            offset=len(recordings),
        )
        recordings += page["recordings"]
        if not page["recordings"] or len(recordings) >= page["recording-count"]:
            return recordings


#: What the plugin reads of a relationship between works, and of a work
#: other than the performed work's own lookup.
RELATION_KEYS = ("type", "target-type", "direction", "ordering-key", "attributes")
WORK_KEYS = ("id", "title", "type", "disambiguation")


def _only(node: dict, keys: tuple[str, ...]) -> dict:
    """A node with only some of its keys, those it has a value for."""
    return {key: node[key] for key in keys if node.get(key) not in (None, "", [])}


def _performed_work(work: dict) -> dict:
    """A work a recording performs, with what places it in a hierarchy, as a release gives it.

    Its parts and parents, and the works it arranges, but not the works
    that arrange it, which the plugin doesn't read: Boléro has hundreds.
    """
    relations = [
        {**_only(rel, RELATION_KEYS), "work": _only(rel["work"], WORK_KEYS)}
        for rel in work.get("relations") or ()
        if rel.get("target-type") == "work"
        and (
            rel.get("type") == "parts"
            or (rel.get("type") == "arrangement" and rel.get("direction") == "backward")
        )
    ]
    return {**_only(work, WORK_KEYS), "relations": relations}


def save_titles(path: Path, work_id: str, recordings: list[dict]) -> list[dict]:
    """Save each recording of part of a work, one a line, with the works it performs.

    One a line, sorted by title, so that a fetch shows in the diff which
    titles MusicBrainz's editors have added, changed or removed. The works
    are kept in the web service's order, as the plugin keeps the first
    link to a work: "The Sorcerer's Apprentice, extract" is linked twice to
    "L'Apprenti sorcier", and only the first link is partial.
    """
    saved = []
    for recording in recordings:
        links = [
            {**_only(rel, RELATION_KEYS), "work": _performed_work(rel["work"])}
            for rel in recording.get("relations") or ()
            if rel.get("target-type") == "work" and rel.get("type") == "performance"
        ]
        if any(
            rel["work"]["id"] == work_id
            and hierarchy.PARTIAL_ATTRIBUTE in rel.get("attributes", ())
            for rel in links
        ):
            saved.append({"id": recording["id"], "title": recording["title"], "relations": links})
    saved.sort(key=lambda recording: (recording["title"], recording["id"]))
    save_lines(path, saved)
    return saved


def save_parts(path: Path, work_id: str) -> None:
    """Save a work and each level below it that has parts, one a line, with their parts.

    Each level with its keys, and each part with its ID, title and
    position: what the plugin reads to name it (see hierarchy._climb). A
    part is saved under the parent the plugin climbs to from it (see
    WorkInfo.parent), as no other is used to name it: no. 28 of the
    Johannes-Passion is a part of "Johannes-Passion, BWV 245" and of
    "Johannes-Passion, BWV 245.1", and is named in the first. A part in a
    collection isn't one, as a collection is no parent. Every part is
    looked up, as only its lookup says whether it has parts and which
    parent the plugin climbs to.

    The levels above the work are saved too, each with the one part the
    climb comes up through, as the climb names the work's parts with the
    titles of the levels above them, and the work's parent is the
    grandparent of its parts. A collection isn't one: Der Ring des
    Nibelungen is a collection of Die Walküre, not its parent. Sorted by
    title, and the parts by position, so that a fetch shows in the diff
    what MusicBrainz's editors have changed.
    """
    lookups: dict[str, WorkInfo] = {}

    def fetch_level(level_id: str) -> WorkInfo:
        if level_id not in lookups:
            lookups[level_id] = WorkInfo.from_json(get(f"work/{level_id}", ["work-rels"]))
        return lookups[level_id]

    def level(work: WorkInfo, parts: Iterable[tuple[WorkInfo, WorkLink]]) -> dict:
        return {
            "id": work.id,
            "title": work.title,
            **({"keys": list(work.keys)} if work.keys else {}),
            "parts": sorted(
                (
                    {"id": part.id, "title": part.title, "position": link.position}
                    for part, link in parts
                ),
                key=lambda part: (part["position"] is None, part["position"] or 0, part["title"]),
            ),
        }

    top = fetch_level(work_id)
    levels = []
    seen = {work_id}
    below = top
    while (link := below.parent()) is not None and link.id not in seen:
        seen.add(link.id)
        above = fetch_level(link.id)
        levels.append(level(above, [(below, link)]))
        below = above
    pending = [work_id]
    count = 0
    while pending:
        work = fetch_level(pending.pop())
        parts = []
        for link in work.parts:
            if link.is_collection or link.id in seen:
                continue
            part = fetch_level(link.id)
            climbs_to = part.parent()
            if climbs_to is not None and climbs_to.id == work.id:
                seen.add(part.id)
                parts.append((part, link))
        if parts:
            levels.append(level(work, parts))
            pending += [part.id for part, _ in parts]
            count += len(parts)
    levels.sort(key=lambda level: (level["title"], level["id"]))
    save_lines(path, levels)
    print(f"parts of {top.title}: {count}")


def main() -> None:
    WORKS_DIR.mkdir(parents=True, exist_ok=True)
    TITLES_DIR.mkdir(exist_ok=True)
    works: dict[str, WorkInfo] = {}

    # First, so that a release performing one of these works finds it with
    # its aliases, as A Liszt Recital does Liszt's sonata, rather than look
    # it up again without them
    for work_id in TITLE_WORKS:
        recordings = save_titles(TITLES_DIR / file_name(work_id), work_id, recordings_of(work_id))
        work = WorkInfo.from_json(
            next(
                rel["work"]
                for recording in recordings
                for rel in recording["relations"]
                if rel["work"]["id"] == work_id
            )
        )
        print(f"titles of {work.title}")
        # The plugin looks a work up for its aliases when it's the work, but
        # not a part of another, as each number of Die Zauberflöte is
        if work.parent() is None:
            works[work_id] = fetch_work(work_id, aliases=True)
        # And the works the plugin needs for the titles it reads, those of
        # the recordings of this work alone: a part's act and opera
        look_up(
            (
                recording
                for recording in recordings
                if {rel["work"]["id"] for rel in recording["relations"]} == {work_id}
            ),
            works,
        )

    for name, release_id in RELEASES.items():
        release = trim(get(f"release/{release_id}", RELEASE_INC))
        save(FIXTURES / f"{name}.json", release)
        print(f"release {name}")
        look_up(
            (track["recording"] for medium in release["media"] for track in medium["tracks"]),
            works,
        )

    print("works")
    for work_id in WORKS:
        fetch_work(work_id)

    PARTS_DIR.mkdir(exist_ok=True)
    for work_id in PART_WORKS:
        save_parts(PARTS_DIR / file_name(work_id), work_id)


if __name__ == "__main__":
    main()
