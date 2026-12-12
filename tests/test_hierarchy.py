"""Work hierarchy logic, without Picard."""

import dataclasses
import json

import pytest
from support import (
    ALL_WORKS,
    FakeMetadata,
    load_fixture,
    recording,
    tag,
    without_credits,
)

from hierarchy import (
    JSON_TAG,
    MAX_DEPTH,
    MOVEMENT_TAGS,
    RECORDING_DATE_TAG,
    WORK_ID_VARIABLE,
    Artist,
    Performance,
    StandardTags,
    WorkInfo,
    WorkLink,
    _catalog_numbers,
    _numeral_value,
    apply_composer_tags,
    apply_lyricist_tags,
    apply_recording_date,
    apply_tags,
    apply_writer_tags,
    display_name,
    inherited_composers,
    inherited_lyricists,
    inherited_writers,
    is_catch_all,
    performances,
    recording_date,
    resolve,
    standard_tags,
    title_tags,
    to_json,
)


def work(
    work_id,
    title,
    parents=(),
    parts=(),
    type=None,
    composers=(),
    writers=(),
    lyricists=(),
    languages=(),
):
    return WorkInfo(
        work_id,
        title,
        type,
        tuple(parents),
        tuple(parts),
        tuple(composers),
        writers=tuple(writers),
        lyricists=tuple(lyricists),
        languages=tuple(languages),
    )


def link(work_id, title, position=None, attributes=()):
    return WorkLink(work_id, title, None, position, tuple(attributes))


def performed(*works, attributes=()):
    return [Performance(w, tuple(attributes)) for w in works]


# Titles


@pytest.mark.parametrize(
    ("title", "parent", "position", "expected"),
    [
        # Exact parent prefix and a matching numeral.
        (
            "Symphony no. 5 in C minor, op. 67: I. Allegro con brio",
            "Symphony no. 5 in C minor, op. 67",
            1,
            ("Allegro con brio", 1),
        ),
        # Shortened parent prefix.
        (
            "Die Zauberflöte: Akt I. No. 1 Introduktion",
            "Die Zauberflöte, K. 620: Akt I",
            1,
            ("No. 1 Introduktion", None),
        ),
        ("Die Zauberflöte: Ouvertüre", "Die Zauberflöte, K. 620", 1, ("Ouvertüre", None)),
        # A part number after a shortened prefix is the part's own, though
        # the parent's title has the same word further on.
        ("Die Zauberflöte: I. Ouvertüre", "Die Zauberflöte, K. 620: Akt I", 1, ("Ouvertüre", 1)),
        (
            "Die Zauberflöte: I. Ouvertüre",
            "Die Zauberflöte, K. 620: Akt I",
            2,
            ("I. Ouvertüre", None),
        ),
        ("Kantate: 4. Versus III", "Kantate, BWV 4", 4, ("Versus III", 4)),
        # Unless the parent's level is numbered, and the parent's title goes
        # on as the part's does.
        (
            "Requiem: I. oddíl: III. Sequentia: Quid sum miser",
            "Requiem, op. 89, B. 165: I. oddíl",
            3,
            ("Sequentia: Quid sum miser", 3),
        ),
        (
            "Die Walküre: 2. Aufzug. Vorspiel",
            "Die Walküre, WWV 86B: 2. Aufzug",
            1,
            ("Vorspiel", None),
        ),
        # A catalog's letter isn't a part number.
        ("Impromptus, D. 899: No. 1", "Impromptus, op. 90, D. 899", 1, ("No. 1", None)),
        ("Symphony No. 5: III. Scherzo", "Symphony no. 5 in C minor, op. 67", 3, ("Scherzo", 3)),
        # Case and accents are ignored when matching the prefix.
        ("Messe Solennelle: Kyrie", "Messe solennelle", 1, ("Kyrie", None)),
        ("Tosca: Act I. Recondita armonia", "Tosca", None, ("Act I. Recondita armonia", None)),
        # A numeral that disagrees with the position is kept.
        ("Suite: IV. Passepied", "Suite", 5, ("IV. Passepied", None)),
        # Arabic numerals, and numerals used when the position is unknown.
        ("Mass: 2. Gloria", "Mass", 2, ("Gloria", 2)),
        (
            "Symphony no. 9 in D minor, op. 125 “Choral”: "
            "I. Allegro ma non troppo, un poco maestoso",
            "Symphony no. 9 in D minor, op. 125 “Choral”",
            1,
            ("Allegro ma non troppo, un poco maestoso", 1),
        ),
        (
            "Choral Fantasy in C minor, op. 80 “Choral Fantasy”: I. Adagio",
            "Choral Fantasy in C minor, op. 80 “Choral Fantasy”",
            1,
            ("Adagio", 1),
        ),
        (
            "Symphony no. 3 (Eroica): II. Marcia funebre",
            "Symphony no. 3 (Eroica)",
            2,
            ("Marcia funebre", 2),
        ),
        (
            'Kantate, BWV 214 "Tönet, ihr Pauken! Erschallet, Trompeten!": I. Coro '
            '"Tönet, ihr Pauken! Erschallet, Trompeten!"',
            'Kantate, BWV 214 "Tönet, ihr Pauken! Erschallet, Trompeten!"',
            1,
            ('Coro "Tönet, ihr Pauken! Erschallet, Trompeten!"', 1),
        ),
        (
            'Kantate, BWV 89 "Was soll ich aus dir machen, Ephraim?": II. Recitativo (Alt)',
            'Kantate, BWV 89 "Was soll ich aus dir machen, Ephraim?"',
            2,
            ("Recitativo (Alt)", 2),
        ),
        (
            "Kantate, BWV 4 „Christ lag in Todesbanden“: I. Sinfonia",
            "Kantate, BWV 4 „Christ lag in Todesbanden“",
            1,
            ("Sinfonia", 1),
        ),
        (
            "Symphonie Nr. 9 »Aus der Neuen Welt«: I. Adagio",
            "Symphonie Nr. 9 »Aus der Neuen Welt«",
            1,
            ("Adagio", 1),
        ),
        ("Concerto 「Spring」: I. Allegro", "Concerto 「Spring」", 1, ("Allegro", 1)),
        # An opening bracket after the parent's title isn't the end of it.
        ("Adelaide (Excerpts)", "Adelaide", None, ("Adelaide (Excerpts)", None)),
        # A quote that isn't closing the parent's title is kept.
        ("Tosca: “Vissi d'arte”", "Tosca", None, ("“Vissi d'arte”", None)),
        ("Mass: II. Gloria", "Mass", None, ("Gloria", 2)),
        # No prefix in common.
        ("Gute Nacht", "Winterreise, D. 911", 1, ("Gute Nacht", None)),
        # A word in common but no separator after it.
        ("Gloria in excelsis Deo", "Gloria, RV 589", 1, ("Gloria in excelsis Deo", None)),
        # Nothing would be left.
        ("Akt I", "Akt I", 1, ("Akt I", None)),
        # Not a Roman numeral.
        ("Op. 10: IIII. Etude", "Op. 10", 4, ("IIII. Etude", None)),
        # A letter, or a catalog such as Schubert's, rather than 100 or 500.
        ("Mass in B minor: C. Credo", "Mass in B minor", None, ("C. Credo", None)),
        ("Impromptus: D. 899", "Impromptus", None, ("D. 899", None)),
        # A period or comma that is the parent's own, followed by its next
        # word, isn't the end of the prefix, even when the title goes on
        # with words the parent doesn't have.
        (
            "Piano Sonata no. 14 “Quasi una fantasia”: I. Adagio sostenuto",
            "Piano Sonata no. 14 in C-sharp minor, op. 27 no. 2 “Moonlight”",
            1,
            ("Piano Sonata no. 14 “Quasi una fantasia”: I. Adagio sostenuto", None),
        ),
        (
            "Symphony no. 3 (Eroica): II. Marcia funebre",
            "Symphony no. 3",
            2,
            ("Symphony no. 3 (Eroica): II. Marcia funebre", None),
        ),
        (
            "Concerto in D, RV 93 (arr. guitar): I. Allegro",
            "Concerto in D, RV 93",
            1,
            ("Concerto in D, RV 93 (arr. guitar): I. Allegro", None),
        ),
        ("Op. 10 No. 3: Etude", "Op. 10", 3, ("Op. 10 No. 3: Etude", None)),
        # A period after the parent's last word still is.
        ("Die Zauberflöte. Ouvertüre", "Die Zauberflöte, K. 620", 1, ("Ouvertüre", None)),
        # The parent's number alone, before the part's own, quotes the parent
        ("Requiem: I. III. Sequentia", "Requiem, op. 89, B. 165: I. oddíl", 3, ("Sequentia", 3)),
        (
            "St Matthew Passion: I. 5. Chorale",
            "St Matthew Passion, BWV 244: Part I",
            5,
            ("Chorale", 5),
        ),
        # but a dash, slash or comma between numbers is a range or list, not the parent's
        (
            "Requiem: I. – II. Dies irae",
            "Requiem, op. 89, B. 165: I. oddíl",
            2,
            ("I. – II. Dies irae", None),
        ),
        (
            "Requiem: I. / II. Dies irae",
            "Requiem, op. 89, B. 165: I. oddíl",
            2,
            ("I. / II. Dies irae", None),
        ),
        (
            "Requiem: I., II. Dies irae",
            "Requiem, op. 89, B. 165: I. oddíl",
            2,
            ("I., II. Dies irae", None),
        ),
        (
            "Requiem: I./II. Dies irae",
            "Requiem, op. 89, B. 165: I. oddíl",
            2,
            ("I./II. Dies irae", None),
        ),
        # A hyphen inside a word joins it: it isn't the end of the prefix,
        ("Goldberg-Variationen: Aria", "Goldberg-Variationen, BWV 988", 1, ("Aria", None)),
        # nor is the rest of the word the start of the part's name
        (
            "Symphony no. 4 in B-dur: I. Adagio",
            "Symphony no. 4 in B-flat major, op. 60",
            1,
            ("Symphony no. 4 in B-dur: I. Adagio", None),
        ),
    ],
)
def test_display_name(title, parent, position, expected):
    assert display_name(title, parent, position)[:2] == expected


def test_display_name_of_top_level_work_is_its_title():
    assert display_name("Die Zauberflöte, K. 620", None, None) == (
        "Die Zauberflöte, K. 620",
        None,
        None,
    )


def test_display_name_gives_the_numeral_removed():
    title = "Requiem, op. 89: I. oddíl: III. Sequentia"
    assert display_name(title, "Requiem, op. 89: I. oddíl", 3) == ("Sequentia", 3, "III")
    assert display_name("Mass: 2. Gloria", "Mass", 2) == ("Gloria", 2, "2")
    # Kept in the name, so not removed.
    assert display_name("Suite: IV. Passepied", "Suite", 5) == ("IV. Passepied", None, None)


PASSION = "Matthäus-Passion, BWV 244"


@pytest.mark.parametrize(
    ("title", "parent", "grandparent", "position", "expected"),
    [
        # The start of its parent's title, which lists the parts after it
        (
            f'{PASSION}: Teil I, IVa. "Da versammelten sich die Hohenpriester" (Evangelista)',
            f'{PASSION}: Teil I, IVa. "Da versammelten sich die Hohenpriester" (Evangelista)'
            ' - IVb. Cori "Ja nicht auf das Fest" - IVc. "Da nun Jesus war zu Bethanien"'
            ' (Evangelista) - IVd. Coro "Wozu dienet dieser Unrat" - IVe. "Da das Jesus'
            ' merkete"',
            f"{PASSION}: Teil I",
            1,
            'IVa. "Da versammelten sich die Hohenpriester" (Evangelista)',
        ),
        # Its own number, which its parent's title has further on, before
        # "Cori", which the part has in brackets instead
        (
            f'{PASSION}: Teil II, XXXVIb. "Er ist des Todes schuldig" (Chori)',
            f'{PASSION}: Teil II, XXXVIa. "Und der Hohepriester antwortete" (Evangelista,'
            ' Pontifex, Jesus) - XXXVIb. Cori "Er ist des Todes schuldig" - XXXVIc. "Da'
            ' speieten sie aus" (Evangelista) - XXXVId. Cori "Weissage uns, Christe"',
            f"{PASSION}: Teil II",
            2,
            'XXXVIb. "Er ist des Todes schuldig" (Chori)',
        ),
    ],
)
def test_display_name_of_a_part_its_parents_title_lists(
    title, parent, grandparent, position, expected
):
    assert display_name(title, parent, position, (PASSION, grandparent))[0] == expected
    # Its parent's title alone takes more than the part's name
    assert display_name(title, parent, position)[0] != expected


def test_display_name_after_the_parent_when_it_goes_on_as_the_parent_does():
    # "Akt" starts the parent's own name, so the part is named after the
    # parent's title, not its grandparent's
    above = ("Die Zauberflöte, K. 620",)
    title = "Die Zauberflöte: Akt I. No. 1 Introduktion"
    assert (
        display_name(title, "Die Zauberflöte, K. 620: Akt I", 1, above)[0] == "No. 1 Introduktion"
    )


WALKUERE = "Die Walküre, WWV 86B"
WALKUERE_SCENE = f'{WALKUERE}: Akt II, Scene I "Nun zäume dein Roß, reisige Maid"'
WALKUERE_PART = "Die Walküre: Act 2. “Mit tiefem Sinne … Was verlangst du?” (Wotan, Fricka)"


def test_display_name_without_a_level_above_named_again():
    # A part of a scene names the scene's act again, in English, after the
    # opera's shortened title
    above = (WALKUERE, f"{WALKUERE}: Akt II")
    name = "“Mit tiefem Sinne … Was verlangst du?” (Wotan, Fricka)"
    assert display_name(WALKUERE_PART, WALKUERE_SCENE, 2, above) == (name, None, None)
    # Another act is no level above it
    other = WALKUERE_PART.replace("Act 2.", "Act 3.")
    assert display_name(other, WALKUERE_SCENE, 2, above)[0] == f"Act 3. {name}"


def test_display_name_takes_its_own_number_before_a_level_above():
    # "I. Introitus" has the shape and the number of "I. oddíl", but its "I."
    # is the part's own number
    requiem = "Requiem v B-moll, op. 89, B. 165"
    title = f"{requiem}: I. oddíl: I. Introitus: Requiem aeternam"
    assert display_name(title, f"{requiem}: I. oddíl", 1, (requiem,)) == (
        "Introitus: Requiem aeternam",
        1,
        "I",
    )


@pytest.mark.parametrize(
    ("title", "parent", "key", "position", "expected"),
    [
        (
            "Symphony no. 5 in C-sharp minor: IV. Adagietto. Sehr langsam",
            "Symphony no. 5",
            "C-sharp minor",
            4,
            ("Adagietto. Sehr langsam", 4, "IV"),
        ),
        # The key in the middle of the parent's title
        (
            "Symphony no. 8 in E-flat major “Symphony of a Thousand”: I. “Veni, creator spiritus”",
            "Symphony no. 8 “Symphony of a Thousand”",
            "E-flat major",
            1,
            ("“Veni, creator spiritus”", 1, "I"),
        ),
    ],
)
def test_display_name_of_a_part_that_adds_its_parents_key(title, parent, key, position, expected):
    assert display_name(title, parent, position, keys=(key,)) == expected
    # Only the parent's own key is taken out
    assert display_name(title, parent, position, keys=("D major",))[0] == title
    assert display_name(title, parent, position)[0] == title


@pytest.mark.parametrize(
    ("numeral", "value"),
    [("I", 1), ("IV", 4), ("IX", 9), ("XIV", 14), ("XL", 40), ("MCMXC", 1990), ("12", 12)],
)
def test_numeral_value(numeral, value):
    assert _numeral_value(numeral) == value


@pytest.mark.parametrize("numeral", ["IIII", "IC", "VX", "MMMM", "C", "D", "L", "M"])
def test_invalid_roman_numerals(numeral):
    assert _numeral_value(numeral) is None


# Parents


def test_collections_are_not_parents():
    partita = ALL_WORKS["ddd67114-e7d5-4b79-bffc-38d6e9ea4ca9"]
    assert partita.parent() is None
    assert [c.title for c in partita.collections] == ["6 Partitas, BWV 825-830"]


def test_parent_whose_title_the_work_extends_is_preferred():
    child = work(
        "c",
        "Winterreise, D. 911: No. 1. Gute Nacht",
        parents=[
            link("x", "Schubert: Favorite Songs", 3),
            link("w", "Winterreise, D. 911", 1),
        ],
    )
    assert child.parent().id == "w"


def test_parent_with_position_is_preferred_when_titles_do_not_help():
    child = work("c", "Ave Maria", parents=[link("x", "Collection A"), link("y", "Songs", 2)])
    assert child.parent().id == "y"


def test_part_total_is_the_highest_position():
    # Act I's positions have gaps, and it has unnumbered appendix parts.
    act = ALL_WORKS["5adc213f-700a-4435-9e95-831ed720f348"]
    positions = [part.position for part in act.parts if part.position is not None]
    assert len(positions) < max(positions)
    assert len(act.parts) > len(positions)
    assert act.part_total == max(positions)


def test_part_total_without_positions_counts_parts():
    assert work("w", "W", parts=[link("a", "A"), link("b", "B")]).part_total == 2


# Resolving


def test_track_with_two_movements_in_reverse_web_service_order():
    # Track 6 lists Bourree II before Bourree I.
    performed = performances(recording("bach_keyboard_suites", 1, 6))
    assert [p.work.title.split(": ")[-1] for p in performed] == [
        "IX. Bourree II",
        "VIII. Bourree I",
    ]

    resolution = resolve(performed, ALL_WORKS)

    assert resolution.unknown == frozenset()
    assert [[node.name for node in s.path] for s in resolution.segments] == [
        ["Ouvertüre nach französischer Art h-Moll, BWV 831", "Bourree I"],
        ["Ouvertüre nach französischer Art h-Moll, BWV 831", "Bourree II"],
    ]


def test_unknown_ancestors_are_reported():
    performed = performances(recording("zauberfloete", 1, 2))

    resolution = resolve(performed, {})

    assert resolution.unknown == {"5adc213f-700a-4435-9e95-831ed720f348"}
    # The act is still included from what the number's relationship says.
    [segment] = resolution.segments
    assert [node.title for node in segment.path] == [
        "Die Zauberflöte, K. 620: Akt I",
        "Die Zauberflöte: Akt I. No. 1 Introduktion „Zu Hilfe! Zu Hilfe!” (Tamino, Damen)",
    ]
    assert segment.path[0].info is None


def test_climb_continues_once_parent_is_known():
    performed = performances(recording("zauberfloete", 1, 2))
    act = "5adc213f-700a-4435-9e95-831ed720f348"

    resolution = resolve(performed, {act: ALL_WORKS[act]})

    assert resolution.unknown == {"e208c5f5-5d37-3dfc-ac0b-999f207c9e46"}
    assert len(resolution.segments[0].path) == 3


def test_failed_ancestors_are_not_reported_again():
    performed = performances(recording("zauberfloete", 1, 2))
    resolution = resolve(performed, {}, failed=["5adc213f-700a-4435-9e95-831ed720f348"])
    assert resolution.unknown == frozenset()


def test_works_performed_whole_are_looked_up_for_their_aliases():
    schubert = Artist("schubert", "Franz Schubert")
    song = work("s", "Erlkönig, D. 328", composers=[schubert])
    resolution = resolve(performed(song), {})
    assert (resolution.unknown, resolution.whole) == (frozenset(), {"s"})
    assert resolve(performed(song), {}, failed=["s"]).whole == frozenset()

    # Once looked up, it has its aliases, and keeps its composers as named
    looked_up = WorkInfo.from_json({
        "id": "s",
        "title": "Erlkönig, D. 328",
        "aliases": [
            {"name": "The Erl-King"},
            {"name": "Erlkönig, D. 328"},
            {"name": "The Erl-King", "locale": "en"},
            {"name": "Le Roi des aulnes"},
        ],
        "relations": [
            {
                "type": "composer",
                "target-type": "artist",
                "artist": {"id": "schubert", "name": "Schubert, Franz"},
            }
        ],
    })
    resolution = resolve(performed(song), {"s": looked_up})
    assert resolution.whole == frozenset()
    [node] = json.loads(to_json(resolution.segments))["segments"][0]["path"]
    assert node["aliases"] == ["The Erl-King", "Le Roi des aulnes"]
    # With no sort name, the name, as composersort has it
    assert node["composers"] == [
        {"id": "schubert", "name": "Franz Schubert", "sort_name": "Franz Schubert", "date": None}
    ]


def test_movements_are_not_looked_up_for_aliases():
    movement = work("m1", "Sonata: I. Allegro", parents=[link("sonata", "Sonata", 1)])
    sonata = work("sonata", "Sonata", parts=[link("m1", "Sonata: I. Allegro", 1)])
    # Not while the paths aren't complete, as the work isn't known yet
    resolution = resolve(performed(movement), {})
    assert (resolution.unknown, resolution.whole) == ({"sonata"}, frozenset())
    # The work is the sonata, an ancestor, looked up already
    assert resolve(performed(movement), {"sonata": sonata}).whole == frozenset()


def test_works_have_no_aliases_unless_asked_for():
    assert WorkInfo.from_json({"id": "x", "title": "X"}).aliases is None
    assert WorkInfo.from_json({"id": "x", "title": "X", "aliases": []}).aliases == ()


def test_work_and_its_part_both_linked():
    whole = work("w", "Suite", parts=[link("p", "Suite: I. Prelude", 1)])
    part = work("p", "Suite: I. Prelude", parents=[link("w", "Suite", 1)])

    resolution = resolve(performed(whole, part), {"w": whole})

    assert [s.performed.id for s in resolution.segments] == ["p"]


def test_duplicate_performances_are_merged():
    song = work("s", "Song")
    resolution = resolve(performed(song, song), {})
    assert len(resolution.segments) == 1


def test_separate_top_level_works_keep_their_order():
    b = work("b2", "B: II. Two", parents=[link("b", "B", 2)])
    a = work("a1", "A: I. One", parents=[link("a", "A", 1)])
    resolution = resolve(performed(b, a), {})
    assert [s.path[0].id for s in resolution.segments] == ["b", "a"]


def test_cycles_stop_the_climb():
    a = work("a", "A", parents=[link("b", "B", 1)])
    b = work("b", "B", parents=[link("a", "A", 1)])
    resolution = resolve(performed(a), {"a": a, "b": b})
    assert [node.id for node in resolution.segments[0].path] == ["b", "a"]
    assert resolution.unknown == frozenset()
    # Each is the other's ancestor, so neither is taken for the other's part
    resolution = resolve(performed(a, b), {"a": a, "b": b})
    assert [[node.id for node in s.path] for s in resolution.segments] == [["b", "a"], ["a", "b"]]


# "50/50" (2011), a soundtrack that lists the songs the film uses, and three
# of them
FIFTY_FIFTY = "0833c785-e98e-4df4-896a-4c3a5532042c"
YELLOW_LEDBETTER = "192334a0-9459-47b0-8108-04ebfa8379e3"  # credited to composers
HIGH_AND_DRY = "cd9694f3-ade2-3ad6-a6e3-34edeb338928"  # credited to writers
BRICKS_OR_COCONUTS = "c990f0f6-6dc4-4172-bfaa-cbdfe4cdbce7"  # credited to no one


def path_ids(segments):
    return [node.id for node in segments[0].path]


def test_songs_a_soundtrack_uses_are_works_of_their_own():
    assert ALL_WORKS[HIGH_AND_DRY].composers == ()
    assert len(ALL_WORKS[HIGH_AND_DRY].writers) == 5
    for song in (YELLOW_LEDBETTER, HIGH_AND_DRY):
        songs = performed(ALL_WORKS[song])
        # Followed as any parent is until it's looked up
        resolution = resolve(songs, {})
        assert resolution.unknown == {FIFTY_FIFTY}
        assert path_ids(resolution.segments) == [FIFTY_FIFTY, song]

        resolution = resolve(songs, {FIFTY_FIFTY: ALL_WORKS[FIFTY_FIFTY]})
        assert resolution.unknown == frozenset()
        assert path_ids(resolution.segments) == [song]
        # Then looked up for its aliases and keys, as any work performed whole
        assert resolution.whole == {song}

    segments = resolve(
        performed(ALL_WORKS[YELLOW_LEDBETTER]), {FIFTY_FIFTY: ALL_WORKS[FIFTY_FIFTY]}
    ).segments
    assert standard_tags(segments) == StandardTags(
        ("Yellow Ledbetter",), work_ids=(YELLOW_LEDBETTER,)
    )


def test_songs_a_soundtrack_uses_lose_their_movement_tags():
    metadata = FakeMetadata()
    metadata["work"] = ["50/50"]
    for name in MOVEMENT_TAGS:
        metadata[name] = ["1"]
    in_track = performed(ALL_WORKS[YELLOW_LEDBETTER])

    tag(metadata, in_track, {FIFTY_FIFTY: ALL_WORKS[FIFTY_FIFTY]}, "Yellow Ledbetter")

    assert metadata["work"] == ["Yellow Ledbetter"]
    assert metadata.deleted >= set(MOVEMENT_TAGS)


def test_songs_a_soundtrack_lists_without_credits_stay_its_parts():
    # Nothing tells them from the cues of a score
    songs = performed(ALL_WORKS[BRICKS_OR_COCONUTS])
    resolution = resolve(songs, {FIFTY_FIFTY: ALL_WORKS[FIFTY_FIFTY]})
    assert path_ids(resolution.segments) == [FIFTY_FIFTY, BRICKS_OR_COCONUTS]


def test_a_soundtrack_that_failed_to_load_stays_the_parent():
    resolution = resolve(performed(ALL_WORKS[YELLOW_LEDBETTER]), {}, failed=[FIFTY_FIFTY])
    assert resolution.unknown == frozenset()
    assert path_ids(resolution.segments) == [FIFTY_FIFTY, YELLOW_LEDBETTER]


def test_cues_of_a_score_stay_its_parts():
    composer = Artist("c", "Composer")
    songwriter = Artist("s", "Songwriter")
    score = work("score", "Score", type="Soundtrack", composers=[composer])
    up = [link("score", "Score")]
    works = {"score": score}

    def path(part):
        return path_ids(resolve(performed(part), works).segments)

    assert path(work("cue", "Score: Main Title", parents=up, composers=[composer])) == [
        "score",
        "cue",
    ]
    assert path(work("cue", "Score: Main Title", parents=up, writers=[composer])) == [
        "score",
        "cue",
    ]
    uncredited = work("cue", "Score: End Credits", parents=up)
    assert path(uncredited) == ["score", "cue"]
    assert inherited_composers(resolve(performed(uncredited), works).segments) == (composer,)
    # A song by someone else that the film uses
    assert path(work("song", "Song", parents=up, composers=[songwriter])) == ["song"]


def test_parts_by_other_composers_are_climbed_when_not_in_a_soundtrack():
    # The movements of the B-la-F Quartet are each by one of its composers,
    # and the quartet is credited to none
    quartet = work("q", "B-la-F Quartet", type="Quartet")
    movement = work(
        "m",
        "B-la-F Quartet: I. Allegro",
        parents=[link("q", "B-la-F Quartet", 1)],
        composers=[Artist("r", "Nikolai Rimsky-Korsakov")],
    )
    assert path_ids(resolve(performed(movement), {"q": quartet}).segments) == ["q", "m"]


def test_depth_is_limited():
    works = {
        str(i): work(str(i), f"W{i}", parents=[link(str(i + 1), f"W{i + 1}", 1)])
        for i in range(MAX_DEPTH * 2)
    }
    resolution = resolve(performed(works["0"]), works)
    assert len(resolution.segments[0].path) == MAX_DEPTH


def test_performance_attributes():
    resolution = resolve(performances(recording("zauberfloete", 1, 11)), ALL_WORKS)
    assert [s.attributes for s in resolution.segments] == [("partial",)]


def test_every_fixture_track_resolves_completely():
    for release in ("bach_keyboard_suites", "zauberfloete"):
        for medium in load_fixture(release)["media"]:
            for t in medium["tracks"]:
                resolution = resolve(performances(t["recording"]), ALL_WORKS)
                assert resolution.unknown == frozenset()
                tags = standard_tags(resolution.segments)
                assert tags.work, t["title"]
                assert tags.movement, t["title"]
                assert tags.movementnumber is not None
                assert tags.movementtotal is not None
                assert tags.movementnumber <= tags.movementtotal, t["title"]


# Standard tags


def zauberfloete_segments(disc, number):
    return resolve(performances(recording("zauberfloete", disc, number)), ALL_WORKS).segments


def test_standard_tags_top_level():
    tags = standard_tags(zauberfloete_segments(1, 4))
    assert tags.work == ("Die Zauberflöte, K. 620",)
    assert tags.movement == "Akt I: No. 3 Arie „Dies Bildnis ist bezaubernd schön“ (Tamino)"
    assert (tags.movementnumber, tags.movementtotal) == (6, 31)


def test_standard_tags_shared_levels_named_once():
    tags = standard_tags(zauberfloete_segments(2, 20))
    assert tags.movement == (
        "Akt II: „Die Strahlen der Sonne vertreiben die Nacht” (Sarastro)"
        " / „Heil sei euch Geweihten” (Chor)"
    )
    assert tags.movementnumber == 35


def test_standard_tags_movements_from_different_levels():
    opera = ALL_WORKS["e208c5f5-5d37-3dfc-ac0b-999f207c9e46"]
    overture = performances(recording("zauberfloete", 1, 1))
    number = performances(recording("zauberfloete", 1, 2))
    tags = standard_tags(resolve(overture + number, ALL_WORKS).segments)
    assert tags.work == (opera.title,)
    assert tags.movement == (
        "Ouvertüre / Akt I: No. 1 Introduktion „Zu Hilfe! Zu Hilfe!” (Tamino, Damen)"
    )


def test_standard_tags_for_a_work_without_parent():
    tags = standard_tags(resolve(performed(work("s", "Erlkönig, D. 328")), {}).segments)
    assert tags.work == ("Erlkönig, D. 328",)
    assert tags.movement is None
    assert tags.movementnumber is None


def test_standard_tags_for_a_medley_of_songs():
    songs = performed(work("a", "Song A"), work("b", "Song B"))
    tags = standard_tags(resolve(songs, {}).segments)
    assert tags.work == ("Song A", "Song B")
    assert tags.movement is None


def test_standard_tags_number_the_levels_above_the_movement():
    requiem = work("r", "Requiem, op. 89")
    part = work("1", "Requiem, op. 89: I. oddíl", parents=[link("r", requiem.title, 1)])
    sequence = work("3", f"{part.title}: III. Sequentia", parents=[link("1", part.title, 3)])
    quid = work("q", f"{sequence.title}: Quid sum miser", parents=[link("3", sequence.title, 3)])
    works = {w.id: w for w in (requiem, part, sequence)}

    tags = standard_tags(resolve(performed(quid), works).segments)

    assert tags.work == ("Requiem, op. 89",)
    # The movement's own number is the movement number.
    assert (tags.movement, tags.movementnumber) == ("I. oddíl: III. Sequentia: Quid sum miser", 3)


# A part with a catalog number of its own is the work

WTC = work("wtc", "The Well-Tempered Clavier")
BOOK_I = work("book1", "The Well-Tempered Clavier, Book I", parents=[link("wtc", WTC.title, 1)])
BWV_846 = work(
    "bwv846",
    f"{BOOK_I.title}: Prelude and Fugue no. 1 in C major, BWV 846",
    parents=[link("book1", BOOK_I.title, 1)],
    parts=[link("p846", "…: Prelude", 1), link("f846", "…: Fugue", 2)],
)
PRELUDE_846 = work("p846", f"{BWV_846.title}: Prelude", parents=[link("bwv846", BWV_846.title, 1)])
FUGUE_846 = work("f846", f"{BWV_846.title}: Fugue", parents=[link("bwv846", BWV_846.title, 2)])
BWV_847 = work(
    "bwv847",
    f"{BOOK_I.title}: Prelude and Fugue no. 2 in C minor, BWV 847",
    parents=[link("book1", BOOK_I.title, 2)],
)
PRELUDE_847 = work("p847", f"{BWV_847.title}: Prelude", parents=[link("bwv847", BWV_847.title, 1)])
WTC_WORKS = {w.id: w for w in (WTC, BOOK_I, BWV_846, BWV_847)}


def wtc_tags(*works):
    return standard_tags(resolve(performed(*works), WTC_WORKS).segments)


def test_a_part_with_its_own_catalog_number_is_the_work():
    resolution = resolve(performed(PRELUDE_846), WTC_WORKS)
    assert [s.work_index for s in resolution.segments] == [2]
    tags = standard_tags(resolution.segments)
    assert tags.work == (BWV_846.title,)
    assert (tags.movement, tags.movementnumber, tags.movementtotal) == ("Prelude", 1, 2)
    # Its movements together
    assert wtc_tags(FUGUE_846, PRELUDE_846).movement == "Prelude / Fugue"


def test_a_whole_part_with_its_own_catalog_number_is_not_a_movement():
    assert wtc_tags(BWV_846) == StandardTags((BWV_846.title,), work_ids=(BWV_846.id,))
    # Unless it has no parts, like a movement with a number of its own
    without_parts = dataclasses.replace(BWV_846, parts=())
    tags = wtc_tags(without_parts)
    assert tags.work == (WTC.title,)
    assert tags.movement == "Book I: Prelude and Fugue no. 1 in C major, BWV 846"


def test_movements_of_two_parts_with_their_own_numbers_are_in_the_work_above():
    tags = wtc_tags(FUGUE_846, PRELUDE_847)
    assert tags.work == (WTC.title,)
    assert tags.movement == (
        "Book I: Prelude and Fugue no. 1 in C major, BWV 846: Fugue"
        " / Prelude and Fugue no. 2 in C minor, BWV 847: Prelude"
    )


def chain(*levels):
    """The performed work, last of the levels, and the works above it.

    Each level is a work's ID, title and position in the one before.
    """
    works = []
    for work_id, title, position in levels:
        parents = [link(works[-1].id, works[-1].title, position)] if works else []
        works.append(work(work_id, title, parents=parents))
    return works[-1], {w.id: w for w in works[:-1]}


def test_parts_of_sets_with_their_own_numbers_are_works():
    giga, works = chain(
        ("op2", "12 sonate da camera, op. 2", None),
        ("op2no4", "Sonata da camera a trè in E minor, op. 2 no. 4", 4),
        ("g", "Sonata da camera a trè in E minor, op. 2 no. 4: Giga", 3),
    )
    tags = standard_tags(resolve(performed(giga), works).segments)
    assert (tags.work, tags.movement) == (
        ("Sonata da camera a trè in E minor, op. 2 no. 4",),
        "Giga",
    )

    suite = "Water Music Suite no. 1 in F major, HWV 348"
    andante, works = chain(
        ("hwv348-350", "Water Music, HWV 348–350", None),
        ("hwv348", suite, 1),
        ("aaa", f"{suite}: III. Allegro - Andante - Allegro", 3),
        ("an", f"{suite}: III. Allegro - Andante - Allegro: Andante", 2),
    )
    tags = standard_tags(resolve(performed(andante), works).segments)
    assert tags.work == (suite,)
    assert tags.movement == "III. Allegro - Andante - Allegro: Andante"


def test_numbers_that_movements_repeat_do_not_make_them_works():
    variation, works = chain(
        ("k359", "12 Variations, K. 374a/359", None),
        ("v1", "Variations in G major, K359: Variation I", 2),
    )
    assert standard_tags(resolve(performed(variation), works).segments).work == (
        "12 Variations, K. 374a/359",
    )
    allemande, works = chain(
        ("bwv813", "Französische Suite Nr. 2 c-Moll, BWV 813", None),
        ("a", "Französische Suite Nr. 2 c-Moll, BWV 813: I. Allemande", 1),
    )
    assert standard_tags(resolve(performed(allemande), works).segments).work == (
        "Französische Suite Nr. 2 c-Moll, BWV 813",
    )
    # Nor do acts, which have no catalog numbers
    tags = standard_tags(zauberfloete_segments(1, 4))
    assert tags.work == ("Die Zauberflöte, K. 620",)


@pytest.mark.parametrize(
    ("name", "numbers"),
    [
        ("Prelude and Fugue no. 1 in C major, BWV 846", ["bwv 846"]),
        ("Sonata da camera a trè in E minor, op. 2 no. 4", ["op 2 no 4"]),
        ("12 sonate da camera, op. 2", ["op 2"]),
        ("Fantasia in A major, TWV 40:18", ["twv 40:18"]),
        ("Sonata in E-flat major, Hob. XVI:52", ["hob xvi:52"]),
        # A key's letters, or another catalog's, after the separator
        ("Concerto in D major, TWV 51:D7", ["twv 51:d7"]),
        ("Sonata in G major, Hob. XVI:G1", ["hob xvi:g1"]),
        ("Piano Sonata in B minor, S178/R21", ["s 178/r21"]),
        ("Siegfried Idyll, WWV 103", ["wwv 103"]),
        ("Piano Sonata no. 11 in A major, K. 331", ["k 331"]),
        ("4 Impromptus, op. 90, D. 899", ["op 90", "d 899"]),
        # The name of the movement after the colon isn't a number in the set
        ("Impromptu in C minor, op. 90, D. 899: No. 1. Allegro", ["op 90", "d 899"]),
        ('Cantata, BuxWV 75a "Membra Jesu Nostri: Ad Pedes"', ["buxwv 75a"]),
        ("Sonata, op.2", ["op 2"]),
        ("Bachianas Brasileiras nº 5, W389", ["w 389"]),
        ("Suite (BWV 1007)", ["bwv 1007"]),
        ("Book I", []),
        ("Act II", []),
        ("Atto IV", []),
        ("No. 4 in E minor", []),
        ("Allegro - Andante - Allegro da capo", []),
        ("Suite in D major", []),
        ("Opus Dei", []),
        ("Sonata, op. posth.", []),
    ],
)
def test_catalog_numbers(name, numbers):
    assert _catalog_numbers(name) == numbers


# A part with a number of its own that arranges a whole work is the work

BV_B_27 = "049c7f6c-f16f-4f4f-ba8a-e626aebb6971"
BV_B_27_2 = "4d11e286-273a-3a80-b8a6-386272c3bbbc"
BV_B_27_3 = "0596a71a-8239-48c9-89ce-76f70dfaee15"
BWV_645 = "d729ebbf-c2d5-3193-a698-96ef50541fa6"
BWV_659_2 = "937fff7e-a992-3606-8fd6-5a402f581d9e"
SET_ONLY = {BV_B_27: ALL_WORKS[BV_B_27]}


def busoni_chorale(number):
    """Track 2 or 3 of Bach Nostalghia: part 3 or 2 of Busoni's BV B 27."""
    return performances(recording("bach_nostalghia", 1, number))


def test_a_part_that_arranges_a_whole_work_is_the_work():
    # A movement until the work it arranges is looked up
    resolution = resolve(busoni_chorale(2), SET_ONLY)
    assert (resolution.arranged, resolution.whole) == ({BWV_659_2}, frozenset())
    assert [s.work_index for s in resolution.segments] == [0]

    resolution = resolve(busoni_chorale(2), {**SET_ONLY, BWV_659_2: ALL_WORKS[BWV_659_2]})
    assert (resolution.arranged, resolution.whole) == (frozenset(), {BV_B_27_3})
    assert [s.work_index for s in resolution.segments] == [1]
    assert standard_tags(resolution.segments) == StandardTags(
        ("Nun komm' der Heiden Heiland, BWV 659, BV B 27/3",), work_ids=(BV_B_27_3,)
    )
    part = json.loads(to_json(resolution.segments))["segments"][0]["path"][1]
    assert part["arrangement_of"]["id"] == BWV_659_2

    # A work in a collection is a whole work: one of the Schübler Chorales
    assert ALL_WORKS[BWV_645].collections
    resolution = resolve(busoni_chorale(3), {**SET_ONLY, BWV_645: ALL_WORKS[BWV_645]})
    assert [s.work_index for s in resolution.segments] == [1]


def test_a_part_that_arranges_a_movement_stays_a_movement():
    transcription, works = chain(
        ("t", "Transcriptions from Bach", None),
        ("t1", "Prelude and Fugue in C major, BWV 846", 1),
    )
    transcription = dataclasses.replace(transcription, arranges=(link(BWV_846.id, BWV_846.title),))
    assert resolve(performed(transcription), works).arranged == {BWV_846.id}
    # The Prelude and Fugue is a part of The Well-Tempered Clavier
    resolution = resolve(performed(transcription), {**works, **WTC_WORKS})
    assert resolution.arranged == frozenset()
    assert standard_tags(resolution.segments).work == ("Transcriptions from Bach",)


def test_a_part_whose_original_failed_stays_a_movement():
    song = work("s", "Erlkönig, D. 328")
    track = [*busoni_chorale(2), *performed(song)]
    # The works performed whole wait for the works arranged
    assert resolve(track, SET_ONLY).whole == frozenset()

    resolution = resolve(track, SET_ONLY, failed=[BWV_659_2])
    assert [s.work_index for s in resolution.segments] == [0, 0]
    assert (resolution.arranged, resolution.whole) == (frozenset(), {"s"})


def test_two_arranged_parts_in_one_track_stay_in_their_set():
    resolution = resolve([*busoni_chorale(2), *busoni_chorale(3)], SET_ONLY)
    # Neither is the work, whatever it arranges, so nothing is looked up
    assert resolution.arranged == frozenset()
    assert [s.work_index for s in resolution.segments] == [0, 0]
    tags = standard_tags(resolution.segments)
    assert tags.work == ("10 Choral Preludes, BV B 27",)
    assert tags.movement == (
        "Wachet auf, ruft uns die Stimme, BWV 645, BV B 27/2"
        " / Nun komm' der Heiden Heiland, BWV 659, BV B 27/3"
    )


def test_originals_wait_for_the_paths():
    # A part's number only counts if no work above it has it
    resolution = resolve(busoni_chorale(2), {})
    assert (resolution.unknown, resolution.arranged) == ({BV_B_27}, frozenset())


# Parts of works named in recordings' titles

FIREWORKS = work("hwv351", "Music for the Royal Fireworks, HWV 351")
OUVERTURE = work(
    "i", f"{FIREWORKS.title}: I. Ouverture", parents=[link("hwv351", FIREWORKS.title, 1)]
)


def tagged(node, title, works=None, attributes=("partial",)):
    """The tags of a track of one work, by default part of it, with the given title."""
    metadata = FakeMetadata()
    tag(metadata, performed(node, attributes=attributes), works or {}, title)
    return metadata


def first_excerpt(metadata):
    """The excerpt of the first segment in the work_hierarchy JSON."""
    return json.loads(metadata[JSON_TAG])["segments"][0]["excerpt"]


def fireworks_movement(title, attributes=("partial",)):
    metadata = tagged(OUVERTURE, title, {"hwv351": FIREWORKS}, attributes)
    return metadata["movement"], first_excerpt(metadata)


@pytest.mark.parametrize(
    ("title", "excerpt"),
    [
        ("Music for the Royal Fireworks, HWV 351: Ia. Overture – Adagio", "Ia. Overture – Adagio"),
        ("Music for the Royal Fireworks: Adagio", "Adagio"),
        # Without the dash of a part running on into the next track
        ("Music for the Royal Fireworks: Ia. Overture – Adagio –", "Ia. Overture – Adagio"),
        # A number like the movement's is left out, as from its name.
        (
            "Music for the Royal Fireworks, HWV 351: I. Ouverture (Beginning)",
            "Ouverture (Beginning)",
        ),
        # Titled in another language
        ("Feuerwerksmusik: Ouvertüre (Teil 1)", "Ouvertüre (Teil 1)"),
        ("Feuerwerksmusik - Ouvertüre (Teil 1)", "Ouvertüre (Teil 1)"),
        # The work's words in another order, at the start or after the composer
        ("Royal Fireworks Music - Overture - Adagio", "Overture - Adagio"),
        ("Handel: Royal Fireworks Music - Overture - Adagio", "Overture - Adagio"),
        # Only in brackets after the work's title and the separator
        ("Music for the Royal Fireworks: (Adagio)", "(Adagio)"),
        # A list after the work's title, which is the tempos of the part
        (
            "Music for the Royal Fireworks, HWV 351: Ia. Overture – Adagio / Allegro",
            "Ia. Overture – Adagio / Allegro",
        ),
    ],
)
def test_part_of_a_movement_is_named_after_the_recording(title, excerpt):
    assert fireworks_movement(title) == (excerpt, excerpt)


@pytest.mark.parametrize(
    "title",
    [
        "Music for the Royal Fireworks, HWV 351: I. Ouverture",
        "Music for the Royal Fireworks, HWV 351: I. Ouverture –",
        "Ouverture",
        "Music for the Royal Fireworks, HWV 351",
        "Music for the Royal Fireworks: ",
        # The work's title after the separator, with something in brackets
        "Handel: Music for the Royal Fireworks (excerpt)",
        "Handel: Royal Fireworks Music (excerpt)",
        # A dash after a bracket, which adds the performer to it
        "Music for the Royal Fireworks (excerpt) - Handel",
        "Handel: Music for the Royal Fireworks (excerpt) - Handel",
        # Another work after a "/" or ";"
        "Music for the Royal Fireworks / Water Music",
        "Music for the Royal Fireworks; Water Music",
        # Only brackets after a separator that only a guess takes for the
        # end of the work's title
        "Handel - (excerpt)",
        # A list after it, which may be the works of a medley, when neither
        # the work's title nor an alias says it's the work
        "Feuerwerksmusik: Ouvertüre / Allegro",
        # A word alone that says the track is an excerpt
        "Music for the Royal Fireworks - extrait",
    ],
)
def test_titles_naming_no_part_of_the_movement(title):
    assert fireworks_movement(title) == ("Ouverture", None)


@pytest.mark.parametrize(
    ("parent_title", "title", "position"),
    [
        (
            "Années de pèlerinage : Deuxième année : Venezia e Napoli, supplément, S. 162",
            "Venezia e Napoli, S. 162: no. 1. Gondoliera",
            1,
        ),
        (
            'Die Walküre, WWV 86B: Akt III, Scene I "Hojotoho! Hojotoho!"',
            "Excerpt from Die Walküre, WWV 86B: Akt III, Scene I, Walkürenritt",
            None,
        ),
    ],
)
def test_a_recording_titled_as_its_part_names_no_part_of_it(parent_title, title, position):
    # Though the part's title doesn't start with its parent's, and would be
    # read as "<Work>: <Part>", as of a recording titled in another language
    parent = work("p", parent_title)
    part = work("m", title, parents=[link("p", parent_title, position)])
    for recording_title in (title, f"{title} –"):
        metadata = tagged(part, recording_title, {"p": parent})
        assert first_excerpt(metadata) is None


def test_part_of_a_movement_is_named_after_an_alias_of_its_work():
    # The work above the movement is looked up to find its own parent, so it
    # has its aliases: after one, a list is the tempos of the part, as after
    # the work's title
    fireworks = dataclasses.replace(FIREWORKS, aliases=("Feuerwerksmusik",))
    for title, excerpt in [
        ("Feuerwerksmusik: Ouvertüre / Allegro", "Ouvertüre / Allegro"),
        ("Feuerwerksmusik: Ouvertüre – Adagio; Allegro", "Ouvertüre – Adagio; Allegro"),
    ]:
        metadata = tagged(OUVERTURE, title, {"hwv351": fireworks})
        assert (metadata["movement"], first_excerpt(metadata)) == (excerpt, excerpt)


def test_shortened_work_title_names_no_part_of_a_movement():
    # A shortened form of the parent's title (in another word order or not)
    # leaves the movement its own name, rather than naming it "op. 77"
    concerto = work("c", "Concerto for Violin in D major, op. 77")
    allegro = work(
        "m",
        "Concerto for Violin in D major, op. 77: I. Allegro non troppo",
        parents=[link("c", concerto.title, 1)],
    )
    for title in ("Violin Concerto, op. 77", "Concerto for Violin, op. 77"):
        metadata = tagged(allegro, title, {"c": concerto})
        assert metadata["movement"] == "Allegro non troppo"
        assert first_excerpt(metadata) is None


def test_catalog_number_names_no_part_of_a_movement():
    # A catalog number the parent's title lacks leaves the movement its own
    # name, whatever separates it from the title, rather than naming it
    # "HWV 348"
    suite = work("s", "Water Music Suite no. 1 in F major")
    ouverture = work("o", f"{suite.title}: I. Ouverture", parents=[link("s", suite.title, 1)])
    for separator in (", ", ": ", " - "):
        metadata = tagged(ouverture, f"{suite.title}{separator}HWV 348", {"s": suite})
        assert metadata["movement"] == "Ouverture"
        assert first_excerpt(metadata) is None


def test_part_of_a_movement_keeps_its_title_when_work_title_word_appears_in_it():
    # "I" in "Act I. Prologue" is a single word of "I Pagliacci", not a
    # quote of the opera's title
    opera = work("p", "I Pagliacci")
    prologo = work("m", "I Pagliacci: Prologo", parents=[link("p", opera.title, 1)])
    metadata = tagged(prologo, "Pagliacci: Act I. Prologue", {"p": opera})
    assert metadata["movement"] == "Act I. Prologue"
    assert first_excerpt(metadata) == "Act I. Prologue"


def zauberfloete_passage(disc, number, title):
    """The tags of a Die Zauberflöte track as a recording of part of its number."""
    numbers = [p.work for p in performances(recording("zauberfloete", disc, number))]
    return tagged(numbers[0], title, ALL_WORKS)


@pytest.mark.parametrize(
    ("disc", "number", "title", "excerpt"),
    [
        (1, 11, "Die Zauberflöte, K. 620: Act I, Scene XIV. Monologue", "Scene XIV. Monologue"),
        (
            1,
            11,
            'Die Zauberflöte: Act I. "O ew\'ge Nacht" (Tamino, Priests)',
            '"O ew\'ge Nacht" (Tamino, Priests)',
        ),
        (
            2,
            13,
            'Die Zauberflöte: Act 2 - "Du also bist mein Bräutigam"',
            '"Du also bist mein Bräutigam"',
        ),
        # The level's word after its number, and a number of the title's
        # own after it, which isn't the part's
        (
            2,
            13,
            "Die Zauberflöte: II. Akt, 27. Auftritt (Pamina, Die drei Knaben). Pamina: “Du also"
            " bist mein Bräutigam?”",
            "27. Auftritt (Pamina, Die drei Knaben). Pamina: “Du also bist mein Bräutigam?”",
        ),
    ],
)
def test_a_part_of_a_number_is_named_without_its_act_named_again(disc, number, title, excerpt):
    # Each title names the act of Die Zauberflöte again, in its own words,
    # as "Act I" for "Akt I"
    metadata = zauberfloete_passage(disc, number, title)
    act = "Akt I" if disc == 1 else "Akt II"
    assert (metadata["movement"], first_excerpt(metadata)) == (f"{act}: {excerpt}", excerpt)


def test_a_part_named_without_a_level_above_it_names_it_once():
    # The act a part of a scene names again is in the movement once, and a
    # recording titled as the part names no excerpt, as the part's name is
    # read without the act too
    opera = work("o", WALKUERE)
    act = work("a", f"{WALKUERE}: Akt II", parents=[link("o", opera.title, 2)])
    scene = work("s", WALKUERE_SCENE, parents=[link("a", act.title, 2)])
    part = work("p", WALKUERE_PART, parents=[link("s", scene.title, 2)])
    metadata = tagged(part, part.title, {"o": opera, "a": act, "s": scene})
    assert metadata["movement"] == (
        'Akt II: Scene I "Nun zäume dein Roß, reisige Maid": “Mit tiefem Sinne … Was verlangst'
        " du?” (Wotan, Fricka)"
    )
    assert first_excerpt(metadata) is None


def test_only_the_level_by_its_own_number_is_left_out_of_a_part():
    # The act in other words is left out, but neither another act nor a
    # number in a set is the act the part is in
    opera = work("o", "Opera")
    act = work("a", "Opera: Act 2", parents=[link("o", opera.title, 2)])
    aria = work("n", "Opera: Act 2. Aria", parents=[link("a", act.title, 1)])
    works = {"o": opera, "a": act}
    for title, excerpt in [
        ("Opera: Atto 2, Aria (Part 2)", "Aria (Part 2)"),
        ("Opera: Atto 1, Aria (Part 2)", "Atto 1, Aria (Part 2)"),
        ("Opera: No. 2, Aria (Part 2)", "No. 2, Aria (Part 2)"),
    ]:
        assert first_excerpt(tagged(aria, title, works)) == excerpt


def test_tracks_of_several_works_are_not_named_after_the_recording():
    # The title names the whole track, not the part of the Ouverture in it
    bourree = work(
        "ii", f"{FIREWORKS.title}: II. Bourrée", parents=[link("hwv351", FIREWORKS.title, 2)]
    )
    in_track = [*performed(OUVERTURE, attributes=["partial"]), *performed(bourree)]
    metadata = FakeMetadata()
    title = f"{FIREWORKS.title}: Ia. Overture – Allegro / II. Bourrée"

    tag(metadata, in_track, {"hwv351": FIREWORKS}, title)

    assert metadata["movement"] == "Ouverture / Bourrée"
    assert [segment["excerpt"] for segment in json.loads(metadata[JSON_TAG])["segments"]] == [
        None,
        None,
    ]


def test_whole_movements_are_named_after_the_work():
    title = "Music for the Royal Fireworks, HWV 351: Ia. Overture – Adagio"
    assert fireworks_movement(title, attributes=("live",)) == ("Ouverture", None)


def test_part_of_a_number_keeps_its_act():
    lakme = work("lakme", "Lakmé")
    act = work("act1", "Lakmé: Acte I", parents=[link("lakme", "Lakmé", 1)])
    air = work(
        "air",
        "Lakmé: Acte I. Air « Prendre le dessin d’un bijou »",
        parents=[link("act1", act.title, 8)],
    )
    in_track = performed(air, attributes=["partial"])
    metadata = FakeMetadata()
    title = "Lakmé : Acte I. Air « Prendre le dessin d’un bijou » (Gerald)"

    tag(metadata, in_track, {"lakme": lakme, "act1": act}, title)

    assert metadata["movement"] == "Acte I: Air « Prendre le dessin d’un bijou » (Gerald)"
    assert metadata["movementnumber"] == "8"


# Sections of works without parts, named in recordings' titles


@pytest.mark.parametrize(
    ("number", "section"),
    [
        (1, "I. Lento assai – Allegro energico"),
        (2, "II. Grandioso – Recitativo"),
        (3, "III. Andante sostenuto"),
        (4, "IV. Allegro energico (Fugato) – V. Andante sostenuto – Lento assai"),
    ],
)
def test_section_of_a_work_without_parts_is_named_after_the_recording(number, section):
    # Liszt's sonata has no parts on MusicBrainz, so each track of it is
    # linked to the whole sonata as partial.
    node = recording("liszt_recital", 1, number)
    metadata = FakeMetadata()

    tag(metadata, performances(node), ALL_WORKS, node["title"])

    assert metadata["work"] == ["Sonata for Piano in B minor, S. 178"]
    assert (metadata["movement"], metadata["showmovement"]) == (section, "1")
    # MusicBrainz numbers no sections, and the title's number stays in the name
    assert {"movementnumber", "movementtotal"} <= metadata.deleted
    assert first_excerpt(metadata) == section


SONATA = work("s178", "Sonata for Piano in B minor, S. 178")


def sonata_section(title, attributes=("partial",)):
    return tagged(SONATA, title, attributes=attributes).get("movement")


@pytest.mark.parametrize(
    ("title", "section"),
    [
        # Titled as MusicBrainz titles the work
        ("Sonata for Piano in B minor, S. 178: Andante sostenuto", "Andante sostenuto"),
        # Titled in another language
        ("Klaviersonate h-Moll - Andante sostenuto", "Andante sostenuto"),
        ("Klaviersonate (Liszt): Andante sostenuto", "Andante sostenuto"),
        # After the composer
        ("Liszt: Sonata for Piano in B minor, S. 178: Andante sostenuto", "Andante sostenuto"),
        ("Liszt: Sonata for Piano in B minor - Andante sostenuto", "Andante sostenuto"),
        ("Liszt: Sonata for Piano in B minor (1853): Andante sostenuto", "Andante sostenuto"),
        ("Liszt: Piano Sonata in B minor (1853): Andante sostenuto", "Andante sostenuto"),
        # A dash before a colon, as more often the composer's than the work's
        ("Liszt - Klaviersonate h-Moll: Andante sostenuto", "Andante sostenuto"),
        # Only in brackets after the work's title and the separator
        ("Piano Sonata in B minor, S. 178: [Recapitulation]", "[Recapitulation]"),
        # Searle's and Raabe's catalog numbers, joined by a "/", which is
        # no list before a colon or a dash
        ("Piano Sonata in B minor, S178/R21: Lento assai", "Lento assai"),
        ("Klaviersonate h-Moll, S178/R21 - Lento assai", "Lento assai"),
        ("Klaviersonate h-Moll, S178/R21: Lento assai", "Lento assai"),
        # A lettered part after ": " isn't read as a catalog number ("B.")
        ("Klaviersonate h-Moll: B. 1. Allegro", "B. 1. Allegro"),
        # After a comma
        (
            "Sonata in B Minor, Part 1: Lento assai - allegro energico",
            "Part 1: Lento assai - allegro energico",
        ),
        # The work's words in another order: the comma ends its title, not
        # the dash, which joins two tempos of the section
        (
            "Piano Sonata in B minor S 178, Andante sostenuto - Quasi Adagio",
            "Andante sostenuto - Quasi Adagio",
        ),
        ("Liszt: Piano Sonata in B minor: Andante sostenuto", "Andante sostenuto"),
        # A number of the work's before the dash, after "op." or "Nr."
        ("Sonate op. 1. Andante - Allegro", "Allegro"),
        # The dash of a section running on into the next track, in any form
        ("Sonata: Lento assai -", "Lento assai"),
        ("Sonata: Lento assai —", "Lento assai"),
        # The title of the whole work, which names no section
        ("Sonata for Piano in B minor, S. 178", None),
        ("Sonata for Piano in B minor, S. 178 –", None),
        ("Klaviersonate", None),
        # A part number before the first dash, which may start the section,
        # the dash joining two of its tempos, or not
        ("Sonate en Si Mineur 1. Lento Assai - Allegro energico", None),
        ("Sonate h-Moll, Konzert am 15. Mai - Andante", None),
    ],
)
def test_sections_named_by_titles(title, section):
    assert sonata_section(title) == section


@pytest.mark.parametrize(
    ("work_title", "section"),
    [
        ("Introduction and Allegro", "Introduction"),
        ("Introduction and Allegro", "Allegro"),
        ("Variations on a Theme by Haydn, op. 56a", "Theme"),
    ],
)
def test_sections_after_the_whole_title_may_repeat_its_words(work_title, section):
    # Not words of the work's title the recording's title left out, as it
    # quotes it all before them
    metadata = tagged(work("w", work_title), f"{work_title}: {section}")
    assert metadata["movement"] == section


@pytest.mark.parametrize(
    ("work_title", "title", "section"),
    [
        (
            "Till Eulenspiegels lustige Streiche",
            "Till Eulenspiegels lustige Streiche, op. 28: Epilog",
            "Epilog",
        ),
        (
            "Till Eulenspiegels lustige Streiche",
            "Till Eulenspiegels lustige Streiche, op. 28:Epilog",
            "Epilog",
        ),
        (
            "Till Eulenspiegels lustige Streiche",
            "Till Eulenspiegels lustige Streiche, op. 28\u2013Epilog",
            "Epilog",
        ),
        (
            "Till Eulenspiegels lustige Streiche",
            "Till Eulenspiegels lustige Streiche, op. 28 (1895): Epilog",
            "Epilog",
        ),
        (
            "Till Eulenspiegels lustige Streiche",
            "Till Eulenspiegels lustige Streiche, op. 28 (1895): Epilog (live)",
            "Epilog (live)",
        ),
        (
            "Till Eulenspiegels lustige Streiche",
            "Till Eulenspiegels lustige Streiche, op. 28, TrV 171: II. Tills Streiche",
            "II. Tills Streiche",
        ),
        # Numbers at the end are the section's after the work's: the bars,
        # though "m." is also Marnat's catalog of Ravel
        (
            "Till Eulenspiegels lustige Streiche",
            "Till Eulenspiegels lustige Streiche, op. 28: Epilog, m. 600–657",
            "Epilog, m. 600–657",
        ),
        # A lettered part after ": " stays intact, not read as a catalog number
        ("Symphony", "Symphony: B. 1. Allegro", "B. 1. Allegro"),
        # After a shortened form of the work's title
        ("Sinfonie Nr. 7 C-Dur", "Sinfonie Nr. 7, op. 105: Adagio", "Adagio"),
        # The section's own number, though the numbers have it too
        (
            "Piano Sonata no. 1 in F minor",
            "Piano Sonata no. 1 in F minor, op. 2 no. 1: 1. Allegro",
            "1. Allegro",
        ),
        (
            "Piano Sonata no. 1 in F minor",
            "Piano Sonata no. 1, op. 2 no. 1: 2. Adagio",
            "2. Adagio",
        ),
    ],
)
def test_catalog_numbers_the_title_lacks_are_the_works_not_the_sections(work_title, title, section):
    # MusicBrainz's title has no "op. 28", so it isn't quoted with the title
    assert tagged(work("w", work_title), title)["movement"] == section


def test_hyphen_inside_a_word_is_no_separator_before_a_section():
    # "B-dur" for "B-flat major", which MusicBrainz writes with the hyphen U+2010:
    # the section follows the colon, not the hyphen
    fugue = work("w", "Große Fuge for String Quartet in B\u2010flat major, op. 133")
    metadata = tagged(fugue, "Große Fuge B-dur, Op. 133: b. Meno mosso e moderato")
    assert metadata["movement"] == "b. Meno mosso e moderato"


@pytest.mark.parametrize(
    ("work_title", "title", "section"),
    [
        # A word of the work's title inside brackets doesn't quote the work
        (
            "Piano Concerto no. 1 in B-flat minor, op. 23",
            "Klavierkonzert Nr. 1: I. Allegro (Piano, Orchestra)",
            "I. Allegro (Piano, Orchestra)",
        ),
        # Nor does a single word of a longer work's title
        (
            "Prelude and Fugue in C major, BWV 846",
            "Wohltemperiertes Klavier: I. Prelude - part 1",
            "I. Prelude - part 1",
        ),
        (
            "Prelude and Fugue in C major, BWV 846",
            "Wohltemperiertes Klavier: I. Prelude (Part 1)",
            "I. Prelude (Part 1)",
        ),
    ],
)
def test_sections_in_another_language_keep_words_shared_with_the_work_title(
    work_title, title, section
):
    assert tagged(work("w", work_title), title)["movement"] == section


@pytest.mark.parametrize(
    "title",
    [
        "Suite (live, 1961: Proms)",
        # Around the work's title, after other words or not
        "(Suite: Allegro)",
        "Handel - (Suite: Allegro)",
    ],
)
def test_separators_in_brackets_name_no_part_of_a_movement(title):
    suite = work("s", "Suite")
    overture = work("o", "Suite: I. Ouverture", parents=[link("s", "Suite", 1)])
    metadata = tagged(overture, title, {"s": suite})
    assert first_excerpt(metadata) is None
    assert metadata["movement"] == "Ouverture"


@pytest.mark.parametrize(
    ("work_title", "title"),
    [
        # A shortened form of the work's title
        ("Sinfonie Nr. 7 C-Dur, op. 105", "Sinfonie Nr. 7 C-Dur"),
        ("Symphony no. 7 in C major, op. 105", "Symphony no. 7, op. 105"),
        # and the words it left out, after its last one
        ("Symphony no. 7 in C major, op. 105", "Symphony No. 7, Op. 105 - C major"),
        ("Symphony no. 7 in C major, op. 105", "Symphony No. 7, op. 105, in C major"),
        ("Piano Sonata in E-flat major, Hob. XVI:52", "Piano Sonata, Hob. XVI:52 - E-flat major"),
        ("Sonata for Piano in B minor, S. 178", "Sonata for Piano, S. 178"),
        # A catalog number the work's title lacks, however it's written
        ("Boléro", "Boléro, M. 81"),
        ("Boléro", "Boléro, M81"),
        ("Piano Sonata no. 3 in C major", "Piano Sonata no. 3 in C major, op. 2/3"),
        # whatever separates it from the title
        ("Boléro", "Boléro: M. 81"),
        ("Boléro", "Boléro - M. 81"),
        ("Till Eulenspiegels lustige Streiche", "Till Eulenspiegels lustige Streiche - Op. 28"),
        # and its number in a set, in any language
        ("Klaviersonate Nr. 3 C-Dur", "Klaviersonate Nr. 3 C-Dur, op. 2 Nr. 3"),
        ("Sonate pour piano en ut majeur", "Sonate pour piano en ut majeur, op. 2 n° 3"),
        # The work after the separator, not before it
        ("Sonata for Piano in B minor, S. 178", "Liszt: Piano Sonata in B minor"),
        ("Yesterday", "Medley: Yesterday / Hey Jude"),
        # A separator in brackets
        ("Yesterday", "Yesterday (live, 1965-08-15: Shea Stadium)"),
        (
            "Sonata for Piano in B minor, S. 178",
            "Sonata for Piano in B minor, S. 178 (live, 1961: Carnegie Hall)",
        ),
        # or around the work's title, after other words or not
        ("Yesterday", "(Yesterday: Live at Shea Stadium)"),
        ("Yesterday", "Beatles - (Yesterday: Live at Shea Stadium)"),
        ("Yesterday", "Beatles: [Yesterday - live]"),
        # or after words of the work's title in brackets
        ("Piano Sonata, op. 1", "Piano Sonata (op. 1 - live)"),
        ("Sonata for Piano in B minor, S. 178", "Sonata for Piano (S. 178 - Carnegie Hall)"),
        # The work after the separator, with something in brackets
        ("Bohemian Rhapsody", "Opening: Bohemian Rhapsody (stage intro)"),
        ("Bohemian Rhapsody", "Marvin’s SFX - “Bohemian Rhapsody” (sample)"),
        ("Boléro", "Ten - Bolero (short version)"),
        ("Sonata for Piano in B minor, S. 178", "Liszt: Piano Sonata in B minor (excerpt)"),
        # A dash after a bracket, which adds the performer or the version
        ("Boléro", "Boléro (excerpt) - Maurice Ravel"),
        ("Boléro", "Ravel: Boléro (excerpt) - Maurice Ravel"),
        ("Yesterday", "Yesterday (Live) - 2009 Remaster"),
        ("Yesterday", "Yesterday {Live} - 2009 Remaster"),
        ("Yesterday", "Beatles: Yesterday (Live) - 2009 Remaster"),
        ("Boléro", "Boléro, M. 81 (live) - 2009 Remaster"),
        ("Boléro", "Boléro, M. 81 (live) – 2009 Remaster"),
        # A number before a dash: a track's, a composer's initial or a book's
        ("Bohemian Rhapsody", "Track 1. Bohemian Rhapsody - 2011 Remaster"),
        ("Symphony no. 3", "Charles V. Stanford - Symphony no. 3"),
        ("Prelude and Fugue in C major, BWV 846", "Wohltemperiertes Klavier I. Präludium - Fuge"),
        # Only brackets after a catalog number the work's title lacks
        ("Boléro", "Boléro, M. 81 (excerpt)"),
        ("Boléro", "Boléro, M. 81 [Excerpt]"),
        # or after words before it, which are part of the work's title
        (
            "An der schönen blauen Donau, op. 314",
            "An der schönen, blauen Donau, Walzer, Op. 314 [Excerpt]",
        ),
        # or after a separator that only a guess takes for the end of the
        # work's title
        ("Yesterday", "Beatles - (live)"),
        ("Yesterday", "Beatles - [Live at Shea Stadium]"),
        # A hyphen inside a word, which is no separator
        (
            "Prélude à l’après\u2010midi d’un faune, L. 86, CD 87",
            "Prélude à l'après-midi d'un faune (extrait)",
        ),
        ("Siegfried Idyll, WWV 103", "Siegfried-Idyll (Exc.)"),
        ("Boléro", "Bolero-Kurzfassung"),
        # A word alone after the separator that says the track is an excerpt,
        # after the work's title or another
        ("Boléro", "Boléro - extrait"),
        ("An der schönen blauen Donau, op. 314", "On the Beautiful, Blue Danube: Excerpt"),
    ],
)
def test_titles_naming_only_the_work_name_no_section(work_title, title):
    metadata = tagged(work("w", work_title), title)
    assert "movement" in metadata.deleted
    assert first_excerpt(metadata) is None


def test_a_word_for_an_excerpt_before_the_separator_leaves_the_section():
    metadata = tagged(
        work("w", "Sinfonia nro 7 C-duuri, op. 105"),
        "Symphony No. 7 in C major Op. 105 (excerpt): Vivace - Presto - Adagio",
    )
    assert metadata["movement"] == "Vivace - Presto - Adagio"


@pytest.mark.parametrize(
    ("work_title", "title"),
    [
        # Another song after the work, not a section of it
        ("Yesterday", "Yesterday / Michelle"),
        ("Whole Lotta Love", "Whole Lotta Love/Ramble On"),
        ("Yesterday", "Yesterday; Hey Jude"),
        # after a catalog number the work's title lacks too
        ("Boléro", "Boléro, M. 81 / La Valse"),
        ("Boléro", "Boléro, M. 81/La Valse"),
        ("Boléro", "Boléro, M. 81; La Valse"),
        # The work among the songs after the separator
        ("Yesterday", "Medley: Yesterday (live) / Hey Jude"),
        ("Hey Jude", "Medley: Yesterday / Hey Jude"),
        ("Hey Jude", "Medley: Yesterday / Hey Jude (live)"),
        ("Hey Jude", "Medley: Yesterday / Hey Jude / Let It Be"),
        # The work's title after the composer and a word that isn't the work's
        ("Suite no. 1 in G major, BWV 1007", "Bach: Cello Suite no. 1 - Prelude"),
        # A ";" or "/" before the separator: what follows it may be the start
        # of the section, the dash joining two of its tempos, or another work
        (
            "Sinfonia nro 7 C-duuri, op. 105",
            "Symphony No. 7 in C major Op. 105; Vivacissimo - Adagio -",
        ),
        ("Michelle", "Yesterday / Michelle - Live"),
        ("Michelle", "Yesterday / Michelle: Live"),
        # A list after the separator, when what's before it isn't the work:
        # the works of a medley
        (
            "An der schönen blauen Donau, op. 314",
            "Viennese Waltz Medley: Blue Danube / Vienna Blood / Gipsy Baron",
        ),
        (
            "Le Sacre du printemps",
            "The Fall and Rise: Sun King / The Rite of Spring / Exit Music (For a Film)",
        ),
        # or the tempos of a section, after the work by a name MusicBrainz
        # doesn't give it (see test_sections_named_after_another_name_of_the_work)
        (
            "Sinfonia nro 7 C-duuri, op. 105",
            "Symphony no. 7 in C, op. 105: II. Vivacissimo; Adagio",
        ),
    ],
)
def test_titles_naming_more_than_the_work_and_a_section_name_no_section(work_title, title):
    metadata = tagged(work("w", work_title), title)
    assert "movement" in metadata.deleted
    assert first_excerpt(metadata) is None


def with_aliases(title, *aliases):
    """A work with other names on MusicBrainz, as when it's performed whole and looked up."""
    return dataclasses.replace(work("w", title), aliases=aliases)


DANUBE = with_aliases(
    "An der schönen blauen Donau, op. 314",
    "On the Beautiful Blue Danube",
    "Blue Danube Waltz",
    "Waltz No. 1 (Blue Danube Op. 314)",
    "Strauss - Blue Danube Waltz",
)
SORCERER = with_aliases("L’Apprenti sorcier", "The Sorcerer's Apprentice")


@pytest.mark.parametrize(
    ("node", "title"),
    [
        # A film, then the work by one of its other names
        (SORCERER, "Fantasia 2000: The Sorcerer's Apprentice (excerpt)"),
        (DANUBE, "2001: The Beautiful Blue Danube Waltz (excerpt)"),
        # The work by one of its other names, then another separator: only
        # the work's own title is taken off the front of a section
        (SORCERER, "Fantasia 2000: The Sorcerer's Apprentice - Excerpt"),
        (SORCERER, "Dukas: The Sorcerer's Apprentice: Part 1"),
        # A medley starting with the work by a name shortened from an alias,
        # after a word that starts another alias
        (DANUBE, "Waltz: Blue Danube / Vienna Blood / Gipsy Baron"),
        # The work by one of its other names, after another shortened to a
        # word: only that name's words would name a section after it
        (DANUBE, "Waltz: On the Beautiful Blue Danube (excerpt)"),
        # A single word of a longer name before the separator isn't the
        # work: the composer, before a medley that doesn't name it
        (DANUBE, "Strauss: Wiener Blut / Kaiserwalzer / Rosen aus dem Süden"),
    ],
)
def test_titles_naming_the_work_by_another_name_name_no_section(node, title):
    metadata = tagged(node, title)
    assert "movement" in metadata.deleted
    assert first_excerpt(metadata) is None


@pytest.mark.parametrize(
    ("work_title", "title"),
    [
        ("L’Apprenti sorcier", "Fantasia 2000: The Sorcerer's Apprentice (excerpt)"),
        ("An der schönen blauen Donau, op. 314", "2001: The Beautiful Blue Danube Waltz (excerpt)"),
        ("An der schönen blauen Donau, op. 314", "Waltz: On the Beautiful Blue Danube (excerpt)"),
    ],
)
def test_excerpts_of_a_work_by_a_name_not_known_name_no_section(work_title, title):
    # The work without its aliases, as when its lookup failed: what follows
    # the separator, ending in "(excerpt)", is still taken for the work
    metadata = tagged(work("w", work_title), title)
    assert "movement" in metadata.deleted
    assert first_excerpt(metadata) is None


@pytest.mark.parametrize(
    ("node", "title", "section"),
    [
        # A name MusicBrainz doesn't give the work is still taken for it
        (
            SORCERER,
            "Der Zauberlehrling: Hilferufe (Takt 695 – 735)",
            "Hilferufe (Takt 695 – 735)",
        ),
        # After an alias, its words name a section, as after the work's title
        (
            with_aliases("Till Eulenspiegels lustige Streiche", "Till Eulenspiegel’s Merry Pranks"),
            "Till Eulenspiegel's Merry Pranks: Till's Pranks",
            "Till's Pranks",
        ),
        # A list after an alias, shortened or not, is the tempos of a section
        (
            with_aliases("Sinfonia nro 7 C-duuri, op. 105", "Symphony no. 7 in C major, op. 105"),
            "Symphony no. 7 in C, op. 105: II. Vivacissimo; Adagio",
            "II. Vivacissimo; Adagio",
        ),
        # An alias that's a track's title, section and all, doesn't hide the
        # section of another track
        (
            with_aliases(
                "Sonata for Piano in B minor, S. 178",
                "Piano Sonata in B minor, S. 178: Andante sostenuto",
            ),
            "Klaviersonate h-Moll - Andante sostenuto",
            "Andante sostenuto",
        ),
    ],
)
def test_sections_named_after_another_name_of_the_work(node, title, section):
    assert tagged(node, title)["movement"] == section


@pytest.mark.parametrize("title", ["? (live)", "Prelude (part 1)"])
def test_nothing_quotes_a_title_without_a_word(title):
    # A song titled "?" has no word for a recording's title to quote, as
    # the work or as the parent of a movement
    assert first_excerpt(tagged(work("w", "?"), title)) is None
    prelude = work("m", "?: I. Prelude", parents=[link("w", "?", 1)])
    assert first_excerpt(tagged(prelude, title, {"w": work("w", "?")})) is None


def test_title_of_a_work_with_a_colon_names_no_section():
    # A movement linked to a work of its own, which isn't part of the suite
    prelude = work("p", "Suite no. 1 in G major, BWV 1007: I. Prélude")
    metadata = tagged(prelude, "Suite No. 1 in G major, BWV 1007: I. Prélude –")
    assert first_excerpt(metadata) is None
    # Read from the work's title instead (see title_tags)
    assert metadata["movement"] == "Prélude"


@pytest.mark.parametrize(
    ("title", "movement"),
    [
        ("Suite no. 1 in G major, BWV 1007: I. Prélude: Coda", "Prélude: Coda"),
        ("Suite no. 1 in G major, BWV 1007: I. Prélude (Part 1)", "Prélude (Part 1)"),
        # A title naming only the movement
        ("Suite no. 1 in G major, BWV 1007: I. Prélude –", "Prélude"),
        # After the composer
        ("Bach: Suite no. 1 in G major, BWV 1007: I. Prélude: Coda", "Prélude: Coda"),
        # Titled in another language
        ("Cellosuite Nr. 1: Prélude (Teil 1)", "Prélude (Teil 1)"),
        # The suite's title further on, after the composer and "Cello": the
        # movement isn't named after the rest of the title
        ("Bach: Cello Suite no. 1 - Prelude - part 1", "Prélude"),
    ],
)
def test_part_of_a_movement_read_from_titles_is_named_as_if_linked(title, movement):
    # The prelude, linked to a work of its own, is tagged as it would be if
    # MusicBrainz linked it to the suite, keeping the work the suite's
    # other movements have
    suite = "Suite no. 1 in G major, BWV 1007"
    unlinked, linked = first_movement_tags(suite, f"{suite}: I. Prélude", title)
    assert unlinked == linked == ([suite], movement, "1")


@pytest.mark.parametrize(
    ("title", "movement"),
    [
        ("Symphony no. 4 in B-flat major, op. 60: I. Adagio", "Adagio"),
        ("Symphony no. 4 in B-flat major, op. 60: I. Allegro vivace –", "Allegro vivace"),
    ],
)
def test_part_of_a_movement_read_from_titles_may_repeat_its_words(title, movement):
    # The first movement, split into its introduction and the Allegro.
    # Neither track's title has a word the movement's lacks, so neither
    # names a section of the movement as a work of its own (see _section),
    # but each names a part of it, as a movement of the symphony.
    symphony = "Symphony no. 4 in B-flat major, op. 60"
    first = f"{symphony}: I. Adagio – Allegro vivace"
    unlinked, linked = first_movement_tags(symphony, first, title)
    assert unlinked == linked == ([symphony], movement, "1")


def first_movement_tags(work_title, movement_title, title):
    """The work and movement tags of a track of part of a work's first movement.

    Twice: with the movement linked to a work of its own, and linked to
    the work as its first part.
    """

    def tags(movement, works):
        metadata = tagged(movement, title, works)
        return metadata["work"], metadata["movement"], metadata["movementnumber"]

    parent = {"w": work("w", work_title)}
    unlinked = tags(work("m", movement_title), {})
    linked = tags(work("m", movement_title, parents=[link("w", work_title, 1)]), parent)
    return unlinked, linked


def test_whole_works_have_no_section():
    title = "Sonata for Piano in B minor, S. 178: Andante sostenuto"
    assert sonata_section(title, attributes=("live",)) is None


def test_section_of_a_part_that_is_the_work_has_no_number():
    # "Nun komm' der Heiden Heiland, BWV 659, BV B 27/3" is the work, though
    # it's part 3 of BV B 27.
    partial = [dataclasses.replace(p, attributes=("partial",)) for p in busoni_chorale(2)]
    metadata = FakeMetadata()

    tag(metadata, partial, ALL_WORKS, "Nun komm' der Heiden Heiland, BWV 659, BV B 27/3: Opening")

    assert metadata["work"] == ["Nun komm' der Heiden Heiland, BWV 659, BV B 27/3"]
    assert metadata["movement"] == "Opening"
    assert {"movementnumber", "movementtotal"} <= metadata.deleted


# Writing tags


def test_apply_tags():
    metadata = FakeMetadata()
    in_track = performances(recording("bach_keyboard_suites", 1, 4))
    segments = resolve(in_track, ALL_WORKS).segments

    apply_tags(metadata, segments, performed=in_track)

    assert metadata["work"] == ["Ouvertüre nach französischer Art h-Moll, BWV 831"]
    assert metadata["movement"] == "Passepied I / Passepied II"
    assert metadata["movementnumber"] == "5"
    assert metadata["movementtotal"] == "11"
    assert metadata["showmovement"] == "1"
    assert json.loads(metadata[JSON_TAG]) == json.loads(to_json(segments))
    assert metadata.deleted == set()


#: As Picard's asciipunct converts the punctuation of these fixtures
ASCII_PUNCTUATION = str.maketrans({"–": "-", "„": '"', "“": '"', "”": '"'})


def ascii_punctuation(text):
    return text.translate(ASCII_PUNCTUATION)


def test_apply_tags_converts_the_text_it_writes():
    # The dash of the section a title names, as "Piano Sonata in B minor,
    # S. 178: II. Grandioso – Recitativo –" does
    metadata = FakeMetadata()
    node = recording("liszt_recital", 1, 2)
    in_track = performances(node)
    tag(metadata, in_track, ALL_WORKS, node["title"], convert=ascii_punctuation)
    assert metadata["movement"] == "II. Grandioso - Recitativo"
    # The work_hierarchy tag's too, so they still match
    assert first_excerpt(metadata) == metadata["movement"]

    # Quotes, which the JSON then escapes
    in_track = performances(recording("zauberfloete", 1, 2))
    tag(metadata, in_track, ALL_WORKS, convert=ascii_punctuation)
    movement = 'Akt I: No. 1 Introduktion "Zu Hilfe! Zu Hilfe!" (Tamino, Damen)'
    assert metadata["movement"] == movement
    number = json.loads(metadata[JSON_TAG])["segments"][0]["path"][-1]
    assert number["title"] == (
        'Die Zauberflöte: Akt I. No. 1 Introduktion "Zu Hilfe! Zu Hilfe!" (Tamino, Damen)'
    )


def test_workid_variable_has_the_ids_of_the_works():
    # The suite's, though musicbrainz_workid has its two movements'
    metadata = FakeMetadata()
    tag(metadata, performances(recording("bach_keyboard_suites", 1, 4)), ALL_WORKS)
    assert metadata[WORK_ID_VARIABLE] == ["13c7fae5-83ee-4a34-be2f-efbf7a0e6639"]

    # Several works, in the order of the work tag
    songs = performed(work("d328", "Erlkönig, D. 328"), work("d257", "Heidenröslein, D. 257"))
    tag(metadata, songs, {})
    assert (metadata["work"], metadata[WORK_ID_VARIABLE]) == (
        ["Erlkönig, D. 328", "Heidenröslein, D. 257"],
        ["d328", "d257"],
    )

    # One for each, though two works have the same title
    medley = performed(work("gounod", "Ave Maria"), work("vavilov", "Ave Maria"))
    tag(metadata, medley, {})
    assert (metadata["work"], metadata[WORK_ID_VARIABLE]) == (
        ["Ave Maria", "Ave Maria"],
        ["gounod", "vavilov"],
    )

    # A work read from a title isn't one on MusicBrainz
    prelude = work("p", "Suite for Cello Solo no. 1 in G major, BWV 1007: I. Prélude")
    tag(metadata, performed(prelude), {})
    assert metadata["work"] == ["Suite for Cello Solo no. 1 in G major, BWV 1007"]
    assert WORK_ID_VARIABLE in metadata.deleted

    # Nor is there one without works
    metadata[WORK_ID_VARIABLE] = ["stale"]
    apply_tags(metadata, [], "Yesterday", performed=[])
    assert WORK_ID_VARIABLE in metadata.deleted


def test_apply_tags_without_movement_removes_movement_tags():
    metadata = FakeMetadata()
    tag(metadata, performed(work("s", "Erlkönig")), {})
    assert metadata["work"] == ["Erlkönig"]
    assert metadata.deleted == {"movement", "movementnumber", "movementtotal", "showmovement"}


def test_apply_tags_without_works_removes_tags_but_keeps_work():
    metadata = FakeMetadata()
    apply_tags(metadata, (), performed=())
    assert metadata.deleted == {
        JSON_TAG,
        "movement",
        "movementnumber",
        "movementtotal",
        "showmovement",
        WORK_ID_VARIABLE,
    }


def test_json_format():
    segments = resolve(performances(recording("zauberfloete", 1, 2)), ALL_WORKS).segments

    document = json.loads(to_json(segments))

    assert document["version"] == 1
    [segment] = document["segments"]
    assert (segment["work_index"], segment["attributes"], segment["excerpt"]) == (0, [], None)
    opera, act, number = segment["path"]
    assert opera == {
        "id": "e208c5f5-5d37-3dfc-ac0b-999f207c9e46",
        "title": "Die Zauberflöte, K. 620",
        "name": "Die Zauberflöte, K. 620",
        "type": "Opera",
        "position": None,
        "number": None,
        "numeral": None,
        "part_total": 3,
        "part_attributes": [],
        "collections": [],
        "composers": [
            {
                "id": "b972f589-fb0e-474e-b64a-803b0364fa75",
                "name": "Wolfgang Amadeus Mozart",
                "sort_name": "Mozart, Wolfgang Amadeus",
                "date": "1791",
            }
        ],
        "writers": [],
        "arrangers": [],
        "disambiguation": "",
        "arrangement_of": None,
        # The fixtures are saved without aliases
        "aliases": None,
        "keys": [],
    }
    assert (act["name"], act["position"], act["part_total"]) == ("Akt I", 2, 31)
    assert act["part_attributes"] == ["act"]
    assert (number["position"], number["part_total"]) == (1, 0)
    # "No. 1" is part of the name, not a numeral removed from it.
    assert (number["number"], number["numeral"]) == (1, None)


def test_json_gives_the_numerals_removed():
    segments = resolve(performances(recording("bach_keyboard_suites", 1, 4)), ALL_WORKS).segments
    movements = [json.loads(to_json(segments))["segments"][i]["path"][-1] for i in (0, 1)]
    assert [(m["name"], m["number"], m["numeral"]) for m in movements] == [
        ("Passepied I", 5, "V"),
        ("Passepied II", 6, "VI"),
    ]


def test_json_number_without_position_is_read_from_the_title():
    mass = work("m", "Mass", parts=[link("g", "Mass: II. Gloria")])
    gloria = work("g", "Mass: II. Gloria", parents=[link("m", "Mass")])
    [segment] = resolve(performed(gloria), {"m": mass}).segments
    node = segment.to_json()["path"][-1]
    assert (node["position"], node["number"], node["numeral"]) == (None, 2, "II")


PARTITA = "20a652f5-4b08-42fe-a036-dcd933885460"
PARTITA_TITLE = "Violin Partita no. 2 in D minor, BWV 1004"


def arrangement_rel(work_id, title, direction, disambiguation=""):
    return {
        "type": "arrangement",
        "direction": direction,
        "target-type": "work",
        "attributes": [],
        "work": {"id": work_id, "title": title, "disambiguation": disambiguation},
    }


def test_catch_alls_for_arrangements_are_spelled_many_ways():
    for text in (
        "catch-all for arrangements",
        "catch all for arrangements",
        "catch\u2010all for arrangements",
        "Catch-All for Arrangements",
    ):
        assert is_catch_all(text), text
    for text in ("", "for two pianos, Busoni", "catch-all for recordings"):
        assert not is_catch_all(text), text


def test_an_arrangement_names_the_work_it_arranges():
    # MusicBrainz's catch-all for the arrangements of a partita, which a
    # recording of its Chaconne on the lute is linked to
    catch_all = WorkInfo.from_json({
        "id": "42419947-4c5a-4623-a4fd-a9cd61611884",
        "title": PARTITA_TITLE,
        "disambiguation": "catch-all for arrangements",
        "relations": [
            arrangement_rel(PARTITA, PARTITA_TITLE, "backward"),
            {
                "type": "parts",
                "direction": "forward",
                "target-type": "work",
                "ordering-key": 5,
                "attributes": [],
                "work": {
                    "id": "c9f2776f-69e4-4f55-9a19-223a0c05ba2a",
                    "title": f"{PARTITA_TITLE}: V. Chaconne",
                },
            },
        ],
    })
    arranged = catch_all.arrangement_of
    assert arranged is not None
    assert arranged.id == PARTITA
    assert catch_all.disambiguation == "catch-all for arrangements"

    chaconne = work(
        "c9f2776f-69e4-4f55-9a19-223a0c05ba2a",
        f"{PARTITA_TITLE}: V. Chaconne",
        parents=[link(catch_all.id, PARTITA_TITLE, 5)],
    )
    segments = resolve(performed(chaconne), {catch_all.id: catch_all}).segments
    partita, part = json.loads(to_json(segments))["segments"][0]["path"]
    assert partita["arrangement_of"] == {"id": PARTITA, "title": PARTITA_TITLE}
    assert partita["disambiguation"] == "catch-all for arrangements"
    assert (part["arrangement_of"], part["disambiguation"]) == (None, "")

    # An arrangement of its own, with what it is in its disambiguation
    busoni = WorkInfo.from_json({
        "id": "b",
        "title": "Chaconne",
        "disambiguation": "for piano, Busoni",
        "relations": [arrangement_rel(PARTITA, PARTITA_TITLE, "backward")],
    })
    arranged = busoni.arrangement_of
    assert arranged is not None
    assert arranged.title == PARTITA_TITLE

    # The original, which others arrange, isn't one
    original = WorkInfo.from_json({
        "id": PARTITA,
        "title": PARTITA_TITLE,
        "relations": [arrangement_rel(catch_all.id, PARTITA_TITLE, "forward")],
    })
    assert original.arrangement_of is None


def test_an_original_linked_to_its_catch_all_is_not_an_arrangement():
    # The Marsch der Priester is linked as an arrangement of its own
    # catch-all for arrangements, the wrong way round
    [performance] = performances(recording("zauberfloete", 2, 1))
    march = performance.work
    assert [is_catch_all(link.disambiguation) for link in march.arranges] == [True]
    assert march.arrangement_of is None

    segments = resolve([performance], ALL_WORKS).segments
    path = json.loads(to_json(segments))["segments"][0]["path"]
    assert path[-1]["arrangement_of"] is None


def test_json_includes_collections():
    segments = resolve(performances(recording("bach_keyboard_suites", 1, 9)), ALL_WORKS).segments
    partita = json.loads(to_json(segments))["segments"][0]["path"][0]
    assert partita["collections"] == [
        {
            "id": "3c1d42c1-0cdc-402e-8a0b-771b79c60742",
            "title": "6 Partitas, BWV 825-830",
            "position": 1,
        }
    ]


def test_json_includes_composers():
    segments = resolve(performances(recording("bach_keyboard_suites", 1, 4)), ALL_WORKS).segments
    bach = [
        {
            "id": "24f1766e-9635-4d58-a4d4-9413f9f98a4c",
            "name": "Johann Sebastian Bach",
            "sort_name": "Bach, Johann Sebastian",
            "date": None,
        }
    ]
    for segment in json.loads(to_json(segments))["segments"]:
        # The performed movements come from the release, the suite from its lookup
        assert [node["composers"] for node in segment["path"]] == [bach, bach]


def test_json_includes_keys():
    segments = resolve(performances(recording("bach_keyboard_suites", 1, 4)), ALL_WORKS).segments
    for segment in json.loads(to_json(segments))["segments"]:
        # In English, though the suite's title is German. Its movements
        # aren't looked up, and the release gives no work's keys.
        assert [node["keys"] for node in segment["path"]] == [["B minor"], None]

    # Empty for a work looked up that has none, as the opera and the number
    # here
    segments = resolve(performances(recording("zauberfloete", 1, 2)), ALL_WORKS).segments
    opera, _, number = json.loads(to_json(segments))["segments"][0]["path"]
    assert (opera["keys"], number["keys"]) == ([], [])

    # Unknown for a work not looked up, as the act here
    segments = resolve(performances(recording("zauberfloete", 1, 2)), {}).segments
    act, number = json.loads(to_json(segments))["segments"][0]["path"]
    assert (act["keys"], number["keys"]) == (None, None)


def test_json_gives_the_keys_of_a_work_performed_whole_once_looked_up():
    # The release gives "Sonata for Piano in B minor, S. 178" no key; its
    # lookup gives "B minor"
    performed = performances(recording("liszt_recital", 1, 1))
    for works, keys in (({}, None), (ALL_WORKS, ["B minor"])):
        [segment] = json.loads(to_json(resolve(performed, works).segments))["segments"]
        assert segment["path"][0]["keys"] == keys


def test_keys_are_read_once_each():
    def attribute(type, value):
        return {"type": type, "value": value}

    node = {
        "id": "w",
        "title": "Prelude and Fugue",
        "attributes": [
            attribute("Key", "E-flat minor"),
            attribute("Key", "D-sharp minor"),
            attribute("Key", "E-flat minor"),
            attribute("GEMA ID", "1234567-001"),
        ],
    }
    assert WorkInfo.from_json(node).keys == ("E-flat minor", "D-sharp minor")


def test_composers_writers_and_arrangers_are_unknown_for_works_not_looked_up():
    segments = resolve(performances(recording("zauberfloete", 1, 2)), {}).segments
    # The path stops at the act, which is known only from the number's
    # relationship to it
    act, number = json.loads(to_json(segments))["segments"][0]["path"]
    assert act["composers"] is None and act["writers"] is None and act["arrangers"] is None
    assert number["composers"] == [
        {
            "id": "b972f589-fb0e-474e-b64a-803b0364fa75",
            "name": "Wolfgang Amadeus Mozart",
            "sort_name": "Mozart, Wolfgang Amadeus",
            "date": "1791",
        }
    ]
    assert number["writers"] == []
    assert number["arrangers"] == []


def test_composers_are_read_once_each():
    node = {
        "id": "w",
        "title": "Trio",
        "relations": [
            {"target-type": "artist", "type": "composer", "artist": {"id": "a", "name": "A"}},
            {"target-type": "artist", "type": "composer", "artist": {"id": "a", "name": "A"}},
            {"target-type": "artist", "type": "lyricist", "artist": {"id": "b", "name": "B"}},
        ],
    }
    assert [c.id for c in WorkInfo.from_json(node).composers] == ["a"]


def test_composers_are_named_by_the_function_given():
    node = {
        "id": "w",
        "title": "Trio",
        "relations": [
            {
                "target-type": "artist",
                "type": "composer",
                "artist": {"id": "a", "name": "Пётр Ильич Чайковский", "sort-name": "Tchaikovsky"},
            },
        ],
    }
    assert WorkInfo.from_json(node).composers[0].name == "Пётр Ильич Чайковский"
    named = WorkInfo.from_json(node, lambda artist: ("P. I. Tchaikovsky", "Tchaikovsky, P. I."))
    assert (named.composers[0].name, named.composers[0].sort_name) == (
        "P. I. Tchaikovsky",
        "Tchaikovsky, P. I.",
    )
    recording = {
        "relations": [{"target-type": "work", "type": "performance", "work": node}],
    }
    [performance] = performances(recording, lambda artist: ("Named", "Named"))
    assert performance.work.composers[0].name == "Named"


# Arrangers, and the dates of credits

BUSONI = "cab67e98-340d-424e-baf1-b127902c200b"


def test_arrangement_credits_its_arranger_and_their_dates():
    chorale = ALL_WORKS[BV_B_27_3]
    # Bach's chorale prelude of 1723, in Busoni's piano arrangement of 1898
    [bach] = chorale.composers
    assert (bach.name, bach.date) == ("Johann Sebastian Bach", "1723")
    [busoni] = chorale.arrangers
    assert (busoni.id, busoni.name, busoni.sort_name) == (
        BUSONI,
        "Ferruccio Busoni",
        "Busoni, Ferruccio",
    )
    assert busoni.date == "1898"
    assert busoni.instruments == ("piano",)


@pytest.mark.parametrize(
    ("work_id", "date"),
    [
        # Partita no. 1, BWV 825
        ("ddd67114-e7d5-4b79-bffc-38d6e9ea4ca9", "1726/1731"),
        # Sonata for Piano in B minor, S. 178, dated less exactly at the start
        ("df6d181d-989e-3aa7-a1e5-63cfd6b9f048", "1852/1853-02-02"),
        # Die Zauberflöte, K. 620, begun and finished in the same year
        ("e208c5f5-5d37-3dfc-ac0b-999f207c9e46", "1791"),
        # Ouvertüre nach französischer Art, BWV 831, undated
        ("13c7fae5-83ee-4a34-be2f-efbf7a0e6639", None),
    ],
)
def test_composers_are_dated_by_their_credits(work_id, date):
    [composer] = ALL_WORKS[work_id].composers
    assert composer.date == date


def credit(kind, artist_id, begin=None, end=None, attributes=()):
    artist = {"id": artist_id, "name": artist_id.title(), "sort-name": artist_id.title()}
    return {**dated("artist", kind, begin, end), "artist": artist, "attributes": list(attributes)}


def test_artist_credited_twice_is_dated_by_both_credits():
    node = {
        "id": "w",
        "title": "Revised Work",
        "relations": [
            credit("composer", "a", "1723", "1723"),
            # A revision, dated more exactly
            credit("composer", "a", "1740-03", "1740-05"),
            credit("composer", "b"),
        ],
    }
    composers = WorkInfo.from_json(node).composers
    assert [(artist.id, artist.date) for artist in composers] == [
        ("a", "1723/1740-05"),
        ("b", None),
    ]


def test_credit_begun_less_exactly_than_it_ended_keeps_its_range():
    # Begun some time in 1791, not on the day it was finished
    node = {
        "id": "w",
        "title": "Opera",
        "relations": [credit("composer", "a", "1791", "1791-09-28")],
    }
    [composer] = WorkInfo.from_json(node).composers
    assert composer.date == "1791/1791-09-28"


def test_every_kind_of_arrangement_credits_an_arranger():
    node = {
        "id": "w",
        "title": "Arrangement",
        "relations": [
            credit("arranger", "a"),
            credit("instrument arranger", "b"),
            credit("orchestrator", "c"),
            credit("vocal arranger", "d"),
            # Read once, as arranger, though credited as two kinds
            credit("orchestrator", "a"),
            credit("composer", "e"),
            credit("lyricist", "f"),
        ],
    }
    info = WorkInfo.from_json(node)
    assert [artist.id for artist in info.arrangers] == ["a", "b", "c", "d"]
    assert [artist.id for artist in info.composers] == ["e"]
    assert [artist.id for artist in info.lyricists] == ["f"]


def test_instrument_arrangers_are_credited_with_their_instruments():
    node = {
        "id": "w",
        "title": "Arrangement",
        "relations": [
            # "additional instrument arranger", for piano and organ
            credit("instrument arranger", "a", attributes=["additional", "piano", "organ"]),
            # Credited again, for an instrument already named
            credit("instrument arranger", "a", attributes=["piano"]),
            credit("orchestrator", "a", attributes=["additional"]),
            # A vocal arranger's attribute is the voices, not an instrument
            credit("vocal arranger", "b", attributes=["choir vocals"]),
            credit("arranger", "c"),
            # "associate harpsichord co-arranger"
            credit("instrument arranger", "d", attributes=["associate", "co", "harpsichord"]),
        ],
    }
    arrangers = WorkInfo.from_json(node).arrangers
    assert [(artist.id, artist.instruments) for artist in arrangers] == [
        ("a", ("piano", "organ")),
        ("b", ()),
        ("c", ()),
        ("d", ("harpsichord",)),
    ]


def test_json_includes_arrangers():
    segments = resolve(busoni_chorale(2), ALL_WORKS).segments
    preludes, chorale = json.loads(to_json(segments))["segments"][0]["path"]
    busoni = {
        "id": BUSONI,
        "name": "Ferruccio Busoni",
        "sort_name": "Busoni, Ferruccio",
        "instruments": ["piano"],
    }
    # The set, 10 Choral Preludes, BV B 27, is undated
    assert preludes["arrangers"] == [{**busoni, "date": None}]
    assert chorale["arrangers"] == [{**busoni, "date": "1898"}]
    # Composers have no instruments
    assert "instruments" not in chorale["composers"][0]
    assert [composer["date"] for composer in chorale["composers"]] == ["1723"]


def test_json_includes_writers():
    # "High and Dry" credits no composer, but the five members of Radiohead
    # as its writers
    works = {FIFTY_FIFTY: ALL_WORKS[FIFTY_FIFTY]}
    segments = resolve(performed(ALL_WORKS[HIGH_AND_DRY]), works).segments
    [song] = json.loads(to_json(segments))["segments"][0]["path"]
    assert song["composers"] == []
    assert sorted(writer["sort_name"] for writer in song["writers"]) == [
        "Greenwood, Colin",
        "Greenwood, Jonny",
        "O’Brien, Ed",
        "Selway, Philip",
        "Yorke, Thom",
    ]
    # As composers are given, and without instruments
    assert {
        "id": "8ed2e0b3-aa4c-4e13-bec3-dc7393ed4d6b",
        "name": "Thom Yorke",
        "sort_name": "Yorke, Thom",
        "date": None,
    } in song["writers"]


# Composers inherited from parent works

MOZART = Artist("b972f589-fb0e-474e-b64a-803b0364fa75", "Wolfgang Amadeus Mozart")
SCHIKANEDER = Artist("s", "Emanuel Schikaneder", "Schikaneder, Emanuel")
SONGWRITER = Artist("w", "Songwriter", "Songwriter, The")


def test_work_without_composers_inherits_its_parents():
    number = recording("zauberfloete", 1, 2)
    segments = resolve(performances(without_credits(number)), ALL_WORKS).segments

    [mozart] = inherited_composers(segments)
    assert mozart == MOZART
    # The sort name comes from the act's lookup.
    assert mozart.sort_name == "Mozart, Wolfgang Amadeus"


def test_works_with_composers_inherit_nothing():
    segments = resolve(performances(recording("zauberfloete", 1, 2)), ALL_WORKS).segments
    assert inherited_composers(segments) == ()


def test_nearest_ancestor_with_composers_wins():
    top = work("t", "Opera", composers=[MOZART])
    act = work("a", "Opera: Act I", parents=[link("t", "Opera")], composers=[SCHIKANEDER])
    scene = work("s1", "Opera: Act I: Scene 1", parents=[link("a", "Opera: Act I")])
    number = work("n", "Opera: Act I: Scene 1: No. 1", parents=[link("s1", "Scene 1", 1)])
    works = {w.id: w for w in (top, act, scene)}

    segments = resolve(performed(number), works).segments

    assert inherited_composers(segments) == (SCHIKANEDER,)


def test_works_credited_to_writers_inherit_no_composers():
    # A song of a musical, credited to its writer
    song = work("n", "Musical: Song", parents=[link("t", "Musical", 1)], writers=[SONGWRITER])
    works = {"t": work("t", "Musical", composers=[MOZART])}
    assert inherited_composers(resolve(performed(song), works).segments) == ()


def test_no_composers_are_inherited_from_works_not_looked_up():
    number = without_credits(recording("zauberfloete", 1, 2))
    segments = resolve(performances(number), {}).segments
    assert inherited_composers(segments) == ()


def test_apply_composer_tags_adds_to_picards():
    linked = work("l", "Song", composers=[SCHIKANEDER])
    unlinked = work("u", "Opera: No. 1", parents=[link("t", "Opera", 1)])
    works = {"t": work("t", "Opera", composers=[MOZART, SCHIKANEDER])}
    segments = resolve(performed(linked, unlinked), works).segments
    metadata = FakeMetadata()
    # As Picard tags it, from the linked work's composer.
    metadata["composer"] = ["Emanuel Schikaneder"]
    metadata["composersort"] = ["Schikaneder, Emanuel"]
    metadata["musicbrainz_composerid"] = ["s"]

    apply_composer_tags(metadata, segments)

    expected = {
        "composer": ["Emanuel Schikaneder", "Wolfgang Amadeus Mozart"],
        # Without a sort name, the name.
        "composersort": ["Schikaneder, Emanuel", "Wolfgang Amadeus Mozart"],
        "musicbrainz_composerid": ["s", MOZART.id],
    }
    assert metadata == expected
    # Applying again, as each level of ancestors arrives, adds nothing.
    apply_composer_tags(metadata, segments)
    assert metadata == expected


def test_apply_composer_tags_keeps_other_values():
    unlinked = work("u", "Opera: No. 1", parents=[link("t", "Opera", 1)])
    works = {"t": work("t", "Opera", composers=[MOZART])}
    segments = resolve(performed(unlinked), works).segments
    metadata = FakeMetadata()
    # Set by something else, without an ID.
    metadata["composer"] = ["W. A. Mozart"]

    apply_composer_tags(metadata, segments)

    assert metadata["composer"] == ["W. A. Mozart", "Wolfgang Amadeus Mozart"]
    assert metadata["musicbrainz_composerid"] == [MOZART.id]


def test_inherited_composers_are_unique_by_id():
    renamed = Artist(MOZART.id, "Mozart")
    first = work("a", "Opera A: No. 1", parents=[link("ta", "Opera A", 1)])
    second = work("b", "Opera B: No. 1", parents=[link("tb", "Opera B", 1)])
    works = {
        "ta": work("ta", "Opera A", composers=[MOZART]),
        "tb": work("tb", "Opera B", composers=[renamed]),
    }
    segments = resolve(performed(first, second), works).segments

    assert [artist.id for artist in inherited_composers(segments)] == [MOZART.id]


def test_apply_tags_adds_inherited_composers():
    number = without_credits(recording("zauberfloete", 1, 2))
    metadata = FakeMetadata()
    tag(metadata, performances(number), ALL_WORKS)
    assert metadata["composer"] == [MOZART.name]
    assert metadata["musicbrainz_composerid"] == [MOZART.id]


def test_apply_composer_tags_leaves_tags_alone_when_nothing_is_inherited():
    segments = resolve(performances(recording("zauberfloete", 1, 2)), ALL_WORKS).segments
    metadata = FakeMetadata()
    apply_composer_tags(metadata, segments)
    assert metadata == {}
    assert metadata.deleted == set()


# Writers inherited from parent works


LYRICIST = Artist("l", "Lyricist")


def inherited(verse, works, attributes=()):
    segments = resolve(performed(verse, attributes=attributes), works).segments
    return {
        "composers": inherited_composers(segments),
        "writers": inherited_writers(segments),
        "lyricists": inherited_lyricists(segments),
    }


def test_parts_of_works_credited_to_writers_inherit_their_writers():
    # A verse of the song, which credits no one: the song's writer wrote it,
    # not the musical's composer
    song = work("s", "Musical: Song", parents=[link("t", "Musical", 1)], writers=[SONGWRITER])
    verse = work("v", "Musical: Song: Verse", parents=[link("s", "Musical: Song", 1)])
    works = {"t": work("t", "Musical", composers=[MOZART]), "s": song}
    assert inherited(verse, works) == {
        "composers": (),
        "writers": (SONGWRITER,),
        "lyricists": (),
    }


def test_json_tells_works_credited_to_writers_from_works_crediting_no_one():
    # Neither the song nor its verse has composers. The verse's music is by
    # whoever a work above it credits, and the song's writers say that's the
    # song, before the musical's composer is reached.
    song = work("s", "Musical: Song", parents=[link("t", "Musical", 1)], writers=[SONGWRITER])
    verse = work("v", "Musical: Song: Verse", parents=[link("s", "Musical: Song", 1)])
    works = {"t": work("t", "Musical", composers=[MOZART]), "s": song}
    segments = resolve(performed(verse), works).segments
    path = json.loads(to_json(segments))["segments"][0]["path"]

    def ids(artists):
        return [artist["id"] for artist in artists]

    assert [(ids(node["composers"]), ids(node["writers"])) for node in path] == [
        ([MOZART.id], []),
        ([], [SONGWRITER.id]),
        ([], []),
    ]


@pytest.mark.parametrize(
    ("languages", "attributes"),
    [
        (["eng"], []),
        # Unknown, which keeps a work from taking a lyricist
        ([], []),
        # As Picard writes a work's own writers for these too
        (["eng"], ["instrumental"]),
    ],
)
def test_writers_are_inherited_with_or_without_words(languages, attributes):
    song = work("s", "Song", writers=[SONGWRITER])
    verse = work("v", "Song: Verse", parents=[link("s", "Song", 1)], languages=languages)
    assert inherited(verse, {"s": song}, attributes)["writers"] == (SONGWRITER,)


def test_writers_are_inherited_only_from_the_nearest_work_crediting_the_music():
    # The song credits a composer, which its verse takes, and not the writer
    # of the show the song is in
    show = work("t", "Show", writers=[SONGWRITER])
    song = work("s", "Show: Song", parents=[link("t", "Show", 1)], composers=[MOZART])
    verse = work("v", "Show: Song: Verse", parents=[link("s", "Show: Song", 1)])
    assert inherited(verse, {"t": show, "s": song}) == {
        "composers": (MOZART,),
        "writers": (),
        "lyricists": (),
    }


@pytest.mark.parametrize("credit", ["composers", "writers"])
def test_works_crediting_their_music_inherit_no_writers(credit):
    song = work("s", "Song", writers=[SONGWRITER])
    verse = work("v", "Song: Verse", parents=[link("s", "Song", 1)], **{credit: [MOZART]})
    assert inherited(verse, {"s": song})["writers"] == ()


def test_writers_of_a_song_write_the_words_of_a_verse_with_its_own_composer():
    # The verse's composer wrote its music, so the song's writer wrote only
    # its words
    song = work("s", "Song", writers=[SONGWRITER])
    verse = work(
        "v", "Song: Verse", parents=[link("s", "Song", 1)], composers=[MOZART], languages=["eng"]
    )
    assert inherited(verse, {"s": song}) == {
        "composers": (),
        "writers": (),
        "lyricists": (SONGWRITER,),
    }


def test_writers_of_a_song_write_the_music_of_a_verse_with_its_own_lyricist():
    song = work("s", "Song", writers=[SONGWRITER])
    verse = work("v", "Song: Verse", parents=[link("s", "Song", 1)], lyricists=[LYRICIST])
    assert inherited(verse, {"s": song}) == {
        "composers": (SONGWRITER,),
        "writers": (),
        "lyricists": (),
    }


def test_writers_write_the_words_of_a_song_crediting_only_its_composer():
    # The song credits its music, which its verse takes, but not its
    # words, which the show's writer wrote
    show = work("t", "Show", writers=[SONGWRITER])
    song = work("s", "Show: Song", parents=[link("t", "Show", 1)], composers=[MOZART])
    verse = work("v", "Show: Song: Verse", parents=[link("s", "Show: Song", 1)], languages=["eng"])
    assert inherited(verse, {"t": show, "s": song}) == {
        "composers": (MOZART,),
        "writers": (),
        "lyricists": (SONGWRITER,),
    }


@pytest.mark.parametrize(("attributes", "lyricists"), [([], (LYRICIST,)), (["instrumental"], ())])
def test_writers_write_the_music_of_a_song_crediting_only_its_lyricist(attributes, lyricists):
    # The song credits its words, which its verse takes, but not its music,
    # which the show's writer wrote, so the writer isn't the verse's writer
    # too, crediting its words twice. An instrumental verse takes the
    # music all the same.
    show = work("t", "Show", writers=[SONGWRITER])
    song = work("s", "Show: Song", parents=[link("t", "Show", 1)], lyricists=[LYRICIST])
    verse = work("v", "Show: Song: Verse", parents=[link("s", "Show: Song", 1)], languages=["eng"])
    assert inherited(verse, {"t": show, "s": song}, attributes) == {
        "composers": (SONGWRITER,),
        "writers": (),
        "lyricists": lyricists,
    }


@pytest.mark.parametrize(
    ("languages", "attributes"),
    [([], []), (["zxx"], []), (["eng"], ["instrumental"])],
)
def test_writers_write_no_words_of_a_verse_without_words(languages, attributes):
    song = work("s", "Song", writers=[SONGWRITER])
    verse = work(
        "v", "Song: Verse", parents=[link("s", "Song", 1)], composers=[MOZART], languages=languages
    )
    assert inherited(verse, {"s": song}, attributes)["lyricists"] == ()


def test_apply_writer_tags_adds_to_picards():
    linked = work("l", "Other Song", writers=[Artist("o", "Other")])
    verse = work("v", "Song: Verse", parents=[link("s", "Song", 1)])
    works = {"s": work("s", "Song", writers=[SONGWRITER])}
    in_track = performed(linked, verse)
    segments = resolve(in_track, works).segments
    metadata = FakeMetadata()
    # As Picard tags it, from the linked work's writer
    metadata["writer"] = ["Other"]
    metadata["~writersort"] = ["Other"]

    apply_writer_tags(metadata, segments, in_track)

    expected = {"writer": ["Other", "Songwriter"], "~writersort": ["Other", "Songwriter, The"]}
    assert metadata == expected
    # Applying again, as each level of ancestors arrives, adds nothing.
    apply_writer_tags(metadata, segments, in_track)
    assert metadata == expected


def test_writers_picard_tagged_under_another_name_are_not_added_again():
    # Two verses of a song in one track. The first credits the song's writer
    # itself, so Picard tags them, by the name its relationship credits. The
    # second takes them from the song, whose lookup gives their main name
    song = {"s": work("s", "Song", writers=[SONGWRITER])}
    parent = [link("s", "Song")]
    crediting = work("v1", "Song: Verse 1", parent, writers=[SONGWRITER])
    inheriting = work("v2", "Song: Verse 2", parent)
    in_track = performed(crediting, inheriting)
    segments = resolve(in_track, song).segments
    assert inherited_writers(segments) == (SONGWRITER,)
    metadata = FakeMetadata()
    metadata["writer"] = ["The Songwriter"]
    metadata["~writersort"] = ["Songwriter, The"]

    apply_writer_tags(metadata, segments, in_track)

    assert metadata == {"writer": ["The Songwriter"], "~writersort": ["Songwriter, The"]}


def test_writers_picard_tagged_for_a_work_linked_with_its_part_are_not_added_again():
    # A recording linked to a song and to a verse of it, an editing mistake
    # that does occur, is a performance of the verse alone (see resolve).
    # Picard still tags the song's writer, by the name its relationship
    # credits, and the verse takes them from the song's lookup, by their
    # main name
    song = work("s", "Song", writers=[SONGWRITER])
    verse = work("v", "Song: Verse", parents=[link("s", "Song", 1)])
    in_track = performed(song, verse)
    segments = resolve(in_track, {"s": song}).segments
    assert [segment.performed.id for segment in segments] == ["v"]
    assert inherited_writers(segments) == (SONGWRITER,)
    metadata = FakeMetadata()
    metadata["writer"] = ["The Songwriter"]
    metadata["~writersort"] = ["Songwriter, The"]

    apply_writer_tags(metadata, segments, in_track)

    assert metadata == {"writer": ["The Songwriter"], "~writersort": ["Songwriter, The"]}


def test_apply_writer_tags_leaves_tags_alone_when_nothing_is_inherited():
    in_track = performances(recording("zauberfloete", 1, 2))
    segments = resolve(in_track, ALL_WORKS).segments
    metadata = FakeMetadata()
    apply_writer_tags(metadata, segments, in_track)
    assert metadata == {}
    assert metadata.deleted == set()


# Lyricists inherited from parent works

SCHIKANEDER_ID = "86104c7c-cda4-4798-a4ab-104318c7ae9c"


def test_sung_work_without_lyricists_inherits_its_parents():
    # „Tamino mein! O welch Glück!”, in German, credits no librettist
    segments = resolve(performances(recording("zauberfloete", 2, 15)), ALL_WORKS).segments

    [schikaneder] = inherited_lyricists(segments)
    assert (schikaneder.id, schikaneder.name) == (SCHIKANEDER_ID, "Emanuel Schikaneder")
    # The sort name comes from the act's lookup.
    assert schikaneder.sort_name == "Schikaneder, Emanuel"


def test_works_without_words_inherit_no_lyricists():
    # The Ouvertüre, whose language is "zxx"
    segments = resolve(performances(recording("zauberfloete", 1, 1)), ALL_WORKS).segments
    assert inherited_lyricists(segments) == ()


def test_works_with_lyricists_inherit_none():
    segments = resolve(performances(recording("zauberfloete", 1, 2)), ALL_WORKS).segments
    assert inherited_lyricists(segments) == ()


OPERA_WITH_LIBRETTIST = {
    "t": work("t", "Opera", lyricists=[SCHIKANEDER], languages=["deu"]),
}


@pytest.mark.parametrize(
    ("languages", "attributes", "inherited"),
    [
        (["deu"], [], (SCHIKANEDER,)),
        # Words in several languages, one of them German
        (["ita", "deu"], [], (SCHIKANEDER,)),
        # No words
        (["zxx"], [], ()),
        # Unknown, as for "Le nozze di Figaro: Finale Atto I. »Mora, mora«"
        ([], [], ()),
        # A performance without the words
        (["deu"], ["instrumental"], ()),
    ],
)
def test_lyricists_are_inherited_by_works_with_words(languages, attributes, inherited):
    number = work("n", "Opera: No. 1", parents=[link("t", "Opera", 1)], languages=languages)
    segments = resolve(performed(number, attributes=attributes), OPERA_WITH_LIBRETTIST).segments
    assert inherited_lyricists(segments) == inherited


def test_works_credited_to_writers_inherit_no_lyricists():
    # A writer credits the words as well as the music
    song = work(
        "n", "Opera: Song", parents=[link("t", "Opera", 1)], writers=[SONGWRITER], languages=["eng"]
    )
    segments = resolve(performed(song), OPERA_WITH_LIBRETTIST).segments
    assert inherited_lyricists(segments) == ()


def test_parts_of_works_credited_to_writers_inherit_no_lyricists():
    song = work(
        "s", "Opera: Song", parents=[link("t", "Opera", 1)], writers=[SONGWRITER], languages=["eng"]
    )
    verse = work(
        "v", "Opera: Song: Verse", parents=[link("s", "Opera: Song", 1)], languages=["eng"]
    )
    segments = resolve(performed(verse), {**OPERA_WITH_LIBRETTIST, "s": song}).segments
    assert inherited_lyricists(segments) == ()


def test_nearest_ancestor_with_lyricists_wins():
    top = work("t", "Opera", lyricists=[SCHIKANEDER])
    act = work("a", "Opera: Act I", parents=[link("t", "Opera")], lyricists=[LYRICIST])
    scene = work("s1", "Opera: Act I: Scene 1", parents=[link("a", "Opera: Act I")])
    number = work(
        "n", "Opera: Act I: Scene 1: No. 1", parents=[link("s1", "Scene 1", 1)], languages=["deu"]
    )
    works = {w.id: w for w in (top, act, scene)}

    segments = resolve(performed(number), works).segments

    assert inherited_lyricists(segments) == (LYRICIST,)


def test_no_lyricists_are_inherited_from_works_not_looked_up():
    segments = resolve(performances(recording("zauberfloete", 2, 15)), {}).segments
    assert inherited_lyricists(segments) == ()


def test_lyricists_are_read_from_librettist_and_lyricist_credits():
    node = {
        "id": "w",
        "title": "Song",
        "languages": ["deu"],
        "relations": [
            credit("librettist", "librettist"),
            credit("lyricist", "lyricist"),
            credit("lyricist", "lyricist"),
            # Words and music, which Picard writes to writer, and the music
            credit("writer", "writer"),
            credit("composer", "composer"),
        ],
    }

    info = WorkInfo.from_json(node, lambda artist: (artist["name"].upper(), artist["name"]))

    assert [(artist.id, artist.name) for artist in info.lyricists] == [
        ("librettist", "LIBRETTIST"),
        ("lyricist", "LYRICIST"),
    ]
    assert info.languages == ("deu",)


@pytest.mark.parametrize(
    ("node", "languages"),
    [
        ({"language": "deu", "languages": ["deu"]}, ("deu",)),
        ({"language": "mul", "languages": ["deu", "ita"]}, ("deu", "ita")),
        # As in responses from before MusicBrainz gave works several languages
        ({"language": "deu"}, ("deu",)),
        ({"language": None, "languages": []}, ()),
    ],
)
def test_languages_of_works(node, languages):
    assert WorkInfo.from_json({"id": "w", **node}).languages == languages


def test_apply_lyricist_tags_adds_to_picards():
    linked = work("l", "Song", lyricists=[Artist("o", "Other")])
    unlinked = work("u", "Opera: No. 1", parents=[link("t", "Opera", 1)], languages=["deu"])
    in_track = performed(linked, unlinked)
    segments = resolve(in_track, OPERA_WITH_LIBRETTIST).segments
    metadata = FakeMetadata()
    # As Picard tags it, from the linked work's lyricist.
    metadata["lyricist"] = ["Other"]
    metadata["~lyricistsort"] = ["Other"]

    apply_lyricist_tags(metadata, segments, in_track)

    expected = {
        "lyricist": ["Other", "Emanuel Schikaneder"],
        "~lyricistsort": ["Other", "Schikaneder, Emanuel"],
    }
    assert metadata == expected
    # Applying again, as each level of ancestors arrives, adds nothing.
    apply_lyricist_tags(metadata, segments, in_track)
    assert metadata == expected


def test_lyricists_already_tagged_are_not_added_again():
    # Two numbers, „Die Strahlen der Sonne vertreiben die Nacht” crediting
    # no librettist and „Heil sei euch Geweihten” crediting Schikaneder
    number = recording("zauberfloete", 2, 20)
    in_track = performances(number)
    segments = resolve(in_track, ALL_WORKS).segments
    assert [artist.name for artist in inherited_lyricists(segments)] == ["Emanuel Schikaneder"]
    metadata = FakeMetadata()
    # As Picard tags it, from the second number's credit
    metadata["lyricist"] = ["Emanuel Schikaneder"]
    metadata["~lyricistsort"] = ["Schikaneder, Emanuel"]

    apply_lyricist_tags(metadata, segments, in_track)

    assert metadata["lyricist"] == ["Emanuel Schikaneder"]
    assert metadata["~lyricistsort"] == ["Schikaneder, Emanuel"]


def test_lyricists_of_the_same_name_are_added_once():
    # Two librettists MusicBrainz tells apart, for the numbers of two
    # operas in one track, but Picard writes only their names
    works = {
        f"t{n}": work(f"t{n}", f"Opera {n}", lyricists=[Artist(f"l{n}", "Librettist")])
        for n in (1, 2)
    }
    numbers = [
        work(f"n{n}", f"Opera {n}: No. 1", parents=[link(f"t{n}", f"Opera {n}")], languages=["ita"])
        for n in (1, 2)
    ]
    in_track = performed(*numbers)
    segments = resolve(in_track, works).segments
    assert len(inherited_lyricists(segments)) == 2
    metadata = FakeMetadata()

    apply_lyricist_tags(metadata, segments, in_track)

    assert metadata == {"lyricist": ["Librettist"], "~lyricistsort": ["Librettist"]}


def iolanta_numbers():
    """Two numbers of "Iolanta", the first crediting the librettist the opera credits."""
    librettist = Artist("mt", "Modest Ilyich Tchaikovsky", "Tchaikovsky, Modest Ilyich")
    opera = {"t": work("t", "Iolanta", lyricists=[librettist], languages=["rus"])}
    parent = [link("t", "Iolanta")]
    crediting = work("n1", "Iolanta: No. 1", parent, lyricists=[librettist], languages=["rus"])
    inheriting = work("n2", "Iolanta: No. 2", parent, languages=["rus"])
    return crediting, inheriting, opera


def test_lyricists_picard_tagged_under_another_name_are_not_added_again():
    # Picard names the librettist of the first number by his alias in the
    # user's language, or as the relationship credits him. The second
    # number takes him from the opera, whose lookup gives only his main name
    crediting, inheriting, opera = iolanta_numbers()
    in_track = performed(crediting, inheriting)
    segments = resolve(in_track, opera).segments
    [inherited_librettist] = inherited_lyricists(segments)
    assert inherited_librettist.name == "Modest Ilyich Tchaikovsky"
    metadata = FakeMetadata()
    metadata["lyricist"] = ["Modest Tchaikovsky"]
    metadata["~lyricistsort"] = ["Tchaikovsky, Modest"]

    apply_lyricist_tags(metadata, segments, in_track)

    assert metadata == {
        "lyricist": ["Modest Tchaikovsky"],
        "~lyricistsort": ["Tchaikovsky, Modest"],
    }


def test_lyricists_of_instrumental_performances_are_not_taken_for_tagged():
    # Picard writes no lyricist for the first number, played without its
    # words, so the second still takes him from the opera
    crediting, inheriting, opera = iolanta_numbers()
    in_track = [*performed(crediting, attributes=["instrumental"]), *performed(inheriting)]
    metadata = FakeMetadata()

    apply_lyricist_tags(metadata, resolve(in_track, opera).segments, in_track)

    assert metadata == {
        "lyricist": ["Modest Ilyich Tchaikovsky"],
        "~lyricistsort": ["Tchaikovsky, Modest Ilyich"],
    }


@pytest.mark.parametrize(
    ("attributes", "picards", "expected"),
    [
        ((), ["Modest Tchaikovsky"], ["Modest Tchaikovsky"]),
        # Picard writes no lyricist for the opera, played without its words
        (["instrumental"], [], ["Modest Ilyich Tchaikovsky"]),
    ],
)
def test_lyricists_picard_tagged_for_a_work_linked_with_its_part_are_not_added_again(
    attributes, picards, expected
):
    # A recording linked to the opera and to one of its numbers is a
    # performance of the number alone (see resolve), but Picard tags the
    # opera's librettist too, by the name it gives him
    _, inheriting, opera = iolanta_numbers()
    in_track = [*performed(opera["t"], attributes=attributes), *performed(inheriting)]
    segments = resolve(in_track, opera).segments
    assert [segment.performed.id for segment in segments] == ["n2"]
    metadata = FakeMetadata()
    if picards:
        metadata["lyricist"] = picards

    apply_lyricist_tags(metadata, segments, in_track)

    assert metadata["lyricist"] == expected


def test_lyricists_without_a_sort_name_are_sorted_by_name():
    unnamed = Artist("x", "Librettist")
    opera = {"t": work("t", "Opera", lyricists=[unnamed])}
    number = work("n", "Opera: No. 1", parents=[link("t", "Opera", 1)], languages=["ita"])
    metadata = FakeMetadata()
    in_track = performed(number)
    apply_lyricist_tags(metadata, resolve(in_track, opera).segments, in_track)
    assert metadata == {"lyricist": ["Librettist"], "~lyricistsort": ["Librettist"]}


def test_apply_tags_adds_inherited_lyricists():
    metadata = FakeMetadata()
    tag(metadata, performances(recording("zauberfloete", 2, 15)), ALL_WORKS)
    assert metadata["lyricist"] == ["Emanuel Schikaneder"]
    assert metadata["~lyricistsort"] == ["Schikaneder, Emanuel"]


def test_apply_lyricist_tags_leaves_tags_alone_when_nothing_is_inherited():
    in_track = performances(recording("zauberfloete", 1, 1))
    segments = resolve(in_track, ALL_WORKS).segments
    metadata = FakeMetadata()
    apply_lyricist_tags(metadata, segments, in_track)
    assert metadata == {}
    assert metadata.deleted == set()


# Work and movement from titles


def test_unlinked_movement_is_read_from_its_title():
    prelude = work("p", "Suite for Cello Solo no. 1 in G major, BWV 1007: I. Prélude")
    metadata = FakeMetadata()

    tag(metadata, performed(prelude), {})

    assert metadata["work"] == ["Suite for Cello Solo no. 1 in G major, BWV 1007"]
    assert metadata["movement"] == "Prélude"
    assert metadata["movementnumber"] == "1"
    assert metadata["showmovement"] == "1"
    assert "movementtotal" in metadata.deleted
    # The JSON still says only what MusicBrainz links
    [segment] = json.loads(metadata[JSON_TAG])["segments"]
    assert [node["title"] for node in segment["path"]] == [prelude.title]


def test_recording_title_is_read_without_works():
    tags = title_tags((), "Introit: Gaudeamus omnes: II. Gloria")
    assert tags is not None
    assert (tags.work, tags.movement, tags.movementnumber, tags.movementtotal) == (
        ("Introit: Gaudeamus omnes",),
        "Gloria",
        2,
        None,
    )


def test_recording_title_is_read_without_the_dash_of_a_movement_running_on():
    # The scherzo runs on into the finale without a break
    tags = title_tags((), "Symphony no. 5 in C minor, op. 67: III. Allegro –")
    assert tags is not None
    assert (tags.work, tags.movement, tags.movementnumber) == (
        ("Symphony no. 5 in C minor, op. 67",),
        "Allegro",
        3,
    )


def test_unlinked_movements_of_the_same_work_are_joined():
    segments = resolve(
        performed(work("a", "Suite: V. Passepied I"), work("b", "Suite: VI. Passepied II")), {}
    ).segments
    tags = title_tags(segments, None)
    assert tags is not None
    assert (tags.work, tags.movement, tags.movementnumber) == (
        ("Suite",),
        "Passepied I / Passepied II",
        5,
    )
    # Not if they are movements of different works
    segments = resolve(performed(work("a", "Suite: V. Air"), work("b", "Partita: I. Air")), {})
    assert title_tags(segments.segments, None) is None


def test_unlinked_movements_are_in_the_order_of_their_numbers():
    # As the web service gives the works of a track of BWV 831, the second first
    bourree_2 = work("b2", "Ouvertüre nach französischer Art h-Moll, BWV 831: IX. Bourree II")
    bourree_1 = work("b1", "Ouvertüre nach französischer Art h-Moll, BWV 831: VIII. Bourree I")
    metadata = FakeMetadata()

    tag(metadata, performed(bourree_2, bourree_1), {})

    assert metadata["movement"] == "Bourree I / Bourree II"
    assert metadata["movementnumber"] == "8"
    segments = json.loads(metadata[JSON_TAG])["segments"]
    assert [segment["path"][-1]["title"] for segment in segments] == [
        bourree_1.title,
        bourree_2.title,
    ]


def test_unlinked_movements_of_different_works_keep_their_order():
    # Their numbers are each of another work's movements
    sarabande = work("s", "Suite: V. Sarabande")
    air = work("a", "Partita: I. Air")
    metadata = FakeMetadata()

    tag(metadata, performed(sarabande, air), {})

    segments = json.loads(metadata[JSON_TAG])["segments"]
    assert [segment["path"][-1]["title"] for segment in segments] == [sarabande.title, air.title]


@pytest.mark.parametrize(
    "title",
    [
        "Erlkönig, D. 328",
        "Slavonic Dances, op. 72: No. 1 in B major",
        "Mass in B minor: Kyrie",
        "Suite: IIII. Gigue",
    ],
)
def test_titles_that_are_not_movements(title):
    assert title_tags(resolve(performed(work("w", title)), {}).segments, None) is None
    assert title_tags((), title) is None


def test_titles_are_not_read_when_musicbrainz_links_the_parent():
    suite = work("s", "Suite", parts=[link("p", "Suite: I. Prélude", 1)])
    prelude = work("p", "Suite: I. Prélude", parents=[link("s", "Suite")])
    segments = resolve(performed(prelude), {"s": suite}).segments
    assert title_tags(segments, None) is None


def test_titles_are_not_read_for_works_in_a_collection():
    waltz = work(
        "w",
        "Waltzes, op. 54: I. Moderato",
        parents=[link("c", "Waltzes", 1, ["part of collection"])],
    )
    assert title_tags(resolve(performed(waltz), {}).segments, None) is None


def test_recording_date_from_the_performance_of_the_work():
    # Beecham's Zauberflöte, recorded from November 1937 to March 1938
    assert recording_date(recording("zauberfloete", 1, 4)) == "1937-11-08/1938-03-08"
    # MusicBrainz has no dates for these
    assert recording_date(recording("bach_keyboard_suites", 1, 4)) is None


def dated(target, kind, begin=None, end=None):
    return {"target-type": target, "type": kind, "begin": begin, "end": end}


def test_recording_date_from_the_sessions_of_the_artists():
    recording = {
        "relations": [
            dated("artist", "instrument", "2011-12-05", "2011-12-07"),
            dated("artist", "conductor", "2011-12"),
            # Not when the music was recorded
            dated("artist", "phonographic copyright", "2013"),
            dated("artist", "mix", "2012-03-01"),
            dated("place", "recorded at", "2010"),
        ]
    }
    # The conductor's month is the same sessions, given less precisely
    assert recording_date(recording) == "2011-12-05/2011-12-07"


@pytest.mark.parametrize("engineer", ["recording", "balance", "sound"])
def test_recording_date_from_the_engineers_at_the_sessions(engineer):
    recording = {
        "relations": [
            dated("artist", engineer, "1975-06-02", "1975-06-04"),
            dated("artist", "mastering", "1975-09"),
        ]
    }
    assert recording_date(recording) == "1975-06-02/1975-06-04"


@pytest.mark.parametrize(
    ("dates", "expected"),
    [
        # A partial date containing an exact one says no more about when,
        # before or after it
        (["1980-05-14", "1980"], "1980-05-14"),
        (["1980", "1980-05", "1980-05-14"], "1980-05-14"),
        # Partial dates that contain no other still count, at either end
        (["2011-11", "2011-12-05"], "2011-11/2011-12-05"),
        (["1980-05-14", "1981"], "1980-05-14/1981"),
        (["1980", "1981-02", "1981-02-10"], "1980/1981-02-10"),
    ],
)
def test_recording_date_with_partial_dates(dates, expected):
    relations = [dated("artist", "performer", date) for date in dates]
    assert recording_date({"relations": relations}) == expected


@pytest.mark.parametrize(
    ("spans", "expected"),
    [
        # A range given less exactly at its start began some time then
        ([("2011-12", "2011-12-07")], "2011-12/2011-12-07"),
        # Each player credited with it
        ([("2011-12", "2011-12-07"), ("2011-12", "2011-12-07")], "2011-12/2011-12-07"),
        # And a conductor's month beside it
        ([("2011-12", "2011-12-07"), ("2011-12", None)], "2011-12/2011-12-07"),
        # Or at its end
        ([("2011-12-05", "2011-12")], "2011-12-05/2011-12"),
        # A partial date isn't the same sessions as a more exact one outside
        # its relationship's range: these sessions ended before 1990-05-03
        ([("1990", "1990-02"), ("1990-05-03", None)], "1990/1990-05-03"),
        # nor for one that is left out itself: the "1990-02" that gives way
        # to 1990-02-10 doesn't stand in for the "1990" of sessions that
        # ended before then
        ([("1990", "1990-02-01"), ("1990-02", "1990-03"), ("1990-02-10", None)], "1990/1990-03"),
        # and these two ranges, each partial at one end, cover all of 2011
        ([("2011", "2011-03"), ("2011-06-01", "2011")], "2011"),
    ],
)
def test_recording_date_keeps_the_range_of_each_relationship(spans, expected):
    relations = [dated("artist", "performer", begin, end) for begin, end in spans]
    assert recording_date({"relations": relations}) == expected


def test_recording_date_of_a_single_day():
    assert recording_date({"relations": [dated("work", "performance", "1999-04-07")]}) == (
        "1999-04-07"
    )
    # A relationship with only an end ended then
    assert recording_date({"relations": [dated("artist", "vocal", end="1992")]}) == "1992"
    assert recording_date({"relations": [dated("work", "performance")]}) is None
    assert recording_date({}) is None


def test_recording_date_tag_is_written_or_deleted():
    metadata = FakeMetadata()
    apply_recording_date(metadata, {"relations": [dated("work", "performance", "1961")]})
    assert metadata[RECORDING_DATE_TAG] == "1961"
    apply_recording_date(metadata, {"relations": []})
    assert RECORDING_DATE_TAG in metadata.deleted
