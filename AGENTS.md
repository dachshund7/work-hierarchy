# AGENTS.md

Guidance for coding agents working in this repository.

Work Hierarchy is a MusicBrainz Picard 3 plugin that tags classical music with
its full work and movement hierarchy (opera → act → number, suite → several
movements in one track, and so on). The repository *is* the plugin: Picard
installs it by cloning it and loads `MANIFEST.toml` and `__init__.py` from the
top level, so every committed file ships to users.

`README.md` is the specification. Its "What gets written" rules and its
`work_hierarchy` field reference describe every behavior the code has. Read
the relevant rule before changing behavior, and update it in the same commit.

## Commands

```sh
uv sync                                  # Python 3.14 dev env, with Picard 3.0.6
uv run pytest                            # whole suite, a few seconds
uv run pytest tests/test_hierarchy.py::test_display_name
uv run pytest -k soundtrack
uv run pytest tests/test_real_titles.py -s  # how many real titles' sections are right
uv run pytest tests/test_part_names.py -s   # how many real parts are named right
uv run ruff check . && uv run ruff format --check .
uv run ty check
uv run scripts/fetch_fixtures.py         # re-download fixtures from MusicBrainz (network)
```

All of these pass on a clean tree.

## Two Python versions

The dev environment is Python 3.14, but the plugin runs in the interpreter
bundled with Picard, Python 3.10+. The plugin's files (`__init__.py`,
`hierarchy.py`) must stay 3.10-compatible; ruff (`target-version = "py310"`)
and ty (`python-version = "3.10"`) enforce it. `tests/` and `scripts/` may use
3.14.

## Architecture

- **`hierarchy.py`**: all resolution, naming and tag logic, as functions
  over MusicBrainz web service JSON. It must not import Picard or Qt: the
  tests import it directly, and `scripts/fetch_fixtures.py` loads it by file
  path. It writes tags through the `MetadataLike` protocol.
- **`__init__.py`**: the Picard side: metadata processors, the work lookups,
  and how they hold up Picard's album loading. It imports `.hierarchy`
  relatively, so it only imports as a package inside Picard. The root
  `conftest.py` stops pytest importing it, and ty ignores its unresolved
  import.

How a release is tagged:

1. With "Use track relationships", Picard's release JSON gives each recording
   the works it performs and each work's *immediate* parent only.
2. `process_album` (album metadata processor) builds `performances()` for each
   recording and starts an `AncestorLookup`. While lookups are pending it holds
   a CRITICAL album task, so Picard doesn't create the tracks until the
   hierarchy is complete.
3. `AncestorLookup._advance` loops: it calls `resolve()` on each recording with
   the works known so far, and `resolve()` reports what is still missing, in
   three stages: `unknown` (the next ancestors up), then `arranged` (the works
   that numbered parts arrange, needed to decide `work_index`), then `whole`
   (works performed whole, for the aliases and keys the release lacks; the
   aliases also steer which section a title names). Missing works come from the
   `WorkStore` cache, or else are requested, `WINDOW` (four) at a time, each
   answer sending the next, so a removed album leaves few lookups in Picard's
   queue. `resolve()` is pure and runs again once all of a round's works have
   answered, so it alone decides what to look up next. A lookup that isn't
   done always waits for a work the store will answer, or nothing would
   finish its album.
4. When nothing is missing, `finished()` completes the task and calls
   `album._finalize_loading`. `process_track` (track metadata processor) then
   resolves each track against the album's works and calls `apply_tags`.
5. Standalone recordings ("non-album tracks") finish loading before their
   lookups return. They are tagged at once with what is known, then tagged
   again by `_update_standalone_track`, which reruns the tagger scripts and
   keeps edits made in Picard meanwhile.

Each recording is resolved on its own. Which level is "the work"
(`_work_index`, the catalog-number rule) depends on the other works in the
same track, never on other tracks.

`WorkStore` is a single module-level instance. It merges concurrent requests
for a work and caches the raw responses for 10 minutes. It keeps the raw JSON,
not `WorkInfo`, so artists are named afresh under Picard's current
translation options. It also fails pending lookups when the web service drops
requests without calling their handlers, so an album never waits forever:
`_reply_finished` watches Picard's network manager for a reply canceled
without its handler being called (a transfer timeout on Qt 6.9 and
earlier), taking only one with the plugin's own query (`WORK_INC`) for its
own, and `_requests_changed` fails whatever is pending once Picard has
no requests left (Stop drops queued requests).

Failures degrade but never block: exceptions in lookups or resolution are
logged, the levels known so far are used, and the album still loads. Picard's
Stop button is the exception: albums still loading are left stopped. A
standalone recording's lookups end at Stop too, and it's tagged with the
levels found; an album's go on after a lookup dropped other than by Stop,
or it would never finish loading (`AncestorLookup._received`).

The plugin relies on some Picard internals:
`picard.mbjson._translate_artist_node` (guarded, falling back to `main_names`),
`album._pending_tasks`, `album._finalize_loading`, `web_service.manager`
(guarded: without it, canceled lookups are only noticed once Picard is idle),
`tagger.stopping` (read as false if missing), `NonAlbumTrack.callback`, which
Picard calls once a standalone recording's scripts have run (without it, their
output is found by running them again), and the `session_restore` task an album
has while Picard builds it from a saved session, with the options that say
whether Picard loads it again after (`_reloaded_after_restore`). It calls
`album.add_task` rather than `api.add_album_task` on purpose. The latter gives
blocking tasks a 30 second timeout, which rate-limited lookups for a box set can
exceed. When the pinned `picard` version changes, `tests/test_plugin.py` is what
catches breakage, except where the fakes stand in for Picard. Check those in
Picard's source: that `WebService.__init__` connects `manager.finished` to
`_process_reply`, the order in which `MainWindow.stop_network_requests` stops,
and that `Tagger.exit` sets `stopping` before the web service stops.

## Tests

- `tests/test_hierarchy.py`: the logic, against real MusicBrainz JSON and
  hand-built works (helpers `work()`, `link()`, `performed()`, and
  `FakeMetadata` from `support`).
- `tests/test_real_titles.py`: the sections read from every title of every
  partial recording of a few works, most with no parts, saved in
  `tests/fixtures/titles/` with the works each recording performs, so each
  is read as in Picard. Liszt's Piano Sonata in B minor, S. 178, and
  Sibelius's 7th have sections titled in many ways. Till Eulenspiegel's
  titles add catalog numbers its title lacks, and Ravel's Introduction et
  allegro's title names its sections. The partial recordings of Boléro and
  Bohemian Rhapsody are mostly excerpts and live versions, whose titles
  name none: they test the rules that keep such titles from naming a
  section. Their medleys are linked to each of their works, so their titles
  aren't read at all. Those of An der schönen blauen Donau, L'Apprenti
  sorcier and Le Sacre du printemps are titled in other languages than the
  work, or for a film or compilation ("Der Zauberlehrling: Hilferufe",
  "2001: The Beautiful Blue Danube Waltz (excerpt)"), so what's before a
  separator isn't always the work. Three numbers of Die Zauberflöte's
  finales are parts of its acts, read for the section of a part, which
  follows the act in the movement: many of their titles name the act again,
  in English ("Die Zauberflöte, K. 620: Act II. "Du also bist mein
  Bräutigam?""). Two parts of numbers of the Matthäus-Passion are a level
  further down, and titled as their number starts ("Matthäus-Passion, BWV
  244: Teil II, LVIIIa. …"). The test compares each title's excerpt, which
  for a work performed whole is its movement.
  `tests/real_titles.py` says which section each title names, judged by a
  reader rather than by the rules, and lists in `NOW` the titles the plugin
  reads wrongly today, with what it gives. A change to how titles are read
  fails it with the real titles the change fixes and breaks: update `NOW`
  to record them.
- `tests/test_part_names.py`: the name the plugin's climb (`_climb`) gives
  every part of a few works, saved in `tests/fixtures/part_names/` under
  the parent the plugin climbs to, with its position and the titles and
  keys of the levels above it. Operas and oratorios start their numbers'
  titles with their acts', often shortened ("Die Zauberflöte: Akt I. No. 1
  Introduktion …" under "Die Zauberflöte, K. 620: Akt I"), Mahler's 2nd,
  5th and 8th add their key in the middle, and the Passions' numbers list
  the parts below them, whose titles then start their parent's.
  `tests/real_part_names.py` names each part as a reader would and lists in
  `NOW` the parts named wrongly today, as `real_titles.py` does for titles.
  `_parent_prefix` both finds the parent's title in a part's and the
  work's in a track's, so a change to it must be checked against both
  tests.
- `tests/test_plugin.py`: the plugin, loaded by Picard's own plugin classes
  and running inside Picard 3's real album and track loading. Only the
  application object and the web service are faked. Lookups queue on
  `FakeWebService` until a test calls `picard_env.web.serve()` (optionally
  with `fail=`), which answers them from `tests/fixtures/works/<id>.json`,
  or `web.answer(work_id)`, which answers one. `web.stop()` does what Picard's Stop does, in its order, and
  `web.time_out(work_id)` times a lookup out as Qt 6.9 and earlier do.
  Load an album with `start_album_load(load_fixture("zauberfloete"))`.
- `tests/test_install.py`: commits the working tree (tracked, plus untracked
  files that aren't ignored) to a fresh repository and installs it through
  Picard's plugin manager in a subprocess. It fails if a file the plugin needs
  is ignored.
- Shared helpers live in `tests/support.py`, imported as `from support import
  …`. Don't import them from `conftest`: the root `conftest.py` makes that
  name ambiguous.

Fixtures are real MusicBrainz data, trimmed to what Picard and the plugin read.
To cover a new case, add the release to `RELEASES` or the work ID to `WORKS` in
`scripts/fetch_fixtures.py` and run it, rather than writing JSON by hand. For a
release, it looks up the works the plugin would, those `resolve()` says are
missing, so the whole release can be loaded in a test; `WORKS` is for works no
release needs. It downloads every fixture again, so check the diff for
MusicBrainz edits that change existing results. MusicBrainz orders a work's
keys differently from one answer to the next, so most files differ only in
that order: revert those. Fixtures are saved without aliases, so tests of
aliases build their work nodes inline. A work ID in `TITLE_WORKS` saves the
work's partial recordings too, with the works each performs, whose titles
then need their sections in `tests/real_titles.py`, and the work with the
names of its aliases, which the plugin has for a work performed whole once
it's looked up. A part of another work isn't looked up, so for one only
the works above it are saved, as its recordings need them. Many aliases are titles of tracks, sections and all
("Piano Sonata in B minor, S. 178: Andante sostenuto"), not other names of
the work. A work ID in `PART_WORKS` saves the levels above the work, and
each of its parts and of theirs all the way down, under the parent the
plugin climbs to (`WorkInfo.parent`), with each level's keys. Their names
then need labels in `tests/real_part_names.py`.

Reading sections from titles is guesswork from their shape, and each rule
written for a made-up title has tended to break real ones. Check a change
to it against `tests/test_real_titles.py`, and prefer naming no section to
naming a wrong one. Check a change to how parts are named against
`tests/test_part_names.py` too, where a part's whole title is better than
a name cut in the wrong place.

The same goes for reviews. A finding about how titles are read needs a
real title: one in `tests/fixtures/titles/`, or a recording's title on
MusicBrainz. A title made up to test a rule, such as "I: Allegro / Adagio"
for Till Eulenspiegel, isn't a finding, however wrong its section: every
rule that reads titles by their shape has such counterexamples, and fixing
them one review at a time has only moved the errors around. A fix must
read some real title better and none worse, where naming no section is
better than naming a wrong one. A title that gets no section though it
names one is a miss, the cost of that preference, not a bug.

## Conventions

- **No settings.** The plugin deliberately has no options: the tags are meant
  to be right as they are.
- **The `work_hierarchy` JSON** (`FORMAT_VERSION`, `Node.to_json`,
  `Segment.to_json`): new fields may be added freely. Bump the format version
  only when an existing field changes meaning. Document every field in the
  README.
- **Tags that don't apply are deleted**, so stale values leave the files. The
  one exception: when "Use track relationships" is off, `process_track`
  leaves all tags alone.
- **Versions.** The version appears in `MANIFEST.toml`, `pyproject.toml`,
  `uv.lock` (refreshed by `uv lock`) and the expected output in
  `tests/test_install.py`. Change all four together. A new tag or JSON field
  bumps the minor version, a fix bumps the patch version, and docs-only
  changes don't bump it. Bump once for the commits that haven't been pushed
  yet, not in each of them: Picard installs the plugin from `main` on
  GitHub, so a version no one pushed reaches no one. If an unpushed commit
  has bumped it already (`git log origin/main..HEAD -- MANIFEST.toml`),
  leave it, unless the commits now add a tag or JSON field and it was only
  a patch bump. `long_description` in `MANIFEST.toml` summarizes the
  features for Picard's plugin list, so keep it current.

## Writing

These rules cover the Markdown files (`README.md` and this one), the
descriptions in `MANIFEST.toml`, the GitHub release notes, docstrings,
comments and commit messages. The first applies to everything written in the
project, `docs/` and the tests included.

- American English everywhere: documents, docstrings and comments, log and
  commit messages, identifiers and test names (`behavior`, `canceled`,
  `catalog`, `labeled`, `summarize`). What comes from elsewhere stays as it
  is: MusicBrainz's titles, aliases and other data, quoted however they're
  spelled, Picard's and Qt's names and text, and the translations in the
  `MANIFEST.toml` `_i18n` tables.
- Plain, direct sentences that say what a thing does. No marketing words
  (powerful, seamless, simply), no filler (automatically, just, labels such
  as "Rules to know:"), and no opening sentence that describes the page
  ("This section describes…").
- Explain *why* with a concrete MusicBrainz example: a real work title such
  as "Die Zauberflöte, K. 620: Akt I", or a real recording's title for a
  rule that reads titles. A made-up title shows how a rule reads it, not why
  the rule is right, as the Tests section says.
- No em dashes. Use a colon, a semicolon, a comma, parentheses or a new
  sentence. Quoted titles keep their own, and so does the code that matches
  them as separators.
- **Bold** for the label that starts a list item naming a thing, such as a
  tag, a field or a convention, and for the names of Picard's UI elements
  (**Options → Plugins**, **Install plugin…**, the **URL** tab). Not for
  emphasis. An option's label is quoted as well: **Options → Metadata →
  "Use track relationships"**. `MANIFEST.toml` is plain text: there, write
  Options > Metadata and quote the label. UI names are written as Picard
  writes them, from its source (`picard/ui/forms/` and the `_()` strings in
  `picard/ui/`).
- Code formatting for what's typed or read literally: tag names and
  variables (`movement`, `_workid`), JSON fields, commands, file names and
  paths, and code. Titles and names from MusicBrainz go in double quotes.
- GitHub alert boxes (`> [!WARNING]`, `> [!IMPORTANT]`) only for what can
  cost the reader something, such as tags in their files that the plugin
  deletes or replaces. Anything else is plain text.
- Each fact in one place, which the others link to, so that two documents
  can't disagree. The README is the specification: AGENTS.md links to its
  rules rather than restating them, and `long_description` and the release
  notes sum them up. A link may sum a fact up in a clause; its details stay
  in its home.
- Check every claim against the code and the tests, not against another
  document. Counts of titles and parts read right come from running
  `tests/test_real_titles.py` and `tests/test_part_names.py` with `-s`.
- Hard-wrap prose at 80 columns, `MANIFEST.toml`'s descriptions included,
  except in the release notes, which keep each paragraph and list item to
  one line. Tables and code blocks can run longer.
- Commit subjects are imperative and describe behavior, not code ("Don't
  take the songs a soundtrack uses for its movements"). Commit bodies
  explain the MusicBrainz case that prompted the change.
- In the release notes, each item starts with a bold label and is a full
  sentence or more. What's new says what the plugin does now; Fixes says
  what went wrong before, as "Picard 3.0.6 changed how it runs tagger
  scripts, which broke re-tagging a standalone recording", then what it does
  instead. Each has a real MusicBrainz work as its example.

## Trying changes in Picard

In Picard 3, go to Options → Plugins → Install plugin… → **Local**, choose this
directory and tick **Load in-place (ignore git)**. Changes take effect the next
time Picard starts. Uninstall any copy installed from GitHub first, since both
copies have the same UUID.
