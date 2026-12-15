"""Die Regel: welches Verfahren bei welcher Datenlage? Reine Funktionen, ohne Streamlit.

**Seit der Messung der frischen Zellen unverändert** (Vorhersage 2): `hauptverfahren`, `ergebnis`, `beziehung` und `lerner_trifft_demos` tragen eine Prüfsumme (`regel_pruefsumme`),
die das Messskript im Moment der Messung zusammen mit den frischen Messungen speichert; ein Test vergleicht beide. Das belegt, dass diese vier Funktionen seit der Messung gleich sind, nicht die Reihenfolge davor.
Wer eine dieser Funktionen nach der Messung ändert, ändert die Regel nachträglich.
Die Zusätze (`zusaetze`, `grenzen`) sind Auskunft zu den Fragen 3 bis 5 und zur Reichweite; sie sagen kein Hauptverfahren voraus und zählen in keiner Trefferzählung.

Die Regel liest nur drei der fünf Fragen: ob die Demonstrationen streuen, ob der Lerner jede Beschriftung der Demonstrationen trifft und ob der Experte abgefragt werden kann.
Die Fragen 3 bis 5 (Modell bekannt, Experte vielgestaltig, Hinweis im Eingang) ändern das Hauptverfahren nicht, sondern bekommen Zusätze mit der Quelle und der Angabe,
ob die Aussage gemessen ist. Gemessen ist im Labyrinth gegen die Tabelle, mit Rutschen 0 bis 20 %, nicht für beliebige Lerner."""

import hashlib
import inspect
from dataclasses import dataclass

import ivw_constants as C

KLONEN = "klonen"
MEHR_DEMOS = "mehr_demos"
DAGGER = "dagger"
LERNER_WECHSELN = "lerner_wechseln"      # als Ergebnis gelesen: kein Verfahren liegt außerhalb der Streuung der drei Mengen vorn
LABELS = (KLONEN, MEHR_DEMOS, DAGGER, LERNER_WECHSELN)
LABEL_NAMEN = {
    KLONEN: "Verhaltensklonen mit wenigen Läufen",
    MEHR_DEMOS: "Verhaltensklonen mit mehr Demonstrationen",
    DAGGER: "DAgger (der Experte beschriftet die Zustände des Lerners)",
    LERNER_WECHSELN: "Lerner oder Merkmale wechseln",
}
LABEL_KURZ = {KLONEN: "Klonen", MEHR_DEMOS: "mehr Demos", DAGGER: "DAgger", LERNER_WECHSELN: "Lerner wechseln"}

VORN, GLEICHAUF, HINTEN = "vorn", "gleichauf", "hinten"


@dataclass(frozen=True)
class Datenlage:
    streuen: bool = False          # Frage 1: Rauschen in den Übergängen (Rutschen): die Läufe des Experten zeigen nicht immer denselben Weg
    abfragen: bool = False         # Frage 2: der Experte kann weitere Zustände beschriften
    trifft_demos: bool = True      # der Lerner trifft jede Beschriftung der Demonstrationen (Tabelle, 1-NN); flache Bäume und andere Lerner nicht immer
    modell: bool = False           # Frage 3: Übergangsmodell und Belohnung bekannt oder rückrechenbar
    vielgestaltig: bool = False    # Frage 4: der Experte wählt zwischen gleich guten Wegen
    hinweis: bool = False          # Frage 5: ein Merkmal im Eingang hängt mit der Aktion zusammen, ohne sie zu verursachen


def lerner_trifft_demos(lerner: int) -> bool:
    """Tabelle und 1-NN treffen jede Beschriftung der Demonstrationen (Stück 1 und 4), flache Bäume und jeder andere Lerner nicht immer (Stück 3: Weg des Experten fehlerfrei gelernt in 8 bzw. 26 von 40 Labyrinthen)."""
    return lerner in (0, 1)


# ------------------------------------------------------------------------------------------------------------------------------------- Regel (Prüfsumme)

def hauptverfahren(d: Datenlage) -> str:
    """Das empfohlene Hauptverfahren, in dieser Reihenfolge:
    1. Der Lerner trifft jede Beschriftung und die Demonstrationen streuen nicht: Klonen mit wenigen Läufen.
    2. Er trifft jede Beschriftung und die Demonstrationen streuen: Klonen mit mehr Demonstrationen.
    3. Er trifft nicht jede Beschriftung, die Demonstrationen streuen: Lerner oder Merkmale wechseln.
    4. Er trifft nicht jede Beschriftung, sie streuen nicht, der Experte ist abfragbar: DAgger; sonst Lerner oder Merkmale wechseln."""
    if d.trifft_demos:
        return MEHR_DEMOS if d.streuen else KLONEN
    if d.streuen:
        return LERNER_WECHSELN
    return DAGGER if d.abfragen else LERNER_WECHSELN


def beziehung(x, y, tol: float = C.GLEICH_TOL) -> str:
    """Wie liegt x gegen y (kleiner ist besser, je Menge ein Wert)? „vorn“, wenn der größte Wert von x unter dem kleinsten von y liegt, „hinten“ im umgekehrten Fall, sonst „gleichauf“.
    Eine Einstufung dieser Demo (wie in Stück 10), kein Test."""
    if max(x) < min(y) - tol:
        return VORN
    if min(x) > max(y) + tol:
        return HINTEN
    return GLEICHAUF


def ergebnis(a, b, c, a_ausfaelle) -> str:
    """Welches Verfahren war in einer Zelle das beste? a = Klonen mit einem Lauf, b = Klonen mit gleich vielen Läufen wie DAgger, c = DAgger; je Menge ein Wert desselben Maßes.
    a_ausfaelle = Zahl der Ausfälle von a je Menge.
    1. DAgger vorn vor b: „dagger“. 2. Sonst b vorn vor a: „mehr_demos“. 3. Sonst, wenn a in keiner Menge einen Ausfall hat: „klonen“. 4. Sonst „lerner_wechseln“ (nichts hilft)."""
    if beziehung(c, b) == VORN:
        return DAGGER
    if beziehung(b, a) == VORN:
        return MEHR_DEMOS
    if all(x == 0 for x in a_ausfaelle):
        return KLONEN
    return LERNER_WECHSELN


def regel_pruefsumme() -> str:
    """SHA-256 über den Quelltext der vier Funktionen der Regel."""
    quelle = "\n".join(inspect.getsource(f) for f in (lerner_trifft_demos, hauptverfahren, beziehung, ergebnis))
    return hashlib.sha256(quelle.encode("utf-8")).hexdigest()


# ------------------------------------------------------------------------------------------------------------------------------------- Zählung

def treffer(vorhergesagt: str, gemessen: str) -> bool:
    return vorhergesagt == gemessen


def zaehle(zeilen) -> dict:
    """Trefferzählung über Zeilen {vorhersage, ergebnis_regret, ergebnis_ausfaelle}: die Regel gegen die festen Strategien „immer Klonen“, „immer mehr Demos“ und „immer DAgger“ (dieselbe Zählung).
    Ein Maß ohne Ergebnis in der Quelle (None) zählt nicht mit. Rückgabe {strategie: {"regret": k, "zellen_regret": m, "ausfaelle": k, "zellen_ausfaelle": m}}."""
    strategien = {"Regel": lambda z: z["vorhersage"], "immer Klonen": lambda z: KLONEN, "immer mehr Demos": lambda z: MEHR_DEMOS, "immer DAgger": lambda z: DAGGER}
    mit_regret = [z for z in zeilen if z["ergebnis_regret"] is not None]
    mit_ausfaelle = [z for z in zeilen if z["ergebnis_ausfaelle"] is not None]
    aus = {}
    for name, wahl in strategien.items():
        aus[name] = {"regret": sum(1 for z in mit_regret if treffer(wahl(z), z["ergebnis_regret"])), "zellen_regret": len(mit_regret),
                     "ausfaelle": sum(1 for z in mit_ausfaelle if treffer(wahl(z), z["ergebnis_ausfaelle"])), "zellen_ausfaelle": len(mit_ausfaelle)}
    return aus


# ------------------------------------------------------------------------------------------------------------------------------------- Zusätze (Auskunft)

@dataclass(frozen=True)
class Zusatz:
    frage: int            # 3, 4 oder 5
    text: str
    quelle: str           # Stück und Zeile der Befundtabelle
    gemessen: bool        # gemessen in den Stücken (mit den dort genannten Voraussetzungen) oder nicht gemessen


def zusaetze(d: Datenlage) -> list:
    """Auskunft zu den Fragen 3 bis 5 (ändert das Hauptverfahren nicht). Jede Aussage ist in `tests/test_claims.py` an die Quelle gebunden."""
    z = []
    if d.hinweis:
        z.append(Zusatz(5, "Prüfauftrag: den Lerner einmal mit und einmal ohne das verdächtige Merkmal anpassen und den Regret im Betrieb vergleichen. Auf den Trainingsdemonstrationen (N = 3) trafen Tabelle und 1-NN sie mit und ohne Hinweis vollständig; "
                           "auf frischen Demonstrationen sank die Trefferquote der Tabelle mit dem Schrittzähler von 0,93 auf 0,65, mit der letzten Aktion nur auf 0,89.", "Stück 5, Zeile „Trefferquote“", True))
        if d.trifft_demos and d.streuen:
            z.append(Zusatz(5, "Gemessen (Rutschen 10 %, 40 Labyrinthe): Der Hinweis schadete der Tabelle bei beiden Hinweisarten (letzte Aktion bis N = 21, Schrittzähler bei allen fünf N) und dem 1-NN mit dem Schrittzähler (bei Gewicht 1 des Hinweises; bei N = 3 schadete er mit den Gewichten 0,1 und 0,5 nicht); "
                               "beim 1-NN mit der letzten Aktion war der Effekt nicht klar. Empfehlung: das Merkmal weglassen; mehr Läufe oder DAgger brachten den Regret mit Schrittzähler nicht auf den Wert ohne Hinweis.",
                            "Stück 5, Zeilen zur Tabelle, zum 1-NN und zu den Abhilfen", True))
        if d.trifft_demos and not d.streuen:
            z.append(Zusatz(5, "Ohne Rutschen blieb der Schaden bei der Tabelle im Einsatz unsichtbar (Regret 0 mit und ohne Hinweis), obwohl sie dem Hinweis folgte; erst ein Eingriff (den Hinweis zufällig setzen) zeigt es.",
                            "Stück 5, Zeile „Ohne Rutschen“", True))
        if not d.trifft_demos:
            z.append(Zusatz(5, "Bei den flachen Bäumen (Tiefe 3, 5, 8) war der Effekt des Hinweises in allen gemessenen Fällen nicht klar (Rutschen 10 %); das ist keine Aussage über andere Lerner.", "Stück 5, Zeile „Bäume“", True))
    if d.vielgestaltig:
        if d.trifft_demos and not d.streuen:
            z.append(Zusatz(4, "Abweichung vom Experten ist kein Fehler: Ohne Rutschen hatten Tabelle, 1-NN, Mischer und Mittler bei jedem der vier gemessenen Experten Regret 0, obwohl die Tabelle in vielen Labyrinthen von der Richtung des deterministischen Experten abwich.",
                            "Stück 6, Zeilen „Ohne Rutschen: Tabelle, 1-NN, Mischer, Mittler?“ und „Regret 0 trotz Abweichung?“", True))
        if not d.trifft_demos and not d.streuen:
            z.append(Zusatz(4, "Beim Baum Tiefe 5 stieg der Regret ohne Rutschen mit der Zahl der Läufe, wenn der Experte je Lauf eine feste Rangfolge wählt oder sie je Schritt wechselt: mehr Läufe sind dann kein Ausweg.",
                            "Stück 6, Zeile „Ohne Rutschen: Baum Tiefe 5“", True))
        if d.abfragen and not d.streuen:
            z.append(Zusatz(4, "Beschriftet der Experte bei DAgger zufällig unter den gleich guten Richtungen, lag DAgger nach zehn Runden bei der Tabelle ohne Rutschen hinter dem Klonen und beim Baum Tiefe 5 vor dem Klonen (zwei Mengen); "
                               "mit der festen Beschriftungsregel gelten die Zahlen von Stück 3.", "Stück 6, Zeilen zu DAgger mit zufälliger Beschriftung", True))
        if d.streuen:
            z.append(Zusatz(4, "Mit Rutschen gab es kaum Gleichstände (in der Haupt-Menge im Mittel 0,8 bis 0,875 Felder je Labyrinth, Hold-out 0,6 bis 0,7, gegen 33,8 bzw. 34,4 ohne Rutschen); mit 10 % Rutschen fiel die Lernkurve der Tabelle bei jedem der vier Experten.",
                            "Stück 6, Zeilen „Wie viele Gleichstände gibt es?“ und „Mit Rutschen 10 %: Tabelle (alle vier Experten)“", True))
    if d.modell:
        if d.streuen and d.trifft_demos:
            z.append(Zusatz(3, "Mit bekanntem Übergangsmodell lagen im mittleren Regret unter dem Klonen der Tabelle: der Rückschluss auf das Ziel (Mindestrand) bei 1 bis 21 Läufen mit Rutschen 10 und 20 %, die Maximale Entropie (harte Politik, Merkmal „Schritt“, das zum Schrittteil der wahren Belohnung passt) bei 1, 5 und 21 Läufen mit Rutschen 10 %, "
                               "der Verteilungsabgleich (harte Politik) in allen 27 Zellen (Rutschen 5, 10, 20 % und 1 bis 55 Läufe). Die weichen Politiken lagen bei der Maximalen Entropie bei 5 und 21 Läufen und beim Abgleich bei 10 % ab 13 Läufen über dem Klonen. "
                               "Das ist kein fairer Wettkampf (das Klonen braucht das Modell nicht) und nur gegen die Tabelle gemessen.",
                            "Stück 7, 8 und 9, Befundtabellen", True))
        if not d.streuen:
            z.append(Zusatz(3, "Ohne Rutschen war nichts zu gewinnen: Das Klonen erreichte schon mit einem Lauf den Regret 0 (Stück 7 und 9).", "Stück 7, Zeile „Ohne Rutschen, ein Lauf“; Stück 9, Zeile „Ohne Rutschen?“", True))
        if not d.trifft_demos:
            z.append(Zusatz(3, "Gegen das Klonen mit flachem Baum, mit 1-NN oder gegen DAgger sind Rückschluss, Maximale Entropie und Abgleich nicht gemessen.", "Stück 7 bis 9: Vergleich nur gegen die Tabelle", False))
    return z


def grenzen(d: Datenlage) -> list:
    """Wo die Empfehlung nicht gemessen ist (deterministisch aus den Antworten)."""
    g = ["Gemessen ist im Labyrinth (10 × 10, 22 % Regale, Rutschen 0 bis 20 %, ein Experte, vier Lerner) und in einem Planungsproblem (Dispatching auf einer Maschine, Stück 10); andere Aufgaben und andere Experten sind nicht untersucht."]
    if not d.trifft_demos:
        g.append("Für Lerner außer Tabelle, 1-NN und flachem Baum gibt es nur das Planungsproblem als Messung (Logit und Bäume, dort ohne Rutschen); die Regel überträgt das Labyrinth dorthin, ohne dass es ein Beleg dafür wäre.")
    if d.streuen and not d.trifft_demos and d.abfragen:
        g.append("Mit Rutschen und flachem Baum sagt die Regel „Lerner wechseln“. Nachträglich gemessen (Baum Tiefe 3 und 5, Rutschen 5, 10 und 15 %, sechs Zellen; Karte der Zellen unten): "
                 "DAgger lag bei den Ausfällen in 4 von 6 Zellen vorn, im Regret (Einstufung nach Bereichen über drei Mengen) nur in 1 von 6; im Mittel über die drei Mengen lag DAgger im Regret in 4 von 6 Zellen unter Klonen mit 11 Läufen. "
                 "Das war nicht die Vorhersage der Regel und steht nicht in ihrer Trefferzählung.")
    if not d.abfragen:
        g.append("Ohne abfragbaren Experten ist keine Zelle gemessen: Alle gerechneten Zellen setzen voraus, dass der Experte abfragbar ist; die Empfehlung ist dort eine Folgerung der Regel.")
    if d.streuen:
        g.append("Rutschen sind nur von 5 bis 20 % gemessen; ein anderes Rauschen in den Übergängen oder ein Experte, der sich irrt, ist nicht untersucht.")
    return g


# ------------------------------------------------------------------------------------------------------------------------------------- Empfehlung

@dataclass(frozen=True)
class Empfehlung:
    label: str
    grund: str
    stuetzen: tuple        # Zellen-Ids, auf die sich die Zeile stützt
    zusaetze: tuple
    grenzen: tuple


GRUENDE = {
    KLONEN: "Der Lerner trifft jede Beschriftung und die Demonstrationen zeigen immer denselben Weg: wenige Läufe des Experten reichen (gemessen für Tabelle und 1-NN ohne Rutschen).",
    MEHR_DEMOS: "Die Demonstrationen streuen und der Lerner trifft jede Beschriftung: mit mehr Läufen des Experten stehen mehr Felder im Datensatz; DAgger lag bei der Tabelle hinter dem Klonen mit gleich vielen Läufen.",
    DAGGER: "Die Demonstrationen zeigen immer denselben Weg, der Lerner trifft aber nicht jede Beschriftung und der Experte ist abfragbar: DAgger lässt ihn die Zustände beschriften, in die der Lerner selbst gerät (eine Erklärung, keine Messgröße; gemessen lag DAgger bei den flachen Bäumen ohne Rutschen im Regret vorn, bei Tiefe 3 knapp, im Planungsproblem nur gleichauf).",
}
GRUND_LERNER_STREUEN = ("Die Demonstrationen streuen und der Lerner trifft nicht jede Beschriftung: Bei den flachen Bäumen mit Rutschen lag beim Regret in 3 von 6 gemessenen Zellen kein Verfahren außerhalb der Streuung vorn, in 2 mehr Läufe und in 1 DAgger "
                        "(Hypothese: der Lerner ist der Engpass); Lerner oder Merkmale wechseln.")
GRUND_LERNER_OHNE_ABFRAGE = "Ohne Rutschen ändern mehr Läufe den Datensatz nicht; ohne Abfragen ist in dieser Demo nichts gemessen, naheliegend ist ein anderer Lerner oder andere Merkmale (Hypothese; Tabelle und 1-NN hatten ohne Rutschen Regret 0)."
STUETZEN = {KLONEN: ("R1", "R2", "Q1"), MEHR_DEMOS: ("R5", "R6"), DAGGER: ("R4", "R3", "Q2"), LERNER_WECHSELN: ("R7", "R4")}


def empfehle(d: Datenlage) -> Empfehlung:
    label = hauptverfahren(d)
    if label == LERNER_WECHSELN:
        grund = GRUND_LERNER_STREUEN if d.streuen else GRUND_LERNER_OHNE_ABFRAGE
    else:
        grund = GRUENDE[label]
    return Empfehlung(label, grund, STUETZEN[label], tuple(zusaetze(d)), tuple(grenzen(d)))
