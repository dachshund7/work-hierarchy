"""The names the plugin gives the parts of real works.

Each level of a work is named by its title without its parent's (see
hierarchy._climb): "Die Zauberflöte: Akt I. No. 1 Introduktion „Zu
Hilfe! Zu Hilfe!” (Tamino, Damen)" under "Die Zauberflöte, K. 620: Akt I"
is "No. 1 Introduktion „Zu Hilfe! Zu Hilfe!” (Tamino, Damen)". The
movement tag of every track is made of those names, and the rules that
find the parent's title in a part's also read sections from the titles of
tracks (see hierarchy._parent_prefix and test_real_titles.py), so a
change made for a track's title can rename movements on every album.

Here every part of a few works, saved under fixtures/part_names/ by
scripts/fetch_fixtures.py under the parent the plugin climbs to, with
its position and the titles and keys of the levels above it, is named by
the plugin's own climb and compared with the name real_part_names.py
gives it. A change to the rules fails the test with the names it fixes
and the ones it breaks, to be recorded in real_part_names.NOW. To see the
score:

    uv run pytest tests/test_part_names.py -s

The same rules read a recording's title against its part's parent's, for
the excerpt of the part it names (see hierarchy.with_excerpts). A
recording is often titled exactly as the part it performs, and then names
no excerpt: "Matthäus-Passion, BWV 244: Teil II, LVIIIa. "Und da sie an
die Stätte kamen" (Evangelista)" is one of LVIIIa's. So each part's title
is read as a partial recording of it would be, and the parts it reads an
excerpt from are recorded in real_part_names.READ_AS_EXCERPT.
"""

from collections import Counter
from dataclasses import replace

import pytest
from real_part_names import NAMES, NOW, READ_AS_EXCERPT
from support import PARTS, load_fixture

from hierarchy import Performance, WorkInfo, WorkLink, _climb, resolve, with_excerpts


def saved_levels(work_id):
    """The work, the levels above it and each below it that has parts, with their parts."""
    return load_fixture(f"part_names/{work_id}")


def saved_works(work_id):
    """Each level and part of the work, by ID, as the plugin knows it once looked up.

    With its title, its keys and the one parent the plugin climbs to, all
    that the climb reads to name it.
    """
    levels = saved_levels(work_id)
    keys = {level["id"]: tuple(level.get("keys", ())) for level in levels}
    works = {
        level["id"]: WorkInfo(
            id=level["id"],
            title=level["title"],
            type=None,
            parents=(),
            parts=(),
            keys=keys[level["id"]],
        )
        for level in levels
    }
    for level in levels:
        for part in level["parts"]:
            parent = WorkLink(
                id=level["id"],
                title=level["title"],
                type=None,
                position=part["position"],
                attributes=(),
            )
            works[part["id"]] = WorkInfo(
                id=part["id"],
                title=part["title"],
                type=None,
                parents=(parent,),
                parts=(),
                keys=keys.get(part["id"], ()),
            )
    return works


def saved_parts(work_id):
    """Each part of the work, and of the levels above and below it, by title, with its name."""
    works = saved_works(work_id)
    parts = {}
    for level in saved_levels(work_id):
        for part in level["parts"]:
            path, missing = _climb(works[part["id"]], works)
            assert missing is None
            title, name = part["title"], path[-1].name
            assert parts.get(title, name) == name, f"{title!r} is named two ways"
            parts[title] = name
    return parts


def excerpt_of_own_title(works, part_id):
    """The excerpt read from a partial recording of a part, titled exactly as the part.

    The part as a release gives it, not looked up, and its parents as
    looked up, but without the aliases the plugin has for them, which the
    fixtures don't keep.
    """
    part = works[part_id]
    looked_up = {work_id: work for work_id, work in works.items() if work_id != part_id}
    performed = replace(part, aliases=None, keys=None)
    resolution = resolve([Performance(performed, ("partial",))], looked_up)
    assert not resolution.unknown
    [segment] = with_excerpts(resolution.segments, part.title)
    return segment.excerpt


def outcome(name, title, expected):
    """Whether a part's name is right, its whole title (kept) or wrong.

    A part keeps its whole title when its parent's isn't found in it,
    which is long, but names it: a name cut in the wrong place is worse.
    """
    if name in (expected if isinstance(expected, tuple) else (expected,)):
        return "right"
    return "kept" if name == title else "wrong"


def test_every_part_is_from_a_saved_work():
    assert sorted(NAMES) == sorted(path.stem for path in PARTS.glob("*.json"))
    assert set(NOW) <= set(NAMES)
    assert set(READ_AS_EXCERPT) <= set(NAMES)


@pytest.mark.parametrize("work_id", sorted(NAMES))
def test_every_part_has_a_name(work_id):
    # A fetch adds the parts MusicBrainz's editors added, which need a name
    # here, and drops the ones they renamed
    fetched, labelled = set(saved_parts(work_id)), set(NAMES[work_id])
    new, gone = sorted(fetched - labelled), sorted(labelled - fetched)
    assert not new, f"Parts to add to real_part_names.py: {new}"
    assert not gone, f"Parts no longer fetched: {gone}"
    assert set(NOW.get(work_id, {})) <= labelled
    assert set(READ_AS_EXCERPT.get(work_id, {})) <= labelled


@pytest.mark.parametrize("work_id", sorted(NAMES))
def test_real_parts_are_named_as_recorded(work_id):
    parts = saved_parts(work_id)
    wrong_now = NOW.get(work_id, {})
    score: Counter[str] = Counter()
    changes = []
    for title, expected in sorted(NAMES[work_id].items()):
        name = parts[title]
        result = outcome(name, title, expected)
        score[result] += 1
        if title not in wrong_now:
            if result != "right":
                changes.append(f"Broken, {result}: {title!r} gives {name!r}")
        elif result == "right":
            changes.append(f"Fixed, remove from NOW: {title!r} gives {name!r}")
        elif name != wrong_now[title]:
            changes.append(f"Still {result}, update NOW: {title!r} gives {name!r}")
    [top] = [level["title"] for level in saved_levels(work_id) if level["id"] == work_id]
    print(
        f"\n{top}: {score['right']} right, {score['kept']} kept whole,"
        f" {score['wrong']} wrong, of {len(NAMES[work_id])} parts"
    )
    assert not changes, "\n".join(changes)


@pytest.mark.parametrize("work_id", sorted(NAMES))
def test_a_recording_titled_as_its_part_names_no_excerpt(work_id):
    works = saved_works(work_id)
    read_now = READ_AS_EXCERPT.get(work_id, {})
    changes = []
    for level in saved_levels(work_id):
        for part in level["parts"]:
            title = part["title"]
            excerpt = excerpt_of_own_title(works, part["id"])
            if title not in read_now:
                if excerpt is not None:
                    changes.append(f"Broken: {title!r} reads {excerpt!r}")
            elif excerpt is None:
                changes.append(f"Fixed, remove from READ_AS_EXCERPT: {title!r}")
            elif excerpt != read_now[title]:
                changes.append(f"Still read, update READ_AS_EXCERPT: {title!r} reads {excerpt!r}")
    assert not changes, "\n".join(changes)
