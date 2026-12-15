"""Kern gegen Handrechnung (DEMO-PLAYBOOK §1b): der Gang aus sieben Feldern (Labyrinth 4 x 4, 25 % Regale, Zufalls-Seed 422, ohne Rutschen, T = 32), mit Brüchen nachgerechnet.

Regale (1) und freie Felder (0), Zeile 0 oben:
    1 0 0 0      Zustände 0 bis 6: 0 = (0,1), 1 = (0,2), 2 = (0,3) Ziel, 3 = (1,0), 4 = (1,1), 5 = (2,0), 6 = (3,0) Start
    0 0 1 1      Experte: 6 N, 5 N, 3 O, 4 N, 0 O, 1 O: sechs Schritte, Rückgabe -5 + 9 = 4
    0 1 0 0      Eine Tabelle ohne die Beschriftung von Feld 4 wählt dort jede Richtung mit 1/4 und braucht im Mittel E = 5 Schritte bis Feld 0 (E = 1/4 + 1/4 (2 + E) + 1/2 (1 + E))
    0 1 0 0
Dazu: die Kerne sind Kopien der Stücke (bis auf das Präfix gleich), die Läufe des Experten ziehen aus dem festen Strom, und die Messung ist deterministisch."""

from fractions import Fraction as F
from pathlib import Path

import pytest

import bewertung as B
import dagger as D
import ivw_algorithm as A
import ivw_constants as C
from lerner import lerne

N, O = 0, 1
ROOT = Path(__file__).resolve().parent.parent
SCHWESTER = ROOT.parent / "demo-menge-demo"


@pytest.fixture(scope="module")
def klein():
    return D.baue_labyrinth(4, 25, 422, 0)


def test_der_gang_hat_sieben_felder_und_den_handgerechneten_experten(klein):
    lab = klein.lab
    assert lab.wand.astype(int).tolist() == [[1, 0, 0, 0], [0, 0, 1, 1], [0, 1, 0, 0], [0, 1, 0, 0]]
    assert lab.zellen == ((0, 1), (0, 2), (0, 3), (1, 0), (1, 1), (2, 0), (3, 0)) and (lab.start, lab.ziel, klein.T) == (6, 2, 32)
    assert klein.aktion.tolist() == [O, O, N, O, N, N, N]
    assert B.rueckgabe(lab, klein.experte, klein.T) == pytest.approx(4.0)


def test_tabelle_ohne_feld_4_gegen_die_handrechnung_mit_bruechen(klein):
    daten = [(6, N), (5, N), (3, O), (0, O), (1, O)]
    politik = lerne(klein.lab, daten, "Tabelle", 0)
    assert politik[4].tolist() == [0.25] * 4
    bew = B.bewerte(klein.lab, politik, klein.aktion, klein.experte, klein.T)
    M = {6: {5: F(1)}, 5: {3: F(1)}, 3: {4: F(1)}, 4: {0: F(1, 4), 3: F(1, 4), 4: F(1, 2)}, 0: {1: F(1)}, 1: {2: F(1)}, 2: {2: F(1)}}
    d, J = {6: F(1)}, F(0)
    for _ in range(klein.T):
        neu = {}
        for s, w in d.items():
            if s == 2:
                neu[2] = neu.get(2, F(0)) + w
                continue
            for t, p in M[s].items():
                neu[t] = neu.get(t, F(0)) + w * p
                J += w * p * (9 if t == 2 else -1)
        d = neu
    assert bew.rueckgabe_lerner == pytest.approx(float(J), abs=1e-12)
    assert bew.regret == pytest.approx(float(4 - J), abs=1e-12) and 4.014 < bew.regret < 4.015


def test_erwartete_schritte_auf_dem_fehlenden_feld_sind_fuenf():
    E = (F(1, 4) + F(2, 4) + F(1, 2)) / (1 - F(1, 4) - F(1, 2))
    assert E == 5 and 4 - (-(3 + E + 2) + 10) == 4


def test_ohne_rutschen_liefert_jeder_lauf_denselben_weg_und_mit_rutschen_nicht_immer(klein):
    laeufe = D.experten_laeufe(klein, 422, 5)
    assert laeufe[0] == [(6, N), (5, N), (3, O), (4, N), (0, O), (1, O)] and all(l == laeufe[0] for l in laeufe)
    inst = D.baue_labyrinth(10, 22, 100003, 10)
    assert len({tuple(l) for l in D.experten_laeufe(inst, 100003, 8)}) > 1


def test_die_vier_verfahren_nehmen_die_ersten_laeufe_desselben_stroms():
    """A, B und D sind Klonen mit den ersten 1, 11 und 55 Läufen; die Paare von A und B passen zu diesen Läufen."""
    inst = D.baue_labyrinth(10, 22, 100003, 10)
    laeufe = D.experten_laeufe(inst, 100003, C.LAUEFE_D)
    z = A.labyrinth_ergebnis(inst, 100003, "Tabelle", 0)
    assert z["a_paare"] == sum(len(l) for l in laeufe[:1]) and z["b_paare"] == sum(len(l) for l in laeufe[:11])
    assert z["c_paare"] >= z["a_paare"]


def test_menge_messen_ist_deterministisch_und_zaehlt_ausfaelle_ueber_fuenf():
    m1 = A.menge_messen(10, 0, 100000, anzahl=3)
    m2 = A.menge_messen(10, 0, 100000, anzahl=3)
    assert m1 == m2 and m1["labyrinthe"] == 3
    for v in "abcd":
        assert m1[v]["regret"] >= 0 and 0 <= m1[v]["ausfaelle"] <= 3


def test_die_kerne_sind_kopien_der_schwester_demo_bis_auf_das_praefix():
    if not SCHWESTER.exists():
        pytest.skip("Schwester-Ordner fehlt")
    for datei in ("labyrinth.py", "experte.py", "lerner.py", "bewertung.py", "dagger.py"):
        eigen = (ROOT / datei).read_text(encoding="utf-8").replace("ivw_", "dmn_")
        fremd = (SCHWESTER / datei).read_text(encoding="utf-8")
        assert eigen == fremd, datei
    assert (ROOT / "ivw_rng.py").read_text(encoding="utf-8").replace("ivw_", "dmn_") == (SCHWESTER / "dmn_rng.py").read_text(encoding="utf-8")
