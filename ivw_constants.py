"""Konstanten: Regler-Grenzen, feste Annahmen, Farben und Presets der Demo „Imitation Learning: Welches Verfahren bei welcher Datenlage?“."""

SEED_MAX, DEFAULT_SEED = 999999, 55

# --- Fragebogen (Eingaben der Regel) ----------------------------------------------------------------------------------------------------------
# Lerner als Index (Permalink = Zahl): 0 Tabelle, 1 1-NN, 2 Baum Tiefe 3, 3 Baum Tiefe 5, 4 anderer Lerner, der nicht jede Beschriftung der Demonstrationen trifft (Logit, tiefer Baum, Netz)
LERNER_MIN, LERNER_MAX, DEFAULT_LERNER = 0, 4, 0
LERNER_NAMEN = ("Tabelle", "1-NN", "Baum, Tiefe 3", "Baum, Tiefe 5", "anderer Lerner")
# die vier im Labyrinth gemessenen Lerner: (Name, Art, Tiefe) für lerner.lerne
LERNER_LABYRINTH = {0: ("Tabelle", "Tabelle", 0), 1: ("1-NN", "1-NN", 0), 2: ("Baum, Tiefe 3", "Baum", 3), 3: ("Baum, Tiefe 5", "Baum", 5)}
RUTSCHEN_MIN, RUTSCHEN_MAX, DEFAULT_RUTSCHEN = 0, 20, 10     # Rutschwahrscheinlichkeit in Prozent: streuen die Demonstrationen? (0 = nein)

# --- Messreihen --------------------------------------------------------------------------------------------------------------------------------
GROESSE, REGAL = 10, 22                                       # fest: 10 × 10 mit 22 % Regalen, wie in den Stücken 1 bis 6
MENGE_GROESSE = 40                                            # Labyrinthe je Menge
MENGEN_RUECKSCHAU = (100000, 200000, 300000)                  # die Mengen der Stücke 3 und 4 (je 40 Labyrinthe ab diesem Zufalls-Seed)
MENGEN_FRISCH = (400000, 500000, 600000)                      # neue Mengen: in keinem Labyrinth-Stück benutzt (Stück 10 nutzt 500000 und 600000 als Seed-Starts für Dispatching-Instanzen)
LAUEFE_A, LAUEFE_B, LAUEFE_D = 1, 11, 55                      # Läufe des Experten: ein Lauf; 1 + 10 Runden (das Budget von DAgger nach zehn Runden); 55 (Ende der Lernkurven in Stück 4)
RUNDEN_DAGGER = 10
DEMO_SEED_VERSATZ = 1_000_000                                 # die Läufe des Experten ziehen aus Zufalls-Seed + Versatz (derselbe Strom wie in den Stücken 1 bis 4)
LAUF_SEED_VERSATZ = 2_000_000                                 # die Läufe des Lerners (DAgger) ziehen aus Zufalls-Seed + doppeltem Versatz
GLEICH_TOL = 1e-9                                             # Regrets, die sich um weniger unterscheiden, gelten als gleich
FRISCH_RUTSCHEN = (5, 15)                                     # Vorhersage 2: neue Rutschwerte (in Stück 4 war Klonen bei 5 % schon gemessen, bei 15 % nicht; die Mengen und die DAgger-Läufe sind neu)

HINWEIS_VORHERSAGE2 = ("Nicht robust: Der Vorsprung der Regel gegen „immer mehr Demos“ beim Regret (6 gegen 5 Zellen) gilt nur für die Einstufung nach Bereichen. "
                       "Je Menge gepaart gezählt (ein Verfahren liegt vorn, wenn es in allen drei Mengen besser ist) trifft die Regel 4, „immer mehr Demos“ 5 und „immer DAgger“ 3 Zellen; nach den Mittelwerten über die drei Mengen 4, 4 und 4. "
                       "Bei den Ausfällen liegt nach den Bereichen eine feste Strategie vor der Regel (5 gegen 4), je Menge gepaart und nach den Mittelwerten keine (4, 4 und 4). Vor „immer Klonen“ (0) liegt die Regel in allen drei Zählweisen.")
BAENDER_DATEI = "ivw_bands.json"                             # übernommene Zahlen der Stücke (Quelle je Zeile)
MESSUNG_DATEI = "ivw_messreihe.json"                          # mit den Kernen dieser Demo gerechnet (ivw_messung.py)

# Namen der Schwester-Demos (Ordner im Projects-Ordner und Streamlit-Adresse)
STUECKE = {
    1: ("verhaltensklonen-demo", "Verhaltensklonen"),
    2: ("verteilungsverschiebung-demo", "Verteilungsverschiebung"),
    3: ("dagger-demo", "DAgger"),
    4: ("demo-menge-demo", "Wie viele Demonstrationen reichen?"),
    5: ("kausale-verwechslung-demo", "Kausale Verwechslung"),
    6: ("vielgestalter-experte-demo", "Vielgestalter Experte"),
    7: ("rueckschluss-ziel-demo", "Rückschluss aufs Ziel"),
    8: ("maximale-entropie-demo", "Maximale Entropie"),
    9: ("verteilungsabgleich-demo", "Verteilungsabgleich"),
    10: ("dispatching-nachahmen-demo", "Dispatching aus optimalen Plänen nachahmen"),
}

COLOR_KLONEN = "#4c78a8"
COLOR_MEHR = "#7fa6cf"
COLOR_DAGGER = "#2F6B65"
COLOR_LERNER = "#C0392B"
COLOR_UNBEKANNT = "#8a8a8a"
COLOR_LINE = "#4c78a8"

# --- Einstellungen der Seitenleiste ------------------------------------------------------------------------------------------------------------
DEFAULT_ABFRAGEN, DEFAULT_MODELL, DEFAULT_VIELGESTALTIG, DEFAULT_HINWEIS = True, False, False, False
DEFAULT_LERNER = 0
PORT_LOKAL = 9596                                             # nur für den lokalen Start (README); die App liest den Port von außen

PRESETS = {
    "Tabelle mit Rutschen (Voreinstellung)": {"rutschen": 10, "abfragen": True, "lerner": 0, "modell": False, "vielgestaltig": False, "hinweis": False},
    "Tabelle ohne Rutschen": {"rutschen": 0, "abfragen": True, "lerner": 0, "modell": False, "vielgestaltig": False, "hinweis": False},
    "Baum Tiefe 5 ohne Rutschen": {"rutschen": 0, "abfragen": True, "lerner": 3, "modell": False, "vielgestaltig": False, "hinweis": False},
    "Baum Tiefe 5 mit Rutschen": {"rutschen": 10, "abfragen": True, "lerner": 3, "modell": False, "vielgestaltig": False, "hinweis": False},
    "Planungsproblem: anderer Lerner": {"rutschen": 0, "abfragen": True, "lerner": 4, "modell": False, "vielgestaltig": False, "hinweis": False},
    "Hinweis im Eingang (Tabelle, Rutschen)": {"rutschen": 10, "abfragen": True, "lerner": 0, "modell": False, "vielgestaltig": False, "hinweis": True},
    "Modell bekannt (Tabelle, Rutschen)": {"rutschen": 10, "abfragen": True, "lerner": 0, "modell": True, "vielgestaltig": False, "hinweis": False},
}
PRESET_HELP = {
    "Tabelle mit Rutschen (Voreinstellung)": "Die Demonstrationen streuen, die Tabelle trifft jede Beschriftung: Die Regel empfiehlt mehr Läufe des Experten statt DAgger.",
    "Tabelle ohne Rutschen": "Ohne Rutschen läuft der Experte immer denselben Weg, und die Tabelle trifft jede Beschriftung: wenige Läufe reichen.",
    "Baum Tiefe 5 ohne Rutschen": "Der flache Baum trifft nicht jede Beschriftung und der Experte ist abfragbar: Die Regel empfiehlt DAgger (gemessen in den Stücken 3 und 4).",
    "Baum Tiefe 5 mit Rutschen": "Der Fall, in dem die Regel nicht durchweg getroffen hat: Sie sagt „Lerner wechseln“; gemessen lag bei den frischen Zellen mit Bäumen und Rutschen bei den Ausfällen DAgger oder mehr Läufe vorn, beim Regret in zwei von vier (Karte der Zellen unten).",
    "Planungsproblem: anderer Lerner": "Ein Lerner, der in diesem Labyrinth nicht gemessen ist (Stück 10: Dispatching mit Logit und Bäumen): Die Regel überträgt das Labyrinth, ohne dass es ein Beleg wäre.",
    "Hinweis im Eingang (Tabelle, Rutschen)": "Ein Merkmal im Eingang hängt mit der Aktion zusammen, ohne sie zu verursachen (Stück 5): Das Hauptverfahren bleibt, der Zusatz sagt, was gemessen ist.",
    "Modell bekannt (Tabelle, Rutschen)": "Übergangsmodell bekannt (Stücke 7 bis 9): Das Hauptverfahren bleibt, der Zusatz nennt die Messungen und ihre Grenzen.",
}
