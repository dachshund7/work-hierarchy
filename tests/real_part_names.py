"""The names of the parts of real works, for test_part_names.py.

NAMES has each part of a few works, as saved under fixtures/part_names/ by
scripts/fetch_fixtures.py, under a comment with its parent's title, with
the name a reader gives it in its parent: what its title says after its
parent's title and the separator, as "Akt I" for "Die Zauberflöte,
K. 620: Akt I" in "Die Zauberflöte, K. 620". It's judged by a reader, not
by the rules of hierarchy.py, so that it can say where they go wrong:

- The parent's title may be shortened or reworded at the start of the
  part's: "Die Zauberflöte: Akt I. No. 1 Introduktion „Zu Hilfe! Zu
  Hilfe!” (Tamino, Damen)" is "No. 1 Introduktion „Zu Hilfe! Zu Hilfe!”
  (Tamino, Damen)" in "Die Zauberflöte, K. 620: Akt I".
- A number before the name that is its position in its parent is left
  out, as the movement numbers the part already: "Ouvertüre nach
  französischer Art h-Moll, BWV 831: I. Ouverture", the first part, is
  "Ouverture". One that isn't is kept: the first part of Teil II of the
  Matthäus-Passion is "XXX. Arie (Alt) und Chor "Ach! nun ist mein Jesus
  hin"".
- The whole title when it doesn't start with its parent's, as
  "Pastorale, S. 160 no. 3" in "Années de pèlerinage : Première année :
  Suisse, S. 160".
- A tuple of the names when there's more than one fair one.

NOW has the parts the plugin names wrongly today, with the name it gives
them, grouped by why. A part it names right is in NAMES alone.

READ_AS_EXCERPT has the parts whose own title, as the title of a partial
recording of them, is read today as naming an excerpt, with the excerpt,
grouped by why. None should be: a recording titled as its part names no
part of it.
"""

# Titles are data, quoted as MusicBrainz has them, however long.
# fmt: off

NAMES = {
    # Die Zauberflöte, K. 620
    "e208c5f5-5d37-3dfc-ac0b-999f207c9e46": {
        # Die Zauberflöte, K. 620
        "Die Zauberflöte: Ouvertüre": "Ouvertüre",
        "Die Zauberflöte, K. 620: Akt I": "Akt I",
        "Die Zauberflöte, K. 620: Akt II": "Akt II",
        # Die Zauberflöte, K. 620: Akt I
        "Die Zauberflöte: Akt I. No. 1 Introduktion „Zu Hilfe! Zu Hilfe!” (Tamino, Damen)": "No. 1 Introduktion „Zu Hilfe! Zu Hilfe!” (Tamino, Damen)",
        "Die Zauberflöte: Akt I. Monolog „Wo bin ich?” (Tamino)": "Monolog „Wo bin ich?” (Tamino)",
        "Die Zauberflöte: Akt I. No. 2 Arie „Was hör’ ich?” … „Der Vogelfänger bin ich ja” (Papageno)": "No. 2 Arie „Was hör’ ich?” … „Der Vogelfänger bin ich ja” (Papageno)",
        "Die Zauberflöte: Akt I. Dialog „He da!” … „Was da!” (Tamino, Papageno)": "Dialog „He da!” … „Was da!” (Tamino, Papageno)",
        "Die Zauberflöte: Akt I. Dialog „Papageno!” ... „Aha! Das geht mich an” (Drei Damen, Papageno, Tamino)": "Dialog „Papageno!” ... „Aha! Das geht mich an” (Drei Damen, Papageno, Tamino)",
        "Die Zauberflöte: Akt I. No. 3 Arie „Dies Bildnis ist bezaubernd schön“ (Tamino)": "No. 3 Arie „Dies Bildnis ist bezaubernd schön“ (Tamino)",
        "Die Zauberflöte: Akt I. Dialog „Rüste dich mit Mut und Standhaftigkeit, schöner Jüngling” (Drei Damen, Tamino)": "Dialog „Rüste dich mit Mut und Standhaftigkeit, schöner Jüngling” (Drei Damen, Tamino)",
        "Die Zauberflöte: Akt I. No. 4 Rezitativ und Arie „O zittre nicht, mein lieber Sohn” ... „Zum Leiden bin ich auserkoren” (Die Königin der Nacht)": "No. 4 Rezitativ und Arie „O zittre nicht, mein lieber Sohn” ... „Zum Leiden bin ich auserkoren” (Die Königin der Nacht)",
        "Die Zauberflöte: Akt I. Monolog „Ist’s denn auch Wirklichkeit, was ich sah?” (Tamino)": "Monolog „Ist’s denn auch Wirklichkeit, was ich sah?” (Tamino)",
        "Die Zauberflöte: Akt I. No. 5 Quintet „Hm! hm! hm! hm!” … „Drei Knaben, jung, schön, hold und weise” (Papageno, Tamino, Drei Damen)": "No. 5 Quintet „Hm! hm! hm! hm!” … „Drei Knaben, jung, schön, hold und weise” (Papageno, Tamino, Drei Damen)",
        "Die Zauberflöte: Akt I. Dialog „Haha... Pst... Was soll denn das Lachen?” (Drei Sklaven, Monostatos)": "Dialog „Haha... Pst... Was soll denn das Lachen?” (Drei Sklaven, Monostatos)",
        "Die Zauberflöte: Akt I. No. 6 Terzett „Du feines Täubchen, nur herein!” (Monostatos, Pamina, Papageno)": "No. 6 Terzett „Du feines Täubchen, nur herein!” (Monostatos, Pamina, Papageno)",
        "Die Zauberflöte: Akt I. Monolog „Mutter! Mutter!” … „Wie? Noch schlägt dies Herz?” (Pamina)": "Monolog „Mutter! Mutter!” … „Wie? Noch schlägt dies Herz?” (Pamina)",
        "Die Zauberflöte: Akt I. Dialog „Bin ich nicht ein Narr” (Papageno, Pamina)": "Dialog „Bin ich nicht ein Narr” (Papageno, Pamina)",
        "Die Zauberflöte: Akt I. No. 7 Duett „Bei Männern, welche Liebe fühlen” (Pamina, Papageno)": "No. 7 Duett „Bei Männern, welche Liebe fühlen” (Pamina, Papageno)",
        "Die Zauberflöte: Akt I. No. 8 Finale „Zum Ziele führt dich diese Bahn” (Knaben, Tamino, Stimmen, Sprecher)": "No. 8 Finale „Zum Ziele führt dich diese Bahn” (Knaben, Tamino, Stimmen, Sprecher)",
        "Die Zauberflöte: Akt I. Rezitativ „Die Weisheitslehre dieser Knaben” (Tamino, Coro)": "Rezitativ „Die Weisheitslehre dieser Knaben” (Tamino, Coro)",
        "Die Zauberflöte: Akt I. „Zurück!” … „Zurück?” … „Wo willst du kühner Fremdling hin?” … „O ewige Nacht” (Priester, Tamino)": "„Zurück!” … „Zurück?” … „Wo willst du kühner Fremdling hin?” … „O ewige Nacht” (Priester, Tamino)",
        "Die Zauberflöte: Akt I. Andante „Wie stark ist nicht dein Zauberton” (Tamino)": "Andante „Wie stark ist nicht dein Zauberton” (Tamino)",
        "Die Zauberflöte: Akt I. \"Schnelle Füsse, rascher Mut … Nur geschwinde, nur geschwinde … Wer viel wagt, gewinnt oft viel! … Das klinget so herrlich … Könnte jeder brave Mann\" (Pamina, Papageno, Monostatos, Sklaven)": "\"Schnelle Füsse, rascher Mut … Nur geschwinde, nur geschwinde … Wer viel wagt, gewinnt oft viel! … Das klinget so herrlich … Könnte jeder brave Mann\" (Pamina, Papageno, Monostatos, Sklaven)",
        "Die Zauberflöte: Akt I. „Das klinget so herrlich” (Monostatos, Sklaven)": "„Das klinget so herrlich” (Monostatos, Sklaven)",
        "Die Zauberflöte: Akt I. „Könnte jeder brave Mann” (Pamina, Papageno)": "„Könnte jeder brave Mann” (Pamina, Papageno)",
        "Die Zauberflöte: Akt I. Allegro maestoso „Es lebe Sarastro!” (Gefolge, Pamina, Papageno)": "Allegro maestoso „Es lebe Sarastro!” (Gefolge, Pamina, Papageno)",
        "Die Zauberflöte: Akt I. „Herr, ich bin zwar Verbrecherin” (Pamina, Sarastro)": "„Herr, ich bin zwar Verbrecherin” (Pamina, Sarastro)",
        "Die Zauberflöte: Akt I. „Nun, stolzer Jüngling; nur hierher!” (Monostatos, Pamina, Tamino, Gefolge, Sarastro)": "„Nun, stolzer Jüngling; nur hierher!” (Monostatos, Pamina, Tamino, Gefolge, Sarastro)",
        "Die Zauberflöte: Akt I. „Führt diese beiden Fremdlinge” (Sarastro, Chor)": "„Führt diese beiden Fremdlinge” (Sarastro, Chor)",
        "Die Zauberflöte: Akt I. Schlußchor „Wenn Tugend und Gerechtigkeit” (Chor)": "Schlußchor „Wenn Tugend und Gerechtigkeit” (Chor)",
        "Die Zauberflöte: Appendix. Nr. 3a Arie: »So reizend hold, so zaubrisch schön« (Tamino)": "Appendix. Nr. 3a Arie: »So reizend hold, so zaubrisch schön« (Tamino)",
        "Die Zauberflöte: Appendix. Nr. 7a Duett: »Der Liebe holdes Glück empfinden« (Pamina, Papageno)": "Appendix. Nr. 7a Duett: »Der Liebe holdes Glück empfinden« (Pamina, Papageno)",
        # Die Zauberflöte, K. 620: Akt II
        "Die Zauberflöte: Akt II. No. 9 Marsch der Priester": "No. 9 Marsch der Priester",
        "Die Zauberflöte: Akt II. Dialog „Ihr, in dem Weisheitstempel eingeweihten Diener” (Sarastro, Sprecher, Priester)": "Dialog „Ihr, in dem Weisheitstempel eingeweihten Diener” (Sarastro, Sprecher, Priester)",
        "Die Zauberflöte: Akt II. No. 10 Arie and Chor „O Isis und Osiris” (Sarastro, Priester)": "No. 10 Arie and Chor „O Isis und Osiris” (Sarastro, Priester)",
        "Die Zauberflöte: Akt II. Dialog „Eine schreckliche Nacht!” … „Papageno! Wo denkst du, daß wir uns befinden?” (Tamino, Papageno, Sprecher, Zweiter Sprecher)": "Dialog „Eine schreckliche Nacht!” … „Papageno! Wo denkst du, daß wir uns befinden?” (Tamino, Papageno, Sprecher, Zweiter Sprecher)",
        "Die Zauberflöte: Akt II. No. 11 Duett „Bewahret euch vor Weibertücken” (zwei Priester)": "No. 11 Duett „Bewahret euch vor Weibertücken” (zwei Priester)",
        "Die Zauberflöte: Akt II. Dialog „He, Lichter her!” (Papageno, Tamino)": "Dialog „He, Lichter her!” (Papageno, Tamino)",
        "Die Zauberflöte: Akt II. „Pamina, wo bist du?” (Tamino, Papageno)": "„Pamina, wo bist du?” (Tamino, Papageno)",
        "Die Zauberflöte: Akt II. No. 12 Quintett „Wie? Wie? Wie? Ihr an diesem Schreckensort?” (Drei Damen, Papageno, Tamino, Priester)": "No. 12 Quintett „Wie? Wie? Wie? Ihr an diesem Schreckensort?” (Drei Damen, Papageno, Tamino, Priester)",
        "Die Zauberflöte: Akt II. Dialog „Heil dir, Jüngling! Dein standhaft männliches Betragen” (Sprecher, 2. Priester, Papageno, Tamino)": "Dialog „Heil dir, Jüngling! Dein standhaft männliches Betragen” (Sprecher, 2. Priester, Papageno, Tamino)",
        "Die Zauberflöte: Akt II. Monolog „Ha, da find’ich ja die spröde Schöne!” (Monostatos)": "Monolog „Ha, da find’ich ja die spröde Schöne!” (Monostatos)",
        "Die Zauberflöte: Akt II. No. 13 Arie „Alles fühlt der Liebe Freuden” (Monostatos)": "No. 13 Arie „Alles fühlt der Liebe Freuden” (Monostatos)",
        "Die Zauberflöte: Akt II. Dialog „Zurück! O weh!” (Die Königin der Nacht, Pamina, Monostatos)": "Dialog „Zurück! O weh!” (Die Königin der Nacht, Pamina, Monostatos)",
        "Die Zauberflöte: Akt II. No. 14 Arie „Der Hölle Rache kocht in meinem Herzen” (Die Königin der Nacht)": "No. 14 Arie „Der Hölle Rache kocht in meinem Herzen” (Die Königin der Nacht)",
        "Die Zauberflöte: Akt II. Dialog „Morden soll ich?” (Pamina, Monostatos, Sarastro)": "Dialog „Morden soll ich?” (Pamina, Monostatos, Sarastro)",
        "Die Zauberflöte: Akt II. No. 15 Arie „In diesen heil’gen Hallen” (Sarastro)": "No. 15 Arie „In diesen heil’gen Hallen” (Sarastro)",
        "Die Zauberflöte: Akt II. Dialog „Hier seid ihr euch beide allein überlassen” (Sprecher, 2. Priester, Papageno, Tamino, Altes Weib)": "Dialog „Hier seid ihr euch beide allein überlassen” (Sprecher, 2. Priester, Papageno, Tamino, Altes Weib)",
        "Die Zauberflöte: Akt II. No. 16 Trio „Seid uns zum zweiten Mal willkommen” (Drei Knaben)": "No. 16 Trio „Seid uns zum zweiten Mal willkommen” (Drei Knaben)",
        "Die Zauberflöte: Akt II. Dialog „Tamino, wollen wir nicht speisen?” (Papageno, Pamina, Tamino)": "Dialog „Tamino, wollen wir nicht speisen?” (Papageno, Pamina, Tamino)",
        "Die Zauberflöte: Akt II. No. 17 Arie „Ach, ich fühl’s, es ist verschwunden“ (Pamina)": "No. 17 Arie „Ach, ich fühl’s, es ist verschwunden“ (Pamina)",
        "Die Zauberflöte: Akt II. Monolog „Nicht wahr, Tamino” (Papageno)": "Monolog „Nicht wahr, Tamino” (Papageno)",
        "Die Zauberflöte: Akt II. No. 18 Chor der Priester „O Isis und Osiris, welche Wonne!” (Priester)": "No. 18 Chor der Priester „O Isis und Osiris, welche Wonne!” (Priester)",
        "Die Zauberflöte: Akt II. Dialog „Prinz, dein Betragen war bis hieher männlich und gelassen” (Sarastro, Pamina, Tamino)": "Dialog „Prinz, dein Betragen war bis hieher männlich und gelassen” (Sarastro, Pamina, Tamino)",
        "Die Zauberflöte: Akt II. No. 19 Trio „Soll ich dich, Teurer, nicht mehr sehn?” (Pamina, Sarastro, Tamino)": "No. 19 Trio „Soll ich dich, Teurer, nicht mehr sehn?” (Pamina, Sarastro, Tamino)",
        "Die Zauberflöte: Akt II. Dialog \"Tamino! Tamino! Willst Du mich denn gänzlich verlassen?\" (Papageno, Stimmen, Zweiter Sprecher)": "Dialog \"Tamino! Tamino! Willst Du mich denn gänzlich verlassen?\" (Papageno, Stimmen, Zweiter Sprecher)",
        "Die Zauberflöte: Akt II. No. 20 Arie „Ein Mädchen oder Weibchen wünscht Papageno sich!” (Papageno)": "No. 20 Arie „Ein Mädchen oder Weibchen wünscht Papageno sich!” (Papageno)",
        "Die Zauberflöte: Akt II. Dialog „Da bin ich schon, mein Engel!” (Altes Weib, Papageno, Zweiter Sprecher)": "Dialog „Da bin ich schon, mein Engel!” (Altes Weib, Papageno, Zweiter Sprecher)",
        "Die Zauberflöte: Akt II. No. 21 Finale „Bald prangt, den Morgen zu verkünden” … „Du also bist mein Bräutigam” (Drei Knaben, Pamina)": "No. 21 Finale „Bald prangt, den Morgen zu verkünden” … „Du also bist mein Bräutigam” (Drei Knaben, Pamina)",
        "Die Zauberflöte: Akt II. „Der, welcher wandelt diese Straße voll Beschwerden” (Zwei Geharnischte, Tamino, Pamina)": "„Der, welcher wandelt diese Straße voll Beschwerden” (Zwei Geharnischte, Tamino, Pamina)",
        "Die Zauberflöte: Akt II. „Tamino mein! O welch Glück!” (Pamina, Tamino)": "„Tamino mein! O welch Glück!” (Pamina, Tamino)",
        "Die Zauberflöte: Akt II. Marsch durch Feuer und Wasser „Wir wandelten durch Feuersgluten” (Pamina, Tamino, Coro)": "Marsch durch Feuer und Wasser „Wir wandelten durch Feuersgluten” (Pamina, Tamino, Coro)",
        "Die Zauberflöte: Akt II. „Triumph! Triumph! Du edles Paar!” (Chor)": "„Triumph! Triumph! Du edles Paar!” (Chor)",
        "Die Zauberflöte: Akt II. „Papagena! Weibchen! Täubchen!” … „Klinget, Glöckchen, klinget!” (Papageno, Drei Knaben, Papagena)": "„Papagena! Weibchen! Täubchen!” … „Klinget, Glöckchen, klinget!” (Papageno, Drei Knaben, Papagena)",
        "Die Zauberflöte: Akt II. Duett „Pa-pa-gena!... Pa-pa-geno!” (Papageno, Papagena)": "Duett „Pa-pa-gena!... Pa-pa-geno!” (Papageno, Papagena)",
        "Die Zauberflöte: Akt II. „Nur stille, stille, stille!” (Monostatos, Königin, Damen)": "„Nur stille, stille, stille!” (Monostatos, Königin, Damen)",
        "Die Zauberflöte: Akt II. „Die Strahlen der Sonne vertreiben die Nacht” (Sarastro)": "„Die Strahlen der Sonne vertreiben die Nacht” (Sarastro)",
        "Die Zauberflöte: Akt II. „Heil sei euch Geweihten” (Chor)": "„Heil sei euch Geweihten” (Chor)",
    },
    # La bohème
    "765c54af-eff4-40ce-8f86-d8aa1c8138d4": {
        # La bohème
        "La bohème: Atto I. In soffitta": "Atto I. In soffitta",
        "La bohème: Atto II. Al Quartiere Latino": "Atto II. Al Quartiere Latino",
        "La bohème: Atto III. La barriera d’Enfer": "Atto III. La barriera d’Enfer",
        "La bohème: Atto IV. In soffitta": "Atto IV. In soffitta",
        # La bohème: Atto I. In soffitta
        "La bohème: Atto I, no. 1. “Questo Mar Rosso” … “Nei cieli bigi\" (Marcello, Rodolfo)": "no. 1. “Questo Mar Rosso” … “Nei cieli bigi\" (Marcello, Rodolfo)",
        "La bohème: Atto I. “Già dell’Apocalisse appariscono i segni” (Colline, Rodolfo, Marcello)": "“Già dell’Apocalisse appariscono i segni” (Colline, Rodolfo, Marcello)",
        "La bohème: Atto I, no. 2. “Pensier profondo!” (Colline, Marcello, Rodolfo)": "no. 2. “Pensier profondo!” (Colline, Marcello, Rodolfo)",
        "La bohème: Atto I. “Abbasso, abbasso l'autor!” … “Legna! ─ Sigari! ─ Bordò!” (Rodolfo, Marcello, Colline, Schaunard)": "“Abbasso, abbasso l'autor!” … “Legna! ─ Sigari! ─ Bordò!” (Rodolfo, Marcello, Colline, Schaunard)",
        "La bohème: Atto I, no. 3. “Si può?” – “Chi è là?” (Benoît, Marcello, Schaunard, Colline, Rodolfo)": "no. 3. “Si può?” – “Chi è là?” (Benoît, Marcello, Schaunard, Colline, Rodolfo)",
        "La bohème: Atto I. “Timido in gioventù” (Benoit, Marcello, Schaunard, Colline, Rodolfo)": "“Timido in gioventù” (Benoit, Marcello, Schaunard, Colline, Rodolfo)",
        "La bohème: Atto I, no. 4. “Al Quartiere Latino ci attende Momus” (Schaunard, Marcello, Rodolfo, Colline)": "no. 4. “Al Quartiere Latino ci attende Momus” (Schaunard, Marcello, Rodolfo, Colline)",
        "La bohème: Atto I. “Io resto per terminar l’articolo” (Rodolfo, Marcello)": "“Io resto per terminar l’articolo” (Rodolfo, Marcello)",
        "La bohème: Atto I, no. 5. “Non sono in vena. Chi è là?” (Rodolfo, Mimì)": "no. 5. “Non sono in vena. Chi è là?” (Rodolfo, Mimì)",
        "La bohème: Atto I. “Si sente meglio?” (Rodolfo, Mimì)": "“Si sente meglio?” (Rodolfo, Mimì)",
        "La bohème: Atto I. “Oh! Sventata, sventata!” (Mimi, Rodolfo)": "“Oh! Sventata, sventata!” (Mimi, Rodolfo)",
        "La bohème: Atto I, no. 6. “Che gelida manina!” (Rodolfo)": "no. 6. “Che gelida manina!” (Rodolfo)",
        "La bohème: Atto I, no. 7. “Sì. Mi chiamano Mimì” (Mimì)": "no. 7. “Sì. Mi chiamano Mimì” (Mimì)",
        "La bohème: Atto I, no. 8. “Ehi! Rodolfo” (Schaunard, Colline, Marcello, Mimi)": "no. 8. “Ehi! Rodolfo” (Schaunard, Colline, Marcello, Mimi)",
        "La bohème: Atto I, no. 9. “O soave fanciulla” (Rodolfo, Marcello, Mimì)": "no. 9. “O soave fanciulla” (Rodolfo, Marcello, Mimì)",
        # La bohème: Atto II. Al Quartiere Latino
        "La bohème: Atto II. no. 10. “Aranci, datteri! Caldi i marroni!” (Venditori [Coro], Schaunard, Colline, Rodolfo, Mimi, Marcello)": "no. 10. “Aranci, datteri! Caldi i marroni!” (Venditori [Coro], Schaunard, Colline, Rodolfo, Mimi, Marcello)",
        "La bohème: Atto II. “Falso questo Re!” (Schaunard, Colline, Rodolfo, Mimì)": "“Falso questo Re!” (Schaunard, Colline, Rodolfo, Mimì)",
        "La bohème: Atto II. no. 11. “Chi guardi?” – “Odio il profano volgo al par d'Orazio” (Rodolfo, Colline, Mimì, Schaunard, Marcello, coro, Parpignol)": "no. 11. “Chi guardi?” – “Odio il profano volgo al par d'Orazio” (Rodolfo, Colline, Mimì, Schaunard, Marcello, coro, Parpignol)",
        "La bohème: Atto II. “Questa è Mimì” (Rodolfo, Marcello, Schaunard, Colline, Parpignol, Coro)": "“Questa è Mimì” (Rodolfo, Marcello, Schaunard, Colline, Parpignol, Coro)",
        "La bohème: Atto II. “Viva Parpignol! Parpignol! Parpignol!” (fanciulli, fanciulle) … “Signorina Mimì” (Marcello, Mimì, Schaunard, Colline)": "“Viva Parpignol! Parpignol! Parpignol!” (fanciulli, fanciulle) … “Signorina Mimì” (Marcello, Mimì, Schaunard, Colline)",
        "La bohème: Atto II. no. 12. “Beviam!… Ch’io beva del tossico!” (Mimì, Rodolfo, Marcello, Schaunard, Colline, Coro, Alcindoro, Musetta)": "no. 12. “Beviam!… Ch’io beva del tossico!” (Mimì, Rodolfo, Marcello, Schaunard, Colline, Coro, Alcindoro, Musetta)",
        "La bohème: Atto II. “Oh!” – “Essa!” – “Musetta!” (Rodolfo, Schaunard, Colline, Marcello, Coro, Alcindoro, Musetta, Mimi)": "“Oh!” – “Essa!” – “Musetta!” (Rodolfo, Schaunard, Colline, Marcello, Coro, Alcindoro, Musetta, Mimi)",
        "La bohème: Atto II. “Domandatelo a me” (Marcello, Musetta, Alcindoro, Colline, Schaunard, Coro, Rodolfo, Mimì)": "“Domandatelo a me” (Marcello, Musetta, Alcindoro, Colline, Schaunard, Coro, Rodolfo, Mimì)",
        "La bohème: Atto II. no. 13. “Quando me’n vo soletta” (Musetta, Marcello, Alcindoro, Mimi, Schaunard, Colline)": "no. 13. “Quando me’n vo soletta” (Musetta, Marcello, Alcindoro, Mimi, Schaunard, Colline)",
        "La bohème: Atto II. “Ahi!” - “Che c’è?” – “Qual dolore, qual bruciore!” (Musetta, Alcindoro)": "“Ahi!” - “Che c’è?” – “Qual dolore, qual bruciore!” (Musetta, Alcindoro)",
        "La bohème: Atto II. “Gioventù mia, tu non sei morta” (Marcello, Musetta, Alcindoro, Schaunard, Colline, Rodolfo)": "“Gioventù mia, tu non sei morta” (Marcello, Musetta, Alcindoro, Schaunard, Colline, Rodolfo)",
        "La bohème: Atto II. no. 14. “Chi l’ha richiesto?” (Colline)": "no. 14. “Chi l’ha richiesto?” (Colline)",
        "La bohème: Atto II. “Caro!” – “Fuori il danaro!” (Rodolfo, Colline, Schaunard, Coro, Marcello, Musetta)": "“Caro!” – “Fuori il danaro!” (Rodolfo, Colline, Schaunard, Coro, Marcello, Musetta)",
        # La bohème: Atto III. La barriera d’Enfer
        # The prelude to the act, which the bracket alone says
        "La bohème: Atto III. La barriera d’Enfer (orchestra)": ("(orchestra)", "orchestra"),
        "La bohème: Atto III. no. 15. “Ohè là, le guardie! Aprite!” (Spazzini [Coro], un doganiere)": "no. 15. “Ohè là, le guardie! Aprite!” (Spazzini [Coro], un doganiere)",
        "La bohème: Atto III. “Chi nel ber trovò il piacer” (Musetta, coro)": "“Chi nel ber trovò il piacer” (Musetta, coro)",
        "La bohème: Atto III. “Sa dirmi, scusi, qual’è l’osteria” (Mimì, Sergente, Doganiere, Marcello)": "“Sa dirmi, scusi, qual’è l’osteria” (Mimì, Sergente, Doganiere, Marcello)",
        "La bohème: Atto III. no. 16. “Mimì! Speravo di trovarti qui” (Marcello, Mimì)": "no. 16. “Mimì! Speravo di trovarti qui” (Marcello, Mimì)",
        "La bohème: Atto III. “O buon Marcello, aiuto!” (Mimì, Marcello)": "“O buon Marcello, aiuto!” (Mimì, Marcello)",
        "La bohème: Atto III. no. 17. “Marcello, finalmente” (Rodolfo, Marcello, Mimì)": "no. 17. “Marcello, finalmente” (Rodolfo, Marcello, Mimì)",
        "La bohème: Atto III. “Mimì è una civetta” (Rodolfo, Marcello, Mimì)": "“Mimì è una civetta” (Rodolfo, Marcello, Mimì)",
        "La bohème: Atto III. “Ebbene no, non lo son” (Rodolfo)": "“Ebbene no, non lo son” (Rodolfo)",
        "La bohème: Atto III. “Mimì è tanto malata!” (Rodolfo, Marcello, Mimì)": "“Mimì è tanto malata!” (Rodolfo, Marcello, Mimì)",
        "La bohème: Atto III. no. 18. “Donde lieta uscì” (Mimì)": "no. 18. “Donde lieta uscì” (Mimì)",
        "La bohème: Atto III. no. 19. “Dunque è proprio finita” … “Sempre tua, per la vita” (Mimì, Rodolfo, Marcello, Musetta)": "no. 19. “Dunque è proprio finita” … “Sempre tua, per la vita” (Mimì, Rodolfo, Marcello, Musetta)",
        "La bohème: Atto III. “Addio dolce svegliare alla mattina!” (Mimì, Rodolfo, Musetta, Marcello)": "“Addio dolce svegliare alla mattina!” (Mimì, Rodolfo, Musetta, Marcello)",
        "La bohème: Atto III. “Che facevi, che dicevi” (Marcello, Musetta, Mimì, Rodolfo)": "“Che facevi, che dicevi” (Marcello, Musetta, Mimì, Rodolfo)",
        # La bohème: Atto IV. In soffitta
        "La bohème: Atto IV. no. 20. “In un coupé?” (Marcello, Rodolfo)": "no. 20. “In un coupé?” (Marcello, Rodolfo)",
        "La bohème: Atto IV. no. 21. “O Mimì, tu più non torni” (Rodolfo, Marcello)": "no. 21. “O Mimì, tu più non torni” (Rodolfo, Marcello)",
        "La bohème: Atto IV. no. 22. “Che ora sia?” – “Eccoci – Ebben?” (Rodolfo, Marcello, Schaunard, Colline)": "no. 22. “Che ora sia?” – “Eccoci – Ebben?” (Rodolfo, Marcello, Schaunard, Colline)",
        "La bohème: Atto IV. (Quadrille, Duel) “La danza con musica vocale!” (Schaunard, Colline, Marcello, Rodolfo)": "(Quadrille, Duel) “La danza con musica vocale!” (Schaunard, Colline, Marcello, Rodolfo)",
        "La bohème: Atto IV. “Vezzosa damigella!” (Rodolfo, Marcello)": "“Vezzosa damigella!” (Rodolfo, Marcello)",
        "La bohème: Atto IV. no. 23. “C’è Mimì che mi segue” (Musetta, Rodolfo, Schaunard, Mimi, Marcello, Colline)": "no. 23. “C’è Mimì che mi segue” (Musetta, Rodolfo, Schaunard, Mimi, Marcello, Colline)",
        "La bohème: Atto IV. no. 24. “Vecchia zimarra, senti” (Colline, Schaunard)": "no. 24. “Vecchia zimarra, senti” (Colline, Schaunard)",
        "La bohème: Atto IV. \"Schaunard, ognuno per diversa via\" (Colline, Schaunard)": "\"Schaunard, ognuno per diversa via\" (Colline, Schaunard)",
        "La bohème: Atto IV. no. 25. “Sono andati? Fingevo di dormire” (Mimì, Rodolfo)": "no. 25. “Sono andati? Fingevo di dormire” (Mimì, Rodolfo)",
        "La bohème: Atto IV. no. 26. “O Dio! Mimì! … Che avvien?” (Rodolfo, Schaunard, Mimì, Musetta, Marcello, Colline)": "no. 26. “O Dio! Mimì! … Che avvien?” (Rodolfo, Schaunard, Mimì, Musetta, Marcello, Colline)",
        "La bohème: Atto IV. “Dorme? … Riposa” (Musetta, Rodolfo, Marcello, Mimi)": "“Dorme? … Riposa” (Musetta, Rodolfo, Marcello, Mimi)",
        "La bohème: Atto IV. “Che ha detto il medico?” (Rodolfo, Marcello, Musetta, Schaunard, Colline)": "“Che ha detto il medico?” (Rodolfo, Marcello, Musetta, Schaunard, Colline)",
    },
    # Symphony no. 8 “Symphony of a Thousand”
    "e0cc93c7-3ebb-41f7-8586-5c0188cccca8": {
        # Symphony no. 8 “Symphony of a Thousand”
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: I. “Veni, creator spiritus”": "“Veni, creator spiritus”",
        # Numbered by a word, which the movement may keep or not
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust": ("Part II. Closing Scene from Goethe's Faust", "Closing Scene from Goethe's Faust"),
        # Symphony no. 8 in E-flat major “Symphony of a Thousand”: I. “Veni, creator spiritus”
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: I. “Veni, creator spiritus”: a. Veni creator spiritus (Chor)": "a. Veni creator spiritus (Chor)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: I. “Veni, creator spiritus”: b. Imple superna gratia (7 Soli, Chor)": "b. Imple superna gratia (7 Soli, Chor)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: I. “Veni, creator spiritus”: c. Infirma nostri corporis (7 Soli, Chor)": "c. Infirma nostri corporis (7 Soli, Chor)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: I. “Veni, creator spiritus”: d. Tempo I (Allegro, etwas hastig)": "d. Tempo I (Allegro, etwas hastig)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: I. “Veni, creator spiritus”: e. Infirma nostri corporis (7 Soli)": "e. Infirma nostri corporis (7 Soli)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: I. “Veni, creator spiritus”: f. Accende lumen sensibus, infunde amorem cordibus (7 Soli, Chor, Knaben Chor)": "f. Accende lumen sensibus, infunde amorem cordibus (7 Soli, Chor, Knaben Chor)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: I. “Veni, creator spiritus”: g. Tu septiformis munere (7 Soli, Chor, Knaben Chor)": "g. Tu septiformis munere (7 Soli, Chor, Knaben Chor)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: I. “Veni, creator spiritus”: g. Veni creator spiritus (reprise) (7 Soli, Chor, Knaben Chor)": "g. Veni creator spiritus (reprise) (7 Soli, Chor, Knaben Chor)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: I. “Veni, creator spiritus”: h. Gloria sit Patri Domino (7 Soli, Chor, Knaben Chor)": "h. Gloria sit Patri Domino (7 Soli, Chor, Knaben Chor)",
        # Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: a. Poco adagio": "a. Poco adagio",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: b. Più mosso (Allegro moderato)": "b. Più mosso (Allegro moderato)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: c. \"Waldung, sie schwankt heran\" (Chor und Echo)": "c. \"Waldung, sie schwankt heran\" (Chor und Echo)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: d. Ewiger Wonnebrand (Pater Ecstaticus)": "d. Ewiger Wonnebrand (Pater Ecstaticus)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: e. Wie Felsenabgrund mir zu Füssen (Pater Profundus)": "e. Wie Felsenabgrund mir zu Füssen (Pater Profundus)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: f. \"Gerettet ist das edle Glied\" (Engel - Chor und Knaben Chor))": "f. \"Gerettet ist das edle Glied\" (Engel - Chor und Knaben Chor))",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: g1. \"Jene Rosen, aus den Händen\" (Engel - Chor)": "g1. \"Jene Rosen, aus den Händen\" (Engel - Chor)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: g2. \"Uns bleibt ein Erdenrest\" (Engel - Chor mit Alto solo))": "g2. \"Uns bleibt ein Erdenrest\" (Engel - Chor mit Alto solo))",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: h1. \"Ich spür' soeben\" (Die jüngeren Engel - Knaben Chor))": "h1. \"Ich spür' soeben\" (Die jüngeren Engel - Knaben Chor))",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: h2. \"Hier ist die Aussicht frei\" (Doctor Marianus, Knaben Chor)": "h2. \"Hier ist die Aussicht frei\" (Doctor Marianus, Knaben Chor)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: i. \"Höchste Herrscherin der Welt\" (Doctor Marianus, Chor)": "i. \"Höchste Herrscherin der Welt\" (Doctor Marianus, Chor)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: j. \"Dir, der Unberührbaren\" (Chor, Una Poenitentium))": "j. \"Dir, der Unberührbaren\" (Chor, Una Poenitentium))",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: k. Bei der Liebe, die den Füssen (Magna Peccatrix, Mulier Samaritana, Maria Aegyptiaca)": "k. Bei der Liebe, die den Füssen (Magna Peccatrix, Mulier Samaritana, Maria Aegyptiaca)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: l. \"Neige, Neige, du Ohnegleiche\" (Una Poenitentium)": "l. \"Neige, Neige, du Ohnegleiche\" (Una Poenitentium)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: m. \"Er überwächst uns schon\" (Knaben Chor, Una Poenitentium)": "m. \"Er überwächst uns schon\" (Knaben Chor, Una Poenitentium)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: n. Komm! Hebe dich zu höhern Sphären! (Mater Gloriosa und Chor)": "n. Komm! Hebe dich zu höhern Sphären! (Mater Gloriosa und Chor)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: o. \"Blicket auf zum Retterblick\" (Doctor Marianus, Chor und Knaben Chor)": "o. \"Blicket auf zum Retterblick\" (Doctor Marianus, Chor und Knaben Chor)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: p. \"Alles Vergängliche ist nur ein Gleichnis\" (Chorus Mysticus, soloists)": "p. \"Alles Vergängliche ist nur ein Gleichnis\" (Chorus Mysticus, soloists)",
        # Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: k. Bei der Liebe, die den Füssen (Magna Peccatrix, Mulier Samaritana, Maria Aegyptiaca)
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: k1. Bei der Liebe, die den Füssen (Magna Peccatrix)": "k1. Bei der Liebe, die den Füssen (Magna Peccatrix)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: k2. Bei dem Bronn, zu dem schon weiland (Mulier Samaritana)": "k2. Bei dem Bronn, zu dem schon weiland (Mulier Samaritana)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: k3. Bei dem hochgeweihten Orte (Maria Aegyptiaca)": "k3. Bei dem hochgeweihten Orte (Maria Aegyptiaca)",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust: k4. Die du großen Sünderinnen": "k4. Die du großen Sünderinnen",
    },
    # Requiem v B-moll, op. 89, B. 165
    "13a54c2c-4075-47a4-aba8-ed399e1c2578": {
        # Requiem v B-moll, op. 89, B. 165
        "Requiem v B-moll, op. 89, B. 165: I. oddíl": "oddíl",
        "Requiem v B-moll, op. 89, B. 165: II. oddíl": "oddíl",
        # Requiem v B-moll, op. 89, B. 165: I. oddíl
        "Requiem v B-moll, op. 89, B. 165: I. oddíl: I. Introitus: Requiem aeternam": "Introitus: Requiem aeternam",
        "Requiem v B-moll, op. 89, B. 165: I. oddíl: II. Graduale: Requiem aeternam": "Graduale: Requiem aeternam",
        "Requiem v B-moll, op. 89, B. 165: I. oddíl: III. Sequentia": "Sequentia",
        # Requiem v B-moll, op. 89, B. 165: II. oddíl
        "Requiem v B-moll, op. 89, B. 165: II. oddíl: IV. Offertorium": "IV. Offertorium",
        "Requiem v B-moll, op. 89, B. 165: II. oddíl: V. Sanctus - Pie Jesu": "V. Sanctus - Pie Jesu",
        "Requiem v B-moll, op. 89, B. 165: II. oddíl: VI. Agnus Dei": "VI. Agnus Dei",
        # Requiem v B-moll, op. 89, B. 165: I. oddíl: III. Sequentia
        "Requiem v B-moll, op. 89, B. 165: I. oddíl: III. Sequentia: Dies irae": "Dies irae",
        "Requiem v B-moll, op. 89, B. 165: I. oddíl: III. Sequentia: Tuba mirum": "Tuba mirum",
        "Requiem v B-moll, op. 89, B. 165: I. oddíl: III. Sequentia: Quid sum miser": "Quid sum miser",
        "Requiem v B-moll, op. 89, B. 165: I. oddíl: III. Sequentia: Recordare": "Recordare",
        "Requiem v B-moll, op. 89, B. 165: I. oddíl: III. Sequentia: Confutatis maledictis": "Confutatis maledictis",
        "Requiem v B-moll, op. 89, B. 165: I. oddíl: III. Sequentia: Lacrimosa": "Lacrimosa",
        # Requiem v B-moll, op. 89, B. 165: II. oddíl: IV. Offertorium
        "Requiem v B-moll, op. 89, B. 165: II. oddíl: IV. Offertorium: Domine Jesu Christe": "Domine Jesu Christe",
        "Requiem v B-moll, op. 89, B. 165: II. oddíl: IV. Offertorium: Hostias": "Hostias",
        # Requiem v B-moll, op. 89, B. 165: II. oddíl: V. Sanctus - Pie Jesu
        "Requiem v B-moll, op. 89, B. 165: II. oddíl: V. Sanctus - Pie Jesu: Sanctus": "Sanctus",
        "Requiem v B-moll, op. 89, B. 165: II. oddíl: V. Sanctus - Pie Jesu: Pie Jesu": "Pie Jesu",
    },
    # Requiem in D minor, K. 626
    "5ba9868e-f053-4520-8957-6a9fedb2455a": {
        # Requiem in D minor, K. 626
        "Requiem in D minor, K. 626: I. Introitus: Requiem aeternam": "Introitus: Requiem aeternam",
        "Requiem in D minor, K. 626: II. Kyrie eleison": "Kyrie eleison",
        # Numbered by its place in the Sequenz, which is its position only by chance
        "Requiem in D minor, K. 626: III. Sequenz: a. Dies irae": ("Sequenz: a. Dies irae", "III. Sequenz: a. Dies irae"),
        "Requiem in D minor, K. 626: III. Sequenz: b. Tuba mirum": "III. Sequenz: b. Tuba mirum",
        "Requiem in D minor, K. 626: III. Sequenz: c. Rex tremendae majestatis": "III. Sequenz: c. Rex tremendae majestatis",
        "Requiem in D minor, K. 626: III. Sequenz: d. Recordare, Jesu pie": "III. Sequenz: d. Recordare, Jesu pie",
        "Requiem in D minor, K. 626: III. Sequenz: e. Confutatis": "III. Sequenz: e. Confutatis",
        "Requiem in D minor, K. 626: III. Sequenz: f. Lacrimosa dies illa": "III. Sequenz: f. Lacrimosa dies illa",
        "Requiem in D minor, K. 626: IV. Offertorium: a. Domine Jesu Christie": "IV. Offertorium: a. Domine Jesu Christie",
        "Requiem in D minor, K. 626: IV. Offertorium: b. Versus: Hostias et preces": "IV. Offertorium: b. Versus: Hostias et preces",
        "Requiem in D minor, K. 626: V. Sanctus: a. Sanctus Dominus Deus Sabaoth": "V. Sanctus: a. Sanctus Dominus Deus Sabaoth",
        "Requiem in D minor, K. 626: V. Sanctus: b. Benedictus": "V. Sanctus: b. Benedictus",
        "Requiem in D minor, K. 626: VI. Agnus Dei": "VI. Agnus Dei",
        "Requiem in D minor, K. 626: VII. Communio: Lux aeterna": "VII. Communio: Lux aeterna",
    },
    # Messiah, HWV 56
    "426b7e1c-68e7-42cf-9cae-4ba34feddf67": {
        # Messiah, HWV 56
        "Messiah, HWV 56: Part I": "Part I",
        "Messiah, HWV 56: Part II": "Part II",
        "Messiah, HWV 56: Part III": "Part III",
        # Messiah, HWV 56: Part I
        "Messiah, HWV 56: Part I, no. 1. Symphony": "no. 1. Symphony",
        "Messiah, HWV 56: Part I, no. 2. Recitative “Comfort ye” (Tenor)": "no. 2. Recitative “Comfort ye” (Tenor)",
        "Messiah, HWV 56: Part I, no. 3. Air “Ev’ry valley shall be exalted” (Tenor)": "no. 3. Air “Ev’ry valley shall be exalted” (Tenor)",
        "Messiah, HWV 56: Part I, no. 4. Chorus “And the glory of the Lord”": "no. 4. Chorus “And the glory of the Lord”",
        "Messiah, HWV 56: Part I, no. 5. Recitative “Thus saith the Lord” (Bass)": "no. 5. Recitative “Thus saith the Lord” (Bass)",
        "Messiah, HWV 56: Part I, no. 6. Air “But who may abide”": "no. 6. Air “But who may abide”",
        "Messiah, HWV 56: Part I, no. 7. Chorus “And He shall purify”": "no. 7. Chorus “And He shall purify”",
        "Messiah, HWV 56: Part I, no. 8. Recitative “Behold, a virgin shall conceive” (Alto)": "no. 8. Recitative “Behold, a virgin shall conceive” (Alto)",
        "Messiah, HWV 56: Part I, no. 9. Air “O thou that tellest good tidings to Zion” (Alto, Chorus)": "no. 9. Air “O thou that tellest good tidings to Zion” (Alto, Chorus)",
        "Messiah, HWV 56: Part I, no. 10. Recitative “For behold, darkness shall cover the earth” (Bass)": "no. 10. Recitative “For behold, darkness shall cover the earth” (Bass)",
        "Messiah, HWV 56: Part I, no. 11. Air “The people that walked in darkness” (Bass)": "no. 11. Air “The people that walked in darkness” (Bass)",
        "Messiah, HWV 56: Part I, no. 12. Chorus “For unto us a Child is born”": "no. 12. Chorus “For unto us a Child is born”",
        "Messiah, HWV 56: Part I, no. 13. Pastoral Symphony (Pifa)": "no. 13. Pastoral Symphony (Pifa)",
        "Messiah, HWV 56: Part I, no. 14. Recitative “There were shepherds, abiding in the field… And lo! the angel of the Lord come upon them” (Soprano)": "no. 14. Recitative “There were shepherds, abiding in the field… And lo! the angel of the Lord come upon them” (Soprano)",
        "Messiah, HWV 56: Part I, no. 15. Recitative “And the angel said unto them” (Soprano)": "no. 15. Recitative “And the angel said unto them” (Soprano)",
        "Messiah, HWV 56: Part I, no. 16. Recitative “And suddenly there was with the angel” (Soprano)": "no. 16. Recitative “And suddenly there was with the angel” (Soprano)",
        "Messiah, HWV 56: Part I, no. 17. Chorus “Glory to God in the highest”": "no. 17. Chorus “Glory to God in the highest”",
        "Messiah, HWV 56: Part I, no. 18. Air “Rejoice greatly, O daughter of Zion” (Soprano)": "no. 18. Air “Rejoice greatly, O daughter of Zion” (Soprano)",
        "Messiah, HWV 56: Part I, no. 19. Recitative “Then shall the eyes of the blind” (Contralto)": "no. 19. Recitative “Then shall the eyes of the blind” (Contralto)",
        "Messiah, HWV 56: Part I, no. 20. Air “He Shall Feed His Flock” (Soprano, Contralto)": "no. 20. Air “He Shall Feed His Flock” (Soprano, Contralto)",
        "Messiah, HWV 56: Part I, no. 21. Chorus “His yoke is easy”": "no. 21. Chorus “His yoke is easy”",
        # Messiah, HWV 56: Part II
        "Messiah, HWV 56: Part II, no. 22. Chorus “Behold the Lamb of God”": "no. 22. Chorus “Behold the Lamb of God”",
        "Messiah, HWV 56: Part II, no. 23. Air “He was despised” (Alto)": "no. 23. Air “He was despised” (Alto)",
        "Messiah, HWV 56: Part II, no. 24. Chorus “Surely He hath borne our griefs”": "no. 24. Chorus “Surely He hath borne our griefs”",
        "Messiah, HWV 56: Part II, no. 25. Chorus “And with His stripes”": "no. 25. Chorus “And with His stripes”",
        "Messiah, HWV 56: Part II, no. 26. Chorus “All we like sheep”": "no. 26. Chorus “All we like sheep”",
        "Messiah, HWV 56: Part II, no. 27. Recitative “All they that see Him” (Tenor)": "no. 27. Recitative “All they that see Him” (Tenor)",
        "Messiah, HWV 56: Part II, no. 28. Chorus “He trusted in God”": "no. 28. Chorus “He trusted in God”",
        "Messiah, HWV 56: Part II, no. 29. Recitative “Thy rebuke hath broken His heart” (Tenor)": "no. 29. Recitative “Thy rebuke hath broken His heart” (Tenor)",
        "Messiah, HWV 56: Part II, no. 30. Arioso “Behold and see” (Tenor)": "no. 30. Arioso “Behold and see” (Tenor)",
        "Messiah, HWV 56: Part II, no. 31. Recitative “He was cut off out of the land of the living…” (Soprano)": "no. 31. Recitative “He was cut off out of the land of the living…” (Soprano)",
        "Messiah, HWV 56: Part II, no. 32. Air “But thou didst not leave His soul in hell…” (Soprano)": "no. 32. Air “But thou didst not leave His soul in hell…” (Soprano)",
        "Messiah, HWV 56: Part II, no. 33. Chorus “Lift up your heads”": "no. 33. Chorus “Lift up your heads”",
        "Messiah, HWV 56: Part II, no. 34. Recitative “Unto Which of the Angels…” (Tenor)": "no. 34. Recitative “Unto Which of the Angels…” (Tenor)",
        "Messiah, HWV 56: Part II, no. 35. Chorus “Let all the angels of God worship Him”": "no. 35. Chorus “Let all the angels of God worship Him”",
        "Messiah, HWV 56: Part II, no. 36. Air “Thou art gone up on high” (Bass)": "no. 36. Air “Thou art gone up on high” (Bass)",
        "Messiah, HWV 56: Part II, no. 37. Chorus “The Lord gave the Word”": "no. 37. Chorus “The Lord gave the Word”",
        "Messiah, HWV 56: Part II, no. 38. Duet “How beautiful are the feet…” (Soprano, Alto & Chorus)": "no. 38. Duet “How beautiful are the feet…” (Soprano, Alto & Chorus)",
        "Messiah, HWV 56: Part II, no. 39. Arioso “Their sound is gone out” (Tenor)": "no. 39. Arioso “Their sound is gone out” (Tenor)",
        "Messiah, HWV 56: Part II, no. 40. Air “Why do the nations” (Bass)": "no. 40. Air “Why do the nations” (Bass)",
        "Messiah, HWV 56: Part II, no. 41. Chorus “Let us break their bonds asunder”": "no. 41. Chorus “Let us break their bonds asunder”",
        "Messiah, HWV 56: Part II, no. 42. Recitative “He that dwelleth in heaven…” (Tenor)": "no. 42. Recitative “He that dwelleth in heaven…” (Tenor)",
        "Messiah, HWV 56: Part II, no. 43. Air “Thou shalt break them” (Tenor)": "no. 43. Air “Thou shalt break them” (Tenor)",
        "Messiah, HWV 56: Part II, no. 44. Chorus “Hallelujah”": "no. 44. Chorus “Hallelujah”",
        "Messiah, HWV 56: Part II, no. 38. Air “How beautiful are the feet…” (Soprano)": "no. 38. Air “How beautiful are the feet…” (Soprano)",
        "Messiah, HWV 56: Part II, no. 39. Chorus “Their sound is gone out”": "no. 39. Chorus “Their sound is gone out”",
        # Messiah, HWV 56: Part III
        "Messiah, HWV 56: Part III, no. 45. Air “I know that my Redeemer liveth” (Soprano)": "no. 45. Air “I know that my Redeemer liveth” (Soprano)",
        "Messiah, HWV 56: Part III, no. 46. Chorus “Since by man came death”": "no. 46. Chorus “Since by man came death”",
        "Messiah, HWV 56: Part III, no. 47. Recitative “Behold, I tell you a mystery” (Bass)": "no. 47. Recitative “Behold, I tell you a mystery” (Bass)",
        "Messiah, HWV 56: Part III, no. 48. Air “The trumpet shall sound” (Bass)": "no. 48. Air “The trumpet shall sound” (Bass)",
        "Messiah, HWV 56: Part III, no. 49. Recitativo “Then shall be brought to pass” (Alto)": "no. 49. Recitativo “Then shall be brought to pass” (Alto)",
        "Messiah, HWV 56: Part III, no. 50. Duet “O death, where is thy sting” (Alt & Tenor)": "no. 50. Duet “O death, where is thy sting” (Alt & Tenor)",
        "Messiah, HWV 56: Part III, no. 51. Chorus “But thanks be to God…”": "no. 51. Chorus “But thanks be to God…”",
        "Messiah, HWV 56: Part III, no. 52. Air “If God be for us” (Soprano)": "no. 52. Air “If God be for us” (Soprano)",
        "Messiah, HWV 56: Part III, no. 53. Chorus “Worthy is the Lamb… Amen”": "no. 53. Chorus “Worthy is the Lamb… Amen”",
        "Messiah, HWV 56: Part III, no. 52. Air “If God be for us” (Alto)": "no. 52. Air “If God be for us” (Alto)",
        # Messiah, HWV 56: Part I, no. 14. Recitative “There were shepherds, abiding in the field… And lo! the angel of the Lord come upon them” (Soprano)
        # Its number without "no.", which its parent's title has too, is fair
        "Messiah, HWV 56: Part I, no. 14a. Recitative “There were shepherds, abiding in the field” (Soprano)": ("no. 14a. Recitative “There were shepherds, abiding in the field” (Soprano)", "14a. Recitative “There were shepherds, abiding in the field” (Soprano)"),
        "Messiah, HWV 56: Part I, no. 14b. Recitative “And lo! the angel of the Lord come upon them” (Soprano)": ("no. 14b. Recitative “And lo! the angel of the Lord come upon them” (Soprano)", "14b. Recitative “And lo! the angel of the Lord come upon them” (Soprano)"),
        # Messiah, HWV 56: Part III, no. 53. Chorus “Worthy is the Lamb… Amen”
        # Its number without "no.", which its parent's title has too, is fair
        "Messiah, HWV 56: Part III, no. 53a. Chorus “Worthy is the Lamb”": ("no. 53a. Chorus “Worthy is the Lamb”", "53a. Chorus “Worthy is the Lamb”"),
        "Messiah, HWV 56: Part III, no. 53b. Chorus “Amen”": ("no. 53b. Chorus “Amen”", "53b. Chorus “Amen”"),
    },
    # Matthäus-Passion, BWV 244
    "45afb3b2-18ac-4187-bc72-beb1b1c194ba": {
        # Matthäus-Passion, BWV 244
        "Matthäus-Passion, BWV 244: Teil I": "Teil I",
        "Matthäus-Passion, BWV 244: Teil II": "Teil II",
        # Matthäus-Passion, BWV 244: Teil I
        "Matthäus-Passion, BWV 244: Teil I, I. Chor I & II \"Kommt, ihr Töchter, helft mir klagen\"": "Chor I & II \"Kommt, ihr Töchter, helft mir klagen\"",
        "Matthäus-Passion, BWV 244: Teil I, II. Rezitativ (Evangelist, Jesus) \"Da Jesus diese Rede vollendet hatte\"": "Rezitativ (Evangelist, Jesus) \"Da Jesus diese Rede vollendet hatte\"",
        "Matthäus-Passion, BWV 244: Teil I, III. Choral \"Herzliebster Jesu, was hast du verbrochen\"": "Choral \"Herzliebster Jesu, was hast du verbrochen\"",
        "Matthäus-Passion, BWV 244: Teil I, IVa. \"Da versammelten sich die Hohenpriester\" (Evangelista) - IVb. Cori \"Ja nicht auf das Fest\" - IVc. \"Da nun Jesus war zu Bethanien\" (Evangelista) - IVd. Coro \"Wozu dienet dieser Unrat\" - IVe. \"Da das Jesus merkete\"": "IVa. \"Da versammelten sich die Hohenpriester\" (Evangelista) - IVb. Cori \"Ja nicht auf das Fest\" - IVc. \"Da nun Jesus war zu Bethanien\" (Evangelista) - IVd. Coro \"Wozu dienet dieser Unrat\" - IVe. \"Da das Jesus merkete\"",
        "Matthäus-Passion, BWV 244: Teil I, V. Accompagnato-Rezitativ (Alt) \"Du lieber Heiland du\"": "Accompagnato-Rezitativ (Alt) \"Du lieber Heiland du\"",
        "Matthäus-Passion, BWV 244: Teil I, VI. Arie (Alt) \"Buß und Reu\"": "Arie (Alt) \"Buß und Reu\"",
        "Matthäus-Passion, BWV 244: Teil I, VII. Rezitativ (Evangelist, Judas) \"Da ging hin der Zwölfen einer\"": "Rezitativ (Evangelist, Judas) \"Da ging hin der Zwölfen einer\"",
        "Matthäus-Passion, BWV 244: Teil I, VIII. Arie (Sopran) \"Blute nur, du liebes Herz\"": "Arie (Sopran) \"Blute nur, du liebes Herz\"",
        "Matthäus-Passion, BWV 244: Teil I, IXa. \"Aber am ersten Tage der süssen Brot\" - IXb. Coro \"Wo willst du, dass wir dir bereiten\" - IXc. \"Er sprach: Gehet hin in die Stadt\" - IXd. \"Und sie wurden sehr betrübt\" - IXe. Coro \"Herr, bin ichs\"": "IXa. \"Aber am ersten Tage der süssen Brot\" - IXb. Coro \"Wo willst du, dass wir dir bereiten\" - IXc. \"Er sprach: Gehet hin in die Stadt\" - IXd. \"Und sie wurden sehr betrübt\" - IXe. Coro \"Herr, bin ichs\"",
        "Matthäus-Passion, BWV 244: Teil I, X. Choral \"Ich bin's, ich sollte büßen\"": "Choral \"Ich bin's, ich sollte büßen\"",
        "Matthäus-Passion, BWV 244: Teil I, XI. Rezitativ (Evangelist, Jesus, Judas) \"Er antwortete und sprach\"": "Rezitativ (Evangelist, Jesus, Judas) \"Er antwortete und sprach\"",
        "Matthäus-Passion, BWV 244: Teil I, XII. Accompagnato-Rezitativ (Sopran) \"Wiewohl mein Herz in Tränen schwimmt\"": "Accompagnato-Rezitativ (Sopran) \"Wiewohl mein Herz in Tränen schwimmt\"",
        "Matthäus-Passion, BWV 244: Teil I, XIII. Arie (Sopran) \"Ich will dir mein Herze schenken\"": "Arie (Sopran) \"Ich will dir mein Herze schenken\"",
        "Matthäus-Passion, BWV 244: Teil I, XIV. Rezitativ (Evangelist, Jesus) \"Und da sie den Lobgesang gesprochen hatten\"": "Rezitativ (Evangelist, Jesus) \"Und da sie den Lobgesang gesprochen hatten\"",
        "Matthäus-Passion, BWV 244: Teil I, XV. Choral \"Erkenne mich, mein Hüter\"": "Choral \"Erkenne mich, mein Hüter\"",
        "Matthäus-Passion, BWV 244: Teil I, XVI. Rezitativ (Evangelist, Petrus, Jesus) \"Petrus aber antwortete und sprach zu ihm\"": "Rezitativ (Evangelist, Petrus, Jesus) \"Petrus aber antwortete und sprach zu ihm\"",
        "Matthäus-Passion, BWV 244: Teil I, XVII. Choral \"Ich will hier bei dir stehen\"": "Choral \"Ich will hier bei dir stehen\"",
        "Matthäus-Passion, BWV 244: Teil I, XVIII. Rezitativ (Evangelist, Jesus) \"Da kam Jesus mit ihnen zu einem Hofe\"": "Rezitativ (Evangelist, Jesus) \"Da kam Jesus mit ihnen zu einem Hofe\"",
        "Matthäus-Passion, BWV 244: Teil I, XIX. Accompagnato-Rezitativ (Tenor) und Choral (Chor II) \"O Schmerz! Hier zittert das gequälte Herz\"": "Accompagnato-Rezitativ (Tenor) und Choral (Chor II) \"O Schmerz! Hier zittert das gequälte Herz\"",
        "Matthäus-Passion, BWV 244: Teil I, XX. Arie (Tenor) und Chor II \"Ich will bei meinen Jesu wachen\"": "Arie (Tenor) und Chor II \"Ich will bei meinen Jesu wachen\"",
        "Matthäus-Passion, BWV 244: Teil I, XXI. Rezitativ (Evangelist, Jesus) \"Und ging hin ein wenig\"": "Rezitativ (Evangelist, Jesus) \"Und ging hin ein wenig\"",
        "Matthäus-Passion, BWV 244: Teil I, XXII. Accompagnato-Rezitativ (Bass) \"Der Heiland fällt vor seinem Vater nieder\"": "Accompagnato-Rezitativ (Bass) \"Der Heiland fällt vor seinem Vater nieder\"",
        "Matthäus-Passion, BWV 244: Teil I, XXIII. Arie (Bass) \"Gerne will ich mich bequemen\"": "Arie (Bass) \"Gerne will ich mich bequemen\"",
        "Matthäus-Passion, BWV 244: Teil I, XXIV. Rezitativ (Evangelist, Jesus) \"Und er kam zu seinen Jüngern\"": "Rezitativ (Evangelist, Jesus) \"Und er kam zu seinen Jüngern\"",
        "Matthäus-Passion, BWV 244: Teil I, XXV. Choral \"Was mein Gott will, das g'scheh allzeit\"": "Choral \"Was mein Gott will, das g'scheh allzeit\"",
        "Matthäus-Passion, BWV 244: Teil I, XXVI. Rezitativ (Evangelist, Jesus) \"Und er kam und fand sie aber schlafend\"": "Rezitativ (Evangelist, Jesus) \"Und er kam und fand sie aber schlafend\"",
        "Matthäus-Passion, BWV 244: Teil I, XXVII. Arie (Sopran, Alt) und Chor \"So ist mein Jesus nun gefangen\" - XXVIIb. Cori \"Sind Blitze, sind Donner in Wolken verschwunden?\"": "Arie (Sopran, Alt) und Chor \"So ist mein Jesus nun gefangen\" - XXVIIb. Cori \"Sind Blitze, sind Donner in Wolken verschwunden?\"",
        "Matthäus-Passion, BWV 244: Teil I, XXVIII. Rezitativ (Evangelist, Jesus) \"Und siehe, einer aus denen, die mit Jesu waren\"": "Rezitativ (Evangelist, Jesus) \"Und siehe, einer aus denen, die mit Jesu waren\"",
        "Matthäus-Passion, BWV 244: Teil I, XXIX. Choral \"O Mensch, bewein dein Sünde groß\"": "Choral \"O Mensch, bewein dein Sünde groß\"",
        # Matthäus-Passion, BWV 244: Teil II
        "Matthäus-Passion, BWV 244: Teil II, XXX. Arie (Alt) und Chor \"Ach! nun ist mein Jesus hin\"": "XXX. Arie (Alt) und Chor \"Ach! nun ist mein Jesus hin\"",
        "Matthäus-Passion, BWV 244: Teil II, XXXI. Rezitativ (Evangelist) \"Die aber Jesum gegriffen hatten\"": "XXXI. Rezitativ (Evangelist) \"Die aber Jesum gegriffen hatten\"",
        "Matthäus-Passion, BWV 244: Teil II, XXXII. Choral \"Mir hat die Welt trüglich gericht'\"": "XXXII. Choral \"Mir hat die Welt trüglich gericht'\"",
        "Matthäus-Passion, BWV 244: Teil II, XXXIII. Rezitativ (Evangelist, 2 Zeugen, Hohepriester) \"Und wiewohl viel falsche Zeugen herzutraten\"": "XXXIII. Rezitativ (Evangelist, 2 Zeugen, Hohepriester) \"Und wiewohl viel falsche Zeugen herzutraten\"",
        "Matthäus-Passion, BWV 244: Teil II, XXXIV. Accompagnato-Rezitativ (Tenor) \"Mein Jesus schweigt zu falschen Lügen stille\"": "XXXIV. Accompagnato-Rezitativ (Tenor) \"Mein Jesus schweigt zu falschen Lügen stille\"",
        "Matthäus-Passion, BWV 244: Teil II, XXXV. Arie (Tenor) \"Geduld! Wenn mich falsche Zungen stechen\"": "XXXV. Arie (Tenor) \"Geduld! Wenn mich falsche Zungen stechen\"",
        "Matthäus-Passion, BWV 244: Teil II, XXXVIa. \"Und der Hohepriester antwortete\" (Evangelista, Pontifex, Jesus) - XXXVIb. Cori \"Er ist des Todes schuldig\" - XXXVIc. \"Da speieten sie aus\" (Evangelista) - XXXVId. Cori \"Weissage uns, Christe\"": "XXXVIa. \"Und der Hohepriester antwortete\" (Evangelista, Pontifex, Jesus) - XXXVIb. Cori \"Er ist des Todes schuldig\" - XXXVIc. \"Da speieten sie aus\" (Evangelista) - XXXVId. Cori \"Weissage uns, Christe\"",
        "Matthäus-Passion, BWV 244: Teil II, XXXVII. Choral \"Wer hat dich so geschlagen\"": "XXXVII. Choral \"Wer hat dich so geschlagen\"",
        "Matthäus-Passion, BWV 244: Teil II, XXXVIIIa. \"Petrus aber saß draussen im Palast\" (Evangelista, Ancilla I/II, Petrus) - XXXVIIIb. Coro \"Wahrlich, du bist auch einer von denen\" - XXXVIIIc. \"Da hub er an, sich zu verfluchen\" (Evangelista, Petrus)": "XXXVIIIa. \"Petrus aber saß draussen im Palast\" (Evangelista, Ancilla I/II, Petrus) - XXXVIIIb. Coro \"Wahrlich, du bist auch einer von denen\" - XXXVIIIc. \"Da hub er an, sich zu verfluchen\" (Evangelista, Petrus)",
        "Matthäus-Passion, BWV 244: Teil II, XXXIX. Aria (Alto) \"Erbarme dich, mein Gott\"": "XXXIX. Aria (Alto) \"Erbarme dich, mein Gott\"",
        "Matthäus-Passion, BWV 244: Teil II, XL. Choral \"Bin ich gleich von dir gewichen\"": "XL. Choral \"Bin ich gleich von dir gewichen\"",
        "Matthäus-Passion, BWV 244: Teil II, XLIa. \"Des Morgens aber hielten alle Hohepriester\" (Evangelista, Judas) - XLIb. Cori \"Was gehet uns das an?\" - XLIc. \"Und er warf die Silberlinge in den Tempel\" (Evangelista, Pontifex I/II)": "XLIa. \"Des Morgens aber hielten alle Hohepriester\" (Evangelista, Judas) - XLIb. Cori \"Was gehet uns das an?\" - XLIc. \"Und er warf die Silberlinge in den Tempel\" (Evangelista, Pontifex I/II)",
        "Matthäus-Passion, BWV 244: Teil II, XLII. Aria (Basso) \"Gebt mir meinen Jesum wieder\"": "XLII. Aria (Basso) \"Gebt mir meinen Jesum wieder\"",
        "Matthäus-Passion, BWV 244: Teil II, XLIII. \"Sie hielten aber einen Rat\" (Evangelista, Pilatus, Jesus)": "XLIII. \"Sie hielten aber einen Rat\" (Evangelista, Pilatus, Jesus)",
        "Matthäus-Passion, BWV 244: Teil II, XLIV. Choral \"Befiehl du deine Wege\"": "XLIV. Choral \"Befiehl du deine Wege\"",
        "Matthäus-Passion, BWV 244: Teil II, XLVa. \"Auf das Fest aber hatte der Landpfleger Gewohnheit\" (Evangelista, Pilatus, Uxor Pilati, Cori) - XLVb. Cori \"Lass ihn kreuzigen\"": "XLVa. \"Auf das Fest aber hatte der Landpfleger Gewohnheit\" (Evangelista, Pilatus, Uxor Pilati, Cori) - XLVb. Cori \"Lass ihn kreuzigen\"",
        "Matthäus-Passion, BWV 244: Teil II, XLVI. Choral \"Wie wunderbarlich ist doch diese Strafe\"": "XLVI. Choral \"Wie wunderbarlich ist doch diese Strafe\"",
        "Matthäus-Passion, BWV 244: Teil II, XLVII. \"Der Landpfleger sagte\" (Evangelista, Pilatus)": "XLVII. \"Der Landpfleger sagte\" (Evangelista, Pilatus)",
        "Matthäus-Passion, BWV 244: Teil II, XLVIII. Recitativo (Soprano) \"Er hat uns allen wohlgetan\"": "XLVIII. Recitativo (Soprano) \"Er hat uns allen wohlgetan\"",
        "Matthäus-Passion, BWV 244: Teil II, XLIX. Aria (Soprano) \"Aus Liebe will mein Heiland sterben\"": "XLIX. Aria (Soprano) \"Aus Liebe will mein Heiland sterben\"",
        "Matthäus-Passion, BWV 244: Teil II, La. \"Sie schrieen aber noch mehr\" (Evangelista) - Lb. Cori \"Lass ihn kreuzigen\" - Lc. \"Da aber Pilatus sahe\" (Evangelista, Pilatus) - Ld. Cori \"Sein Blut komme über uns\" - Le. \"Da gab er ihnen Barrabam los\"": "La. \"Sie schrieen aber noch mehr\" (Evangelista) - Lb. Cori \"Lass ihn kreuzigen\" - Lc. \"Da aber Pilatus sahe\" (Evangelista, Pilatus) - Ld. Cori \"Sein Blut komme über uns\" - Le. \"Da gab er ihnen Barrabam los\"",
        "Matthäus-Passion, BWV 244: Teil II, LI. Recitativo (Alto) \"Erbarm es Gott\"": "LI. Recitativo (Alto) \"Erbarm es Gott\"",
        "Matthäus-Passion, BWV 244: Teil II, LII. Aria (Alto) \"Können Tränen meiner Wangen\"": "LII. Aria (Alto) \"Können Tränen meiner Wangen\"",
        "Matthäus-Passion, BWV 244: Teil II, LIIIa. \"Da nahmen die Kriegsknechte\" (Evangelista) - LIIIb. Cori \"Gegrüsset seist du, Jüdenkönig\" - LIIIc. \"Und speieten ihn an\" (Evangelista)": "LIIIa. \"Da nahmen die Kriegsknechte\" (Evangelista) - LIIIb. Cori \"Gegrüsset seist du, Jüdenkönig\" - LIIIc. \"Und speieten ihn an\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil II, LIV. Choral \"O Haupt voll Blut und Wunden\"": "LIV. Choral \"O Haupt voll Blut und Wunden\"",
        "Matthäus-Passion, BWV 244: Teil II, LV. \"Und da sie ihn verspottet hatten\" (Evangelista)": "LV. \"Und da sie ihn verspottet hatten\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil II, LVI. Recitativo (Basso) \"Ja freilich will in uns das Fleisch und Blut\"": "LVI. Recitativo (Basso) \"Ja freilich will in uns das Fleisch und Blut\"",
        "Matthäus-Passion, BWV 244: Teil II, LVII. Aria (Basso) \"Komm, süßes Kreuz, so will ich sagen\"": "LVII. Aria (Basso) \"Komm, süßes Kreuz, so will ich sagen\"",
        "Matthäus-Passion, BWV 244: Teil II, LVIIIa. \"Und da sie an die Stätte kamen\" - LVIIIb. Cori \"Der du den Tempel Gottes zerbrichst\" - LVIIIc. \"Desgleichen auch die Hohenpriester\" - LVIIId. Cori \"Andern hat er geholfen\" - LVIIIe. \"Desgleichen [...]\"": "LVIIIa. \"Und da sie an die Stätte kamen\" - LVIIIb. Cori \"Der du den Tempel Gottes zerbrichst\" - LVIIIc. \"Desgleichen auch die Hohenpriester\" - LVIIId. Cori \"Andern hat er geholfen\" - LVIIIe. \"Desgleichen [...]\"",
        "Matthäus-Passion, BWV 244: Teil II, LIX. Recitativo (Alto) \"Ach Golgotha\"": "LIX. Recitativo (Alto) \"Ach Golgotha\"",
        "Matthäus-Passion, BWV 244: Teil II, LX. Aria (Alto) \"Sehet, Jesus hat die Hand\", Coro \"Wohin?\"": "LX. Aria (Alto) \"Sehet, Jesus hat die Hand\", Coro \"Wohin?\"",
        "Matthäus-Passion, BWV 244: Teil II, LXIa. \"Und von der sechsten Stunde an\" (Evangelista, Jesus) - LXIb. Coro \"Der rufet dem Elias\" - LXIc. \"Und bald lief einer unter ihnen\" (Evangelista) - LXId. Coro \"Halt! Lass sehen\" - LXIe. \"Aber Jesus schriee abermal\"": "LXIa. \"Und von der sechsten Stunde an\" (Evangelista, Jesus) - LXIb. Coro \"Der rufet dem Elias\" - LXIc. \"Und bald lief einer unter ihnen\" (Evangelista) - LXId. Coro \"Halt! Lass sehen\" - LXIe. \"Aber Jesus schriee abermal\"",
        "Matthäus-Passion, BWV 244: Teil II, LXII. Choral \"Wenn ich einmal soll scheiden\"": "LXII. Choral \"Wenn ich einmal soll scheiden\"",
        "Matthäus-Passion, BWV 244: Teil II, LXIIIa. \"Und siehe da, der Vorhang im Tempel zerriss\" (Evangelista) - LXIIIb. Cori \"Wahrlich, dieser ist Gottes Sohn gewesen\" - LXIIIc. \"Und es waren viel Weiber da\" (Evangelista)": "LXIIIa. \"Und siehe da, der Vorhang im Tempel zerriss\" (Evangelista) - LXIIIb. Cori \"Wahrlich, dieser ist Gottes Sohn gewesen\" - LXIIIc. \"Und es waren viel Weiber da\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil II, LXIV. Recitativo (Basso) \"Am Abend, da es kühle war\"": "LXIV. Recitativo (Basso) \"Am Abend, da es kühle war\"",
        "Matthäus-Passion, BWV 244: Teil II, LXV. Aria (Basso) \"Mache dich, mein Herze, rein\"": "LXV. Aria (Basso) \"Mache dich, mein Herze, rein\"",
        "Matthäus-Passion, BWV 244: Teil II, LXVIa. \"Und Joseph nahm den Leib\" (Evangelista) - LXVIb. Cori \"Herr, wir haben gedacht\" - LXVIc. \"Pilatus sprach zu ihnen\" (Evangelista, Pilatus)": "LXVIa. \"Und Joseph nahm den Leib\" (Evangelista) - LXVIb. Cori \"Herr, wir haben gedacht\" - LXVIc. \"Pilatus sprach zu ihnen\" (Evangelista, Pilatus)",
        "Matthäus-Passion, BWV 244: Teil II, LXVII. Recitativo (Soprano, Alto, Tenore, Basso) \"Nun ist der Herr zur Ruh gebracht\" - Coro \"Mein Jesu, gute Nacht\"": "LXVII. Recitativo (Soprano, Alto, Tenore, Basso) \"Nun ist der Herr zur Ruh gebracht\" - Coro \"Mein Jesu, gute Nacht\"",
        "Matthäus-Passion, BWV 244: Teil II, LXVIII. Coro \"Wir setzen uns mit Tränen nieder\"": "LXVIII. Coro \"Wir setzen uns mit Tränen nieder\"",
        # Matthäus-Passion, BWV 244: Teil I, IVa. "Da versammelten sich die Hohenpriester" (Evangelista) - IVb. Cori "Ja nicht auf das Fest" - IVc. "Da nun Jesus war zu Bethanien" (Evangelista) - IVd. Coro "Wozu dienet dieser Unrat" - IVe. "Da das Jesus merkete"
        "Matthäus-Passion, BWV 244: Teil I, IVa. \"Da versammelten sich die Hohenpriester\" (Evangelista)": "IVa. \"Da versammelten sich die Hohenpriester\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil I, IVb. Cori \"Ja nicht auf das Fest\"": "IVb. Cori \"Ja nicht auf das Fest\"",
        "Matthäus-Passion, BWV 244: Teil I, IVc. \"Da nun Jesus war zu Bethanien\" (Evangelista)": "IVc. \"Da nun Jesus war zu Bethanien\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil I, IVd. Coro \"Wozu dienet dieser Unrat\"": "IVd. Coro \"Wozu dienet dieser Unrat\"",
        "Matthäus-Passion, BWV 244: Teil I, IVe. \"Da das Jesus merkete\" (Evangelista, Jesus)": "IVe. \"Da das Jesus merkete\" (Evangelista, Jesus)",
        # Matthäus-Passion, BWV 244: Teil I, IXa. "Aber am ersten Tage der süssen Brot" - IXb. Coro "Wo willst du, dass wir dir bereiten" - IXc. "Er sprach: Gehet hin in die Stadt" - IXd. "Und sie wurden sehr betrübt" - IXe. Coro "Herr, bin ichs"
        "Matthäus-Passion, BWV 244: Teil I, IXa. \"Aber am ersten Tage der süssen Brot\" (Evangelista)": "IXa. \"Aber am ersten Tage der süssen Brot\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil I, IXb. Coro \"Wo willst du, dass wir dir bereiten\"": "IXb. Coro \"Wo willst du, dass wir dir bereiten\"",
        "Matthäus-Passion, BWV 244: Teil I, IXc. \"Er sprach: Gehet hin in die Stadt\" (Evangelista, Jesus)": "IXc. \"Er sprach: Gehet hin in die Stadt\" (Evangelista, Jesus)",
        "Matthäus-Passion, BWV 244: Teil I, IXd. \"Und sie wurden sehr betrübt\" (Evangelista)": "IXd. \"Und sie wurden sehr betrübt\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil I, IXe. Coro \"Herr, bin ichs\"": "IXe. Coro \"Herr, bin ichs\"",
        # Matthäus-Passion, BWV 244: Teil I, XXVII. Arie (Sopran, Alt) und Chor "So ist mein Jesus nun gefangen" - XXVIIb. Cori "Sind Blitze, sind Donner in Wolken verschwunden?"
        "Matthäus-Passion, BWV 244: Teil I, XXVIIa. Arie (Sopran, Alt) und Chor \"So ist mein Jesus nun gefangen\"": "XXVIIa. Arie (Sopran, Alt) und Chor \"So ist mein Jesus nun gefangen\"",
        "Matthäus-Passion, BWV 244: Teil I, XXVIIb. \"Sind Blitze, sind Donner in Wolken verschwunden\" (Chori)": "XXVIIb. \"Sind Blitze, sind Donner in Wolken verschwunden\" (Chori)",
        # Matthäus-Passion, BWV 244: Teil II, XXXVIa. "Und der Hohepriester antwortete" (Evangelista, Pontifex, Jesus) - XXXVIb. Cori "Er ist des Todes schuldig" - XXXVIc. "Da speieten sie aus" (Evangelista) - XXXVId. Cori "Weissage uns, Christe"
        "Matthäus-Passion, BWV 244: Teil II, XXXVIa. \"Und der Hohepriester antwortete\" (Evangelista, Pontifex, Jesus)": "XXXVIa. \"Und der Hohepriester antwortete\" (Evangelista, Pontifex, Jesus)",
        "Matthäus-Passion, BWV 244: Teil II, XXXVIb. \"Er ist des Todes schuldig\" (Chori)": "XXXVIb. \"Er ist des Todes schuldig\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, XXXVIc. \"Da speieten sie aus\" (Evangelista)": "XXXVIc. \"Da speieten sie aus\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil II, XXXVId. \"Weissage uns, Christe\" (Chori)": "XXXVId. \"Weissage uns, Christe\" (Chori)",
        # Matthäus-Passion, BWV 244: Teil II, XXXVIIIa. "Petrus aber saß draussen im Palast" (Evangelista, Ancilla I/II, Petrus) - XXXVIIIb. Coro "Wahrlich, du bist auch einer von denen" - XXXVIIIc. "Da hub er an, sich zu verfluchen" (Evangelista, Petrus)
        "Matthäus-Passion, BWV 244: Teil II, XXXVIIIa. \"Petrus aber saß draußen im Palast\" (Evangelista, Ancilla I & II, Petrus)": "XXXVIIIa. \"Petrus aber saß draußen im Palast\" (Evangelista, Ancilla I & II, Petrus)",
        "Matthäus-Passion, BWV 244: Teil II, XXXVIIIb. \"Wahrlich, du bist auch einer von denen\" (Chorus)": "XXXVIIIb. \"Wahrlich, du bist auch einer von denen\" (Chorus)",
        "Matthäus-Passion, BWV 244: Teil II, XXXVIIIc. \"Da hub er an, sich zu verfluchen\" (Evangelista, Petrus)": "XXXVIIIc. \"Da hub er an, sich zu verfluchen\" (Evangelista, Petrus)",
        # Matthäus-Passion, BWV 244: Teil II, XLIa. "Des Morgens aber hielten alle Hohepriester" (Evangelista, Judas) - XLIb. Cori "Was gehet uns das an?" - XLIc. "Und er warf die Silberlinge in den Tempel" (Evangelista, Pontifex I/II)
        "Matthäus-Passion, BWV 244: Teil II, XLIa. \"Des Morgens aber hielten alle Hohepriester\" (Evangelista, Judas)": "XLIa. \"Des Morgens aber hielten alle Hohepriester\" (Evangelista, Judas)",
        "Matthäus-Passion, BWV 244: Teil II, XLIb. \"Was gehet uns das an\" (Chori)": "XLIb. \"Was gehet uns das an\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, XLIc. \"Und er warf die Silberlinge in den Tempel\" (Evangelista, Pontifex I & II)": "XLIc. \"Und er warf die Silberlinge in den Tempel\" (Evangelista, Pontifex I & II)",
        # Matthäus-Passion, BWV 244: Teil II, XLVa. "Auf das Fest aber hatte der Landpfleger Gewohnheit" (Evangelista, Pilatus, Uxor Pilati, Cori) - XLVb. Cori "Lass ihn kreuzigen"
        "Matthäus-Passion, BWV 244: Teil II, XLVa. \"Auf das Fest aber hatte der Landpfleger Gewohnheit\" (Evangelista, Pilatus, Uxor Pilati, Chori)": "XLVa. \"Auf das Fest aber hatte der Landpfleger Gewohnheit\" (Evangelista, Pilatus, Uxor Pilati, Chori)",
        "Matthäus-Passion, BWV 244: Teil II, XLVb. \"Laß ihn kreuzigen\" (Chori)": "XLVb. \"Laß ihn kreuzigen\" (Chori)",
        # Matthäus-Passion, BWV 244: Teil II, La. "Sie schrieen aber noch mehr" (Evangelista) - Lb. Cori "Lass ihn kreuzigen" - Lc. "Da aber Pilatus sahe" (Evangelista, Pilatus) - Ld. Cori "Sein Blut komme über uns" - Le. "Da gab er ihnen Barrabam los"
        "Matthäus-Passion, BWV 244: Teil II, La. \"Sie schrieen aber noch mehr\" (Evangelista)": "La. \"Sie schrieen aber noch mehr\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil II, Lb. \"Laß ihn kreuzigen\" (Chori)": "Lb. \"Laß ihn kreuzigen\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, Lc. \"Da aber Pilatus sahe\" (Evangelista, Pilatus)": "Lc. \"Da aber Pilatus sahe\" (Evangelista, Pilatus)",
        "Matthäus-Passion, BWV 244: Teil II, Ld. \"Sein Blut komme über uns\" (Chori)": "Ld. \"Sein Blut komme über uns\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, Le. \"Da gab er ihnen Barrabam los\" (Evangelista)": "Le. \"Da gab er ihnen Barrabam los\" (Evangelista)",
        # Matthäus-Passion, BWV 244: Teil II, LIIIa. "Da nahmen die Kriegsknechte" (Evangelista) - LIIIb. Cori "Gegrüsset seist du, Jüdenkönig" - LIIIc. "Und speieten ihn an" (Evangelista)
        "Matthäus-Passion, BWV 244: Teil II, LIIIa. \"Da nahmen die Kriegsknechte\" (Evangelista)": "LIIIa. \"Da nahmen die Kriegsknechte\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil II, LIIIb. \"Gegrüßet seist du, Jüdenkönig\" (Chori)": "LIIIb. \"Gegrüßet seist du, Jüdenkönig\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, LIIIc. \"Und speieten ihn an\" (Evangelista)": "LIIIc. \"Und speieten ihn an\" (Evangelista)",
        # Matthäus-Passion, BWV 244: Teil II, LVIIIa. "Und da sie an die Stätte kamen" - LVIIIb. Cori "Der du den Tempel Gottes zerbrichst" - LVIIIc. "Desgleichen auch die Hohenpriester" - LVIIId. Cori "Andern hat er geholfen" - LVIIIe. "Desgleichen [...]"
        "Matthäus-Passion, BWV 244: Teil II, LVIIIa. \"Und da sie an die Stätte kamen\" (Evangelista)": "LVIIIa. \"Und da sie an die Stätte kamen\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil II, LVIIIb. \"Der du den Tempel Gottes zerbrichst\" (Chori)": "LVIIIb. \"Der du den Tempel Gottes zerbrichst\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, LVIIIc. \"Desgleichen auch die Hohenpriester\" (Evangelista)": "LVIIIc. \"Desgleichen auch die Hohenpriester\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil II, LVIIId. \"Andern hat er geholfen\" (Chori)": "LVIIId. \"Andern hat er geholfen\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, LVIIIe. \"Desgleichen schmäheten ihn auch die Mörder\" (Evangelista)": "LVIIIe. \"Desgleichen schmäheten ihn auch die Mörder\" (Evangelista)",
        # Matthäus-Passion, BWV 244: Teil II, LXIa. "Und von der sechsten Stunde an" (Evangelista, Jesus) - LXIb. Coro "Der rufet dem Elias" - LXIc. "Und bald lief einer unter ihnen" (Evangelista) - LXId. Coro "Halt! Lass sehen" - LXIe. "Aber Jesus schriee abermal"
        "Matthäus-Passion, BWV 244: Teil II, LXIa. \"Und von der sechsten Stunde an\" (Evangelista, Jesus)": "LXIa. \"Und von der sechsten Stunde an\" (Evangelista, Jesus)",
        "Matthäus-Passion, BWV 244: Teil II, LXIb. \"Der rufet dem Elias\" (Chorus)": "LXIb. \"Der rufet dem Elias\" (Chorus)",
        "Matthäus-Passion, BWV 244: Teil II, LXIc. \"Und bald lief einer unter ihnen\" (Evangelista)": "LXIc. \"Und bald lief einer unter ihnen\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil II, LXId. \"Halt! Laß sehen\" (Chorus)": "LXId. \"Halt! Laß sehen\" (Chorus)",
        "Matthäus-Passion, BWV 244: Teil II, LXIe. \"Aber Jesus schriee abermal\" (Evangelista)": "LXIe. \"Aber Jesus schriee abermal\" (Evangelista)",
        # Matthäus-Passion, BWV 244: Teil II, LXIIIa. "Und siehe da, der Vorhang im Tempel zerriss" (Evangelista) - LXIIIb. Cori "Wahrlich, dieser ist Gottes Sohn gewesen" - LXIIIc. "Und es waren viel Weiber da" (Evangelista)
        "Matthäus-Passion, BWV 244: Teil II, LXIIIa. \"Und siehe da, der Vorhang im Tempel zerriß\" (Evangelista)": "LXIIIa. \"Und siehe da, der Vorhang im Tempel zerriß\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil II, LXIIIb. \"Wahrlich, dieser ist Gottes Sohn gewesen\" (Chori in unisono)": "LXIIIb. \"Wahrlich, dieser ist Gottes Sohn gewesen\" (Chori in unisono)",
        "Matthäus-Passion, BWV 244: Teil II, LXIIIc. \"Und es waren viel Weiber da\" (Evangelista)": "LXIIIc. \"Und es waren viel Weiber da\" (Evangelista)",
        # Matthäus-Passion, BWV 244: Teil II, LXVIa. "Und Joseph nahm den Leib" (Evangelista) - LXVIb. Cori "Herr, wir haben gedacht" - LXVIc. "Pilatus sprach zu ihnen" (Evangelista, Pilatus)
        "Matthäus-Passion, BWV 244: Teil II, LXVIa. \"Und Joseph nahm den Leib\" (Evangelista)": "LXVIa. \"Und Joseph nahm den Leib\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil II, LXVIb. \"Herr, wir haben gedacht\" (Chori)": "LXVIb. \"Herr, wir haben gedacht\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, LXVIc. \"Pilatus sprach zu ihnen\" (Evangelista, Pilatus)": "LXVIc. \"Pilatus sprach zu ihnen\" (Evangelista, Pilatus)",
    },
    # The Well-Tempered Clavier
    "bd511c33-29d3-332d-b2b7-7753d3cf42af": {
        # The Well-Tempered Clavier
        "The Well-Tempered Clavier, Book I": "Book I",
        "The Well-Tempered Clavier, Book II": "Book II",
        # The Well-Tempered Clavier, Book I
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 1 in C major, BWV 846": "Prelude and Fugue no. 1 in C major, BWV 846",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 2 in C minor, BWV 847.2/847": "Prelude and Fugue no. 2 in C minor, BWV 847.2/847",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 3 in C-sharp major, BWV 848.2/848": "Prelude and Fugue no. 3 in C-sharp major, BWV 848.2/848",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 4 in C-sharp minor, BWV 849": "Prelude and Fugue no. 4 in C-sharp minor, BWV 849",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 5 in D major, BWV 850.2/850": "Prelude and Fugue no. 5 in D major, BWV 850.2/850",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 6 in D minor, BWV 851": "Prelude and Fugue no. 6 in D minor, BWV 851",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 7 in E-flat major, BWV 852": "Prelude and Fugue no. 7 in E-flat major, BWV 852",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 8 in E-flat minor, BWV 853": "Prelude and Fugue no. 8 in E-flat minor, BWV 853",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 9 in E major, BWV 854.2/854": "Prelude and Fugue no. 9 in E major, BWV 854.2/854",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 10 in E minor, BWV 855.2/855": "Prelude and Fugue no. 10 in E minor, BWV 855.2/855",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 11 in F major, BWV 856.2/856": "Prelude and Fugue no. 11 in F major, BWV 856.2/856",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 12 in F minor, BWV 857": "Prelude and Fugue no. 12 in F minor, BWV 857",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 13 in F-sharp major, BWV 858": "Prelude and Fugue no. 13 in F-sharp major, BWV 858",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 14 in F-sharp minor, BWV 859": "Prelude and Fugue no. 14 in F-sharp minor, BWV 859",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 15 in G major, BWV 860": "Prelude and Fugue no. 15 in G major, BWV 860",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 16 in G minor, BWV 861": "Prelude and Fugue no. 16 in G minor, BWV 861",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 17 in A-flat major, BWV 862": "Prelude and Fugue no. 17 in A-flat major, BWV 862",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 18 in G-sharp minor, BWV 863": "Prelude and Fugue no. 18 in G-sharp minor, BWV 863",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 19 in A major, BWV 864": "Prelude and Fugue no. 19 in A major, BWV 864",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 20 in A minor, BWV 865": "Prelude and Fugue no. 20 in A minor, BWV 865",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 21 in B-flat major, BWV 866": "Prelude and Fugue no. 21 in B-flat major, BWV 866",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 22 in B-flat minor, BWV 867": "Prelude and Fugue no. 22 in B-flat minor, BWV 867",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 23 in B major, BWV 868": "Prelude and Fugue no. 23 in B major, BWV 868",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 24 in B minor, BWV 869": "Prelude and Fugue no. 24 in B minor, BWV 869",
        # The Well-Tempered Clavier, Book II
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 1 in C major, BWV 870": "Prelude and Fugue no. 1 in C major, BWV 870",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 2 in C minor, BWV 871": "Prelude and Fugue no. 2 in C minor, BWV 871",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 3 in C-sharp major, BWV 872": "Prelude and Fugue no. 3 in C-sharp major, BWV 872",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 4 in C-sharp minor, BWV 873": "Prelude and Fugue no. 4 in C-sharp minor, BWV 873",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 5 in D major, BWV 874": "Prelude and Fugue no. 5 in D major, BWV 874",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 6 in D minor, BWV 875": "Prelude and Fugue no. 6 in D minor, BWV 875",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 7 in E-flat major, BWV 876": "Prelude and Fugue no. 7 in E-flat major, BWV 876",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 8 in D-sharp minor, BWV 877": "Prelude and Fugue no. 8 in D-sharp minor, BWV 877",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 9 in E major, BWV 878": "Prelude and Fugue no. 9 in E major, BWV 878",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 10 in E minor, BWV 879": "Prelude and Fugue no. 10 in E minor, BWV 879",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 11 in F major, BWV 880": "Prelude and Fugue no. 11 in F major, BWV 880",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 12 in F minor, BWV 881": "Prelude and Fugue no. 12 in F minor, BWV 881",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 13 in F-sharp major, BWV 882": "Prelude and Fugue no. 13 in F-sharp major, BWV 882",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 14 in F-sharp minor, BWV 883": "Prelude and Fugue no. 14 in F-sharp minor, BWV 883",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 15 in G major, BWV 884": "Prelude and Fugue no. 15 in G major, BWV 884",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 16 in G minor, BWV 885": "Prelude and Fugue no. 16 in G minor, BWV 885",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 17 in A-flat major, BWV 886": "Prelude and Fugue no. 17 in A-flat major, BWV 886",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 18 in G-sharp minor, BWV 887": "Prelude and Fugue no. 18 in G-sharp minor, BWV 887",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 19 in A major, BWV 888": "Prelude and Fugue no. 19 in A major, BWV 888",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 20 in A minor, BWV 889": "Prelude and Fugue no. 20 in A minor, BWV 889",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 21 in B-flat major, BWV 890": "Prelude and Fugue no. 21 in B-flat major, BWV 890",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 22 in B-flat minor, BWV 891": "Prelude and Fugue no. 22 in B-flat minor, BWV 891",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 23 in B major, BWV 892": "Prelude and Fugue no. 23 in B major, BWV 892",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 24 in B minor, BWV 893": "Prelude and Fugue no. 24 in B minor, BWV 893",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 1 in C major, BWV 846
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 1 in C major, BWV 846: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 1 in C major, BWV 846: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 2 in C minor, BWV 847.2/847
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 2 in C minor, BWV 847: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 2 in C minor, BWV 847: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 3 in C-sharp major, BWV 848.2/848
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 3 in C-sharp major, BWV 848.2/848: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 3 in C-sharp major, BWV 848.2/848: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 4 in C-sharp minor, BWV 849
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 4 in C-sharp minor, BWV 849: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 4 in C-sharp minor, BWV 849: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 5 in D major, BWV 850.2/850
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 5 in D major, BWV 850.2/850: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 5 in D major, BWV 850.2/850: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 6 in D minor, BWV 851
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 6 in D minor, BWV 851: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 6 in D minor, BWV 851: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 7 in E-flat major, BWV 852
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 7 in E-flat major, BWV 852: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 7 in E-flat major, BWV 852: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 8 in E-flat minor, BWV 853
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 8 in E-flat minor, BWV 853: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 8 in E-flat minor, BWV 853: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 9 in E major, BWV 854.2/854
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 9 in E major, BWV 854.2/854: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 9 in E major, BWV 854.2/854: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 10 in E minor, BWV 855.2/855
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 10 in E minor, BWV 855.2/855: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 10 in E minor, BWV 855.2/855: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 11 in F major, BWV 856.2/856
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 11 in F major, BWV 856.2/856: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 11 in F major, BWV 856.2/856: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 12 in F minor, BWV 857
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 12 in F minor, BWV 857: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 12 in F minor, BWV 857: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 13 in F-sharp major, BWV 858
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 13 in F-sharp major, BWV 858: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 13 in F-sharp major, BWV 858: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 14 in F-sharp minor, BWV 859
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 14 in F-sharp minor, BWV 859: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 14 in F-sharp minor, BWV 859: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 15 in G major, BWV 860
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 15 in G major, BWV 860: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 15 in G major, BWV 860: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 16 in G minor, BWV 861
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 16 in G minor, BWV 861: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 16 in G minor, BWV 861: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 17 in A-flat major, BWV 862
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 17 in A-flat major, BWV 862: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 17 in A-flat major, BWV 862: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 18 in G-sharp minor, BWV 863
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 18 in G-sharp minor, BWV 863: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 18 in G-sharp minor, BWV 863: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 19 in A major, BWV 864
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 19 in A major, BWV 864: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 19 in A major, BWV 864: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 20 in A minor, BWV 865
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 20 in A minor, BWV 865: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 20 in A minor, BWV 865: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 21 in B-flat major, BWV 866
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 21 in B-flat major, BWV 866: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 21 in B-flat major, BWV 866: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 22 in B-flat minor, BWV 867
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 22 in B-flat minor, BWV 867: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 22 in B-flat minor, BWV 867: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 23 in B major, BWV 868
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 23 in B major, BWV 868: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 23 in B major, BWV 868: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book I: Prelude and Fugue no. 24 in B minor, BWV 869
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 24 in B minor, BWV 869: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book I: Prelude and Fugue no. 24 in B minor, BWV 869: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 1 in C major, BWV 870
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 1 in C major, BWV 870: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 1 in C major, BWV 870: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 2 in C minor, BWV 871
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 2 in C minor, BWV 871: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 2 in C minor, BWV 871: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 3 in C-sharp major, BWV 872
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 3 in C-sharp major, BWV 872: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 3 in C-sharp major, BWV 872: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 4 in C-sharp minor, BWV 873
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 4 in C-sharp minor, BWV 873: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 4 in C-sharp minor, BWV 873: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 5 in D major, BWV 874
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 5 in D major, BWV 874: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 5 in D major, BWV 874: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 6 in D minor, BWV 875
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 6 in D minor, BWV 875: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 6 in D minor, BWV 875: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 7 in E-flat major, BWV 876
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 7 in E-flat major, BWV 876: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 7 in E-flat major, BWV 876: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 8 in D-sharp minor, BWV 877
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 8 in D-sharp minor, BWV 877: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 8 in D-sharp minor, BWV 877: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 9 in E major, BWV 878
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 9 in E major, BWV 878: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 9 in E major, BWV 878: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 10 in E minor, BWV 879
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 10 in E minor, BWV 879: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 10 in E minor, BWV 879: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 11 in F major, BWV 880
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 11 in F major, BWV 880: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 11 in F major, BWV 880: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 12 in F minor, BWV 881
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 12 in F minor, BWV 881: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 12 in F minor, BWV 881: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 13 in F-sharp major, BWV 882
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 13 in F-sharp major, BWV 882: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 13 in F-sharp major, BWV 882: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 14 in F-sharp minor, BWV 883
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 14 in F-sharp minor, BWV 883: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 14 in F-sharp minor, BWV 883: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 15 in G major, BWV 884
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 15 in G major, BWV 884: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 15 in G major, BWV 884: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 16 in G minor, BWV 885
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 16 in G minor, BWV 885: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 16 in G minor, BWV 885: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 17 in A-flat major, BWV 886
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 17 in A-flat major, BWV 886: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 17 in A-flat major, BWV 886: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 18 in G-sharp minor, BWV 887
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 18 in G-sharp minor, BWV 887: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 18 in G-sharp minor, BWV 887: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 19 in A major, BWV 888
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 19 in A major, BWV 888: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 19 in A major, BWV 888: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 20 in A minor, BWV 889
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 20 in A minor, BWV 889: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 20 in A minor, BWV 889: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 21 in B-flat major, BWV 890
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 21 in B-flat major, BWV 890: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 21 in B-flat major, BWV 890: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 22 in B-flat minor, BWV 891
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 22 in B-flat minor, BWV 891: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 22 in B-flat minor, BWV 891: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 23 in B major, BWV 892
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 23 in B major, BWV 892: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 23 in B major, BWV 892: Fugue": "Fugue",
        # The Well-Tempered Clavier, Book II: Prelude and Fugue no. 24 in B minor, BWV 893
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 24 in B minor, BWV 893: Prelude": "Prelude",
        "The Well-Tempered Clavier, Book II: Prelude and Fugue no. 24 in B minor, BWV 893: Fugue": "Fugue",
    },
    # Goldberg-Variationen, BWV 988
    "1d51e560-2a59-4e97-8943-13052b6adc03": {
        # Goldberg-Variationen, BWV 988
        "Goldberg-Variationen, BWV 988: Aria": "Aria",
        "Goldberg-Variationen, BWV 988: Variatio 1. a 1 Clav.": "Variatio 1. a 1 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 2. a 1 Clav.": "Variatio 2. a 1 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 3. Canone all Unisuono. a 1 Clav.": "Variatio 3. Canone all Unisuono. a 1 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 4. a 1 Clav.": "Variatio 4. a 1 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 5. a 1 ô vero 2 Clav.": "Variatio 5. a 1 ô vero 2 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 6. Canone alla Seconda. a 1 Clav.": "Variatio 6. Canone alla Seconda. a 1 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 7. a 1 ô vero 2 Clav. al tempo di Giga": "Variatio 7. a 1 ô vero 2 Clav. al tempo di Giga",
        "Goldberg-Variationen, BWV 988: Variatio 8. a 2 Clav.": "Variatio 8. a 2 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 9. Canone alla Terza. a 1 Clav.": "Variatio 9. Canone alla Terza. a 1 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 10. Fughetta. a 1 Clav.": "Variatio 10. Fughetta. a 1 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 11. a 2 Clav.": "Variatio 11. a 2 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 12. Canone alla Quarta": "Variatio 12. Canone alla Quarta",
        "Goldberg-Variationen, BWV 988: Variatio 13. a 2 Clav.": "Variatio 13. a 2 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 14. a 2 Clav.": "Variatio 14. a 2 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 15. Canone alla Quinta. a 1 Clav. andante": "Variatio 15. Canone alla Quinta. a 1 Clav. andante",
        "Goldberg-Variationen, BWV 988: Variatio 16. Ouverture. a 1 Clav.": "Variatio 16. Ouverture. a 1 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 17. a 2 Clav.": "Variatio 17. a 2 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 18. Canone alla Sexta. a 1 Clav.": "Variatio 18. Canone alla Sexta. a 1 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 19. a 1 Clav.": "Variatio 19. a 1 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 20. a 2 Clav.": "Variatio 20. a 2 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 21. Canone alla Settima": "Variatio 21. Canone alla Settima",
        "Goldberg-Variationen, BWV 988: Variatio 22. a 1 Clav. alla breve": "Variatio 22. a 1 Clav. alla breve",
        "Goldberg-Variationen, BWV 988: Variatio 23. a 2 Clav.": "Variatio 23. a 2 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 24. Canone all’Ottava. a 1 Clav.": "Variatio 24. Canone all’Ottava. a 1 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 25. a 2 Clav. adagio": "Variatio 25. a 2 Clav. adagio",
        "Goldberg-Variationen, BWV 988: Variatio 26. a 2 Clav.": "Variatio 26. a 2 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 27. Canone alla Nona. a 2 Clav.": "Variatio 27. Canone alla Nona. a 2 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 28. a 2 Clav.": "Variatio 28. a 2 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 29. a 1 ô vero 2 Clav.": "Variatio 29. a 1 ô vero 2 Clav.",
        "Goldberg-Variationen, BWV 988: Variatio 30. a 1 Clav. Quodlibet": "Variatio 30. a 1 Clav. Quodlibet",
        "Goldberg-Variationen, BWV 988: Aria da capo": "Aria da capo",
    },
    # Années de pèlerinage
    "29954628-3a98-41f9-87a1-14dc00bcfbe6": {
        # Années de pèlerinage
        "Années de pèlerinage : Première année : Suisse, S. 160": "Première année : Suisse, S. 160",
        "Années de pèlerinage : Deuxième année : Italie, S. 161": "Deuxième année : Italie, S. 161",
        "Années de pèlerinage : Deuxième année : Venezia e Napoli, supplément, S. 162": "Deuxième année : Venezia e Napoli, supplément, S. 162",
        "Années de pèlerinage : Troisième année, S. 163": "Troisième année, S. 163",
        # Années de pèlerinage : Première année : Suisse, S. 160
        "Chapelle de Guillaume Tell, S. 160 no. 1": "Chapelle de Guillaume Tell, S. 160 no. 1",
        "Au lac de Wallenstadt, S. 160 no. 2": "Au lac de Wallenstadt, S. 160 no. 2",
        "Pastorale, S. 160 no. 3": "Pastorale, S. 160 no. 3",
        "Au bord d'une source, S. 160 no. 4": "Au bord d'une source, S. 160 no. 4",
        "Orage, S. 160 no. 5": "Orage, S. 160 no. 5",
        "Vallée d’Obermann, S. 160 no. 6": "Vallée d’Obermann, S. 160 no. 6",
        "Eglogue, S. 160 no. 7": "Eglogue, S. 160 no. 7",
        "Le Mal du pays, S. 160 no. 8": "Le Mal du pays, S. 160 no. 8",
        "Les Cloches de Genève : Nocturne, S. 160 no. 9": "Les Cloches de Genève : Nocturne, S. 160 no. 9",
        # Années de pèlerinage : Deuxième année : Italie, S. 161
        "Années de pèlerinage, Deuxième année; Italie, S. 161: Sposalizio, S. 161 no. 1": "Sposalizio, S. 161 no. 1",
        "Années de pèlerinage, Deuxième année; Italie, S. 161: Il penseroso, S. 161 no. 2": "Il penseroso, S. 161 no. 2",
        "Années de pèlerinage, Deuxième année; Italie, S. 161: Canzonetta del Salvator Rosa, S. 161 no. 3": "Canzonetta del Salvator Rosa, S. 161 no. 3",
        "Années de pèlerinage, Deuxième année; Italie, S. 161: Sonetto 47 del Petrarca, S. 161 no. 4": "Sonetto 47 del Petrarca, S. 161 no. 4",
        "Années de pèlerinage, Deuxième année; Italie, S. 161: Sonetto 104 del Petrarca, S. 161 no. 5": "Sonetto 104 del Petrarca, S. 161 no. 5",
        "Années de pèlerinage, Deuxième année; Italie, S. 161: Sonetto 123 del Petrarca, S. 161 no. 6": "Sonetto 123 del Petrarca, S. 161 no. 6",
        "Années de pèlerinage, Deuxième année; Italie, S. 161: Après une lecture de Dante: Fantasia quasi sonata, S. 161 no. 7": "Après une lecture de Dante: Fantasia quasi sonata, S. 161 no. 7",
        # Années de pèlerinage : Deuxième année : Venezia e Napoli, supplément, S. 162
        "Venezia e Napoli, S. 162: no. 1. Gondoliera": "no. 1. Gondoliera",
        "Venezia e Napoli, S. 162: no. 2. Canzone": "no. 2. Canzone",
        "Venezia e Napoli, S. 162: no. 3. Tarantella": "no. 3. Tarantella",
        # Années de pèlerinage : Troisième année, S. 163
        "Angélus ! Prière aux anges gardiens, S. 163 no. 1": "Angélus ! Prière aux anges gardiens, S. 163 no. 1",
        "Aux cyprès de la Villa d’Este I : Thrénodie, S. 163 no. 2": "Aux cyprès de la Villa d’Este I : Thrénodie, S. 163 no. 2",
        "Aux cyprès de la Villa d’Este II : Thrénodie, S. 163 no. 3": "Aux cyprès de la Villa d’Este II : Thrénodie, S. 163 no. 3",
        "Les Jeux d’eaux à la Villa d’Este, S. 163 no. 4": "Les Jeux d’eaux à la Villa d’Este, S. 163 no. 4",
        "Sunt lacrymae rerum / En mode hongrois, S. 163 no. 5": "Sunt lacrymae rerum / En mode hongrois, S. 163 no. 5",
        "Marche funèbre, S. 163 no. 6": "Marche funèbre, S. 163 no. 6",
        "Sursum corda, S. 163 no. 7": "Sursum corda, S. 163 no. 7",
    },
    # Le Sacre du printemps
    "54dacada-b00c-34b6-bbbb-e89855c7219f": {
        # Le Sacre du printemps
        "Le Sacre du printemps: I. L’Adoration de la terre": "L’Adoration de la terre",
        "Le Sacre du printemps: II. Le Sacrifice": "Le Sacrifice",
        # Le Sacre du printemps: I. L’Adoration de la terre
        "Le Sacre du printemps: I. L’Adoration de la terre: I. Introduction": "Introduction",
        "Le Sacre du printemps: I. L’Adoration de la terre: II. Les Augures printaniers – Danses des adolescentes": "Les Augures printaniers – Danses des adolescentes",
        "Le Sacre du printemps: I. L’Adoration de la terre: III. Jeu du rapt": "Jeu du rapt",
        "Le Sacre du printemps: I. L’Adoration de la terre: IV. Rondes printanières": "Rondes printanières",
        "Le Sacre du printemps: I. L’Adoration de la terre: V. Jeux des cités rivales": "Jeux des cités rivales",
        "Le Sacre du printemps: I. L’Adoration de la terre: VI. Cortège du Sage": "Cortège du Sage",
        "Le Sacre du printemps: I. L’Adoration de la terre: VII. Le Sage": "Le Sage",
        "Le Sacre du printemps: I. L’Adoration de la terre: VIII. Danse de la terre": "Danse de la terre",
        # Le Sacre du printemps: II. Le Sacrifice
        "Le Sacre du printemps: II. Le Sacrifice: I. Introduction": "Introduction",
        "Le Sacre du printemps: II. Le Sacrifice: II. Cercles mystérieux des adolescentes": "Cercles mystérieux des adolescentes",
        "Le Sacre du printemps: II. Le Sacrifice: III. Glorification de l’élue": "Glorification de l’élue",
        "Le Sacre du printemps: II. Le Sacrifice: IV. Evocation des ancêtres": "Evocation des ancêtres",
        "Le Sacre du printemps: II. Le Sacrifice: V. Action rituelle des ancêtres": "Action rituelle des ancêtres",
        "Le Sacre du printemps: II. Le Sacrifice: VI. Danse sacrale (L’Élue)": "Danse sacrale (L’Élue)",
    },
    # Symphony no. 4 in B-flat major, op. 60
    "273fea50-59bf-4711-81c8-035502b40c24": {
        # Symphony no. 4 in B-flat major, op. 60
        "Symphony no. 4 in B-flat major, op. 60: I. Adagio – Allegro vivace": "Adagio – Allegro vivace",
        "Symphony no. 4 in B-flat major, op. 60: II. Adagio": "Adagio",
        "Symphony no. 4 in B-flat major, op. 60: III. Allegro vivace": "Allegro vivace",
        "Symphony no. 4 in B-flat major, op. 60: IV. Allegro ma non troppo": "Allegro ma non troppo",
    },
    # Ouvertüre nach französischer Art h-Moll, BWV 831
    "13c7fae5-83ee-4a34-be2f-efbf7a0e6639": {
        # Ouvertüre nach französischer Art h-Moll, BWV 831
        "Ouvertüre nach französischer Art h-Moll, BWV 831: I. Ouverture": "Ouverture",
        "Ouvertüre nach französischer Art h-Moll, BWV 831: II. Courante": "Courante",
        "Ouvertüre nach französischer Art h-Moll, BWV 831: III. Gavotte I": "Gavotte I",
        "Ouvertüre nach französischer Art h-Moll, BWV 831: IV. Gavotte II": "Gavotte II",
        "Ouvertüre nach französischer Art h-Moll, BWV 831: V. Passepied I": "Passepied I",
        "Ouvertüre nach französischer Art h-Moll, BWV 831: VI. Passepied II": "Passepied II",
        "Ouvertüre nach französischer Art h-Moll, BWV 831: VII. Sarabande": "Sarabande",
        "Ouvertüre nach französischer Art h-Moll, BWV 831: VIII. Bourree I": "Bourree I",
        "Ouvertüre nach französischer Art h-Moll, BWV 831: IX. Bourree II": "Bourree II",
        "Ouvertüre nach französischer Art h-Moll, BWV 831: X. Gigue": "Gigue",
        "Ouvertüre nach französischer Art h-Moll, BWV 831: XI. Echo": "Echo",
    },
    # 10 Choral Preludes, BV B 27
    "049c7f6c-f16f-4f4f-ba8a-e626aebb6971": {
        # 10 Choral Preludes, BV B 27
        "Komm, Gott Schöpfer, heiliger Geist, BWV 667, BV B 27/1": "Komm, Gott Schöpfer, heiliger Geist, BWV 667, BV B 27/1",
        "Wachet auf, ruft uns die Stimme, BWV 645, BV B 27/2": "Wachet auf, ruft uns die Stimme, BWV 645, BV B 27/2",
        "Nun komm' der Heiden Heiland, BWV 659, BV B 27/3": "Nun komm' der Heiden Heiland, BWV 659, BV B 27/3",
        "Nun freut euch lieben Christen, BWV 734, BV B 27/4": "Nun freut euch lieben Christen, BWV 734, BV B 27/4",
        "Ich ruf' zu dir, Herr Jesu Christ, BWV 639, BV B 27/5": "Ich ruf' zu dir, Herr Jesu Christ, BWV 639, BV B 27/5",
        "Herr Gott, nun schleuss den Himmel auf, BWV 617, BV B 27/6": "Herr Gott, nun schleuss den Himmel auf, BWV 617, BV B 27/6",
        "Durch Adams Fall ist ganz verdebt, BWV 637, BV B 27/7 (7a)": "Durch Adams Fall ist ganz verdebt, BWV 637, BV B 27/7 (7a)",
        "Das Orgelbüchlein: Durch Adams Fall ist ganz verderbt, BWV 705, BV B 27/7b": "Das Orgelbüchlein: Durch Adams Fall ist ganz verderbt, BWV 705, BV B 27/7b",
        "In dir ist Freude, BWV 615, BV B 27/8": "In dir ist Freude, BWV 615, BV B 27/8",
        "Jesus Christus, unser Heiland, BWV 665, BV B 27/9": "Jesus Christus, unser Heiland, BWV 665, BV B 27/9",
    },
    # Symphony no. 2 “Resurrection”
    "ad8df966-dba7-43d0-8d0e-91e69df5b5ef": {
        # Symphony no. 2 “Resurrection”
        "Symphony no. 2 in C minor \"Resurrection\": I. Allegro maestoso": "Allegro maestoso",
        "Symphony no. 2 in C minor \"Resurrection\": II. Andante moderato": "Andante moderato",
        "Symphony no. 2 in C minor \"Resurrection\": III. In ruhig fließender Bewegung": "In ruhig fließender Bewegung",
        "Symphony no. 2 in C minor \"Resurrection\": IV. Urlicht. Sehr feierlich, aber schlicht": "Urlicht. Sehr feierlich, aber schlicht",
        "Symphony no. 2 in C minor \"Resurrection\": V. Im Tempo des Scherzos. Wild herausfahrend": "Im Tempo des Scherzos. Wild herausfahrend",
    },
    # Symphony no. 5
    "adcdc472-8b19-4e6f-aa4e-be8c6aea5f8a": {
        # Symphony no. 5
        "Symphony no. 5 in C-sharp minor: I. Trauermarsch (In gemessenem Schritt. Streng. Wie ein Kondukt)": "Trauermarsch (In gemessenem Schritt. Streng. Wie ein Kondukt)",
        "Symphony no. 5 in C-sharp minor: II. Stürmisch bewegt. Mit größter Vehemenz": "Stürmisch bewegt. Mit größter Vehemenz",
        "Symphony no. 5 in C-sharp minor: III. Scherzo. Kräftig, nicht zu schnell": "Scherzo. Kräftig, nicht zu schnell",
        "Symphony no. 5 in C-sharp minor: IV. Adagietto. Sehr langsam": "Adagietto. Sehr langsam",
        "Symphony no. 5 in C-sharp minor: V. Rondo-Finale. Allegro – Allegro giocoso. Frisch": "Rondo-Finale. Allegro – Allegro giocoso. Frisch",
    },
    # Die Walküre, WWV 86B
    "a87e8996-da9e-49a8-80f2-c5d8342b67e6": {
        # Die Walküre, WWV 86B
        "Die Walküre, WWV 86B: Akt I": "Akt I",
        "Die Walküre, WWV 86B: Akt II": "Akt II",
        "Die Walküre, WWV 86B: Akt III": "Akt III",
        # Die Walküre, WWV 86B: Akt I
        "Die Walküre, WWV 86B: Akt I, Vorspiel": "Vorspiel",
        "Die Walküre, WWV 86B: Akt I, Scene I \"Wess' Herd diess auch sei, hier muss ich rasten\"": "Scene I \"Wess' Herd diess auch sei, hier muss ich rasten\"",
        "Die Walküre, WWV 86B: Akt I, Scene II \"Müd' am Herd fand ich den Mann\"": "Scene II \"Müd' am Herd fand ich den Mann\"",
        "Die Walküre, WWV 86B: Akt I, Scene III. “Ein Schwert verhieß mir der Vater“": "Scene III. “Ein Schwert verhieß mir der Vater“",
        "Die Walküre: Akt I, Scene 3. “Winterstürme wichen dem Wonnemond” (Siegmund, Sieglinde)": "Scene 3. “Winterstürme wichen dem Wonnemond” (Siegmund, Sieglinde)",
        # Die Walküre, WWV 86B: Akt II
        "Die Walküre, WWV 86B: Akt II, Vorspiel": "Vorspiel",
        "Die Walküre, WWV 86B: Akt II, Scene I \"Nun zäume dein Roß, reisige Maid\"": "Scene I \"Nun zäume dein Roß, reisige Maid\"",
        "Die Walküre, WWV 86B: Akt II, Scene II \"Schlimm, fürcht' ich, schloß der Streit\"": "Scene II \"Schlimm, fürcht' ich, schloß der Streit\"",
        "Die Walküre, WWV 86B: Akt II, Scene III \"Raste nun hier, gönne dir Ruh'!\"": "Scene III \"Raste nun hier, gönne dir Ruh'!\"",
        "Die Walküre, WWV 86B: Akt II, Scene IV \"Siegmund! Sieh auf mich!\"": "Scene IV \"Siegmund! Sieh auf mich!\"",
        "Die Walküre, WWV 86B: Akt II, Scene V \"Zauberfest bezähmt ein Schlaf\"": "Scene V \"Zauberfest bezähmt ein Schlaf\"",
        "Die Walküre: Akt II, Scene 4. “So grüsse mir Walhall” (Siegmund, Brünnhilde)": "Scene 4. “So grüsse mir Walhall” (Siegmund, Brünnhilde)",
        # Die Walküre, WWV 86B: Akt III
        "Die Walküre, WWV 86B: Akt III, Scene I \"Hojotoho! Hojotoho!\"": "Scene I \"Hojotoho! Hojotoho!\"",
        "Die Walküre, WWV 86B: Akt III, Scene II \"Wo ist Brünnhild', wo die Verbrecherin?\"": "Scene II \"Wo ist Brünnhild', wo die Verbrecherin?\"",
        "Die Walküre, WWV 86B: Akt III, Scene III \"War es so schmählich, was ich verbrach\"": "Scene III \"War es so schmählich, was ich verbrach\"",
        # Die Walküre, WWV 86B: Akt II, Scene I "Nun zäume dein Roß, reisige Maid"
        "Die Walküre: Act 2. “Der alte Sturm, die alte Müh! … So ist es denn aus” (Wotan, Fricka)": "“Der alte Sturm, die alte Müh! … So ist es denn aus” (Wotan, Fricka)",
        "Die Walküre: Act 2. “Mit tiefem Sinne … Was verlangst du?” (Wotan, Fricka)": "“Mit tiefem Sinne … Was verlangst du?” (Wotan, Fricka)",
        # Die Walküre, WWV 86B: Akt III, Scene I "Hojotoho! Hojotoho!"
        "Excerpt from Die Walküre, WWV 86B: Akt III, Scene I, Walkürenritt": "Walkürenritt",
        # Die Walküre, WWV 86B: Akt III, Scene III "War es so schmählich, was ich verbrach"
        "Excerpt from Die Walküre, WWV 86B: Akt III, Scene III, Wotans Abschied und Feuerzauber": "Wotans Abschied und Feuerzauber",
    },
    # Weihnachts-Oratorium, BWV 248
    "2fc5f337-e5f6-41d0-9c91-95d42908f2ba": {
        # Weihnachts-Oratorium, BWV 248
        "Weihnachts‐Oratorium, BWV 248: Teil I, I. Coro „Jauchzet, frohlocket“": "Teil I, I. Coro „Jauchzet, frohlocket“",
        "Weihnachts-Oratorium, BWV 248: Teil I, II. Recitativo „Es begab sich aber zu der Zeit“ (Evangelista)": "Teil I, II. Recitativo „Es begab sich aber zu der Zeit“ (Evangelista)",
        "Weihnachts-Oratorium, BWV 248: Teil I, III. Recitativo (Alto) „Nun wird mein liebster Bräutigam“": "Teil I, III. Recitativo (Alto) „Nun wird mein liebster Bräutigam“",
        "Weihnachts-Oratorium, BWV 248: Teil I, IV. Aria (Alto) „Bereite dich, Zion“": "Teil I, IV. Aria (Alto) „Bereite dich, Zion“",
        "Weihnachts-Oratorium, BWV 248: Teil I, V. Choral „Wie soll ich dich empfangen“": "Teil I, V. Choral „Wie soll ich dich empfangen“",
        "Weihnachts-Oratorium, BWV 248: Teil I, VI. Recitativo „Und sie gebar ihren ersten Sohn“ (Evangelista)": "Teil I, VI. Recitativo „Und sie gebar ihren ersten Sohn“ (Evangelista)",
        "Weihnachts-Oratorium, BWV 248: Teil I, VII. Choral (Soprano) con Recitativo (Basso) „Er ist auf Erden kommen arm“": "Teil I, VII. Choral (Soprano) con Recitativo (Basso) „Er ist auf Erden kommen arm“",
        "Weihnachts-Oratorium, BWV 248: Teil I, VIII. Aria (Basso) „Großer Herr, o starker König“": "Teil I, VIII. Aria (Basso) „Großer Herr, o starker König“",
        "Weihnachts-Oratorium, BWV 248: Teil I, IX. Choral „Ach mein herzliebes Jesulein“": "Teil I, IX. Choral „Ach mein herzliebes Jesulein“",
        "Weihnachts-Oratorium, BWV 248: Teil II, X. Sinfonia": "Teil II, X. Sinfonia",
        "Weihnachts-Oratorium, BWV 248: Teil II, XI. Recitativo „Und es waren Hirten in derselben Gegend“ (Evangelista)": "Teil II, XI. Recitativo „Und es waren Hirten in derselben Gegend“ (Evangelista)",
        "Weihnachts-Oratorium, BWV 248: Teil II, XII. Choral „Brich an, o schönes Morgenlicht“": "Teil II, XII. Choral „Brich an, o schönes Morgenlicht“",
        "Weihnachts-Oratorium, BWV 248: Teil II, XIII. Recitativo „Und der Engel sprach zu ihnen“ (Evangelista, Angelus)": "Teil II, XIII. Recitativo „Und der Engel sprach zu ihnen“ (Evangelista, Angelus)",
        "Weihnachts-Oratorium, BWV 248: Teil II, XIV. Recitativo (Basso) „Was Gott dem Abraham verheißen“": "Teil II, XIV. Recitativo (Basso) „Was Gott dem Abraham verheißen“",
        "Weihnachts-Oratorium, BWV 248: Teil II, XV. Aria (Tenore) „Frohe Hirten, eilt, ach eilet“": "Teil II, XV. Aria (Tenore) „Frohe Hirten, eilt, ach eilet“",
        "Weihnachts-Oratorium, BWV 248: Teil II, XVI. Recitativo „Und das habt zum Zeichen“ (Evangelista)": "Teil II, XVI. Recitativo „Und das habt zum Zeichen“ (Evangelista)",
        "Weihnachts-Oratorium, BWV 248: Teil II, XVII. Choral „Schaut hin, dort liegt im finstern Stall“": "Teil II, XVII. Choral „Schaut hin, dort liegt im finstern Stall“",
        "Weihnachts-Oratorium, BWV 248: Teil II, XVIII. Recitativo (Basso) „So geht denn hin“": "Teil II, XVIII. Recitativo (Basso) „So geht denn hin“",
        "Weihnachts-Oratorium, BWV 248: Teil II, XIX. Aria (Alto) „Schlafe, mein Liebster“": "Teil II, XIX. Aria (Alto) „Schlafe, mein Liebster“",
        "Weihnachts-Oratorium, BWV 248: Teil II, XX. Recitativo „Und alsobald war da bei dem Engel“ (Evangelista)": "Teil II, XX. Recitativo „Und alsobald war da bei dem Engel“ (Evangelista)",
        "Weihnachts-Oratorium, BWV 248: Teil II, XXI. Coro „Ehre sei Gott in der Höhe“": "Teil II, XXI. Coro „Ehre sei Gott in der Höhe“",
        "Weihnachts-Oratorium, BWV 248: Teil II, XXII. Recitativo (Basso) „So recht, ihr Engel“": "Teil II, XXII. Recitativo (Basso) „So recht, ihr Engel“",
        "Weihnachts-Oratorium, BWV 248: Teil II, XXIII. Choral „Wir singen dir in deinem Heer“": "Teil II, XXIII. Choral „Wir singen dir in deinem Heer“",
        "Weihnachts-Oratorium, BWV 248: Teil III, XXIV. Coro „Herrscher des Himmels, erhöre das Lallen“": "Teil III, XXIV. Coro „Herrscher des Himmels, erhöre das Lallen“",
        "Weihnachts-Oratorium, BWV 248: Teil III, XXV. Recitativo „Und da die Engel“ (Evangelista)": "Teil III, XXV. Recitativo „Und da die Engel“ (Evangelista)",
        "Weihnachts-Oratorium, BWV 248: Teil III, XXVI. Coro „Lasset uns nun gehen“": "Teil III, XXVI. Coro „Lasset uns nun gehen“",
        "Weihnachts-Oratorium, BWV 248: Teil III, XXVII. Recitativo (Basso) „Er hat sein Volk getröst“": "Teil III, XXVII. Recitativo (Basso) „Er hat sein Volk getröst“",
        "Weihnachts-Oratorium, BWV 248: Teil III, XXVIII. Choral „Dies hat er alles uns getan“": "Teil III, XXVIII. Choral „Dies hat er alles uns getan“",
        "Weihnachts-Oratorium, BWV 248: Teil III, XXIX. Aria duetto (Soprano, Basso) „Herr, dein Mitleid“": "Teil III, XXIX. Aria duetto (Soprano, Basso) „Herr, dein Mitleid“",
        "Weihnachts-Oratorium, BWV 248: Teil III, XXX. Recitativo „Und sie kamen eilend“ (Evangelista)": "Teil III, XXX. Recitativo „Und sie kamen eilend“ (Evangelista)",
        "Weihnachts-Oratorium, BWV 248: Teil III, XXXI. Aria (Alto) „Schließe, mein Herze“": "Teil III, XXXI. Aria (Alto) „Schließe, mein Herze“",
        "Weihnachts-Oratorium, BWV 248: Teil III, XXXII. Recitativo (Alto) „Ja, ja, mein Herz soll es bewahren“": "Teil III, XXXII. Recitativo (Alto) „Ja, ja, mein Herz soll es bewahren“",
        "Weihnachts-Oratorium, BWV 248: Teil III, XXXIII. Choral „Ich will dich mit Fleiß bewahren“": "Teil III, XXXIII. Choral „Ich will dich mit Fleiß bewahren“",
        "Weihnachts-Oratorium, BWV 248: Teil III, XXXIV. Recitativo „Und die Hirten kehrten wieder um“ (Evangelista)": "Teil III, XXXIV. Recitativo „Und die Hirten kehrten wieder um“ (Evangelista)",
        "Weihnachts-Oratorium, BWV 248: Teil III, XXXV. Choral \"Seid froh dieweil\"": "Teil III, XXXV. Choral \"Seid froh dieweil\"",
        "Weihnachts-Oratorium, BWV 248: Teil III, XXIV (da capo). Coro da capo „Herrscher des Himmels, erhöre das Lallen“": "Teil III, XXIV (da capo). Coro da capo „Herrscher des Himmels, erhöre das Lallen“",
        "Weihnachts-Oratorium, BWV 248: Teil IV, XXXVI. Coro „Fallt mit Danken, fallt mit Loben“": "Teil IV, XXXVI. Coro „Fallt mit Danken, fallt mit Loben“",
        "Weihnachts-Oratorium, BWV 248: Teil IV, XXXVII. Recitativo „Und da acht Tage um waren“ (Evangelista)": "Teil IV, XXXVII. Recitativo „Und da acht Tage um waren“ (Evangelista)",
        "Weihnachts-Oratorium, BWV 248: Teil IV, XXXVIII. Recitativo (Basso) con Chorale (Soprano) „Immanuel, o süßes Wort“": "Teil IV, XXXVIII. Recitativo (Basso) con Chorale (Soprano) „Immanuel, o süßes Wort“",
        "Weihnachts-Oratorium, BWV 248: Teil IV, XXXIX. (Soprano) „Flößt, mein Heiland, flößt dein Namen“": "Teil IV, XXXIX. (Soprano) „Flößt, mein Heiland, flößt dein Namen“",
        "Weihnachts-Oratorium, BWV 248: Teil IV, XL. Recitativo (Basso) con Chorale (Soprano) „Wohlan, dein Name soll allein“": "Teil IV, XL. Recitativo (Basso) con Chorale (Soprano) „Wohlan, dein Name soll allein“",
        "Weihnachts-Oratorium, BWV 248: Teil IV, XLI. Aria (Tenore) „Ich will nur dir zu Ehren leben“": "Teil IV, XLI. Aria (Tenore) „Ich will nur dir zu Ehren leben“",
        "Weihnachts-Oratorium, BWV 248: Teil IV, XLII. Choral „Jesus richte mein Beginnen“": "Teil IV, XLII. Choral „Jesus richte mein Beginnen“",
        "Weihnachts-Oratorium, BWV 248: Teil V, XLIII. Coro „Ehre sei dir, Gott, gesungen“": "Teil V, XLIII. Coro „Ehre sei dir, Gott, gesungen“",
        "Weihnachts-Oratorium, BWV 248: Teil V, XLIV. Recitativo „Da Jesus geboren war zu Bethlehem“ (Evangelista)": "Teil V, XLIV. Recitativo „Da Jesus geboren war zu Bethlehem“ (Evangelista)",
        "Weihnachts-Oratorium, BWV 248: Teil V, XLV. Coro e Recitativo (Alto) „Wo ist der neugeborne König“": "Teil V, XLV. Coro e Recitativo (Alto) „Wo ist der neugeborne König“",
        "Weihnachts-Oratorium, BWV 248: Teil V, XLVI. Choral „Dein Glanz all Finsternis verzehrt“": "Teil V, XLVI. Choral „Dein Glanz all Finsternis verzehrt“",
        "Weihnachts-Oratorium, BWV 248: Teil V, XLVII. Aria (Basso) „Erleucht auch meine finstre Sinnen“": "Teil V, XLVII. Aria (Basso) „Erleucht auch meine finstre Sinnen“",
        "Weihnachts-Oratorium, BWV 248: Teil V, XLVIII. Recitativo „Da das der König Herodes hörte“ (Evangelista)": "Teil V, XLVIII. Recitativo „Da das der König Herodes hörte“ (Evangelista)",
        "Weihnachts-Oratorium, BWV 248: Teil V, XLIX. Recitativo (Alto) „Warum wollt ihr erschrecken“": "Teil V, XLIX. Recitativo (Alto) „Warum wollt ihr erschrecken“",
        "Weihnachts-Oratorium, BWV 248: Teil V, L. Recitativo „Und ließ versammeln alle Hohepriester“ (Evangelista)": "Teil V, L. Recitativo „Und ließ versammeln alle Hohepriester“ (Evangelista)",
        "Weihnachts-Oratorium, BWV 248: Teil V, LI. Aria Terzetto (Soprano, Alto, Tenore) „Ach, wenn wird die Zeit erscheinen“": "Teil V, LI. Aria Terzetto (Soprano, Alto, Tenore) „Ach, wenn wird die Zeit erscheinen“",
        "Weihnachts-Oratorium, BWV 248: Teil V, LII. Recitativo (Alto) „Mein Liebster herrschet schon“": "Teil V, LII. Recitativo (Alto) „Mein Liebster herrschet schon“",
        "Weihnachts-Oratorium, BWV 248: Teil V, LIII. Choral „Zwar ist solche Herzensstube“": "Teil V, LIII. Choral „Zwar ist solche Herzensstube“",
        "Weihnachts-Oratorium, BWV 248: Teil VI, LIV. Coro „Herr, wenn die stolzen Feinde schnauben“": "Teil VI, LIV. Coro „Herr, wenn die stolzen Feinde schnauben“",
        "Weihnachts-Oratorium, BWV 248: Teil VI, LV. Recitativo „Da berief Herodes die Weisen heimlich“ (Evangelista)": "Teil VI, LV. Recitativo „Da berief Herodes die Weisen heimlich“ (Evangelista)",
        "Weihnachts-Oratorium, BWV 248: Teil VI, LVI. Recitativo (Soprano) „Du Falscher, suche nur den Herrn zu fällen“": "Teil VI, LVI. Recitativo (Soprano) „Du Falscher, suche nur den Herrn zu fällen“",
        "Weihnachts-Oratorium, BWV 248: Teil VI, LVII. Aria (Soprano) „Nur ein Wink von seinen Händen“": "Teil VI, LVII. Aria (Soprano) „Nur ein Wink von seinen Händen“",
        "Weihnachts-Oratorium, BWV 248: Teil VI, LVIII. Recitativo „Als sie nun den König gehöret hatten“ (Evangelista)": "Teil VI, LVIII. Recitativo „Als sie nun den König gehöret hatten“ (Evangelista)",
        "Weihnachts-Oratorium, BWV 248: Teil VI, LIX. Choral „Ich steh an deiner Krippen hier“": "Teil VI, LIX. Choral „Ich steh an deiner Krippen hier“",
        "Weihnachts-Oratorium, BWV 248: Teil VI, LX. Recitativo „Und Gott befahl ihnen im Traum“ (Evangelista)": "Teil VI, LX. Recitativo „Und Gott befahl ihnen im Traum“ (Evangelista)",
        "Weihnachts-Oratorium, BWV 248: Teil VI, LXI. Recitativo (Tenore) „So geht! Genug, mein Schatz geht nicht von hier“": "Teil VI, LXI. Recitativo (Tenore) „So geht! Genug, mein Schatz geht nicht von hier“",
        "Weihnachts-Oratorium, BWV 248: Teil VI, LXII. Aria (Tenore) „Nun mögt ihr stolzen Feinde schrecken“": "Teil VI, LXII. Aria (Tenore) „Nun mögt ihr stolzen Feinde schrecken“",
        "Weihnachts-Oratorium, BWV 248: Teil VI, LXIII. Recitativo (Soprano, Alto, Tenore, Basso) „Was will der Höllen Schrecken nun“": "Teil VI, LXIII. Recitativo (Soprano, Alto, Tenore, Basso) „Was will der Höllen Schrecken nun“",
        "Weihnachts-Oratorium, BWV 248: Teil VI, LXIV. Choral „Nun seid ihr wohl gerochen“": "Teil VI, LXIV. Choral „Nun seid ihr wohl gerochen“",
    },
    # Johannes-Passion, BWV 245
    "b16e5420-5d26-4760-9491-0fdb5ca2bcf2": {
        # Johannes-Passion, BWV 245
        "Johannes-Passion, BWV 245: Teil I. No. 1 Chorus \"Herr, unser Herrscher\"": "Teil I. No. 1 Chorus \"Herr, unser Herrscher\"",
        "Johannes-Passion, BWV 245: Teil I. No. 2 \"Jesus ging mit seinen Jüngern\" (Evangelista, Jesus, Chorus)": "Teil I. No. 2 \"Jesus ging mit seinen Jüngern\" (Evangelista, Jesus, Chorus)",
        "Johannes-Passion, BWV 245: Teil I. No. 3 Choral \"O große Lieb\"": "Teil I. No. 3 Choral \"O große Lieb\"",
        "Johannes-Passion, BWV 245: Teil I. No. 4 \"Auf daß das Wort erfüllet werde\" (Evangelista, Jesus)": "Teil I. No. 4 \"Auf daß das Wort erfüllet werde\" (Evangelista, Jesus)",
        "Johannes-Passion, BWV 245: Teil I. No. 5 Choral \"Dein Will gescheh, Herr Gott, zugleich\"": "Teil I. No. 5 Choral \"Dein Will gescheh, Herr Gott, zugleich\"",
        "Johannes-Passion, BWV 245: Teil I. No. 6 \"Die Schar aber und der Oberhauptmann\" (Evangelista)": "Teil I. No. 6 \"Die Schar aber und der Oberhauptmann\" (Evangelista)",
        "Johannes-Passion, BWV 245: Teil I. No. 7 Aria (Alt) \"Von den Stricken meiner Sünden\"": "Teil I. No. 7 Aria (Alt) \"Von den Stricken meiner Sünden\"",
        "Johannes-Passion, BWV 245: Teil I. No. 8 \"Simon Petrus aber folgete Jesu nach\" (Evangelista)": "Teil I. No. 8 \"Simon Petrus aber folgete Jesu nach\" (Evangelista)",
        "Johannes-Passion, BWV 245: Teil I. No. 9 Aria (Sopran) \"Ich folge dir gleichfalls\"": "Teil I. No. 9 Aria (Sopran) \"Ich folge dir gleichfalls\"",
        "Johannes-Passion, BWV 245: Teil I. No. 10 \"Derselbige Jünger war\" (Evangelista, Ancilla, Servus, Petrus, Jesus)": "Teil I. No. 10 \"Derselbige Jünger war\" (Evangelista, Ancilla, Servus, Petrus, Jesus)",
        "Johannes-Passion, BWV 245: Teil I. No. 11 Choral \"Wer hat dich so geschlagen\"": "Teil I. No. 11 Choral \"Wer hat dich so geschlagen\"",
        "Johannes-Passion, BWV 245: Teil I. No. 12 \"Und Hannas sandte ihn gebunden\" (Evangelista, Chorus, Servus, Petrus)": "Teil I. No. 12 \"Und Hannas sandte ihn gebunden\" (Evangelista, Chorus, Servus, Petrus)",
        "Johannes-Passion, BWV 245: Teil I. No. 13 Aria (Tenor) \"Ach, mein Sinn\"": "Teil I. No. 13 Aria (Tenor) \"Ach, mein Sinn\"",
        "Johannes-Passion, BWV 245: Teil I. No. 14 Choral \"Petrus, der nicht denkt zurück\"": "Teil I. No. 14 Choral \"Petrus, der nicht denkt zurück\"",
        "Johannes-Passion, BWV 245: Teil II. No. 15 Choral \"Christus, der uns selig macht\"": "Teil II. No. 15 Choral \"Christus, der uns selig macht\"",
        "Johannes-Passion, BWV 245: Teil II. No. 16 \"Da führeten sie Jesum\" (Evangelista, Pilatus, Jesus, Chorus)": "Teil II. No. 16 \"Da führeten sie Jesum\" (Evangelista, Pilatus, Jesus, Chorus)",
        "Johannes-Passion, BWV 245: Teil II. No. 17 Choral \"Ach großer König\"": "Teil II. No. 17 Choral \"Ach großer König\"",
        "Johannes-Passion, BWV 245: Teil II. No. 18 \"Da sprach Pilatus zu ihm\" (Evangelista, Pilatus, Jesus, Chorus)": "Teil II. No. 18 \"Da sprach Pilatus zu ihm\" (Evangelista, Pilatus, Jesus, Chorus)",
        "Johannes-Passion, BWV 245: Teil II. No. 19 Arioso (Bass) \"Betrachte, meine Seel\"": "Teil II. No. 19 Arioso (Bass) \"Betrachte, meine Seel\"",
        "Johannes-Passion, BWV 245: Teil II. No. 20 Aria (Tenor) \"Erwäge, wie sein blutgefärbter Rücken\"": "Teil II. No. 20 Aria (Tenor) \"Erwäge, wie sein blutgefärbter Rücken\"",
        "Johannes-Passion, BWV 245: Teil II. No. 21 \"Und die Kriegsknechte flochten\" (Evangelista, Chorus, Pilatus, Jesus)": "Teil II. No. 21 \"Und die Kriegsknechte flochten\" (Evangelista, Chorus, Pilatus, Jesus)",
        "Johannes-Passion, BWV 245: Teil II. No. 22 Choral \"Durch dein Gefängnis, Gottes Sohn\"": "Teil II. No. 22 Choral \"Durch dein Gefängnis, Gottes Sohn\"",
        "Johannes-Passion, BWV 245: Teil II. No. 23 \"Die Juden aber schrieen\" (Evangelista, Chorus, Pilatus)": "Teil II. No. 23 \"Die Juden aber schrieen\" (Evangelista, Chorus, Pilatus)",
        "Johannes-Passion, BWV 245: Teil II. No. 24 Aria (Bass, Chorus) \"Eilt, ihr angefochtnen Seelen\"": "Teil II. No. 24 Aria (Bass, Chorus) \"Eilt, ihr angefochtnen Seelen\"",
        "Johannes-Passion, BWV 245: Teil II. No. 25 \"Allda kreuzigten sie ihn\" (Evangelista, Chorus, Pilatus)": "Teil II. No. 25 \"Allda kreuzigten sie ihn\" (Evangelista, Chorus, Pilatus)",
        "Johannes-Passion, BWV 245: Teil II. No. 26 Choral \"In meines Herzens Grunde\"": "Teil II. No. 26 Choral \"In meines Herzens Grunde\"",
        "Johannes-Passion, BWV 245: Teil II. No. 27 \"Die Kriegsknechte aber\" (Evangelista, Chorus, Jesus)": "Teil II. No. 27 \"Die Kriegsknechte aber\" (Evangelista, Chorus, Jesus)",
        "Johannes-Passion, BWV 245: Teil II. No. 29 \"Und von Stund an\" (Evangelista, Jesus)": "Teil II. No. 29 \"Und von Stund an\" (Evangelista, Jesus)",
        "Johannes-Passion, BWV 245: Teil II. No. 30 Aria (Alt) \"Es ist vollbracht!\"": "Teil II. No. 30 Aria (Alt) \"Es ist vollbracht!\"",
        "Johannes-Passion, BWV 245: Teil II. No. 31 \"Und neiget sein Haupt\" (Evangelista)": "Teil II. No. 31 \"Und neiget sein Haupt\" (Evangelista)",
        "Johannes-Passion, BWV 245: Teil II. No. 32 Aria (Bass, Chorus) \"Mein teurer Heiland, laß dich fragen\"": "Teil II. No. 32 Aria (Bass, Chorus) \"Mein teurer Heiland, laß dich fragen\"",
        "Johannes-Passion, BWV 245: Teil II. No. 33 \"Und siehe da, der Vorhang\" (Evangelista)": "Teil II. No. 33 \"Und siehe da, der Vorhang\" (Evangelista)",
        "Johannes-Passion, BWV 245: Teil II. No. 34 Arioso (Tenor) \"Mein Herz, in dem die ganze Welt\"": "Teil II. No. 34 Arioso (Tenor) \"Mein Herz, in dem die ganze Welt\"",
        "Johannes-Passion, BWV 245: Teil II. No. 35 Aria (Sopran) \"Zerfließe, mein Herze\"": "Teil II. No. 35 Aria (Sopran) \"Zerfließe, mein Herze\"",
        "Johannes-Passion, BWV 245: Teil II. No. 36 \"Die Juden aber\" (Evangelista)": "Teil II. No. 36 \"Die Juden aber\" (Evangelista)",
        "Johannes-Passion, BWV 245: Teil II. No. 37 Choral \"O hilf, Christe, Gottes Sohn\"": "Teil II. No. 37 Choral \"O hilf, Christe, Gottes Sohn\"",
        "Johannes-Passion, BWV 245: Teil II. No. 38 \"Darnach bat Pilatum\" (Evangelista)": "Teil II. No. 38 \"Darnach bat Pilatum\" (Evangelista)",
        "Johannes-Passion, BWV 245: Teil II. No. 39 Chorus \"Ruht wohl, ihr heiligen Gebeine\"": "Teil II. No. 39 Chorus \"Ruht wohl, ihr heiligen Gebeine\"",
        "Johannes-Passion, BWV 245: Teil II. No. 40 Choral \"Ach Herr, laß dein lieb Engelein\"": "Teil II. No. 40 Choral \"Ach Herr, laß dein lieb Engelein\"",
        # Johannes-Passion, BWV 245: Teil I. No. 2 "Jesus ging mit seinen Jüngern" (Evangelista, Jesus, Chorus)
        # Its number without "No.", which its parent's title has too, is fair, as in
        # Messiah
        "Johannes-Passion, BWV 245: Teil I. No. 2a Recitativo \"Jesus ging mit seinen Jüngern\" (Evangelista, Jesus)": ("No. 2a Recitativo \"Jesus ging mit seinen Jüngern\" (Evangelista, Jesus)", "2a Recitativo \"Jesus ging mit seinen Jüngern\" (Evangelista, Jesus)"),
        "Johannes-Passion, BWV 245: Teil I. No. 2b Coro \"Jesum von Nazareth\"": ("No. 2b Coro \"Jesum von Nazareth\"", "2b Coro \"Jesum von Nazareth\""),
        "Johannes-Passion, BWV 245: Teil I, No. 2c Recitativo \"Jesus spricht zu ihnen\" (Evangelista, Jesus)": ("No. 2c Recitativo \"Jesus spricht zu ihnen\" (Evangelista, Jesus)", "2c Recitativo \"Jesus spricht zu ihnen\" (Evangelista, Jesus)"),
        "Johannes-Passion, BWV 245: Teil I, No. 2d Coro \"Jesum von Nazareth\"": ("No. 2d Coro \"Jesum von Nazareth\"", "2d Coro \"Jesum von Nazareth\""),
        "Johannes-Passion, BWV 245: Teil I, No. 2e Recitativo \"Jesus antwortete\" (Evangelista, Jesus)": ("No. 2e Recitativo \"Jesus antwortete\" (Evangelista, Jesus)", "2e Recitativo \"Jesus antwortete\" (Evangelista, Jesus)"),
        # Johannes-Passion, BWV 245: Teil I. No. 12 "Und Hannas sandte ihn gebunden" (Evangelista, Chorus, Servus, Petrus)
        "Johannes-Passion, BWV 245: Teil I. No. 12a Recitativo \"Und Hannas sandte ihn gebunden\" (Evangelista)": ("No. 12a Recitativo \"Und Hannas sandte ihn gebunden\" (Evangelista)", "12a Recitativo \"Und Hannas sandte ihn gebunden\" (Evangelista)"),
        "Johannes-Passion, BWV 245: Teil I. No. 12b Coro \"Bist du nicht seiner Jünger einer?\"": ("No. 12b Coro \"Bist du nicht seiner Jünger einer?\"", "12b Coro \"Bist du nicht seiner Jünger einer?\""),
        "Johannes-Passion, BWV 245: Teil I. No. 12c Recitativo \"Er leugnete aber und sprach\" (Evangelista, Petrus, Servus)": ("No. 12c Recitativo \"Er leugnete aber und sprach\" (Evangelista, Petrus, Servus)", "12c Recitativo \"Er leugnete aber und sprach\" (Evangelista, Petrus, Servus)"),
        # Johannes-Passion, BWV 245: Teil II. No. 16 "Da führeten sie Jesum" (Evangelista, Pilatus, Jesus, Chorus)
        "Johannes-Passion, BWV 245: Teil II. No. 16a Recitativo \"Da führeten sie Jesum\" (Evangelista, Pilatus)": ("No. 16a Recitativo \"Da führeten sie Jesum\" (Evangelista, Pilatus)", "16a Recitativo \"Da führeten sie Jesum\" (Evangelista, Pilatus)"),
        "Johannes-Passion, BWV 245: Teil II, No. 16b. Coro \"Wäre dieser nicht ein Übeltäter\"": ("No. 16b. Coro \"Wäre dieser nicht ein Übeltäter\"", "16b. Coro \"Wäre dieser nicht ein Übeltäter\""),
        "Johannes-Passion, BWV 245: Teil II, No. 16c. Recitativo \"Da sprach Pilatus zu ihnen\" (Evangelista, Pilatus)": ("No. 16c. Recitativo \"Da sprach Pilatus zu ihnen\" (Evangelista, Pilatus)", "16c. Recitativo \"Da sprach Pilatus zu ihnen\" (Evangelista, Pilatus)"),
        "Johannes-Passion, BWV 245: Teil II, No. 16d. Coro \"Wir dürfen niemand töten\"": ("No. 16d. Coro \"Wir dürfen niemand töten\"", "16d. Coro \"Wir dürfen niemand töten\""),
        "Johannes-Passion, BWV 245: Teil II, No. 16e. Recitativo \"Auf daß erfüllet würde das Wort\" (Evangelista, Pilatus, Jesus)": ("No. 16e. Recitativo \"Auf daß erfüllet würde das Wort\" (Evangelista, Pilatus, Jesus)", "16e. Recitativo \"Auf daß erfüllet würde das Wort\" (Evangelista, Pilatus, Jesus)"),
        # Johannes-Passion, BWV 245: Teil II. No. 18 "Da sprach Pilatus zu ihm" (Evangelista, Pilatus, Jesus, Chorus)
        "Johannes-Passion, BWV 245: Teil II. No. 18a Recitativo \"Da sprach Pilatus zu ihm\" (Evangelista, Pilatus, Jesus)": ("No. 18a Recitativo \"Da sprach Pilatus zu ihm\" (Evangelista, Pilatus, Jesus)", "18a Recitativo \"Da sprach Pilatus zu ihm\" (Evangelista, Pilatus, Jesus)"),
        "Johannes-Passion, BWV 245: Teil II, No. 18b. Coro \"Nicht diesen, sondern Barrabam\"": ("No. 18b. Coro \"Nicht diesen, sondern Barrabam\"", "18b. Coro \"Nicht diesen, sondern Barrabam\""),
        "Johannes-Passion, BWV 245: Teil II, No. 18c. Recitativo \"Barrabas aber war ein Mörder\" (Evangelista)": ("No. 18c. Recitativo \"Barrabas aber war ein Mörder\" (Evangelista)", "18c. Recitativo \"Barrabas aber war ein Mörder\" (Evangelista)"),
        # Johannes-Passion, BWV 245: Teil II. No. 21 "Und die Kriegsknechte flochten" (Evangelista, Chorus, Pilatus, Jesus)
        "Johannes-Passion, BWV 245: Teil II. No. 21a \"Und die Kriegsknechte flochten\" (Evangelista)": ("No. 21a \"Und die Kriegsknechte flochten\" (Evangelista)", "21a \"Und die Kriegsknechte flochten\" (Evangelista)"),
        "Johannes-Passion, BWV 245: Teil II, No. 21b. Coro \"Sei gegrüßet, lieber Jüdenkönig\"": ("No. 21b. Coro \"Sei gegrüßet, lieber Jüdenkönig\"", "21b. Coro \"Sei gegrüßet, lieber Jüdenkönig\""),
        "Johannes-Passion, BWV 245: Teil II, No. 21c. Recitativo \"Und gaben ihm Backenstreiche\" (Evangelista, Pilatus)": ("No. 21c. Recitativo \"Und gaben ihm Backenstreiche\" (Evangelista, Pilatus)", "21c. Recitativo \"Und gaben ihm Backenstreiche\" (Evangelista, Pilatus)"),
        "Johannes-Passion, BWV 245: Teil II, No. 21d. Coro \"Kreuzige, kreuzige!\"": ("No. 21d. Coro \"Kreuzige, kreuzige!\"", "21d. Coro \"Kreuzige, kreuzige!\""),
        "Johannes-Passion, BWV 245: Teil II, No. 21e. Recitativo \"Pilatus sprach zu ihnen\" (Evangelista, Pilatus)": ("No. 21e. Recitativo \"Pilatus sprach zu ihnen\" (Evangelista, Pilatus)", "21e. Recitativo \"Pilatus sprach zu ihnen\" (Evangelista, Pilatus)"),
        "Johannes-Passion, BWV 245: Teil II, No. 21f. Coro \"Wir haben ein Gesetz\"": ("No. 21f. Coro \"Wir haben ein Gesetz\"", "21f. Coro \"Wir haben ein Gesetz\""),
        "Johannes-Passion, BWV 245: Teil II, No. 21g. Recitativo \"Da Pilatus das Wort hörete\" (Evangelista, Pilatus, Jesus)": ("No. 21g. Recitativo \"Da Pilatus das Wort hörete\" (Evangelista, Pilatus, Jesus)", "21g. Recitativo \"Da Pilatus das Wort hörete\" (Evangelista, Pilatus, Jesus)"),
        # Johannes-Passion, BWV 245: Teil II. No. 23 "Die Juden aber schrieen" (Evangelista, Chorus, Pilatus)
        "Johannes-Passion, BWV 245: Teil II. No. 23a Recitativo \"Die Juden aber schrieen\" (Evangelista)": ("No. 23a Recitativo \"Die Juden aber schrieen\" (Evangelista)", "23a Recitativo \"Die Juden aber schrieen\" (Evangelista)"),
        "Johannes-Passion, BWV 245: Teil II, No. 23b. Coro \"Lässest du diesen los\"": ("No. 23b. Coro \"Lässest du diesen los\"", "23b. Coro \"Lässest du diesen los\""),
        "Johannes-Passion, BWV 245: Teil II, No. 23c. Recitativo \"Da Pilatus das Wort hörete\" (Evangelista, Pilatus)": ("No. 23c. Recitativo \"Da Pilatus das Wort hörete\" (Evangelista, Pilatus)", "23c. Recitativo \"Da Pilatus das Wort hörete\" (Evangelista, Pilatus)"),
        "Johannes-Passion, BWV 245: Teil II, No. 23d. Coro \"Weg, Weg mit dem, kreuzige ihn!\"": ("No. 23d. Coro \"Weg, Weg mit dem, kreuzige ihn!\"", "23d. Coro \"Weg, Weg mit dem, kreuzige ihn!\""),
        "Johannes-Passion, BWV 245: Teil II, No. 23e. Recitativo \"Spricht Pilatus zu ihnen\" (Evangelista, Pilatus)": ("No. 23e. Recitativo \"Spricht Pilatus zu ihnen\" (Evangelista, Pilatus)", "23e. Recitativo \"Spricht Pilatus zu ihnen\" (Evangelista, Pilatus)"),
        "Johannes-Passion, BWV 245: Teil II, No. 23f. Coro \"Wir haben keinen König\"": ("No. 23f. Coro \"Wir haben keinen König\"", "23f. Coro \"Wir haben keinen König\""),
        "Johannes-Passion, BWV 245: Teil II, No. 23g. Recitativo \"Da überantwortete er ihn\" (Evangelista)": ("No. 23g. Recitativo \"Da überantwortete er ihn\" (Evangelista)", "23g. Recitativo \"Da überantwortete er ihn\" (Evangelista)"),
        # Johannes-Passion, BWV 245: Teil II. No. 25 "Allda kreuzigten sie ihn" (Evangelista, Chorus, Pilatus)
        "Johannes-Passion, BWV 245: Teil II. No. 25a Recitativo \"Allda kreuzigten sie ihn\" (Evangelista)": ("No. 25a Recitativo \"Allda kreuzigten sie ihn\" (Evangelista)", "25a Recitativo \"Allda kreuzigten sie ihn\" (Evangelista)"),
        "Johannes-Passion, BWV 245: Teil II, No. 25b. Coro \"Schreibe nicht: der Juden König\"": ("No. 25b. Coro \"Schreibe nicht: der Juden König\"", "25b. Coro \"Schreibe nicht: der Juden König\""),
        "Johannes-Passion, BWV 245: Teil II, No. 25c. Recitativo \"Pilatus antwortet\" (Evangelista, Pilatus)": ("No. 25c. Recitativo \"Pilatus antwortet\" (Evangelista, Pilatus)", "25c. Recitativo \"Pilatus antwortet\" (Evangelista, Pilatus)"),
        # Johannes-Passion, BWV 245: Teil II. No. 27 "Die Kriegsknechte aber" (Evangelista, Chorus, Jesus)
        "Johannes-Passion, BWV 245: Teil II. No. 27a Recitativo \"Die Kriegsknechte aber\" (Evangelista)": ("No. 27a Recitativo \"Die Kriegsknechte aber\" (Evangelista)", "27a Recitativo \"Die Kriegsknechte aber\" (Evangelista)"),
        "Johannes-Passion, BWV 245: Teil II, No. 27b. Coro \"Lasset uns den nicht zerteilen\"": ("No. 27b. Coro \"Lasset uns den nicht zerteilen\"", "27b. Coro \"Lasset uns den nicht zerteilen\""),
        "Johannes-Passion, BWV 245: Teil II, No. 27c. Recitativo \"Auf daß erfüllet würde die Schrift\" (Evangelista, Jesus)": ("No. 27c. Recitativo \"Auf daß erfüllet würde die Schrift\" (Evangelista, Jesus)", "27c. Recitativo \"Auf daß erfüllet würde die Schrift\" (Evangelista, Jesus)"),
    },
}

NOW = {
    # La bohème
    "765c54af-eff4-40ce-8f86-d8aa1c8138d4": {
        # Its parent's title and a bracket, with no separator between them, so the
        # parent's title is kept
        "La bohème: Atto III. La barriera d’Enfer (orchestra)": "Atto III. La barriera d’Enfer (orchestra)",
    },
    # Symphony no. 8 “Symphony of a Thousand”
    "e0cc93c7-3ebb-41f7-8586-5c0188cccca8": {
        # The key, which the part's title adds in the middle of its parent's
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: I. “Veni, creator spiritus”": "Symphony no. 8 in E-flat major “Symphony of a Thousand”: I. “Veni, creator spiritus”",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust": "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust",
    },
    # Matthäus-Passion, BWV 244
    "45afb3b2-18ac-4187-bc72-beb1b1c194ba": {
        # The start of its parent's title, which goes on to list the parts after it, so
        # no separator ends the parent's title in it, and only the work's title is left
        # out
        "Matthäus-Passion, BWV 244: Teil I, IVa. \"Da versammelten sich die Hohenpriester\" (Evangelista)": "Teil I, IVa. \"Da versammelten sich die Hohenpriester\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil I, IXa. \"Aber am ersten Tage der süssen Brot\" (Evangelista)": "Teil I, IXa. \"Aber am ersten Tage der süssen Brot\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil II, XXXVIa. \"Und der Hohepriester antwortete\" (Evangelista, Pontifex, Jesus)": "Teil II, XXXVIa. \"Und der Hohepriester antwortete\" (Evangelista, Pontifex, Jesus)",
        "Matthäus-Passion, BWV 244: Teil II, XXXVIIIa. \"Petrus aber saß draußen im Palast\" (Evangelista, Ancilla I & II, Petrus)": "Teil II, XXXVIIIa. \"Petrus aber saß draußen im Palast\" (Evangelista, Ancilla I & II, Petrus)",
        "Matthäus-Passion, BWV 244: Teil II, XLIa. \"Des Morgens aber hielten alle Hohepriester\" (Evangelista, Judas)": "Teil II, XLIa. \"Des Morgens aber hielten alle Hohepriester\" (Evangelista, Judas)",
        "Matthäus-Passion, BWV 244: Teil II, XLVa. \"Auf das Fest aber hatte der Landpfleger Gewohnheit\" (Evangelista, Pilatus, Uxor Pilati, Chori)": "Teil II, XLVa. \"Auf das Fest aber hatte der Landpfleger Gewohnheit\" (Evangelista, Pilatus, Uxor Pilati, Chori)",
        "Matthäus-Passion, BWV 244: Teil II, La. \"Sie schrieen aber noch mehr\" (Evangelista)": "Teil II, La. \"Sie schrieen aber noch mehr\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil II, LIIIa. \"Da nahmen die Kriegsknechte\" (Evangelista)": "Teil II, LIIIa. \"Da nahmen die Kriegsknechte\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil II, LVIIIa. \"Und da sie an die Stätte kamen\" (Evangelista)": "Teil II, LVIIIa. \"Und da sie an die Stätte kamen\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil II, LXIa. \"Und von der sechsten Stunde an\" (Evangelista, Jesus)": "Teil II, LXIa. \"Und von der sechsten Stunde an\" (Evangelista, Jesus)",
        "Matthäus-Passion, BWV 244: Teil II, LXIIIa. \"Und siehe da, der Vorhang im Tempel zerriß\" (Evangelista)": "Teil II, LXIIIa. \"Und siehe da, der Vorhang im Tempel zerriß\" (Evangelista)",
        "Matthäus-Passion, BWV 244: Teil II, LXVIa. \"Und Joseph nahm den Leib\" (Evangelista)": "Teil II, LXVIa. \"Und Joseph nahm den Leib\" (Evangelista)",
        # Its number, which its parent's title has too, followed there by "Cori" or
        # "Coro", which the part has in brackets after its words instead, so the number
        # is read as part of its parent's title
        "Matthäus-Passion, BWV 244: Teil I, XXVIIb. \"Sind Blitze, sind Donner in Wolken verschwunden\" (Chori)": "\"Sind Blitze, sind Donner in Wolken verschwunden\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, XXXVIb. \"Er ist des Todes schuldig\" (Chori)": "\"Er ist des Todes schuldig\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, XXXVId. \"Weissage uns, Christe\" (Chori)": "\"Weissage uns, Christe\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, XXXVIIIb. \"Wahrlich, du bist auch einer von denen\" (Chorus)": "\"Wahrlich, du bist auch einer von denen\" (Chorus)",
        "Matthäus-Passion, BWV 244: Teil II, XLIb. \"Was gehet uns das an\" (Chori)": "\"Was gehet uns das an\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, XLVb. \"Laß ihn kreuzigen\" (Chori)": "\"Laß ihn kreuzigen\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, Lb. \"Laß ihn kreuzigen\" (Chori)": "\"Laß ihn kreuzigen\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, Ld. \"Sein Blut komme über uns\" (Chori)": "\"Sein Blut komme über uns\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, LIIIb. \"Gegrüßet seist du, Jüdenkönig\" (Chori)": "\"Gegrüßet seist du, Jüdenkönig\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, LVIIIb. \"Der du den Tempel Gottes zerbrichst\" (Chori)": "\"Der du den Tempel Gottes zerbrichst\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, LVIIId. \"Andern hat er geholfen\" (Chori)": "\"Andern hat er geholfen\" (Chori)",
        "Matthäus-Passion, BWV 244: Teil II, LXIb. \"Der rufet dem Elias\" (Chorus)": "\"Der rufet dem Elias\" (Chorus)",
        "Matthäus-Passion, BWV 244: Teil II, LXId. \"Halt! Laß sehen\" (Chorus)": "\"Halt! Laß sehen\" (Chorus)",
        "Matthäus-Passion, BWV 244: Teil II, LXIIIb. \"Wahrlich, dieser ist Gottes Sohn gewesen\" (Chori in unisono)": "\"Wahrlich, dieser ist Gottes Sohn gewesen\" (Chori in unisono)",
        "Matthäus-Passion, BWV 244: Teil II, LXVIb. \"Herr, wir haben gedacht\" (Chori)": "\"Herr, wir haben gedacht\" (Chori)",
        # A colon in the words it quotes, which its parent's title quotes too, read as
        # the separator after its parent's title
        "Matthäus-Passion, BWV 244: Teil I, IXc. \"Er sprach: Gehet hin in die Stadt\" (Evangelista, Jesus)": "Gehet hin in die Stadt\" (Evangelista, Jesus)",
    },
    # Années de pèlerinage
    "29954628-3a98-41f9-87a1-14dc00bcfbe6": {
        # Titled with the end of its parent's title, not its start
        "Venezia e Napoli, S. 162: no. 1. Gondoliera": "Venezia e Napoli, S. 162: no. 1. Gondoliera",
        "Venezia e Napoli, S. 162: no. 2. Canzone": "Venezia e Napoli, S. 162: no. 2. Canzone",
        "Venezia e Napoli, S. 162: no. 3. Tarantella": "Venezia e Napoli, S. 162: no. 3. Tarantella",
    },
    # Symphony no. 2 “Resurrection”
    "ad8df966-dba7-43d0-8d0e-91e69df5b5ef": {
        # The key, which the part's title adds in the middle of its parent's
        "Symphony no. 2 in C minor \"Resurrection\": I. Allegro maestoso": "Symphony no. 2 in C minor \"Resurrection\": I. Allegro maestoso",
        "Symphony no. 2 in C minor \"Resurrection\": II. Andante moderato": "Symphony no. 2 in C minor \"Resurrection\": II. Andante moderato",
        "Symphony no. 2 in C minor \"Resurrection\": III. In ruhig fließender Bewegung": "Symphony no. 2 in C minor \"Resurrection\": III. In ruhig fließender Bewegung",
        "Symphony no. 2 in C minor \"Resurrection\": IV. Urlicht. Sehr feierlich, aber schlicht": "Symphony no. 2 in C minor \"Resurrection\": IV. Urlicht. Sehr feierlich, aber schlicht",
        "Symphony no. 2 in C minor \"Resurrection\": V. Im Tempo des Scherzos. Wild herausfahrend": "Symphony no. 2 in C minor \"Resurrection\": V. Im Tempo des Scherzos. Wild herausfahrend",
    },
    # Symphony no. 5
    "adcdc472-8b19-4e6f-aa4e-be8c6aea5f8a": {
        # The key, which the part's title adds in the middle of its parent's
        "Symphony no. 5 in C-sharp minor: I. Trauermarsch (In gemessenem Schritt. Streng. Wie ein Kondukt)": "Symphony no. 5 in C-sharp minor: I. Trauermarsch (In gemessenem Schritt. Streng. Wie ein Kondukt)",
        "Symphony no. 5 in C-sharp minor: II. Stürmisch bewegt. Mit größter Vehemenz": "Symphony no. 5 in C-sharp minor: II. Stürmisch bewegt. Mit größter Vehemenz",
        "Symphony no. 5 in C-sharp minor: III. Scherzo. Kräftig, nicht zu schnell": "Symphony no. 5 in C-sharp minor: III. Scherzo. Kräftig, nicht zu schnell",
        "Symphony no. 5 in C-sharp minor: IV. Adagietto. Sehr langsam": "Symphony no. 5 in C-sharp minor: IV. Adagietto. Sehr langsam",
        "Symphony no. 5 in C-sharp minor: V. Rondo-Finale. Allegro – Allegro giocoso. Frisch": "Symphony no. 5 in C-sharp minor: V. Rondo-Finale. Allegro – Allegro giocoso. Frisch",
    },
    # Die Walküre, WWV 86B
    "a87e8996-da9e-49a8-80f2-c5d8342b67e6": {
        # The act named again in its own words ("Act 2." for "Akt II"), and not the
        # scene the part is of, as the titles of Die Zauberflöte's finales name their
        # acts
        "Die Walküre: Act 2. “Der alte Sturm, die alte Müh! … So ist es denn aus” (Wotan, Fricka)": "Act 2. “Der alte Sturm, die alte Müh! … So ist es denn aus” (Wotan, Fricka)",
        "Die Walküre: Act 2. “Mit tiefem Sinne … Was verlangst du?” (Wotan, Fricka)": "Act 2. “Mit tiefem Sinne … Was verlangst du?” (Wotan, Fricka)",
        # Titled as an excerpt from its parent, so not starting with its parent's title
        "Excerpt from Die Walküre, WWV 86B: Akt III, Scene I, Walkürenritt": "Excerpt from Die Walküre, WWV 86B: Akt III, Scene I, Walkürenritt",
        "Excerpt from Die Walküre, WWV 86B: Akt III, Scene III, Wotans Abschied und Feuerzauber": "Excerpt from Die Walküre, WWV 86B: Akt III, Scene III, Wotans Abschied und Feuerzauber",
    },
}

READ_AS_EXCERPT = {
    # Symphony no. 8 “Symphony of a Thousand”
    "e0cc93c7-3ebb-41f7-8586-5c0188cccca8": {
        # Named by its whole title, as its parent's isn't found at its start (see NOW),
        # and read as "<Work>: <Part>"
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: I. “Veni, creator spiritus”": "“Veni, creator spiritus”",
        "Symphony no. 8 in E-flat major “Symphony of a Thousand”: Part II. Closing Scene from Goethe's Faust": "Part II. Closing Scene from Goethe's Faust",
    },
    # Années de pèlerinage
    "29954628-3a98-41f9-87a1-14dc00bcfbe6": {
        # Named by its whole title, as its parent's isn't found at its start (see NOW),
        # and read as "<Work>: <Part>"
        "Venezia e Napoli, S. 162: no. 1. Gondoliera": "no. 1. Gondoliera",
        "Venezia e Napoli, S. 162: no. 2. Canzone": "no. 2. Canzone",
        "Venezia e Napoli, S. 162: no. 3. Tarantella": "no. 3. Tarantella",
        # Titled as a work of its own, not starting with its parent's title, so named by
        # its whole title, and read as "<Work>: <Part>"
        "Les Cloches de Genève : Nocturne, S. 160 no. 9": "Nocturne, S. 160 no. 9",
        "Aux cyprès de la Villa d’Este I : Thrénodie, S. 163 no. 2": "Thrénodie, S. 163 no. 2",
        "Aux cyprès de la Villa d’Este II : Thrénodie, S. 163 no. 3": "Thrénodie, S. 163 no. 3",
    },
    # 10 Choral Preludes, BV B 27
    "049c7f6c-f16f-4f4f-ba8a-e626aebb6971": {
        # Titled as a work of its own, not starting with its parent's title, so named by
        # its whole title, and read as "<Work>: <Part>"
        "Das Orgelbüchlein: Durch Adams Fall ist ganz verderbt, BWV 705, BV B 27/7b": "Durch Adams Fall ist ganz verderbt, BWV 705, BV B 27/7b",
    },
    # Symphony no. 2 “Resurrection”
    "ad8df966-dba7-43d0-8d0e-91e69df5b5ef": {
        # Named by its whole title, as its parent's isn't found at its start (see NOW),
        # and read as "<Work>: <Part>"
        "Symphony no. 2 in C minor \"Resurrection\": I. Allegro maestoso": "Allegro maestoso",
        "Symphony no. 2 in C minor \"Resurrection\": II. Andante moderato": "Andante moderato",
        "Symphony no. 2 in C minor \"Resurrection\": III. In ruhig fließender Bewegung": "In ruhig fließender Bewegung",
        "Symphony no. 2 in C minor \"Resurrection\": IV. Urlicht. Sehr feierlich, aber schlicht": "Urlicht. Sehr feierlich, aber schlicht",
        "Symphony no. 2 in C minor \"Resurrection\": V. Im Tempo des Scherzos. Wild herausfahrend": "Im Tempo des Scherzos. Wild herausfahrend",
    },
    # Symphony no. 5
    "adcdc472-8b19-4e6f-aa4e-be8c6aea5f8a": {
        # Named by its whole title, as its parent's isn't found at its start (see NOW),
        # and read as "<Work>: <Part>"
        "Symphony no. 5 in C-sharp minor: I. Trauermarsch (In gemessenem Schritt. Streng. Wie ein Kondukt)": "Trauermarsch (In gemessenem Schritt. Streng. Wie ein Kondukt)",
        "Symphony no. 5 in C-sharp minor: II. Stürmisch bewegt. Mit größter Vehemenz": "Stürmisch bewegt. Mit größter Vehemenz",
        "Symphony no. 5 in C-sharp minor: III. Scherzo. Kräftig, nicht zu schnell": "Scherzo. Kräftig, nicht zu schnell",
        "Symphony no. 5 in C-sharp minor: IV. Adagietto. Sehr langsam": "Adagietto. Sehr langsam",
        "Symphony no. 5 in C-sharp minor: V. Rondo-Finale. Allegro – Allegro giocoso. Frisch": "Rondo-Finale. Allegro – Allegro giocoso. Frisch",
    },
    # Die Walküre, WWV 86B
    "a87e8996-da9e-49a8-80f2-c5d8342b67e6": {
        # Named by its whole title, as its parent's isn't found at its start (see NOW),
        # and read as "<Work>: <Part>"
        "Excerpt from Die Walküre, WWV 86B: Akt III, Scene I, Walkürenritt": "Akt III, Scene I, Walkürenritt",
        "Excerpt from Die Walküre, WWV 86B: Akt III, Scene III, Wotans Abschied und Feuerzauber": "Akt III, Scene III, Wotans Abschied und Feuerzauber",
    },
}

# fmt: on
