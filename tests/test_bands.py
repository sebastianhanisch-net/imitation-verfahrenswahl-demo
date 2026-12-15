"""ivw_bands.json: jede übernommene Zahl hat ein wörtliches Zitat aus der README (oder test_claims.py) des Schwester-Ordners (DEMO-PLAYBOOK §4).

Ist ein Schwester-Ordner nicht vorhanden (CI ohne die anderen Demos), wird nur die Struktur geprüft."""

import json
from pathlib import Path

import pytest

import ivw_constants as C
import ivw_evaluation as ev

ROOT = Path(__file__).resolve().parent.parent
BAENDER = json.loads((ROOT / C.BAENDER_DATEI).read_text(encoding="utf-8"))
ZELLEN = BAENDER["zellen"]


def test_struktur_und_eindeutige_ids():
    ids = [z["id"] for z in ZELLEN]
    assert len(ids) == len(set(ids)) == 15
    assert {z["gruppe"] for z in ZELLEN} == {"rueckschau", "vorhersage1", "weitere"}
    for z in ZELLEN:
        assert z["zitate"] and z["titel"] and z["hinweis"] and z["text"] and z["stueck"] in C.STUECKE
        assert z["gezaehlt"] == (z["gruppe"] != "weitere")


def test_gezaehlte_zellen_haben_werte_und_die_anderen_nicht():
    for z in ZELLEN:
        if z["gezaehlt"]:
            assert z["werte"]["regret"] and "c" in z["werte"]["regret"] and "b" in z["werte"]["regret"]
        else:
            assert "werte" not in z


def test_jede_zahl_der_werte_steht_in_text_oder_zitat():
    for z in ZELLEN:
        if not z["gezaehlt"]:
            continue
        stellen = 3 if z["gruppe"] == "vorhersage1" else 2
        quelle = " ".join(list(z["text"].values()) + [t["text"] for t in z["zitate"]])
        for verfahren, werte in z["werte"]["regret"].items():
            for x in werte:
                assert f"{x:.{stellen}f}".replace(".", ",") in quelle, (z["id"], verfahren, x)


def test_ausfaelle_der_zitierten_zellen_stehen_im_text():
    q1 = next(z for z in ZELLEN if z["id"] == "Q1")
    assert q1["werte"]["ausfaelle"]["c"] == [7, 4] and "Ausfälle 7 | 4" in q1["text"]["c"]
    assert next(z for z in ZELLEN if z["id"] == "Q2")["werte"]["ausfaelle"] is None


def test_das_planungsproblem_liefert_je_zelle_zwei_bereiche_mit_kleinstem_und_groesstem_wert():
    for z in (z for z in ZELLEN if z["gruppe"] == "vorhersage1"):
        for v in "bc":
            lo, hi = z["werte"]["regret"][v]
            assert 0 < lo <= hi


@pytest.mark.parametrize("zelle", ZELLEN, ids=lambda z: z["id"])
def test_jedes_zitat_steht_woertlich_in_der_quelle(zelle):
    for zit in zelle["zitate"]:
        pfad = ROOT.parent / C.STUECKE[zit["stueck"]][0] / zit["datei"]
        if not pfad.exists():
            pytest.skip(f"{pfad} fehlt")
        assert zit["text"] in pfad.read_text(encoding="utf-8"), (zelle["id"], zit["text"][:80])


def test_zeilen_der_app_lesen_die_baender_ohne_verlust():
    zeilen = {z["id"]: z for z in ev.alle_zeilen()}
    assert all(i in zeilen for i in [z["id"] for z in ZELLEN])
    assert zeilen["Q1"]["ergebnis_regret"] == "klonen" and zeilen["Q1"]["ergebnis_ausfaelle"] == "klonen"
    assert zeilen["Q2"]["ergebnis_regret"] == "dagger" and zeilen["Q2"]["ergebnis_ausfaelle"] is None
