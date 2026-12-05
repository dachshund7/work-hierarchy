"""Sections read from the titles of real recordings.

Liszt's Piano Sonata in B minor, S. 178, has no parts on MusicBrainz, and
releases split it into tracks: 435 recordings are linked to it as
partial, each titled for the section it has, as "Piano Sonata in B minor,
S. 178: II. Andante sostenuto" is. The rules for reading those titles
(see hierarchy._section) were each written for a few examples, and a rule
that fixed some titles often broke others no one had tried.

Here every title of every partial recording of a few works like it, saved
under fixtures/titles/ by scripts/fetch_fixtures.py, is read as the plugin
reads it and compared with the section real_titles.py says it names. A
change to the rules fails the test with the real titles it fixes and the
ones it breaks, to be recorded in real_titles.NOW. To see the score:

    uv run pytest tests/test_real_titles.py -s
"""

import json
from collections import Counter

import pytest
from real_titles import NOW, SECTIONS
from support import FIXTURES, WORKS, FakeMetadata, load_work

from hierarchy import PARTIAL_ATTRIBUTE, Performance, WorkInfo, apply_tags, resolve

TITLES = FIXTURES / "titles"
ALL_WORKS = {path.stem: WorkInfo.from_json(load_work(path.stem)) for path in WORKS.glob("*.json")}


def fetched_titles(work_id):
    """The titles of the work's partial recordings, once each."""
    recordings = json.loads((TITLES / f"{work_id}.json").read_text(encoding="utf-8"))
    return {recording["title"] for recording in recordings}


def movement(work, title):
    """The movement the plugin tags a recording of part of the work with."""
    in_track = [Performance(work, (PARTIAL_ATTRIBUTE,))]
    metadata = FakeMetadata()
    apply_tags(metadata, resolve(in_track, ALL_WORKS).segments, title, performed=in_track)
    return metadata.get("movement")


def outcome(section, expected):
    """Whether a title's section is right, missed (None for a title that names one) or wrong.

    A wrong name is worse than none: the track keeps its work either way.
    """
    if expected is None:
        return "right" if section is None else "wrong"
    if section in (expected if isinstance(expected, tuple) else (expected,)):
        return "right"
    return "missed" if section is None else "wrong"


def test_every_title_is_from_a_saved_work():
    assert sorted(SECTIONS) == sorted(path.stem for path in TITLES.glob("*.json"))
    assert set(NOW) <= set(SECTIONS)


@pytest.mark.parametrize("work_id", sorted(SECTIONS))
def test_every_title_names_a_section_or_none(work_id):
    # A fetch adds the titles MusicBrainz's editors added, which need a
    # section here, and drops the ones they changed
    fetched, labelled = fetched_titles(work_id), set(SECTIONS[work_id])
    assert not fetched - labelled, f"Titles to add to real_titles.py: {sorted(fetched - labelled)}"
    assert not labelled - fetched, f"Titles no longer fetched: {sorted(labelled - fetched)}"
    assert set(NOW.get(work_id, {})) <= labelled


@pytest.mark.parametrize("work_id", sorted(SECTIONS))
def test_real_titles_are_read_as_recorded(work_id):
    work = ALL_WORKS[work_id]
    wrong_now = NOW.get(work_id, {})
    score: Counter[str] = Counter()
    changes = []
    for title, expected in sorted(SECTIONS[work_id].items()):
        section = movement(work, title)
        result = outcome(section, expected)
        score[result] += 1
        if title not in wrong_now:
            if result != "right":
                changes.append(f"Broken, {result}: {title!r} gives {section!r}")
        elif result == "right":
            changes.append(f"Fixed, remove from NOW: {title!r} gives {section!r}")
        elif section != wrong_now[title]:
            changes.append(f"Still {result}, update NOW: {title!r} gives {section!r}")
    print(
        f"\n{work.title}: {score['right']} right, {score['missed']} missed,"
        f" {score['wrong']} wrong, of {len(SECTIONS[work_id])} titles"
    )
    assert not changes, "\n".join(changes)
