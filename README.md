# Work Hierarchy: a MusicBrainz Picard 3 plugin

Tags classical music with its work and movement structure from MusicBrainz:

- **Every level.** The plugin follows "part of" relationships up as far as
  they go, so an opera number is tagged as opera → act → number, a mass
  section as mass → section, and a symphony movement as symphony →
  movement. A path stops at twelve levels, as a guard against bad data; a
  part of a number of the Matthäus-Passion is four levels down, counting
  the Passion.
- **Several movements in one track.** A track that performs, say, movements
  V and VI of a suite gets both, in the right order.
- **Partial tracks and unlinked movements.** When a movement, or a work
  without parts, is split across tracks, each track is named from its
  recording's title. When MusicBrainz doesn't link a movement to its work,
  titles of the form `<Work>: <Roman numeral>. <Movement>` are read instead.
- **Inherited credits.** When MusicBrainz credits a composer, writer or
  lyricist only on a work above the performed one, the track gets them too.
- **Recording dates.** A `recordingdate` tag says when the recording was
  made, from the dates MusicBrainz gives its performances and sessions, so a
  reissue can be told from the recording it reissues.
- **Arrangements.** Each work in the `work_hierarchy` tag says which work
  it's an arrangement of, if it is one, so a lute arrangement of a violin
  partita can be told from the partita, whose title it has, and who
  arranged it, for which instruments. Composers and arrangers come with the
  dates MusicBrainz gives them, so Busoni's piano arrangement of a Bach
  chorale prelude has both Bach's 1723 and Busoni's 1898.
- **Other names and keys.** Each work also gives its other names on
  MusicBrainz, in any language, and its keys, so a player can find
  Schubert's "Quintett A-Dur, D. 667 „Forellenquintett“" by "Trout".
- **Machine-readable output.** Besides the standard tags, a `work_hierarchy`
  tag holds JSON describing every work in the track and its path from the
  top-level work, for players that want to show the structure or list the
  movements a track contains.

It replaces the Work & Movement plugin, which looks only one level up and uses
only the first work linked to a recording. Disable that plugin when using this
one.

## Requirements

- Picard 3. (Version 0.1 of this plugin is for Picard 2.9 to 2.13.)
- **Options → Metadata → "Use track relationships"** must be enabled. Without
  it MusicBrainz doesn't send work relationships, and the plugin leaves tags
  alone.

## Installing

In Picard, go to **Options → Plugins**, click **Install plugin…**, and on the
**URL** tab enter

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

For [Keyboard Suites](https://musicbrainz.org/release/9706c884-fede-44d6-879d-cf19cd75a92e)
track 4, which performs movements V and VI of BWV 831:

| Tag              | Value                                               |
| ---------------- | --------------------------------------------------- |
| `work`           | Ouvertüre nach französischer Art h-Moll, BWV 831    |
| `movement`       | Passepied I / Passepied II                          |
| `movementnumber` | 5                                                   |
| `movementtotal`  | 11                                                  |
| `showmovement`   | 1                                                   |
| `work_hierarchy` | JSON ([below](#the-work_hierarchy-tag))             |

And for a number of an opera (Die Zauberflöte → Akt I → No. 1):

| Tag              | Value                                                              |
| ---------------- | ------------------------------------------------------------------ |
| `work`           | Die Zauberflöte, K. 620                                            |
| `movement`       | Akt I: No. 1 Introduktion „Zu Hilfe! Zu Hilfe!” (Tamino, Damen)    |
| `movementnumber` | 1                                                                  |
| `movementtotal`  | 31                                                                 |
| `showmovement`   | 1                                                                  |
| `recordingdate`  | 1937-11-08/1938-03-08                                              |

The plugin writes these tags and script variables, and deletes a tag that
doesn't apply to a track, so a stale value leaves its files:

| Tag or variable | What the plugin writes |
| --- | --- |
| `work` | The work's title, or the titles of the works in the track ([Choosing the work](#choosing-the-work)). Left as it is when the recording has no works and its title names none |
| `movement`, `movementnumber`, `movementtotal`, `showmovement` | The movements in the track and their number ([Movements and numbering](#movements-and-numbering)) |
| `work_hierarchy` | JSON describing the works MusicBrainz links to the recording ([The `work_hierarchy` tag](#the-work_hierarchy-tag)) |
| `recordingdate` | When the recording was made, as an ISO 8601 date or interval ([Recording dates](#recording-dates)) |
| `composer`, `composersort`, `musicbrainz_composerid` | Composers inherited from works above the performed ones, after Picard's own ([Inherited composers, writers and lyricists](#inherited-composers-writers-and-lyricists)) |
| `writer`, `_writersort` | Writers inherited in the same way |
| `lyricist`, `_lyricistsort` | Librettists, lyricists and writers inherited by works with words |
| `musicbrainz_workid` | Nothing: Picard's value, the IDs of the performed works, stays |
| `_recording_work`, `_recording_workid` | Picard's own `work` and `musicbrainz_workid` |
| `_workid` | The MusicBrainz IDs of the works in `work` ([Script variables and Picard options](#script-variables-and-picard-options)) |

Tagger scripts run after the plugin has finished, so they can use all of
these tags and variables.

### Choosing the work

- **Top-level work, or a part with a catalog number.** `work` is the
  top-level work, unless a part of it has a catalog number of its own, one
  the works above it don't have, and every performed part of that top-level
  work in the track belongs to it. Then the deepest such part is the work:
  each Prelude and Fugue of The Well-Tempered Clavier (BWV 846 and on), each
  sonata of a set like "12 sonate da camera, op. 2" (op. 2 no. 4). Acts and
  books have no catalog numbers, so an opera stays the work. A catalog
  number can have letters after its separator, such as a key's in "TWV
  51:D7" or "Hob. XVI:G1".
- **Whole parts and arrangements.** A track of a whole part with a catalog
  number, such as a Prelude and Fugue in one track, has no movement tags.
  Movements often repeat their work's number, or give it another one, so the
  performed work itself only counts as the work when it has parts, or when
  it arranges a whole work, one that's no part of another (a collection
  doesn't count): each of Busoni's "10 Choral Preludes, BV B 27" is a work,
  as it has the BWV number of the chorale it arranges.
- **Collections.** "Part of collection" relationships, such as that of
  Partita no. 1 to "6 Partitas, BWV 825-830", aren't followed. The partita
  stays the work, and the collection is in `work_hierarchy`.
- **Soundtracks.** MusicBrainz lists the songs a film uses as parts of its
  soundtrack, as the soundtrack of 50/50 lists Pearl Jam's "Yellow
  Ledbetter" and Radiohead's "High and Dry". A part of a soundtrack that
  credits its music to someone (a composer, or a writer, as many songs have
  instead), but to none of the people the soundtrack credits, is someone
  else's song: it's a work of its own, gets no movement tags, and the
  soundtrack isn't in `work_hierarchy`. The cues of a score, by its
  composer, stay its movements. So does a part that credits no one, as
  nothing tells it from a cue; crediting it on MusicBrainz fixes that. A cue
  credited only to a composer the soundtrack doesn't credit, such as one who
  wrote additional music, is taken for a song.
- **Works without parts.** A recording of a work without parts, such as a
  song, gets `work` and no movement tags.
- **A work and one of its parts.** A recording linked to both a work and
  one of its parts, an editing mistake that does occur on MusicBrainz, is
  taken as a performance of the part. When each of the two is a part of the
  other, through a loop of relationships, it performs both.
- **No works.** When a recording has no works, and its title doesn't name a
  movement as [Unlinked movements](#unlinked-movements) describes, the
  movement tags, `work_hierarchy` and `_workid` are deleted, and `work` is
  left as it is.

### Movements and numbering

- **Levels.** `movement` names every level below the work, joined with ": ",
  with their numbers ("I. oddíl: III. Sequentia: Quid sum miser"), except
  the performed work's, which is `movementnumber`. `showmovement` is `1`
  when there's a `movement`. Players that want a different level can read it
  from `work_hierarchy`.
- **Several works in one track.** Their names are joined with " / ", and
  levels they share are named once ("Akt II: „Die Strahlen…” / „Heil sei
  euch…”"). `movementnumber` and `movementtotal` are the first movement's.
- **Position and total.** `movementnumber` is the position in the parent
  work, MusicBrainz's order of the parts, or else the number the movement's
  title starts with. `movementtotal` is the parent's highest position.
  Positions sometimes have gaps: Akt I of Die Zauberflöte has 27 numbered
  parts, positioned up to 31.
- **Names without the parent's title.** A movement's name is its title less
  its parent's, and less a leading number like "V." that matches its
  position. MusicBrainz often titles parts with a shortened form of their
  parent's title ("Die Zauberflöte: Akt I. No. 1 …" under "Die Zauberflöte,
  K. 620: Akt I"), so the match allows words to be skipped:
  - A number straight after the shortened title is the part's own, even when
    the parent's title has it further on: "Die Zauberflöte: I. Ouvertüre"
    under "Die Zauberflöte, K. 620: Akt I" is "Ouvertüre", number I, not a
    part of "Akt I". It's the parent's when the parent's title goes on as the
    part's does ("Requiem: I. oddíl: III. Sequentia: Quid sum miser" under
    "Requiem, op. 89, B. 165: I. oddíl" is "Sequentia: Quid sum miser",
    number III), or when the part's own number follows it, the parent's
    title being shortened to its number ("Requiem: I. III. Sequentia" is
    "Sequentia", number III, too).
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
  "Da versammelten sich die Hohenpriester" (Evangelista)" is "IVa. "Da
  versammelten sich die Hohenpriester" (Evangelista)", after
  "Matthäus-Passion, BWV 244: Teil I", and "…: Teil II, XXXVIb. "Er ist des
  Todes schuldig" (Chori)" keeps its "XXXVIb.", as its parent's own name
  starts with "XXXVIa.".
- **The parent's key in a part's title.** A part's title can add its
  parent's key where the parent's title lacks it, as the movements of
  Mahler's symphonies do: "Symphony no. 5 in C-sharp minor: IV. Adagietto.
  Sehr langsam" under "Symphony no. 5", whose key on MusicBrainz is C-sharp
  minor, is "Adagietto. Sehr langsam". When the parent's title isn't found
  at the start of a part's, it's looked for again with "in" and one of the
  parent's keys, as MusicBrainz gives them, taken out of the part's title.
- **A level named again.** A part's title can name a level above it again in
  other words, after the work's shortened title. When a level below the work
  is named by a word and its number, such as an act of an opera, and the
  part's name starts with a word and the same number, either way round,
  before a separator, the level is left out: "Die Walküre: Act 2. “Mit
  tiefem Sinne … Was verlangst du?” (Wotan, Fricka)", a part of "Die
  Walküre, WWV 86B: Akt II, Scene I "Nun zäume dein Roß, reisige Maid"", is
  "“Mit tiefem Sinne … Was verlangst du?” (Wotan, Fricka)", so `movement`
  doesn't name the act twice. The part's own number is taken off first:
  "Requiem v B-moll, op. 89, B. 165: I. oddíl: I. Introitus: Requiem
  aeternam" under "… I. oddíl" is "Introitus: Requiem aeternam", number I,
  though "I. Introitus" has the shape and the number of "I. oddíl".

### Partial recordings

When MusicBrainz marks a recording's performance of a work `partial`, and
the track contains no other work, the plugin reads the recording's title for
the part or section it names. A track that contains other works too keeps
the works' names, as its title names them all: the end of an overture and
the Bourrée after it, "Wien - Medley", linked to "An der schönen blauen
Donau, op. 314" and five songs, or "Viennese Waltzes: Introduction to the
Music", linked to it and two other waltzes. A dash at the end of a title,
which marks a part that runs on into the next track ("Adagio –"), is left
out.

- **Part of a movement.** One half of an overture split across two tracks
  is named after its recording's title, "Ia. Overture – Adagio" in "Music
  for the Royal Fireworks, HWV 351: Ia. Overture – Adagio", rather than
  "Ouverture", which MusicBrainz links all the halves to. The levels above
  stay in `movement`. A title that is the movement's own
  ("Matthäus-Passion, BWV 244: Teil II, LVIIIa. "Und da sie an die Stätte
  kamen" (Evangelista)") names no part, and the track keeps the movement's
  name.
- **An act named again.** When the movement is in a level named by a word
  and its number, such as an act of an opera, and the title names that
  level again its own way, by a word and the same number, either way round,
  before a separator, the level is left out: "Die Zauberflöte, K. 620: Act
  I, Scene XIV. Monologue", part of a number of "Die Zauberflöte, K. 620:
  Akt I", gets the `movement` "Akt I: Scene XIV. Monologue", not "Akt I: Act
  I, Scene XIV. Monologue", and "Die Zauberflöte: II. Akt, 27. Auftritt
  (Pamina, Die drei Knaben). Pamina: “Du also bist mein Bräutigam?”" names
  "27. Auftritt (Pamina, Die drei Knaben). Pamina: “Du also bist mein
  Bräutigam?”". A number in a set, as "No. 2" is, is never the level.
- **Part of the work itself.** A track with only part of the work is read
  the same way, and the section its title names is the `movement`. Liszt's
  Piano Sonata in B minor, S. 178, is one work on MusicBrainz, with no parts,
  and recordings split into tracks are linked to it as `partial`: "Piano
  Sonata in B minor, S. 178: II. Grandioso – Recitativo –" gets the
  `movement` "II. Grandioso – Recitativo". Any number in the title stays in
  the name, and there's no `movementnumber` or `movementtotal`, as
  MusicBrainz doesn't number the sections and releases divide a work
  differently: another track of the same recital is "IV. Allegro energico
  (Fugato) – V. Andante sostenuto – Lento assai".
- **Where the part starts.**
  - When the title starts with the work's title (or its parent's, for a
    movement), or quotes it after words of the title in another order, the
    part follows it: "Royal Fireworks Music - Overture - Adagio" names
    "Overture - Adagio", and "Piano Sonata in B minor S 178, Andante
    sostenuto - Quasi Adagio" gets "Andante sostenuto - Quasi Adagio", the
    comma ending the work's title, not the dash. After the whole of the
    work's title, every word of it, other words name a section even when the
    title has them too: "Introduction and Allegro: Allegro" gets "Allegro". A
    title that skips words of the work's names only the work when it has them
    after it: "Symphony No. 7, Op. 105 - C major", for "Symphony no. 7 in C
    major, op. 105", names none. A hyphen inside a word doesn't end the
    work's title, so "Große Fuge B-dur, op. 133: b. Meno mosso e moderato"
    is read after the colon instead, naming "b. Meno mosso e moderato".
  - Otherwise, as for a title in another language, the title is read as
    `<Work>: <Part>` or `<Work> - <Part>`: "Feuerwerksmusik: Ouvertüre (Teil
    1)" names "Ouvertüre (Teil 1)", and "Der Zauberlehrling: Hilferufe (Takt
    695 – 735)" gets "Hilferufe (Takt 695 – 735)", though "L'Apprenti
    sorcier" has no German alias. The work after ": " can itself be followed
    by a section ("Liszt: Sonata for Piano in B minor, S. 178: Andante
    sostenuto"). After one of the work's aliases before the separator, the
    words of that name do name a section, as they do after the work's title:
    "Till Eulenspiegel's Merry Pranks: Till's Pranks" gets "Till's Pranks".
- **Catalog numbers in titles.** A catalog number that MusicBrainz's title
  lacks, after a comma, belongs to the work, and a bracketed note such as a
  year after it, before ": ", is skipped: "Till Eulenspiegels lustige
  Streiche, op. 28: Epilog" and "Till Eulenspiegels lustige Streiche, op. 28
  (1895): Epilog" get "Epilog", and "Boléro, M. 81 (excerpt)" gets none.
  - Two catalog numbers joined by "/" are read as one, as Searle's and
    Raabe's are in "Piano Sonata in B minor, S178/R21: Lento assai", which
    gets "Lento assai".
  - Each word of a catalog number counts once: "Boléro, op. 2 2" gets "op. 2
    2", its last "2" being neither the number's nor the title's. A section's
    own number stays though the catalog number has it too: "Piano Sonata no.
    1 in F minor, op. 2 no. 1: 1. Allegro" gets "1. Allegro".
  - At the end of the title, apart from brackets, a catalog number is the
    work's, with any words before it: "An der schönen, blauen Donau, Walzer,
    Op. 314 [Excerpt]" names none.
  - After ": " or a dash, what looks like a catalog number stays part of the
    section, so a lettered part keeps its letter ("Symphony: B. 1. Allegro"
    gets "B. 1. Allegro"), and so do bars after a section's title ("Till
    Eulenspiegels lustige Streiche, op. 28: Epilog, m. 600–657" gets "Epilog,
    m. 600–657"). A catalog number or bar numbers alone never name a
    section, whatever separates them from the title: "Boléro, M. 81",
    "Boléro, M81", "Boléro: M. 81", "Boléro - M. 81" and "Piano Sonata in B
    minor, S. 178: m. 105–118" all name none.
- **Titles that name no part.** The track keeps the movement's name, or has
  no movement tags for a work performed whole, when its title names no part:
  - **Only the work.** A title that names only the work names no part: a
    shortened form of the work's title ("Sinfonie Nr. 7 C-Dur" for "Sinfonie
    Nr. 7 C-Dur, op. 105"), its title with a catalog number MusicBrainz's
    lacks, or the work's title or one of its `aliases` after the separator,
    whatever it has in brackets. So "Liszt: Piano Sonata in B minor",
    "Handel: Music for the Royal Fireworks (excerpt)", "Handel: Royal
    Fireworks Music (excerpt)", "Opening: Bohemian Rhapsody (stage intro)",
    "Fantasia 2000: The Sorcerer's Apprentice (excerpt)" and "2001: The
    Beautiful Blue Danube Waltz (excerpt)", which ends with "Blue Danube
    Waltz", an alias of "An der schönen blauen Donau, op. 314", name none.
    Nor does an alias with another separator after it: "Dukas: The
    Sorcerer's Apprentice: Part 1" names none, though "Dukas: L'Apprenti
    sorcier: Part 1" gets "Part 1", as only the work's own title is taken off
    the front of a section. Nor does a title with the work's title further
    on, after other words: "Bach: Cello Suite no. 1 - Prelude - part 1", for
    the Prélude of "Suite no. 1 in G major, BWV 1007", and "Medley: Yesterday
    / Hey Jude", for "Hey Jude".
  - **Another work or a medley.** Wherever the work's title is, what follows
    it after "/" or ";" is another work, not a section: "Yesterday /
    Michelle", "Medley: Yesterday / Hey Jude" for "Yesterday", and "Boléro,
    M. 81 / La Valse" name none. A list after the separator, with ";" or a
    spaced "/", names no section either when what's before it isn't the
    work by its title or an alias, shortened or not, as it's the works of a
    medley: "Viennese Waltz Medley: Blue Danube / Vienna Blood / Gipsy
    Baron". A single word of a longer name isn't the work, so "Strauss:
    Wiener Blut / Kaiserwalzer / Rosen aus dem Süden" names none, though
    "Strauss - Blue Danube Waltz" is an alias of "An der schönen blauen
    Donau, op. 314". After the work or an alias, a list names the tempos of
    a section: for Sibelius's "Sinfonia nro 7 C-duuri, op. 105", which has
    the alias "Symphony no. 7 in C major, op. 105", "Symphony no. 7 in C, op.
    105: II. Vivacissimo; Adagio" gets "II. Vivacissimo; Adagio", and for
    "Music for the Royal Fireworks, HWV 351: I. Ouverture", whose parent has
    the alias "Feuerwerksmusik", "Feuerwerksmusik: Ouvertüre / Allegro" names
    "Ouvertüre / Allegro". Works performed whole and the parents of
    movements are looked up for their `aliases`; without the alias, such a
    title would name none.
  - **Unclear separators.** A dash after a bracket adds the performer or the
    version to what the bracket says: "Music for the Royal Fireworks
    (excerpt) - Handel", "Yesterday (Live) - 2009 Remaster". A number before
    the dash leaves it unclear whether the section starts at the number, as
    in "Sonate en Si Mineur 1. Lento Assai - Allegro energico", or follows
    the dash, as in "Sonate h-Moll, Konzert am 15. Mai - Andante". So does a
    ";" or a spaced "/" before the separator: for Sibelius's 7th, "Symphony
    No. 7 in C major Op. 105; Vivacissimo - Adagio -" may name "Vivacissimo -
    Adagio" or "Adagio", and in "Yesterday / Michelle - Live" or "Yesterday /
    Michelle: Live", for "Michelle", the separator follows another song. A
    "/" with no space beside it joins catalog numbers instead and doesn't
    count: "Klaviersonate h-Moll, S178/R21 - Lento assai" names "Lento
    assai".
  - **Brackets.** Separators in brackets don't count: "Yesterday (live,
    1965-08-15: Shea Stadium)" names none, nor does "Piano Sonata (op. 1 -
    live)" under "Piano Sonata, op. 1", or a title with the work's in
    brackets, "(Yesterday: Live at Shea Stadium)" or "Beatles - (Yesterday:
    live)". What's only in brackets after the separator of a title read as
    `<Work>: <Part>` says something of the track, not which part it is, so
    "Beatles - (live)" names none. After the work's own title and a
    separator, it does name one: "Piano Sonata in B minor, S. 178:
    [Recapitulation]" gets "[Recapitulation]", and "Music for the Royal
    Fireworks: (Adagio)" names "(Adagio)".
  - **Excerpt words.** The rules read a title's shape, not what its words
    mean, except for the words that say a track is an excerpt: excerpt,
    extract, extrait, Auszug and Ausschnitt. One alone after the separator,
    in brackets or not, names no section: "Boléro - extrait", "On the
    Beautiful, Blue Danube: Excerpt". Nor does what follows a separator after
    something other than the work's title, when it ends with one of them
    alone in brackets: it's the work being excerpted, by a name the plugin may
    not know. The work's aliases would tell, but a lookup that failed leaves
    it without them, and "Fantasia 2000: The Sorcerer's Apprentice
    (excerpt)" still names none.
- **Known mistakes.** Three kinds of title still come out wrong:
  1. What follows the separator after the work's title is taken for a
     section even when it's the track's version or performer, in brackets or
     not: "Yesterday - Remastered 2009" gets "Remastered 2009", "“10” (’79) –
     Bolero: Short Version" gets "Short Version", "Requiem, K. 626 - Live"
     gets "Live", and "Yesterday: (live)" gets "(live)".
  2. A dash after a bracket is taken for one that adds to it, even when the
     bracket translates the title: "Vltava (Die Moldau) - Allegro" names no
     section.
  3. What's before the separator is taken for the work in another language
     even when it's an album or a compilation, unless an alias of the work
     or a list follows it: "Gramophone Magazine Contest Samples: Identify 5
     works on a watery theme [October 2001 Sample 5]" gets "Identify 5 works
     on a watery theme [October 2001 Sample 5]" for "An der schönen blauen
     Donau, op. 314".

### Unlinked movements

Many movements on MusicBrainz aren't linked to their work, but are titled
like one of its parts ("Suite for Cello Solo no. 1 in G major, BWV 1007: I.
Prélude"), and many recordings aren't linked to works at all.

- **Titles read as movements.** When the performed works have no parent and
  aren't in a collection, or there are none, their titles, or the
  recording's, are read as `<Work>: <Roman numeral>. <Movement>`, as the
  Work & Movement plugin does, for `work`, `movement` and `movementnumber`,
  with `showmovement` `1`. A dash at the end, which marks a movement that
  runs on into the next track, is left out: "Symphony no. 5 in C minor, op.
  67: III. Allegro –" gets the `movement` "Allegro".
- **Several movements.** Several such movements of one work in a track are
  named in the order of their numerals, and so are their segments in
  `work_hierarchy`, as MusicBrainz gives the works in no particular order: a
  track of "Ouvertüre nach französischer Art h-Moll, BWV 831: IX. Bourree II"
  and "…: VIII. Bourree I" gets the `movement` "Bourree I / Bourree II" and
  the `movementnumber` 8.
- **Part of a movement.** A track with only part of such a movement, whose
  title names the part, is named as it would be if MusicBrainz linked the
  movement to its work: "Suite for Cello Solo no. 1 in G major, BWV 1007: I.
  Prélude: Coda" gets the `movement` "Prélude: Coda" and the
  `movementnumber` 1, and its `work` is still the suite, as for the suite's
  other movements. So does a title with only the movement's words: "Symphony
  no. 4 in B-flat major, op. 60: I. Adagio", part of "…: I. Adagio – Allegro
  vivace", gets the `movement` "Adagio". `work_hierarchy` still describes
  only the works MusicBrainz links, so its `excerpt` is `null` there, as the
  title names no section of the movement taken as a work of its own.

### Inherited composers, writers and lyricists

MusicBrainz often credits a composer, writer or librettist on a work or an
act without repeating the credit on every movement or number.

- **Composers and writers.** When a performed work credits no one for its
  music on MusicBrainz, no composer and no writer (MusicBrainz's credit for
  words and music together, as many songs have), but a work above it does,
  the nearest such work's composers are added to `composer`, `composersort`
  and `musicbrainz_composerid`, and its writers to `writer` and
  `_writersort`.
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
  and `_lyricistsort`, and so are its writers, unless the work took them as
  writers already: a verse of a song by its writer that credits its own
  composer takes the writer as its lyricist, as the writer wrote only its
  words.
  - On one recording of Die Zauberflöte, "Die Zauberflöte: Akt II. „Tamino
    mein! O welch Glück!” (Pamina, Tamino)" credits no one, though the
    numbers around it credit Emanuel Schikaneder, so it takes Schikaneder
    from "Die Zauberflöte, K. 620: Akt II".
  - A work has words if MusicBrainz gives it a language other than "[No
    lyrics]": the Ouvertüre and "Marsch der Priester" take no lyricist, and
    nor does a work whose language MusicBrainz doesn't give, or a recording
    marked `instrumental`, for which Picard writes no lyricists either.
- **Order and names.** Inherited credits are added after any Picard set for
  the track's other works, and named the way Picard names the ones it sets
  itself ([Composer names in other
  scripts](#composer-names-in-other-scripts)). Writers and lyricists are
  added once each by name, as Picard writes no IDs for them. A writer or
  librettist Picard set for another work the recording is linked to isn't
  added again, though Picard may name them another way there, by an alias in
  your language or as the relationship credits them: "Modest Tchaikovsky",
  where the opera's lookup gives "Modest Ilyich Tchaikovsky". That work is
  another number in the track, or the work above, when a recording is linked
  to both a song and a verse of it, or to both an opera and one of its
  numbers.

### Recording dates

`recordingdate` runs from the earliest to the latest date MusicBrainz gives
the recording's performance of its works and the sessions of its players,
singers and conductors, and of its recording, balance and sound engineers,
who work at the sessions too. It's an ISO 8601 interval
("1937-11-08/1938-03-08"), or a single date when they're the same.

- **Other dates.** The dates of other relationships are left out, as they can
  be later (a mix) or about the release (the phonographic copyright).
- **Partial dates.** Dates can be partial ("2011-12", "1992"). A partial date
  that contains a more exact one of another relationship is left out, as the
  same sessions given less precisely: a conductor's "2011-12" beside
  players' sessions on 2011-12-05 to 2011-12-07 gives
  "2011-12-05/2011-12-07".
  - A relationship's own begin and end are kept, as the two ends of a range:
    sessions from "2011-12" to "2011-12-07" give "2011-12/2011-12-07", as
    they began some time in December.
  - A partial date is only left out for a more exact date in its own
    relationship's range: sessions from "1990" to "1990-02" ended before one
    on "1990-05-03", so the two give "1990/1990-05-03".
  - Nor is it left out for a date that is left out itself: sessions from
    "1990" to "1990-02-01", beside others from "1990-02" to "1990-03" and one
    on 1990-02-10, give "1990/1990-03". The "1990-02" gives way to
    1990-02-10, which is after the first sessions ended, so their "1990"
    stays.
- **The tag.** Picard's `date` is the release date, and `originaldate` the
  first release's, which for a reissue is the closer of the two. When
  MusicBrainz has no date, `recordingdate` is deleted. Picard has no
  standard field for it, so it's a Vorbis comment `RECORDINGDATE`, a `TXXX`
  frame described `recordingdate`, an APE item `Recordingdate`, and a
  `----:com.apple.iTunes:recordingdate` atom, like `work_hierarchy`.

### Script variables and Picard options

- **`musicbrainz_workid`** is left as Picard sets it: the IDs of the works
  the recording performs. Picard's own `work` and `musicbrainz_workid` are
  kept in the `_recording_work` and `_recording_workid` script variables, as
  with Work & Movement.
- **`_workid`** has the MusicBrainz IDs of the works in `work`, one for each
  and in the same order: the suite's for track 4 above, where
  `musicbrainz_workid` has its two movements'. Two works in a track with one
  title, such as Gounod's and Vavilov's "Ave Maria" in a medley, are both
  in `work`, so the two still match one for one. All the tracks of a work
  have the same `_workid`, so a tagger script can copy it to a tag of its own
  for players that group tracks by it; as a variable, it isn't written to
  files otherwise. It isn't set when `work` is read from titles, which names
  no work on MusicBrainz, or when there are no works.
- **Unicode punctuation.** With **Options → Metadata → "Convert Unicode
  punctuation characters to ASCII"** on, the plugin converts what it writes
  as Picard converts its own tags. Picard converts them before plugins run,
  so `movement` would otherwise keep the dash of "II. Grandioso –
  Recitativo" and the quotes of „Zu Hilfe! Zu Hilfe!”, and an inherited
  composer with a Unicode hyphen in their name, as MusicBrainz writes
  Rimsky‐Korsakov's, would keep it. The titles and names in `work_hierarchy`
  are converted too, so they still match `work`, `movement` and the credit
  tags.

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
translated the same way as the ones Picard writes, so they match whichever
of these options are on. They're never named as MusicBrainz credits them,
though, while Picard writes the name a credit gives an untranslated artist
when **"Standardize artist names:"** is set to "Do not standardize artist
names": "Emanuel Johann Josef Schikaneder", as Die Zauberflöte credits its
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
    tag: `0` for the top-level work, or a part with a catalog number of its
    own ([Choosing the work](#choosing-the-work)). It's the same for all
    segments under one top-level work.
  - **`attributes`**: the recording–work relationship's attributes, such as
    `partial`, `live`, `medley`, `instrumental` or `cover`.
  - **`excerpt`**: for a track with only part of the performed work
    (`partial`), and no other work, the name the recording's title gives
    that part, when it isn't the performed work's `name`; otherwise `null`.
    It's in the form of `name`, without its parent's title or a number that
    matches its position, except when the performed work is the work: then
    it's the section the title names, without the work's title but with any
    number the title gives it ("II. Grandioso – Recitativo"), or `null` when
    the title names only the work ([Partial
    recordings](#partial-recordings)). Either way, it has no dash at the
    end. It describes the works MusicBrainz links, so for a movement linked
    to a work of its own, whose `work` and `movement` are read from titles
    ([Unlinked movements](#unlinked-movements)), the `excerpt` "Coda" is the
    `movement` "Prélude: Coda".

### Path node fields

- **`id`**: MusicBrainz work ID.
- **`title`**: the full MusicBrainz title.
- **`name`**: the title relative to the parent ([Movements and
  numbering](#movements-and-numbering)); for the top-level work, the title.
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
  `id` (MusicBrainz artist ID), `name`, `sort_name`, the name to sort by, as
  `composersort` has it ("Bach, Johann Sebastian"), and `date`; `null` if
  the work's own data couldn't be looked up. Picard's own `composer` and
  `musicbrainz_composerid` tags cover only the performed works, while these
  are given for every level of the hierarchy, named as the composer tags are
  ([Composer names in other scripts](#composer-names-in-other-scripts)),
  though never as credited. A part's `composers` are empty when MusicBrainz
  links the composer only to its parent, even when the composer tags inherit
  them ([Inherited composers, writers and
  lyricists](#inherited-composers-writers-and-lyricists)), and when it
  credits its music to `writers` instead.
  - **`date`**: when they wrote the work, from the dates MusicBrainz gives
    the credit, written as `recordingdate` is: "1726/1731" for the Partita
    no. 1, BWV 825, "1791" for Die Zauberflöte. `null` when MusicBrainz
    gives none, which is often.
- **`writers`**: the artists credited as the work's writers, MusicBrainz's
  credit for words and music together, which many songs have instead of
  composers and lyricists: "High and Dry" has no `composers` and five
  `writers`, the members of Radiohead. Each has `id`, `name`, `sort_name`
  and `date`, as for `composers`; `null` if the work's own data couldn't be
  looked up. Picard writes the performed works' writers to `writer` by name,
  without IDs, so these are the only IDs the tags have for them. A work with
  `writers` credits its music, as one with `composers` does: the music of a
  part that has neither is by the `composers` and `writers` of the nearest
  work above it that has either. A verse that credits no one, in a song by
  its writer, is by the song's writer, and not by the composer of the
  musical the song is in.
- **`arrangers`**: the artists credited with arranging the work, as
  arranger, instrument arranger, orchestrator or vocal arranger, all of
  which Picard writes to `arranger` for the performed works; each with `id`,
  `name`, `sort_name` and `date`, as for `composers`, and `instruments`;
  `null` if the work's own data couldn't be looked up. Each date is its own
  credit's: "Nun komm' der Heiden Heiland, BWV 659, BV B 27/3", Busoni's
  piano arrangement of Bach's chorale prelude, dates Bach's credit 1723 and
  Busoni's 1898, when he made the arrangement.
  - **`instruments`**: the instruments an instrument arranger credit says
    the work was arranged for, named in English as MusicBrainz names them,
    whatever the language of the titles: `["piano"]` for Busoni. Empty for
    the other kinds of arrangement, as an orchestration is for orchestra,
    and a vocal arranger's credit names voices, not instruments.
- **`disambiguation`**: the comment that MusicBrainz gives the work to tell
  it from works with the same title, such as "for two pianos, Busoni", or
  `""` when it has none; `null` if the work's own data couldn't be looked
  up.
- **`arrangement_of`**: for an arrangement, the work it arranges, with `id`
  and `title`; otherwise `null`, also when the work's own data couldn't be
  looked up. MusicBrainz keeps the arrangements that have no work of their
  own under a "catch-all for arrangements" work, such as the one for Bach's
  Violin Partita no. 2, which is an arrangement of the partita. Some
  originals are linked to their catch-all the wrong way round, as
  arrangements of it, so a catch-all is never taken for the work arranged.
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
the work that a part with a catalog number of its own arranges, to see that
it's a whole work.

Each work is looked up once for the whole release (twenty tracks of three
suites cost three requests), the lookups are shared with other albums
loading at the same time, and the answers are kept for 10 minutes. An album
of songs or separate pieces, whose works have no parents, costs a request for
each work, and Picard sends one a second: twelve songs take about twelve
seconds longer to load than without the plugin. The lookups go ahead of other
albums' loading, so albums loaded together finish one after another rather
than all at the end, and an album added while a box set's works are looked up
waits for them. Each album keeps up to four lookups in Picard's queue at a
time, so one removed while loading leaves no more than four behind.

Picard waits for the lookups before creating the album's tracks, so each
track is tagged once, with the complete hierarchy, before other plugins'
track processors and the tagger scripts run. If a lookup fails or times out,
the affected tracks are tagged with the levels that are known, and the album
still loads. Picard's Stop button stops the lookups too, and the albums still
loading are shown as stopped, as with Picard's own requests, rather than as
loaded with the hierarchy incomplete.

When Picard restores a session saved with **Options → Advanced → Sessions →
"Include MusicBrainz data in saved sessions"**, it builds each album from the
release the session saved, then loads it again from MusicBrainz, and the plugin
looks up the works then. With **"Do not make MusicBrainz requests on restore"**
on, Picard doesn't load the album again, but the plugin still looks up its
works, and the album waits for them. The session doesn't save them, and without
them the numbers of the first act of Die Zauberflöte would be tagged with the
act, "Die Zauberflöte, K. 620: Akt I", as their work.

For standalone recordings ("non-album tracks"), Picard finishes loading before
the lookups return. Once they arrive, the plugin tags the track, runs the tagger
scripts on it again, as Picard does when loading, and updates its files, keeping
any tags changed in Picard meanwhile, on the track or on one of its files. Each
file starts again from its own tags, as when it's added to the track, so it
loses a tag a script set only because the lookups hadn't finished. Composers,
writers and lyricists it inherited from the works known before the lookups are
taken back first, as the works found may give it others, and its files keep
their own credits, as they would on an album. If the lookups find nothing new,
the track is left as it is. Picard's Stop button ends its lookups too, and it's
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
- `scripts/fetch_fixtures.py`: downloads the test fixtures in
  `tests/fixtures/` again.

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
