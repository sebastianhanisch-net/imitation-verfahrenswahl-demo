"""Jede Zahl der README (DEMO-PLAYBOOK §4): hier über dieselben Funktionen nachgerechnet wie in der App (ivw_evaluation).

Messbasis: `ivw_messreihe.json`, mit `ivw_messung.py` gerechnet (40 Labyrinthe je Menge, 10 × 10, 22 % Regale). Rückschau: Zufalls-Seeds ab 100000, 200000, 300000;
frisch: ab 400000, 500000, 600000. Verfahren A = Klonen mit 1 Lauf, B = Klonen mit 11 Läufen, C = DAgger nach zehn Runden, D = Klonen mit 55 Läufen."""

import json
from pathlib import Path

import pytest

import ivw_algorithm as A
import ivw_constants as C
import ivw_evaluation as ev
import ivw_rule as R

ROOT = Path(__file__).resolve().parent.parent
MESS = json.loads((ROOT / C.MESSUNG_DATEI).read_text(encoding="utf-8"))
ZEILEN = ev.alle_zeilen()
ZELLE = {z["id"]: z for z in ZEILEN}


def _zellen(gruppe):
    return ev.zaehlzeilen(gruppe, ZEILEN)


def test_die_messreihe_hat_die_geplante_form():
    assert MESS["rueckschau"]["mengen"] == list(C.MENGEN_RUECKSCHAU) and MESS["frisch"]["mengen"] == list(C.MENGEN_FRISCH)
    assert [(z["rutschen"], z["lerner"]) for z in MESS["rueckschau"]["zellen"]] == [(0, 0), (0, 1), (0, 2), (0, 3), (10, 0), (10, 1), (10, 3)]
    assert [(z["rutschen"], z["lerner"]) for z in MESS["frisch"]["zellen"]] == [(5, 0), (5, 1), (5, 2), (5, 3), (15, 0), (15, 1), (15, 2), (15, 3), (10, 2)]
    for gruppe in ("rueckschau", "frisch"):
        for z in MESS[gruppe]["zellen"]:
            assert [m["start"] for m in z["mengen"]] == MESS[gruppe]["mengen"] and all(m["labyrinthe"] == C.MENGE_GROESSE for m in z["mengen"])


def test_die_frischen_mengen_ueberlappen_keine_menge_der_rueckschau():
    alt = {s for start in C.MENGEN_RUECKSCHAU for s in range(start, start + C.MENGE_GROESSE)}
    neu = {s for start in C.MENGEN_FRISCH for s in range(start, start + C.MENGE_GROESSE)}
    assert not alt & neu and C.FRISCH_RUTSCHEN == (5, 15)


def test_d_ist_ein_lauf_mehr_als_b_und_b_ein_lauf_mehr_als_a_hat_dasselbe_budget_wie_dagger():
    assert (C.LAUEFE_A, C.LAUEFE_B, C.RUNDEN_DAGGER, C.LAUEFE_D) == (1, 11, 10, 55) and C.LAUEFE_B == C.LAUEFE_A + C.RUNDEN_DAGGER


# ----- Zählung (README, Abschnitt Befunde)

def test_zaehlung_rueckschau():
    z = R.zaehle(_zellen("rueckschau"))
    assert len(_zellen("rueckschau")) == 9
    assert (z["Regel"]["regret"], z["Regel"]["zellen_regret"], z["Regel"]["ausfaelle"], z["Regel"]["zellen_ausfaelle"]) == (8, 9, 7, 8)
    assert (z["immer Klonen"]["regret"], z["immer mehr Demos"]["regret"], z["immer DAgger"]["regret"]) == (3, 3, 3)
    assert (z["immer Klonen"]["ausfaelle"], z["immer mehr Demos"]["ausfaelle"], z["immer DAgger"]["ausfaelle"]) == (3, 2, 1)


def test_zaehlung_vorhersage2():
    zellen = _zellen("vorhersage2")
    assert [z["id"] for z in zellen] == [f"F{i}" for i in range(1, 9)]             # die Zusatzzelle F9 zählt nicht
    z = R.zaehle(zellen)
    assert (z["Regel"]["regret"], z["Regel"]["zellen_regret"], z["Regel"]["ausfaelle"], z["Regel"]["zellen_ausfaelle"]) == (6, 8, 4, 8)
    assert (z["immer Klonen"]["regret"], z["immer mehr Demos"]["regret"], z["immer DAgger"]["regret"]) == (0, 5, 1)
    assert (z["immer Klonen"]["ausfaelle"], z["immer mehr Demos"]["ausfaelle"], z["immer DAgger"]["ausfaelle"]) == (0, 5, 3)


def test_fehlschlaege_der_regel():
    fehl = {z["id"]: (z["vorhersage"], z["ergebnis_regret"], z["ergebnis_ausfaelle"]) for z in _zellen("vorhersage2")
            if z["vorhersage"] != z["ergebnis_regret"] or z["vorhersage"] != z["ergebnis_ausfaelle"]}
    assert fehl == {"F3": ("lerner_wechseln", "lerner_wechseln", "dagger"), "F4": ("lerner_wechseln", "dagger", "dagger"),
                    "F7": ("lerner_wechseln", "lerner_wechseln", "dagger"), "F8": ("lerner_wechseln", "mehr_demos", "mehr_demos")}


def test_die_zusatzzelle_f9_steht_in_der_karte_aber_nicht_in_der_zaehlung():
    f9 = ZELLE["F9"]
    assert (f9["rutschen"], f9["lerner"]) == (10, 2) and f9["gruppe"] == "vorhersage2"
    assert (f9["vorhersage"], f9["ergebnis_regret"], f9["ergebnis_ausfaelle"]) == ("lerner_wechseln", "lerner_wechseln", "dagger")


def test_tabelle_und_1nn_mit_rutschen():
    ids = ["R5", "R6", "F1", "F2", "F5", "F6"]
    for i in ids:
        z = ZELLE[i]
        assert z["lerner"] in (0, 1) and z["rutschen"] > 0
        assert (z["vorhersage"], z["ergebnis_regret"], z["ergebnis_ausfaelle"]) == ("mehr_demos",) * 3, i
        assert R.beziehung(z["werte"]["regret"]["b"], z["werte"]["regret"]["a"]) == R.VORN and R.beziehung(z["werte"]["ausfaelle"]["b"], z["werte"]["ausfaelle"]["a"]) == R.VORN
        assert z["beziehung_c_b"]["regret"] != R.VORN and z["beziehung_c_b"]["ausfaelle"] != R.VORN
    assert [ZELLE[i]["beziehung_c_b"]["regret"] for i in ids].count(R.HINTEN) == 4


def test_ohne_rutschen_tabelle_und_1nn():
    for i in ("R1", "R2"):
        z = ZELLE[i]
        for v in "abc":
            assert z["werte"]["regret"][v] == [0.0, 0.0, 0.0] and z["werte"]["ausfaelle"][v] == [0, 0, 0]
        assert z["ergebnis_regret"] == z["ergebnis_ausfaelle"] == "klonen"


def test_ohne_rutschen_flache_baeume():
    r4, r3 = ZELLE["R4"], ZELLE["R3"]
    assert (r4["ergebnis_regret"], r4["ergebnis_ausfaelle"]) == ("dagger", "dagger")
    assert (r3["ergebnis_regret"], r3["ergebnis_ausfaelle"]) == ("dagger", "lerner_wechseln")
    assert max(r3["werte"]["regret"]["c"]) == pytest.approx(39.5) and min(r3["werte"]["regret"]["b"]) == pytest.approx(39.55)
    assert max(r3["werte"]["ausfaelle"]["c"]) == 22 and min(r3["werte"]["ausfaelle"]["b"]) == 22


def test_mit_rutschen_flache_baeume():
    ids = ["R7", "F3", "F4", "F7", "F8", "F9"]
    assert all(ZELLE[i]["lerner"] in (2, 3) and ZELLE[i]["rutschen"] > 0 and ZELLE[i]["vorhersage"] == "lerner_wechseln" for i in ids)
    regret = [ZELLE[i]["ergebnis_regret"] for i in ids]
    ausf = [ZELLE[i]["ergebnis_ausfaelle"] for i in ids]
    assert (regret.count("dagger"), regret.count("mehr_demos"), regret.count("lerner_wechseln")) == (1, 2, 3)
    assert (ausf.count("dagger"), ausf.count("mehr_demos"), ausf.count("lerner_wechseln")) == (4, 1, 1)


def test_planungsproblem_sechs_zellen():
    v1 = ev.zeilen_der_gruppe("vorhersage1", ZEILEN)
    assert len(v1) == 6 and all(z["vorhersage"] == "dagger" for z in v1)
    assert ev.zaehlung_v1(v1) == {"vorn": 0, "gleichauf": 6, "hinten": 0, "zellen": 6}
    assert R.beziehung([0.156, 0.179], [0.154, 0.199]) == R.GLEICHAUF          # Logit, 20 Instanzen: die Bereiche überlappen


def test_die_zusatzzahlen_der_grenzen_stehen_in_der_messung():
    """In `ivw_rule.grenzen` steht: DAgger bei den Ausfällen in 4 von 6 Zellen vorn, im mittleren Regret in 1 von 6 (Bäume mit Rutschen)."""
    text = " ".join(R.grenzen(R.Datenlage(streuen=True, abfragen=True, trifft_demos=False)))
    assert "4 von 6" in text and "1 von 6" in text
    ids = ["R7", "F3", "F4", "F7", "F8", "F9"]
    assert sum(ZELLE[i]["ergebnis_ausfaelle"] == "dagger" for i in ids) == 4 and sum(ZELLE[i]["ergebnis_regret"] == "dagger" for i in ids) == 1


# ----- Gegenprobe

@pytest.mark.parametrize("g", ev.GEGENPROBEN, ids=lambda g: g.zid)
def test_gegenprobe_stimmt_mit_stuecken_3_und_4(g):
    menge = A.menge_messen(g.rutschen, g.lerner, C.MENGEN_RUECKSCHAU[0])
    zeilen = ev.vergleich_gegenprobe(g, menge)
    assert all(z["gleich"] for z in zeilen) and len(zeilen) == 4
    assert ev.verdict_gegenprobe(zeilen)[0] == "success"
    # dieselbe Menge steht in der Messreihe der Rückschau, Wert für Wert
    gespeichert = MESS["rueckschau"]["zellen"][int(g.zid[1:]) - 1]["mengen"][0]
    # Ausfälle exakt, Regret bis auf die letzte Stelle der Gleitkommazahl (numpy/BLAS summieren je Plattform in anderer Reihenfolge; die Linux-CI lieferte …059 statt …057)
    for schluessel in "abcd":
        assert gespeichert[schluessel]["ausfaelle"] == menge[schluessel]["ausfaelle"], schluessel
        assert gespeichert[schluessel]["regret"] == pytest.approx(menge[schluessel]["regret"], rel=1e-9, abs=1e-9), schluessel


def test_die_zahlen_der_gegenprobe_stehen_in_den_readme_der_stuecke_3_und_4():
    dagger = ROOT.parent / "dagger-demo" / "README.md"
    menge = ROOT.parent / "demo-menge-demo" / "README.md"
    if not dagger.exists() or not menge.exists():
        pytest.skip("Schwester-Ordner fehlen")
    t3, t4 = dagger.read_text(encoding="utf-8"), menge.read_text(encoding="utf-8")
    assert "DAgger 23,25 → 8,85 → 10,65 → 5,40 → 0,00, Verhaltensklonen 23,25 in jeder Runde" in t3
    assert "DAgger 11,16 → 7,55 → 5,63 → 4,58 → 2,99, Verhaltensklonen 11,16 → 5,98 → 5,08 → 3,60 → 2,33" in t3
    assert "0,35" in t4 and "11,16" in t4
    z2, z4 = ev.GEGENPROBEN
    assert z2.erwartet["a"] == ("23,25", 13) and z2.erwartet["c"] == ("0,00", 0) and z4.erwartet["a"] == ("11,16", 38) and z4.erwartet["b"] == ("2,33", 1) and z4.erwartet["c"] == ("2,99", 7) and z4.erwartet["d"] == ("0,35", 0)


# ----- Robustheit der Zählung gegen die Einstufung (README, Befunde nach der unabhängigen Prüfung)

README = (ROOT / "README.md").read_text(encoding="utf-8")
TOL = 1e-9


def _rel_gepaart(x, y):
    """Je Menge gepaart (gleiche Labyrinthe): vorn, wenn x in allen Mengen kleiner ist, hinten, wenn in allen größer, sonst gleichauf."""
    if all(a < b - TOL for a, b in zip(x, y)):
        return R.VORN
    if all(a > b + TOL for a, b in zip(x, y)):
        return R.HINTEN
    return R.GLEICHAUF


def _rel_mittel(x, y):
    mx, my = sum(x) / len(x), sum(y) / len(y)
    return R.VORN if mx < my - TOL else R.HINTEN if mx > my + TOL else R.GLEICHAUF


def _ergebnis(zeile, mass, rel):
    w = zeile["werte"][mass]
    a_aus = [m["a"]["ausfaelle"] for m in zeile["mengen_roh"]]
    if rel(w["c"], w["b"]) == R.VORN:
        return R.DAGGER
    if rel(w["b"], w["a"]) == R.VORN:
        return R.MEHR_DEMOS
    return R.KLONEN if all(x == 0 for x in a_aus) else R.LERNER_WECHSELN


def _zaehlung(ids, mass, rel):
    erg = [(ZELLE[i]["vorhersage"], _ergebnis(ZELLE[i], mass, rel)) for i in ids]
    return (sum(v == e for v, e in erg), sum(e == R.KLONEN for _, e in erg), sum(e == R.MEHR_DEMOS for _, e in erg), sum(e == R.DAGGER for _, e in erg))


def test_vorhersage2_haengt_an_der_einstufung():
    """Regel, immer Klonen, immer mehr Demos, immer DAgger: nach Bereichen (README), je Menge gepaart und nach den Mittelwerten über die drei Mengen."""
    f = [f"F{i}" for i in range(1, 9)]
    assert _zaehlung(f, "regret", R.beziehung) == (6, 0, 5, 1) and _zaehlung(f, "ausfaelle", R.beziehung) == (4, 0, 5, 3)
    assert _zaehlung(f, "regret", _rel_gepaart) == (4, 0, 5, 3) and _zaehlung(f, "ausfaelle", _rel_gepaart) == (4, 0, 4, 4)
    assert _zaehlung(f, "regret", _rel_mittel) == (4, 0, 4, 4) and _zaehlung(f, "ausfaelle", _rel_mittel) == (4, 0, 4, 4)
    for text in ("Regel 4, immer Klonen 0, immer mehr Demos 5, immer DAgger 3", "nach den Mittelwerten über die drei Mengen 4, 0, 4, 4", "je Menge gepaart und nach den Mittelwerten 4, 0, 4, 4"):
        assert text in README, text
    for text in ("6 gegen 5", "4, 4 und 4", "(5 gegen 4)", "4, 4 und 4"):
        assert text in C.HINWEIS_VORHERSAGE2, text


def test_f8_dagger_liegt_im_mittel_vor_klonen_mit_11_laeufen_aber_in_zwei_mengen_dahinter():
    w = ZELLE["F8"]["werte"]["regret"]
    assert ev.zahl(sum(w["c"]) / 3) == "7,49" and ev.zahl(sum(w["b"]) / 3) == "8,00"
    assert sum(c > b for c, b in zip(w["c"], w["b"])) == 2 and ev.zahl(w["c"][2]) == "10,31" and ev.zahl(max(w["b"])) == "9,17"
    assert R.beziehung(w["c"], w["b"]) == R.GLEICHAUF and R.beziehung(w["b"], w["a"]) == R.VORN
    assert "7,49 gegen 8,00, in zwei der drei Mengen darüber" in README


def test_rueckschau_haengt_an_r3():
    """Bei einer Toleranz von 0,05 im Regret wird R3 gleichauf, und die Regel trifft 7 statt 8 von 9."""
    def rel(x, y):
        return R.beziehung(x, y, 0.05)
    treffer = sum(ZELLE[i]["vorhersage"] == _ergebnis(ZELLE[i], "regret", rel) for i in [f"R{k}" for k in range(1, 8)])
    treffer += sum(ZELLE[i]["vorhersage"] == ZELLE[i]["ergebnis_regret"] for i in ("Q1", "Q2"))
    assert treffer == 7 and R.zaehle(_zellen("rueckschau"))["Regel"]["regret"] == 8
    assert _ergebnis(ZELLE["R3"], "regret", R.beziehung) == R.DAGGER and _ergebnis(ZELLE["R3"], "regret", rel) == R.LERNER_WECHSELN
    assert "bei einer Toleranz von 0,05 im Regret wäre R3 gleichauf, und die Regel träfe 7 von 9" in README


def test_mit_rutschen_flache_baeume_im_mittel():
    """Im Mittel über die drei Mengen liegt DAgger unter Klonen mit 11 Läufen: Regret in 4 von 6 Zellen, Ausfälle in 6 von 6 (README und Grenzen)."""
    ids = ["R7", "F3", "F4", "F7", "F8", "F9"]
    w = lambda i, mass, v: sum(ZELLE[i]["werte"][mass][v]) / 3  # noqa: E731
    assert sum(w(i, "regret", "c") < w(i, "regret", "b") for i in ids) == 4
    assert sum(w(i, "ausfaelle", "c") < w(i, "ausfaelle", "b") for i in ids) == 6
    assert [i for i in ids if w(i, "regret", "c") > w(i, "regret", "b")] == ["R7", "F9"]
    assert "im Regret in 4 von 6 Zellen und bei den Ausfällen in 6 von 6" in README
    text = " ".join(R.grenzen(R.Datenlage(streuen=True, abfragen=True, trifft_demos=False)))
    assert "im Mittel über die drei Mengen lag DAgger im Regret in 4 von 6 Zellen unter Klonen mit 11 Läufen" in text


def test_fehlschlaege_liegen_in_vier_zellen_regret_in_zwei_ausfaelle_in_allen_vier():
    ids = ["F3", "F4", "F7", "F8"]
    assert [ZELLE[i]["ergebnis_regret"] for i in ids].count("dagger") == 1 and [ZELLE[i]["ergebnis_regret"] for i in ids].count("mehr_demos") == 1
    assert [ZELLE[i]["ergebnis_ausfaelle"] for i in ids].count("dagger") == 3 and [ZELLE[i]["ergebnis_ausfaelle"] for i in ids].count("mehr_demos") == 1
    assert "Bei den Ausfällen lag dort in drei Zellen DAgger und in einer mehr Läufe vorn, beim Regret in einer DAgger und in einer mehr Läufe" in README


def test_ohne_rutschen_tabelle_und_1nn_sind_120_labyrinthe():
    assert C.MENGE_GROESSE * len(C.MENGEN_RUECKSCHAU) == 120 and "In diesen 120 Labyrinthen (drei Mengen zu 40)" in README


# ----- Zahlen der neuen Texte gegen die README der Schwester-Ordner (übersprungen, wenn sie fehlen)

def _quelle(ordner):
    pfad = ROOT.parent / ordner / "README.md"
    if not pfad.exists():
        pytest.skip(f"{pfad} fehlt")
    return pfad.read_text(encoding="utf-8")


def test_trefferquote_zahlen_stehen_in_stueck_5():
    t5 = _quelle("kausale-verwechslung-demo")
    assert "Auf den Trainingsdaten 1,0000 bei Tabelle und 1-NN, mit und ohne Hinweis" in t5
    assert "Tabelle ohne Hinweis 0,9281, mit der letzten Aktion 0,8904" in t5 and "mit dem Schrittzähler 0,6502" in t5
    assert [f"{x:.2f}".replace(".", ",") for x in (0.9281, 0.6502, 0.8904)] == ["0,93", "0,65", "0,89"]
    assert "0,93 → 0,65" in README and "0,93 → 0,89" in README
    text = " ".join(z.text for z in R.zusaetze(R.Datenlage(hinweis=True)))
    assert "von 0,93 auf 0,65" in text and "nur auf 0,89" in text and "Trainingsdemonstrationen (N = 3)" in text


def test_schrittzaehler_heilung_und_gewicht_stehen_in_stueck_5():
    t5 = _quelle("kausale-verwechslung-demo")
    assert "auch bei *N* = 55 (10,42 gegen 0,35) reichen mehr Läufe (bis 55) nicht" in t5
    assert "bei *N* = 55 „kein klarer Effekt“ (Unterschied 0,48)" in t5
    assert "Mit dem Schrittzähler schadet es ab Gewicht 1" in t5 and "bei Gewicht 1 des Hinweises; bei N = 3 schadete er mit den Gewichten 0,1 und 0,5 nicht" in R.zusaetze(R.Datenlage(hinweis=True, trifft_demos=True, streuen=True))[1].text


def test_klonen_bei_5_prozent_war_in_stueck_4_gemessen():
    t4 = _quelle("demo-menge-demo")
    assert "Tabelle 4,79 → 0,37 (5 %)" in t4 and "1-NN 12,32 → 0,68" in t4 and "bei 5 % Baum Tiefe 3 zwischen 53,09 und 55,79" in t4
    assert "Klonen bei 5 % war in Stück 4 für Tabelle, 1-NN und Baum Tiefe 3 schon gemessen (bei 15 % nicht)" in README


def test_die_seeds_500000_und_600000_nutzt_auch_stueck_10_fuer_dispatching():
    pfad = ROOT.parent / "dispatching-nachahmen-demo" / "dnm_constants.py"
    if not pfad.exists():
        pytest.skip(f"{pfad} fehlt")
    assert "POOLS = (500000, 600000, 700000, 800000, 900000)" in pfad.read_text(encoding="utf-8")
    assert "Stück 10 nutzt 500000 und 600000 als Seed-Starts für Dispatching-Instanzen" in README and C.MENGEN_FRISCH == (400000, 500000, 600000)


def test_gleichstaende_und_weiche_politiken_stehen_in_stuecke_6_8_und_9():
    t6, t8, t9 = _quelle("vielgestalter-experte-demo"), _quelle("maximale-entropie-demo"), _quelle("verteilungsabgleich-demo")
    assert "Mit 5, 10 und 20 % Rutschen nur 0,875, 0,85 und 0,8 Felder (Hold-out 0,7, 0,65, 0,6)" in t6 and "Hold-out: 34,4" in t6 and "Ohne Rutschen im Mittel 33,8 Felder" in t6
    assert "**fällt bei jedem Experten in beiden Mengen**" in t6
    assert "Klonen 11,16 (38), 3,99 (9), 1,22 (0)" in t8 and "5,51 (25), 5,82 (35)" in t8
    assert "10 %: ab N = 13" in t9
    zs = {z.frage: z.text for z in R.zusaetze(R.Datenlage(streuen=True, trifft_demos=True, modell=True, vielgestaltig=True))}
    assert "Hold-out 0,6 bis 0,7, gegen 33,8 bzw. 34,4" in zs[4] and "bei 5 und 21 Läufen und beim Abgleich bei 10 % ab 13 Läufen über dem Klonen" in zs[3]

