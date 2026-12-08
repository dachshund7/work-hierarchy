# Work Hierarchy: a MusicBrainz Picard 3 plugin

Tags classical music with its work and movement structure from MusicBrainz:

- **Any depth.** Follows "part of" relationships up as far as they go, so an
  opera number is tagged as opera → act → number, a mass section as
  mass → section, and a symphony movement as symphony → movement.
- **Several movements in one track.** A track that performs, say, movements
  V and VI of a suite gets both, in the right order.
- **Partial tracks and unlinked movements.** Reads the recording's title when
  a movement or a single-movement work is split across tracks, and falls back
  to `<Work>: <Roman numeral>. <Movement>` titles when MusicBrainz doesn't
  link a movement to its work.
- **Inherited credits.** Fills in composers, writers and lyricists from
  parent works when MusicBrainz credits only the parent.
- **Recording dates.** Writes a `recordingdate` tag from the dates
  MusicBrainz gives the recording's performances and sessions, so a reissue
  can be told from the recording it reissues.
- **Arrangements.** Records in `work_hierarchy` which work an arrangement
  arranges — so a lute arrangement of a violin partita can be told from the
  partita whose title it shares — and who arranged it, for which instruments,
  with dates for both composers and arrangers (such as Bach's 1723 and
  Busoni's 1898 on Busoni's piano arrangement of a chorale prelude).
- **Other names and keys.** Includes each work's aliases in any language and
  its keys in `work_hierarchy`, so a player can find Schubert's "Quintett
  A-Dur, D. 667 „Forellenquintett“" by "Trout".
- **Machine-readable output.** Alongside the standard tags, a
  `work_hierarchy` tag holds JSON describing every work in the track and its
  path from the top-level work, for players that want to show the structure
  or list the movements a track contains.

It replaces the Work & Movement plugin, which looks only one level up and
uses only the first work linked to a recording. Disable that plugin when
using this one.

## Requirements

- Picard 3. (Version 0.1 of this plugin is for Picard 2.9 to 2.13.)
- **Options → Metadata → "Use track relationships"** must be enabled. Without
  it MusicBrainz doesn't send work relationships, and the plugin leaves tags
  alone.

## Installing

In Picard, go to **Options → Plugins**, click **Install plugin…**, and on the
**URL** tab enter:

```
https://github.com/dachshund7/work-hierarchy
```

leaving **Ref** empty. Or from a terminal:

```sh
picard-cli plugins install https://github.com/dachshund7/work-hierarchy
```

The plugin isn't in Picard's plugin registry, so Picard warns that it's
unregistered before installing it. Updates are installed from **Options →
Plugins** like any other plugin's.

## What gets written

For [*Keyboard Suites*](https://musicbrainz.org/release/9706c884-fede-44d6-879d-cf19cd75a92e)
track 4, which is a performance of BWV 831 movements V and VI:

| Tag              | Value                                               |
| ---------------- | --------------------------------------------------- |
| `work`           | Ouvertüre nach französischer Art h-Moll, BWV 831    |
| `movement`       | Passepied I / Passepied II                          |
| `movementnumber` | 5                                                   |
| `movementtotal`  | 11                                                  |
| `showmovement`   | 1                                                   |
| `work_hierarchy` | JSON ([see below](#the-work_hierarchy-tag))         |

And for an opera number (Die Zauberflöte → Akt I → No. 1):

| Tag              | Value                                                              |
| ---------------- | ------------------------------------------------------------------ |
| `work`           | Die Zauberflöte, K. 620                                            |
| `movement`       | Akt I: No. 1 Introduktion „Zu Hilfe! Zu Hilfe!” (Tamino, Damen)    |
| `movementnumber` | 1                                                                  |
| `movementtotal`  | 31                                                                 |
| `showmovement`   | 1                                                                  |
| `recordingdate`  | 1937-11-08/1938-03-08                                              |

Summary of every tag and script variable the plugin touches (tags that don't
apply are deleted so stale values leave files):

| Tag or variable | What the plugin does |
| --- | --- |
| `work` | Set to the work title(s) ([Choosing the work](#choosing-the-work)); left untouched if there are no works and no title fallback |
| `movement`, `movementnumber`, `movementtotal`, `showmovement` | Set for movements and sections ([Movements and numbering](#movements-and-numbering)); deleted when none apply |
| `work_hierarchy` | Compact JSON describing the MusicBrainz hierarchy ([The `work_hierarchy` tag](#the-work_hierarchy-tag)); deleted when there are no linked works |
| `recordingdate` | ISO 8601 date or interval from performance and session dates ([Recording dates](#recording-dates)); deleted when MusicBrainz has none |
| `composer`, `composersort`, `musicbrainz_composerid` | Appends inherited composers from parent works ([Inherited composers, writers and lyricists](#inherited-composers-writers-and-lyricists)) |
| `writer`, `_writersort` | Appends inherited writers from parent works |
| `lyricist`, `_lyricistsort` | Appends inherited librettists, lyricists and writers for works with words |
| `musicbrainz_workid` | Left as Picard sets it (the performed works' IDs) |
| `_recording_work`, `_recording_workid` | Script variables keeping Picard's original `work` and `musicbrainz_workid` |
| `_workid` | Script variable holding the MusicBrainz ID(s) of `work` ([Script variables and Picard options](#script-variables-and-picard-options)) |

Tagger scripts run after the plugin has finished, so they can use all of
these tags and variables.

### Choosing the work

- **Top-level work, or catalogue-numbered part.** `work` is the top-level
  work, unless a part of it has a catalogue number of its own — one the works
  above it don't have — that every performed part of that top-level work in
  the track belongs to. Then the deepest such part is the work: each Prelude
  and Fugue of *The Well-Tempered Clavier* (BWV 846 and on), each sonata of a
  set like *12 sonate da camera, op. 2* (op. 2 no. 4). Acts and books have no
  catalogue numbers, so an opera stays the work. A catalogue number can have
  letters after its separator, such as a key's in "TWV 51:D7" or
  "Hob. XVI:G1".
- **Whole parts and arrangements.** A track of a whole catalogue-numbered
  part, such as a Prelude and Fugue in one track, has no movement tags.
  Because movements often repeat their work's number, or give it another one,
  the performed work itself only counts as the work when it has parts, or
  when it arranges a whole work that is no part of another (a collection
  doesn't count): each of Busoni's *10 Choral Preludes, BV B 27* is a work,
  as it has the BWV number of the chorale it arranges.
- **Collections.** "Part of collection" relationships (such as *6 Partitas,
  BWV 825-830*) are not followed. The partita stays the work; the collection
  is recorded in `work_hierarchy`.
- **Soundtracks.** MusicBrainz lists the songs a film uses as parts of its
  soundtrack, as *50/50* lists Pearl Jam's "Yellow Ledbetter" and Radiohead's
  "High and Dry". A part of a soundtrack that credits its music to someone
  (a composer, or a writer, as many songs have instead), but to none of the
  people the soundtrack credits, is someone else's song: it becomes a work of
  its own, gets no movement tags, and the soundtrack isn't in
  `work_hierarchy`. The cues of a score, by its composer, stay its movements.
  So does a part that credits no one, as nothing tells it from a cue
  (crediting it on MusicBrainz fixes that). A cue credited only to a composer
  the soundtrack doesn't credit, such as one who wrote additional music, is
  taken for a song.
- **Works without parts, or no works.** A recording of a work without parts
  (such as a song) gets `work` and no movement tags. If a recording is linked
  to both a work and one of its parts (an editing mistake on MusicBrainz), it
  is treated as a performance of the part. When a recording has no work
  relationships and its title doesn't match the
  [unlinked-movement format](#unlinked-movements), the movement tags,
  `work_hierarchy` and `_workid` are deleted so stale values don't linger in
  files, and `work` is left as it is.

### Movements and numbering

- **Levels and `showmovement`.** `movement` names every level below the work,
  joined with ": ", with their numbers ("I. oddíl: III. Sequentia: Quid sum
  miser"), except the performed work's number, which goes in
  `movementnumber`. `showmovement` is set to `1` whenever `movement` is set,
  and deleted otherwise. Players that want a different level can read it from
  `work_hierarchy`.
- **Several works in one track.** Their names are joined with " / ". Levels
  they share are named once ("Akt II: „Die Strahlen…” / „Heil sei euch…”").
  `movementnumber` and `movementtotal` come from the first movement.
- **Position and total.** `movementnumber` is the position in the parent work
  (MusicBrainz's ordering of the parts). `movementtotal` is the parent's
  highest position. Positions sometimes have gaps: Act I of *Die Zauberflöte*
  has 27 numbered parts positioned up to 31.
- **Stripping the parent's title and matching number.** Movement names have
  their parent's title removed, along with a leading number like "V." when it
  matches the movement's position. Because MusicBrainz often titles parts
  with a shortened form of the parent's title ("Die Zauberflöte: Akt I. No.
  1 …" under "Die Zauberflöte, K. 620: Akt I"), the match allows words to be
  skipped:
  - A number straight after the shortened title is the part's own, even if
    the parent's title has that number further on: "Die Zauberflöte: I.
    Ouvertüre" under "Die Zauberflöte, K. 620: Akt I" is "Ouvertüre", number
    I, not a part of "Akt I". It is the parent's when the parent's title goes
    on as the part's does ("Requiem: I. oddíl: III. Sequentia: Quid sum
    miser" under "Requiem, op. 89, B. 165: I. oddíl" is "Sequentia: Quid sum
    miser", number III), or when the part's own number follows it because the
    parent's title was shortened to its number ("Requiem: I. III. Sequentia"
    is "Sequentia", number III, too).
  - A hyphen inside a word joins it and doesn't end the parent's title:
    "Goldberg-Variationen: Aria" under "Goldberg-Variationen, BWV 988" is
    "Aria", and "Symphony no. 4 in B-dur: I. Adagio" under "Symphony no. 4 in
    B-flat major, op. 60" keeps its title rather than becoming "dur: I.
    Adagio".
- **Parents whose titles list their parts.** A parent's title can list its
  own parts, as the numbers of the Matthäus-Passion do ("Matthäus-Passion,
  BWV 244: Teil I, IVa. "Da versammelten sich die Hohenpriester"
  (Evangelista) - IVb. Cori "Ja nicht auf das Fest" - …"), so a part's title
  quotes it past where the parent's own name starts. A part's title is read
  against its grandparent's title too, and its name starts after that when
  the parent's title reaches no further in it, or reaches past words that
  don't start the parent's own name: "Matthäus-Passion, BWV 244: Teil I, IVa.
  "Da versammelten sich die Hohenpriester" (Evangelista)" becomes "IVa. "Da
  versammelten sich die Hohenpriester" (Evangelista)" (after
  "Matthäus-Passion, BWV 244: Teil I"), and "…: Teil II, XXXVIb. "Er ist des
  Todes schuldig" (Chori)" keeps "XXXVIb." because its parent's own name
  starts with "XXXVIa.".
- **Parent's key added in the part's title.** A part's title can add its
  parent's key when the parent's title lacks it, as the movements of Mahler's
  symphonies do: "Symphony no. 5 in C-sharp minor: IV. Adagietto. Sehr
  langsam" under "Symphony no. 5" (whose key on MusicBrainz is C-sharp minor)
  becomes "Adagietto. Sehr langsam". When the parent's title isn't found at
  the start of a part's, it's looked for again without "in" and one of the
  parent's keys, as MusicBrainz gives them.
- **Repeated numbered levels.** A part's title can name a level above it
  again in other words after the work's shortened title. When a level below
  the work is named by a word and its number (such as an act of an opera) and
  the part's name starts with a word and the same number, either way round,
  before a separator, the level is left out: "Die Walküre: Act 2. “Mit tiefem
  Sinne … Was verlangst du?” (Wotan, Fricka)", a part of "Die Walküre, WWV
  86B: Akt II, Scene I "Nun zäume dein Roß, reisige Maid"", becomes "“Mit
  tiefem Sinne … Was verlangst du?” (Wotan, Fricka)", so `movement` doesn't
  name the act twice. The part's own number is taken off first: "Requiem v
  B-moll, op. 89, B. 165: I. oddíl: I. Introitus: Requiem aeternam" under
  "… I. oddíl" is "Introitus: Requiem aeternam", number I, though "I.
  Introitus" has the shape and number of "I. oddíl".

### Partial recordings

When MusicBrainz marks a recording's performance of a work `partial` — and
the track contains no other work — the plugin reads the recording's title to
name the part or section. A track that contains other works too (such as the
end of an overture and the Bourrée after it, "Wien - Medley" linked to "An
der schönen blauen Donau, op. 314" and five songs, or "Viennese Waltzes:
Introduction to the Music" linked to it and two other waltzes) keeps the
works' names, as its title names them all. A dash at the end of the title,
which marks a part running on into the next track ("Adagio –"), is left out.

- **Part of a movement.** One half of an overture split across two tracks is
  named after its recording's title — "Ia. Overture – Adagio" in "Music for
  the Royal Fireworks, HWV 351: Ia. Overture – Adagio", rather than
  "Ouverture", which MusicBrainz links all the halves to — while the levels
  above stay in `movement`. If the title is the movement's own
  ("Matthäus-Passion, BWV 244: Teil II, LVIIIa. "Und da sie an die Stätte
  kamen" (Evangelista)"), it names no part and the track keeps the movement's
  name. When the movement is in a level named by a word and its number, such
  as an act of an opera, and the title names that level again its own way (a
  word and the same number, either way round, before a separator), the level
  is left out: "Die Zauberflöte, K. 620: Act I, Scene XIV. Monologue", part
  of a number of "Die Zauberflöte, K. 620: Akt I", gets the `movement` "Akt
  I: Scene XIV. Monologue", not "Akt I: Act I, Scene XIV. Monologue", and
  "Die Zauberflöte: II. Akt, 27. Auftritt (Pamina, Die drei Knaben). Pamina:
  “Du also bist mein Bräutigam?”" names "27. Auftritt (Pamina, Die drei
  Knaben). Pamina: “Du also bist mein Bräutigam?”". A number in a set, as
  "No. 2" is, is never the level.
- **Part of the work itself.** Read the same way, with the section it names
  becoming `movement`. Liszt's Piano Sonata in B minor, S. 178, is one work
  on MusicBrainz with no parts, and recordings split into tracks are linked
  to it as `partial`: "Piano Sonata in B minor, S. 178: II. Grandioso –
  Recitativo –" gets the `movement` "II. Grandioso – Recitativo". Any number
  in the title stays in the name, and there is no `movementnumber` or
  `movementtotal`, as MusicBrainz doesn't number the sections and releases
  divide a work differently (another track of the same recital is "IV.
  Allegro energico (Fugato) – V. Andante sostenuto – Lento assai").
- **Finding the part in the title.**
  - When the title starts with the work's title (or its parent's, for a
    movement), or quotes it after words of the title in another order, the
    part follows it: "Royal Fireworks Music - Overture - Adagio" names
    "Overture - Adagio", and "Piano Sonata in B minor S 178, Andante
    sostenuto - Quasi Adagio" gets "Andante sostenuto - Quasi Adagio" (the
    comma ends the work's title, not the dash). After the whole of the work's
    title — every word of it — other words name a section even when the title
    has them too ("Introduction and Allegro: Allegro" gets "Allegro"). A
    title that skips words of the work's names only the work with them after
    it too ("Symphony No. 7, Op. 105 - C major" for "Symphony no. 7 in C
    major, op. 105" names none). A hyphen inside a word doesn't end the
    work's title, so "Große Fuge B-dur, op. 133: b. Meno mosso e moderato"
    reads after the colon instead, naming "b. Meno mosso e moderato".
  - Otherwise, as for a title in another language, the title is read as
    `<Work>: <Part>` or `<Work> - <Part>`: "Feuerwerksmusik: Ouvertüre (Teil
    1)" names "Ouvertüre (Teil 1)", and "Der Zauberlehrling: Hilferufe (Takt
    695 – 735)" gets "Hilferufe (Takt 695 – 735)" though "L'Apprenti
    sorcier" has no German alias. The work after ": " can itself be followed
    by a section ("Liszt: Sonata for Piano in B minor, S. 178: Andante
    sostenuto"). After an alias before the separator, words of that name
    still name a section, as after the work's title ("Till Eulenspiegel's
    Merry Pranks: Till's Pranks" gets "Till's Pranks").
- **Catalogue numbers in titles.** A catalogue number MusicBrainz's title
  lacks, after a comma, belongs to the work (with a bracketed note like a
  year before ": " skipped): "Till Eulenspiegels lustige Streiche, op. 28:
  Epilog" and "Till Eulenspiegels lustige Streiche, op. 28 (1895): Epilog"
  get "Epilog", and "Boléro, M. 81 (excerpt)" gets none. Two catalogue
  numbers joined by "/" are read as one, as Searle's and Raabe's are in
  "Piano Sonata in B minor, S178/R21: Lento assai", which gets "Lento assai".
  Each word of a catalogue number counts once ("Boléro, op. 2 2" gets "op. 2
  2", its last "2" being neither the number's nor the title's), and a
  section's own number stays even when the catalogue number has it too
  ("Piano Sonata no. 1 in F minor, op. 2 no. 1: 1. Allegro" gets "1.
  Allegro"). At the end of the title, apart from brackets, a catalogue number
  is the work's along with any words before it ("An der schönen, blauen
  Donau, Walzer, Op. 314 [Excerpt]" names none). After ": " or a dash, what
  looks like a catalogue number stays part of the section ("Symphony: B. 1.
  Allegro" gets "B. 1. Allegro", and "Till Eulenspiegels lustige Streiche,
  op. 28: Epilog, m. 600–657" gets "Epilog, m. 600–657"), except that a
  catalogue number or measure numbers alone never name a section, whatever
  separates them ("Boléro, M. 81", "Boléro, M81", "Boléro: M. 81", "Boléro -
  M. 81" and "Piano Sonata in B minor, S. 178: m. 105–118" all name none).
- **When a title names no part.** A track keeps the movement's name (or gets
  no movement tags, for a whole work) when:
  - **Only the work is named:** A shortened form of the work's title
    ("Sinfonie Nr. 7 C-Dur" for "Sinfonie Nr. 7 C-Dur, op. 105"), one with a
    catalogue number MusicBrainz's title lacks, or one where what follows the
    separator is the work's title or one of its `aliases` (whatever it has in
    brackets): "Liszt: Piano Sonata in B minor", "Handel: Music for the Royal
    Fireworks (excerpt)", "Handel: Royal Fireworks Music (excerpt)",
    "Opening: Bohemian Rhapsody (stage intro)", "Fantasia 2000: The
    Sorcerer's Apprentice (excerpt)", and "2001: The Beautiful Blue Danube
    Waltz (excerpt)" (which ends with the alias "Blue Danube Waltz" of "An
    der schönen blauen Donau, op. 314"). Nor does a title with another
    separator after an alias ("Dukas: The Sorcerer's Apprentice: Part 1"
    names none, though "Dukas: L'Apprenti sorcier: Part 1" gets "Part 1", as
    only the work's own title is taken off the front of a section), or one
    with the work's title further on after other words ("Bach: Cello Suite
    no. 1 - Prelude - part 1" for the Prélude of "Suite no. 1 in G major, BWV
    1007", or "Medley: Yesterday / Hey Jude" for "Hey Jude").
  - **Another work or a medley follows:** Wherever the work's title is, what
    follows it after "/" or ";" is another work ("Yesterday / Michelle",
    "Medley: Yesterday / Hey Jude", "Boléro, M. 81 / La Valse"). A list after
    the separator, with ";" or spaced "/", also names no section when what's
    before it isn't the work by its title or an alias (a single word of a
    longer name doesn't count): "Viennese Waltz Medley: Blue Danube / Vienna
    Blood / Gipsy Baron" and "Strauss: Wiener Blut / Kaiserwalzer / Rosen aus
    dem Süden" (despite the alias "Strauss - Blue Danube Waltz") name none.
    After the work or an alias, a list names the tempos of a section: for
    Sibelius's "Sinfonia nro 7 C-duuri, op. 105" (alias "Symphony no. 7 in C
    major, op. 105"), "Symphony no. 7 in C, op. 105: II. Vivacissimo; Adagio"
    gets "II. Vivacissimo; Adagio", and for "Music for the Royal Fireworks,
    HWV 351: I. Ouverture" (parent alias "Feuerwerksmusik"),
    "Feuerwerksmusik: Ouvertüre / Allegro" names "Ouvertüre / Allegro". Works
    performed whole and parents of movements are looked up for their
    `aliases`; without the alias, such a title names none.
  - **Ambiguous separators:** A dash follows a bracket, adding a performer or
    version ("Music for the Royal Fireworks (excerpt) - Handel", "Yesterday
    (Live) - 2009 Remaster"). Or a part number comes before the dash, where
    the title doesn't say whether the section starts at the number ("Sonate
    en Si Mineur 1. Lento Assai - Allegro energico") or follows the dash
    ("Sonate h-Moll, Konzert am 15. Mai - Andante"). Or a ";" or spaced "/"
    comes before the separator ("Symphony No. 7 in C major Op. 105;
    Vivacissimo - Adagio -" for "Sinfonia nro 7 C-duuri, op. 105", or
    "Yesterday / Michelle - Live" and "Yesterday / Michelle: Live" for
    "Michelle"). An unspaced "/" joins catalogue numbers instead and doesn't
    count ("Klaviersonate h-Moll, S178/R21 - Lento assai" names "Lento
    assai").
  - **Brackets:** Separators in brackets don't count ("Yesterday (live,
    1965-08-15: Shea Stadium)", "Piano Sonata (op. 1 - live)" under "Piano
    Sonata, op. 1", "(Yesterday: Live at Shea Stadium)", "Beatles -
    (Yesterday: live)"). Text that is only in brackets after the separator of
    a `<Work>: <Part>` title says something of the track rather than which
    part it is, so "Beatles - (live)" names none; after the work's own title
    and a separator it does name one ("Piano Sonata in B minor, S. 178:
    [Recapitulation]" gets "[Recapitulation]", "Music for the Royal
    Fireworks: (Adagio)" names "(Adagio)").
  - **Excerpt words:** The rules read a title's shape rather than what its
    words mean, except for a word alone after the separator (bracketed or
    not) that says the track is an excerpt: excerpt, extract, extrait, Auszug
    or Ausschnitt ("Boléro - extrait", "On the Beautiful, Blue Danube:
    Excerpt"). Nor does text after a separator (following something other
    than the work's title) that ends with one of those words alone in
    brackets, so "Fantasia 2000: The Sorcerer's Apprentice (excerpt)" still
    names none even if a failed lookup leaves the work without aliases.
- **Known limits.** Three cases still come out wrong:
  1. What follows a separator after the work's title is taken for a section
     even when it's the track's version or performer, bracketed or not:
     "Yesterday - Remastered 2009" gets "Remastered 2009", "“10” (’79) –
     Bolero: Short Version" gets "Short Version", "Requiem, K. 626 - Live"
     gets "Live", and "Yesterday: (live)" gets "(live)".
  2. A dash after a bracket is taken for a note even when the bracket
     translates the title: "Vltava (Die Moldau) - Allegro" names no section.
  3. What's before the separator is taken for the work in another language
     even when it's an album or compilation, unless an alias or a list
     follows: "Gramophone Magazine Contest Samples: Identify 5 works on a
     watery theme [October 2001 Sample 5]" gets "Identify 5 works on a watery
     theme [October 2001 Sample 5]" for "An der schönen blauen Donau, op.
     314".

### Unlinked movements

Many movements on MusicBrainz aren't linked to their work, but are titled
like one of its parts ("Suite for Cello Solo no. 1 in G major, BWV 1007: I.
Prélude"), and many recordings aren't linked to works at all.

- When the performed works have no parent and aren't in a collection, or
  there are none, their titles — or the recording's — are read as
  `<Work>: <Roman numeral>. <Movement>`, as the Work & Movement plugin does,
  for `work`, `movement` and `movementnumber` (with `showmovement` set to
  `1`).
- A dash at the end, marking a movement that runs on into the next track, is
  left out: "Symphony no. 5 in C minor, op. 67: III. Allegro –" gets the
  `movement` "Allegro".
- Several such movements of one work in a track are named in the order of
  their numerals, and so are their segments in `work_hierarchy`, as
  MusicBrainz gives the works in no particular order: a track of "Ouvertüre
  nach französischer Art h-Moll, BWV 831: IX. Bourree II" and "…: VIII.
  Bourree I" gets the `movement` "Bourree I / Bourree II" and the
  `movementnumber` `8`.
- A track with only part of such a movement, whose title names the part, is
  named as it would be if MusicBrainz linked the movement to its work: "Suite
  for Cello Solo no. 1 in G major, BWV 1007: I. Prélude: Coda" gets the
  `movement` "Prélude: Coda" and the `movementnumber` `1`, and its `work` is
  still the suite, as for the suite's other movements. So does a title with
  only the movement's words: "Symphony no. 4 in B-flat major, op. 60: I.
  Adagio", part of "…: I. Adagio – Allegro vivace", gets the `movement`
  "Adagio". `work_hierarchy` still describes only the works MusicBrainz
  links, so its `excerpt` is `null` there, as the title names no section of
  the movement taken as a work of its own.

### Inherited composers, writers and lyricists

MusicBrainz often credits a composer, writer or librettist on a work or an
act without repeating the credit on every movement or number.

- **Composers and writers.** When a performed work credits no one for its
  music — no composer and no writer (MusicBrainz's credit for words and music
  together, as many songs have) — but a work above it does, the nearest such
  work's composers are added to `composer`, `composersort` and
  `musicbrainz_composerid`, and its writers to `writer` and `_writersort`.
  - A song of a musical, by its writer, takes none of the musical's
    composers, as Picard writes the writer to `writer`. A verse of the song
    that credits no one takes the song's writer, who wrote it, and not the
    musical's composer, who didn't.
  - Writers are added whether the work has words or not, as Picard writes a
    work's own writers for an instrumental recording too.
  - A verse that credits its own librettist or lyricist takes the song's
    writer as a composer instead, as the writer wrote only its music, and so
    does a verse whose words a work between them credits: in a show credited
    to its writer, a verse of a song that credits only its lyricist takes the
    show's writer as its composer and the song's lyricist as its lyricist.
- **Librettists and lyricists.** In the same way, when a performed work with
  words credits no librettist, lyricist or writer, but a work above it does,
  the nearest such work's librettists and lyricists are added to `lyricist`
  and `_lyricistsort`, and so are its writers unless the work took them as
  writers already: a verse of a song by its writer that credits its own
  composer takes the writer as its lyricist, as the writer wrote only its
  words.
  - On one recording of *Die Zauberflöte*, "Die Zauberflöte: Akt II. „Tamino
    mein! O welch Glück!” (Pamina, Tamino)" credits no one, though the
    numbers around it credit Emanuel Schikaneder, so it takes Schikaneder
    from "Die Zauberflöte, K. 620: Akt II".
  - A work has words if MusicBrainz gives it a language other than
    "[No lyrics]": the Ouvertüre and "Marsch der Priester" take no lyricist,
    and neither does a work whose language MusicBrainz doesn't give, or a
    recording marked `instrumental`, for which Picard writes no lyricists
    either.
- **Ordering, naming and deduplication.** Inherited credits are added after
  any Picard set for the track's other works, named the way Picard names the
  ones it sets itself (see [Composer names in other
  scripts](#composer-names-in-other-scripts)). Writers and lyricists are
  added once each by name, as Picard writes no IDs for them. A writer or
  librettist Picard set for another work the recording is linked to isn't
  added again, even if Picard named them differently there (by an alias in
  your language or as the relationship credits them — "Modest Tchaikovsky",
  where the opera's lookup gives "Modest Ilyich Tchaikovsky"). That includes
  another number in the track, or the parent work itself when a recording is
  linked to both a song and a verse, or both an opera and one of its numbers.

### Recording dates

- `recordingdate` runs from the earliest to the latest date MusicBrainz gives
  the recording's performance of its works and the sessions of its players,
  singers and conductors, and of its recording, balance and sound engineers
  (who work at the sessions too), formatted as an ISO 8601 interval
  ("1937-11-08/1938-03-08") or a single date when they're the same. Dates of
  other relationships are left out, as they can be later (a mix) or about the
  release (the phonographic copyright).
- **Partial dates.** Dates can be partial ("2011-12", "1992"). A partial date
  that contains a more exact date of another relationship is left out as the
  same sessions given less precisely: a conductor's "2011-12" beside players'
  sessions on 2011-12-05 to 2011-12-07 gives "2011-12-05/2011-12-07". A
  relationship's own begin and end are kept as the two ends of a range
  ("2011-12" to "2011-12-07" gives "2011-12/2011-12-07", as they began some
  time in December). A partial date is only left out for a more exact date
  within its own relationship's range — sessions from "1990" to "1990-02"
  ended before one on "1990-05-03", so the two give "1990/1990-05-03" — and
  never for a date that is left out itself: sessions from "1990" to
  "1990-02-01", beside others from "1990-02" to "1990-03" and one on
  1990-02-10, give "1990/1990-03" (the "1990-02" gives way to 1990-02-10,
  which is after the first sessions ended, so their "1990" stays).
- **Tag format.** Picard's `date` is the release date, and `originaldate` the
  first release's, which for a reissue is the closer of the two. When
  MusicBrainz has no date, `recordingdate` is deleted. Picard has no standard
  field for it, so it is written as a Vorbis comment `RECORDINGDATE`, a
  `TXXX` frame described `recordingdate`, an APE item `Recordingdate`, and a
  `----:com.apple.iTunes:recordingdate` atom, like `work_hierarchy`.

### Script variables and Picard options

- `musicbrainz_workid` is left as Picard sets it: the IDs of the works the
  recording performs. Picard's original `work` and `musicbrainz_workid`
  values are kept in the `_recording_work` and `_recording_workid` script
  variables, as with Work & Movement.
- `_workid` holds the MusicBrainz IDs of the works in `work`, one for each
  and in the same order (if two works in the same track share a title, such
  as Gounod's and Vavilov's "Ave Maria" in a medley, `work` lists both so the
  two match one for one): the suite's ID for track 4 above, where
  `musicbrainz_workid` has its two movements'. All tracks of a work have the
  same `_workid`, so a tagger script can copy it to a custom tag for players
  that group tracks by it; as a variable, it isn't written to files
  otherwise. It isn't set when `work` is read from titles, which names no
  work on MusicBrainz, or when there are no works.
- With **Options → Metadata → "Convert Unicode punctuation characters to
  ASCII"** on, the plugin converts what it writes as Picard converts its own
  tags. Picard converts them before plugins run, so `movement` would
  otherwise keep the dash of "II. Grandioso – Recitativo" and the quotes of
  „Zu Hilfe! Zu Hilfe!”, and an inherited composer with a Unicode hyphen in
  their name, as MusicBrainz writes Rimsky‐Korsakov's, would keep it. The
  titles and names in `work_hierarchy` are converted too, so they still match
  `work`, `movement` and the credit tags.

## Composer names in other scripts

MusicBrainz names some composers in the script of their language, such as
Валентин Сильвестров or Пётр Ильич Чайковский, and Picard writes those names
to `composer` unless it translates them. To have them in Latin letters, turn
on both of these in **Options → Metadata**:

- **"Artist names"**, under "Translate names when available:", with a
  language such as English in "Preferred locales:".
- **"Use artist sort name for translation"**. MusicBrainz sends no aliases of
  the composers linked to works, which Picard would translate from, so
  without this option their names stay as they are. With it, a name in
  another script is taken from the composer's sort name: "Tchaikovsky, Pyotr
  Ilyich" gives "Pyotr Ilyich Tchaikovsky". Names already in Latin letters
  stay as they are.

The composers, writers and lyricists this plugin adds from parent works, and
the composers, writers and arrangers in its `work_hierarchy` tag, are
translated the same way as the ones Picard writes, so they match whichever of
these options are on. They're never named as MusicBrainz credits them,
though, while Picard writes the name a credit gives an untranslated artist
when **"Standardize artist names:"** is set to "Do not standardize artist
names": "Emanuel Johann Josef Schikaneder", as *Die Zauberflöte* credits its
librettist, where this plugin writes "Emanuel Schikaneder". Under the other
two settings, its default among them, Picard names them as this plugin does.
The default keeps a credit under a name the artist used to have, but tells
one only from the artist's aliases, which MusicBrainz doesn't send for the
artists linked to works.

## The `work_hierarchy` tag

A JSON object. Track 4 above:

```json
{
  "version": 1,
  "segments": [
    {
      "path": [
        {
          "id": "13c7fae5-83ee-4a34-be2f-efbf7a0e6639",
          "title": "Ouvertüre nach französischer Art h-Moll, BWV 831",
          "name": "Ouvertüre nach französischer Art h-Moll, BWV 831",
          "type": "Suite",
          "position": null,
          "number": null,
          "numeral": null,
          "part_total": 11,
          "part_attributes": [],
          "collections": [],
          "composers": [
            {
              "id": "24f1766e-9635-4d58-a4d4-9413f9f98a4c",
              "name": "Johann Sebastian Bach",
              "sort_name": "Bach, Johann Sebastian",
              "date": null
            }
          ],
          "writers": [],
          "arrangers": [],
          "disambiguation": "",
          "arrangement_of": null,
          "aliases": [
            "French overture in B minor, BWV 831",
            "Overture in the French style, BWV 831"
          ],
          "keys": ["B minor"]
        },
        {
          "id": "87f88e03-4f1d-3230-a37f-c12d23d8b091",
          "title": "Ouvertüre nach französischer Art h-Moll, BWV 831: V. Passepied I",
          "name": "Passepied I",
          "type": null,
          "position": 5,
          "number": 5,
          "numeral": "V",
          "part_total": 0,
          "part_attributes": ["movement"],
          "collections": [],
          "composers": [
            {
              "id": "24f1766e-9635-4d58-a4d4-9413f9f98a4c",
              "name": "Johann Sebastian Bach",
              "sort_name": "Bach, Johann Sebastian",
              "date": null
            }
          ],
          "writers": [],
          "arrangers": [],
          "disambiguation": "",
          "arrangement_of": null,
          "aliases": null,
          "keys": null
        }
      ],
      "work_index": 0,
      "attributes": [],
      "excerpt": null
    },
    {
      "path": [
        { "id": "13c7fae5-…", "…": "same top-level work as above" },
        {
          "id": "36580573-9b66-3a7f-95ef-b12fb0b915ef",
          "title": "Ouvertüre nach französischer Art h-Moll, BWV 831: VI. Passepied II",
          "name": "Passepied II",
          "type": null,
          "position": 6,
          "number": 6,
          "numeral": "VI",
          "part_total": 0,
          "part_attributes": ["movement"],
          "collections": [],
          "composers": [
            {
              "id": "24f1766e-9635-4d58-a4d4-9413f9f98a4c",
              "name": "Johann Sebastian Bach",
              "sort_name": "Bach, Johann Sebastian",
              "date": null
            }
          ],
          "writers": [],
          "arrangers": [],
          "disambiguation": "",
          "arrangement_of": null,
          "aliases": null,
          "keys": null
        }
      ],
      "work_index": 0,
      "attributes": [],
      "excerpt": null
    }
  ]
}
```

(The tag itself is written compactly, without whitespace.)

### Top-level and segment fields

- **`version`**: format version, currently `1`. It will change only if
  existing fields change meaning; new fields may be added without a change.
- **`segments`**: one entry per work the track performs, in performance
  order.
  - **`path`**: from the top-level work (first) down to the performed work
    (last). Paths in one track can have different lengths.
  - **`work_index`**: which node of `path` is the work, as for the `work`
    tag: `0` for the top-level work, or a part with a catalogue number of its
    own ([Choosing the work](#choosing-the-work)). It's the same for all
    segments under one top-level work.
  - **`attributes`**: the recording–work relationship's attributes, such as
    `partial`, `live`, `medley`, `instrumental` or `cover`.
  - **`excerpt`**: for a track with only part of the performed work
    (`partial`), and no other work, the name the recording's title gives that
    part when it isn't the performed work's `name`; otherwise `null`. It's in
    the form of `name`, without its parent's title or a number that matches
    its position, except when the performed work is the work: then it's the
    section the title names, without the work's title but with any number the
    title gives it ("II. Grandioso – Recitativo"), or `null` when the title
    names only the work ([Partial recordings](#partial-recordings)). Either
    way, without a dash at the end. It describes the works MusicBrainz links,
    so for a movement linked to a work of its own whose `work` and `movement`
    are read from titles ([Unlinked movements](#unlinked-movements)), the
    `excerpt` "Coda" gives the `movement` "Prélude: Coda".

### Path node fields

- **`id`**: MusicBrainz work ID.
- **`title`**: the full MusicBrainz title.
- **`name`**: the title relative to the parent
  ([Movements and numbering](#movements-and-numbering)); for the top-level
  work, the title.
- **`type`**: MusicBrainz work type (`Opera`, `Symphony`, `Aria`, …) or
  `null`.
- **`position`**: position in the parent work, or `null` for the top-level
  work or when MusicBrainz doesn't give one.
- **`number`**: the number to show for the work: its `position`, or else the
  number its title starts with (as in "Mass: II. Gloria"), or `null`.
- **`numeral`**: the number removed from the start of the title to give
  `name`, as the title writes it (`"V"` for "V. Passepied I"), or `null`. A
  number that disagrees with `position` stays in `name` instead.
- **`part_total`**: the highest position among this work's parts (the number
  of parts if none are numbered; `0` if it has none), or `null` if the work's
  own data couldn't be looked up.
- **`part_attributes`**: attributes of the relationship to the parent, such
  as `act`, `movement` or `number`, when MusicBrainz has them.
- **`collections`**: collections this work is part of, each with `id`,
  `title` and `position`.
- **`composers`**: the work's composers as linked on MusicBrainz, each with
  `id` (MusicBrainz artist ID), `name`, `sort_name` (the name to sort by, as
  `composersort` has it: "Bach, Johann Sebastian"), and `date`; `null` if the
  work's own data couldn't be looked up. Picard's own `composer` and
  `musicbrainz_composerid` tags cover only the performed works, while these
  are given for every level of the hierarchy, named as the composer tags are
  ([Composer names in other scripts](#composer-names-in-other-scripts)),
  though never as credited. A part's `composers` are empty when MusicBrainz
  links the composer only to its parent — even when the composer tags are
  inherited
  ([Inherited composers, writers and lyricists](#inherited-composers-writers-and-lyricists))
  — and when it credits its music to `writers` instead.
  - **`date`**: when they wrote the work, from the dates MusicBrainz gives
    the credit, written as `recordingdate` is: "1726/1731" for the Partita
    no. 1, BWV 825, "1791" for *Die Zauberflöte*. `null` when MusicBrainz
    gives none, which is often.
- **`writers`**: the artists credited as the work's writers — MusicBrainz's
  credit for words and music together, which many songs have instead of
  composers and lyricists ("High and Dry" has no `composers` and five
  `writers`, the members of Radiohead). Each has `id`, `name`, `sort_name`
  and `date`, as for `composers`; `null` if the work's own data couldn't be
  looked up. Picard writes the performed works' writers to `writer` by name,
  without IDs, so these are the only IDs the tags have for them. A work with
  `writers` credits its music, as one with `composers` does: the music of a
  part that has neither is by the `composers` and `writers` of the nearest
  work above it that has either. A verse that credits no one, in a song by
  its writer, is by the song's writer, and not by the composer of the musical
  the song is in.
- **`arrangers`**: the artists credited with arranging the work, as arranger,
  instrument arranger, orchestrator or vocal arranger, all of which Picard
  writes to `arranger` for the performed works; each with `id`, `name`,
  `sort_name` and `date` (as for `composers`), and `instruments`; `null` if
  the work's own data couldn't be looked up. Each date is its own credit's:
  "Nun komm' der Heiden Heiland, BWV 659, BV B 27/3", Busoni's piano
  arrangement of Bach's chorale prelude, dates Bach's credit 1723 and
  Busoni's 1898, when he made the arrangement.
  - **`instruments`**: the instruments an instrument arranger credit says the
    work was arranged for, named in English as MusicBrainz names them,
    whatever the language of the titles: `["piano"]` for Busoni. Empty for
    the other kinds of arrangement, as an orchestration is for orchestra, and
    a vocal arranger's credit names voices, not instruments.
- **`disambiguation`**: the comment that MusicBrainz gives the work to tell
  it from works with the same title, such as "for two pianos, Busoni", or
  `""` when it has none; `null` if the work's own data couldn't be looked up.
- **`arrangement_of`**: for an arrangement, the work it arranges, with `id`
  and `title`; otherwise `null`, also when the work's own data couldn't be
  looked up. MusicBrainz keeps the arrangements that have no work of their
  own under a "catch-all for arrangements" work, such as the one for Bach's
  Violin Partita no. 2, which is an arrangement of the partita. Some originals
  are linked to their catch-all the wrong way round, as arrangements of it,
  so a catch-all is never taken for the work arranged.
- **`aliases`**: the work's other names on MusicBrainz, in any language, once
  each and without its `title`, such as "Piano quintet in A, 'Trout
  Quintet'"; `null` if they weren't looked up. They're looked up for the
  works above the performed ones and for a work performed whole, but not for
  the movements of a work.
- **`keys`**: the work's keys on MusicBrainz, usually one, in English
  whatever the language of its title: `["B minor"]` for "Ouvertüre nach
  französischer Art h-Moll, BWV 831". Empty when MusicBrainz gives it none;
  `null` if the work's own data wasn't looked up, or couldn't be. They're
  looked up for the same works as `aliases`: a release gives the works it
  links without their keys, so the movements of a work have `null`, whatever
  keys MusicBrainz gives them.

### Grouping

- To group tracks by composition, use the `id` of the path node at
  `work_index`, which tagger scripts have as `_workid`. Within a composition,
  sort by the `position` values along each path.
- Each segment is one movement, so a track with two segments can be listed
  under both movements.
- **Timing isn't included.** MusicBrainz doesn't record where in a recording
  each work starts, so the plugin doesn't say where one segment ends and the
  next begins, and it doesn't estimate. A track with several segments can't
  be split into one playable item per movement from this data alone.

## How it works

When Picard loads an album, the release data already includes, for each
recording, the works it performs and each work's immediate parent. The plugin
looks up each parent with `/ws/2/work/<id>?inc=artist-rels+work-rels+aliases`
to find the next level up, how many parts it has, who composed it, its key
and its other names, and repeats until it reaches a top-level work, or a
soundtrack that lists the work as one of the songs the film uses
([Choosing the work](#choosing-the-work)). A work performed whole, which
isn't a parent, is looked up too, for its key and its other names, and so is
the work that a part with a catalogue number of its own arranges, to see that
it's a whole work.

Lookups are deduplicated across the whole release (twenty tracks of three
suites cost three requests), shared with other albums loading at the same
time, and cached for 10 minutes. An album of songs or separate pieces whose
works have no parents costs one request per work, and Picard sends one a
second: twelve songs take about twelve seconds longer to load than without
the plugin. Lookups go ahead of other albums' loading so albums loaded
together finish one after another rather than all at the end, and an album
added while a box set's works are being looked up waits for them. Each album
keeps up to four lookups in Picard's queue at a time, so one removed while
loading leaves no more than four behind.

Picard waits for the lookups before creating the album's tracks, so each
track is tagged once, with the complete hierarchy, before other plugins'
track processors and the tagger scripts run. If a lookup fails or times out,
the affected tracks are tagged with the levels that are known, and the album
still loads. Picard's Stop button stops the lookups too, and albums still
loading are shown as stopped, as with Picard's own requests, rather than as
loaded with the hierarchy incomplete.

For standalone recordings ("non-album tracks"), Picard finishes loading
before the lookups return. Once they arrive, the plugin tags the track, runs
the tagger scripts on it again (as Picard does when loading) and updates its
files, keeping any tags changed in Picard meanwhile. Composers, writers and
lyricists it inherited from the works known before the lookups are taken back
first, as the works found may give it others, and its files keep their own
credits, as they would on an album. If the lookups find nothing new, the
track is left as it is. Picard's Stop button ends its lookups too, and it's
tagged with the levels they found before it.

## Development

```sh
uv sync
uv run pytest
uv run ruff check . && uv run ruff format --check .
uv run ty check
```

The repository is the plugin: Picard installs it by cloning it, and loads
`MANIFEST.toml` and `__init__.py` from the top level.

- `hierarchy.py`: resolution, naming and tag logic, with no Picard
  dependency.
- `__init__.py`: the Picard plugin (metadata processors and work lookups). It
  has no settings: the tags are meant to be right as they are.
- `tests/test_hierarchy.py`: the logic, against real MusicBrainz data.
- `tests/test_plugin.py`: the plugin, loaded by Picard's own plugin code,
  running inside Picard 3's real album and track loading code, with only the
  web service faked.
- `tests/test_install.py`: the working tree installing from git through
  Picard's plugin manager.
- `tests/test_real_titles.py`: the sections read from the titles of every
  recording of part of a few works, each with the works it performs, against
  the sections a reader says they name (`tests/real_titles.py`).
- `tests/test_part_names.py`: the names given to every part of a few works,
  against the names a reader gives them (`tests/real_part_names.py`).
- `conftest.py`: stops pytest importing the top-level `__init__.py`, which
  only works inside Picard.
- `scripts/fetch_fixtures.py`: re-downloads the test fixtures in
  `tests/fixtures/`.

The development environment uses Python 3.14, but the plugin runs on the
Python bundled with Picard (3.10+ for Picard 3), so the plugin code avoids
newer syntax. Ruff and ty target 3.10 for the plugin's files.

To try changes in Picard without committing them, install from the **Local**
tab instead, choosing this directory and ticking **Load in-place (ignore
git)**. Picard then loads the plugin from here, and changes take effect the
next time it starts. Uninstall any copy installed from GitHub first: both
have the same UUID.

## Translating

The plugin has no interface of its own. Its name and descriptions, shown in
Picard's plugin list, are translated in `MANIFEST.toml`, in `[name_i18n]`,
`[description_i18n]` and `[long_description_i18n]` tables:

```toml
[name_i18n]
de = "Werkhierarchie"
```

## License

GPL-2.0-or-later, like Picard.
