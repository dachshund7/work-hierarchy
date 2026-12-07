"""Sections read from the titles of real recordings.

Liszt's Piano Sonata in B minor, S. 178, has no parts on MusicBrainz, and
releases split it into tracks: 435 recordings are linked to it as
partial, each titled for the section it has, as "Piano Sonata in B minor,
S. 178: II. Andante sostenuto" is. The rules for reading those titles
(see hierarchy._section) were each written for a few examples, and a rule
that fixed some titles often broke others no one had tried.

Here every title of every partial recording of a few works like it, saved
under fixtures/titles/ by scripts/fetch_fixtures.py with the works each
recording performs, is read as the plugin reads it in Picard and compared
with the section real_titles.py says it names. Three numbers of Die
Zauberflöte's finales, parts of its acts, are read the other way the
plugin reads titles, for the section of a part (see
hierarchy.with_excerpts). A change to the rules fails
the test with the real titles it fixes and the ones it breaks, to be
recorded in real_titles.NOW. To see the score:

    uv run pytest tests/test_real_titles.py -s
"""

import json
from collections import Counter, defaultdict

import pytest
from real_titles import NOW, SECTIONS
from support import ALL_WORKS, TITLES, FakeMetadata, load_fixture, tag

from hierarchy import JSON_TAG, performances


def fetched_recordings(work_id):
    """The work's partial recordings, by title."""
    recordings = load_fixture(f"titles/{work_id}")
    by_title = defaultdict(list)
    for recording in recordings:
        by_title[recording["title"]].append(recording)
    return by_title


def work_title(work_id):
    """The work's title, as the recordings performing it give it.

    A part, as each number of Die Zauberflöte is, isn't looked up, so it
    has no fixture of its own.
    """
    return next(
        rel["work"]["title"]
        for recording in load_fixture(f"titles/{work_id}")
        for rel in recording["relations"]
        if rel["work"]["id"] == work_id
    )


def section_of(recording):
    """The section the plugin reads from a recording's title, as process_track tags it.

    With every work the recording performs, as Picard's release gives
    them, and the works the plugin looks up for it. The section is the
    segment's excerpt, which is the movement when the work is performed
    whole, and follows the levels above a part ("Akt I: „O ew’ge Nacht“
    (Tamino, Priester)"). A recording of several works names none, as its
    title names them all: "Wien - Medley" is linked to "An der schönen
    blauen Donau, op. 314" and five songs. Its `movement` tag can be
    another work's part, as "Les Noces: Part 1, Scene 1…" is of "Ansermet
    and Stravinsky", but no section is read.
    """
    metadata = FakeMetadata()
    segments = tag(metadata, performances(recording), ALL_WORKS, recording["title"])
    tagged = json.loads(metadata[JSON_TAG])["segments"]
    if len(segments) != 1:
        assert all(segment["excerpt"] is None for segment in tagged), recording["title"]
        return None
    return tagged[0]["excerpt"]


def read(recordings):
    """The section the plugin reads from a title, the same for each of its recordings."""
    sections = {section_of(recording) for recording in recordings}
    assert len(sections) == 1, f"{recordings[0]['title']!r} gives {sorted(map(str, sections))}"
    return sections.pop()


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
    fetched, labelled = set(fetched_recordings(work_id)), set(SECTIONS[work_id])
    assert not fetched - labelled, f"Titles to add to real_titles.py: {sorted(fetched - labelled)}"
    assert not labelled - fetched, f"Titles no longer fetched: {sorted(labelled - fetched)}"
    assert set(NOW.get(work_id, {})) <= labelled


@pytest.mark.parametrize("work_id", sorted(SECTIONS))
def test_real_titles_are_read_as_recorded(work_id):
    recordings = fetched_recordings(work_id)
    wrong_now = NOW.get(work_id, {})
    score: Counter[str] = Counter()
    changes = []
    for title, expected in sorted(SECTIONS[work_id].items()):
        section = read(recordings[title])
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
        f"\n{work_title(work_id)}: {score['right']} right, {score['missed']} missed,"
        f" {score['wrong']} wrong, of {len(SECTIONS[work_id])} titles"
    )
    assert not changes, "\n".join(changes)
