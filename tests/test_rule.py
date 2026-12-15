"""Die Regel (DEMO-PLAYBOOK §1b, §5): Handfälle der Entscheidungstabelle, Eigenschaften, Einstufung und Ergebnis an Handmengen, eingefrorene Prüfsumme."""

import itertools
import json
from pathlib import Path

import pytest

import ivw_constants as C
import ivw_rule as R

D = R.Datenlage
ROOT = Path(__file__).resolve().parent.parent


# ----- Entscheidungstabelle von Hand: (streuen, trifft_demos, abfragen) -> Hauptverfahren

TABELLE = {
    (False, True, False): R.KLONEN, (False, True, True): R.KLONEN,
    (True, True, False): R.MEHR_DEMOS, (True, True, True): R.MEHR_DEMOS,
    (True, False, False): R.LERNER_WECHSELN, (True, False, True): R.LERNER_WECHSELN,
    (False, False, False): R.LERNER_WECHSELN, (False, False, True): R.DAGGER,
}


@pytest.mark.parametrize("streuen,trifft,abfragen", list(TABELLE))
def test_entscheidungstabelle_von_hand(streuen, trifft, abfragen):
    assert R.hauptverfahren(D(streuen=streuen, trifft_demos=trifft, abfragen=abfragen)) == TABELLE[(streuen, trifft, abfragen)]


def test_die_tabelle_deckt_alle_acht_kombinationen_ab():
    assert set(TABELLE) == set(itertools.product((False, True), repeat=3))


# ----- Eigenschaften

def test_die_fragen_3_bis_5_aendern_das_hauptverfahren_nie():
    for streuen, trifft, abfragen in TABELLE:
        gleich = {R.hauptverfahren(D(streuen=streuen, trifft_demos=trifft, abfragen=abfragen, modell=m, vielgestaltig=v, hinweis=h))
                  for m, v, h in itertools.product((False, True), repeat=3)}
        assert gleich == {TABELLE[(streuen, trifft, abfragen)]}


def test_ohne_streuung_nie_mehr_demos_und_mit_streuung_nie_klonen_und_nie_dagger():
    for d in (D(*c) for c in itertools.product((False, True), repeat=6)):
        label = R.hauptverfahren(d)
        if not d.streuen:
            assert label != R.MEHR_DEMOS
        else:
            assert label not in (R.KLONEN, R.DAGGER)


def test_dagger_nur_wenn_der_lerner_nicht_trifft_und_der_experte_abfragbar_ist():
    for d in (D(*c) for c in itertools.product((False, True), repeat=6)):
        if R.hauptverfahren(d) == R.DAGGER:
            assert d.abfragen and not d.trifft_demos and not d.streuen


def test_der_lerner_bestimmt_trifft_demos():
    assert [R.lerner_trifft_demos(i) for i in range(C.LERNER_MIN, C.LERNER_MAX + 1)] == [True, True, False, False, False]


def test_jedes_label_hat_name_und_kurzname_und_jeder_grund_gehoert_zu_einem_label():
    assert set(R.LABEL_NAMEN) == set(R.LABELS) == set(R.LABEL_KURZ)
    for d in (D(*c) for c in itertools.product((False, True), repeat=6)):
        e = R.empfehle(d)
        assert e.label in R.LABELS and e.grund and e.grenzen and set(e.stuetzen)


# ----- Einstufung und Ergebnis an Handmengen

def test_beziehung_an_handmengen():
    assert R.beziehung([1, 2], [3, 4]) == R.VORN
    assert R.beziehung([3, 4], [1, 2]) == R.HINTEN
    assert R.beziehung([1, 3], [2, 4]) == R.GLEICHAUF           # die Bereiche überlappen
    assert R.beziehung([2, 3], [3, 4]) == R.GLEICHAUF           # größter Wert 3 gegen kleinster 3: nicht kleiner, also gleichauf
    assert R.beziehung([5], [5]) == R.GLEICHAUF
    assert R.beziehung([0, 0, 0], [0, 0, 0]) == R.GLEICHAUF     # Regret 0 bei beiden
    assert R.beziehung([1.0], [1.0 + 1e-12]) == R.GLEICHAUF     # unter der Toleranz 1e-9
    assert R.beziehung([1.0], [1.0 + 1e-6]) == R.VORN


def test_ergebnis_an_handfaellen():
    a, b, c = [10, 11, 12], [2, 3, 4], [0.5, 1.5, 1.9]
    assert R.ergebnis(a, b, c, [5, 5, 5]) == R.DAGGER                  # C vorn vor B
    assert R.ergebnis(a, b, [2, 3, 4], [5, 5, 5]) == R.MEHR_DEMOS     # C gleichauf B, B vorn vor A
    assert R.ergebnis(a, b, [8, 9, 9], [5, 5, 5]) == R.MEHR_DEMOS     # C hinten
    assert R.ergebnis([0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]) == R.KLONEN
    assert R.ergebnis([5, 6], [5, 6], [5, 6], [1, 0]) == R.LERNER_WECHSELN
    assert R.ergebnis([5, 6], [5, 6], [5, 6], [0, 0]) == R.KLONEN      # kein Ausfall bei A, nichts schlägt A


def test_dagger_ganz_knapp_vorn_zaehlt_als_vorn():
    """Der Fall Baum Tiefe 3 ohne Rutschen: größter Wert von C 39,50, kleinster von B 39,55: vorn (in der Messung mit Differenz 0,05)."""
    assert R.beziehung([39.5, 35.95, 28.8], [55.6, 39.55, 53.9]) == R.VORN


def test_zaehle_mit_fehlenden_ergebnissen():
    zeilen = [{"vorhersage": R.KLONEN, "ergebnis_regret": R.KLONEN, "ergebnis_ausfaelle": R.KLONEN},
              {"vorhersage": R.DAGGER, "ergebnis_regret": R.MEHR_DEMOS, "ergebnis_ausfaelle": None},
              {"vorhersage": R.MEHR_DEMOS, "ergebnis_regret": None, "ergebnis_ausfaelle": R.MEHR_DEMOS}]
    z = R.zaehle(zeilen)
    assert z["Regel"] == {"regret": 1, "zellen_regret": 2, "ausfaelle": 2, "zellen_ausfaelle": 2}
    assert z["immer Klonen"]["regret"] == 1 and z["immer mehr Demos"]["regret"] == 1 and z["immer DAgger"]["regret"] == 0
    assert z["immer mehr Demos"]["ausfaelle"] == 1 and z["immer DAgger"]["ausfaelle"] == 0


def test_zaehle_ohne_zeilen():
    z = R.zaehle([])
    assert all(v["zellen_regret"] == 0 and v["regret"] == 0 for v in z.values())


# ----- Zusätze

def test_zusaetze_nennen_quelle_und_ob_gemessen():
    for d in (D(*c) for c in itertools.product((False, True), repeat=6)):
        for z in R.zusaetze(d):
            assert z.frage in (3, 4, 5) and z.text and z.quelle.startswith("Stück") and isinstance(z.gemessen, bool)


def test_ohne_die_fragen_3_bis_5_gibt_es_keine_zusaetze():
    assert R.zusaetze(D()) == []


def test_ein_modell_ohne_vergleich_gegen_den_lerner_steht_als_nicht_gemessen():
    z = R.zusaetze(D(modell=True, streuen=True, trifft_demos=False))
    assert [x.gemessen for x in z if x.frage == 3] == [False]


# ----- eingefrorene Regel

def test_pruefsumme_der_regel_gleich_der_der_messung():
    """Die frischen Zellen sind mit genau diesem Quelltext von lerner_trifft_demos, hauptverfahren, beziehung und ergebnis gemessen."""
    messung = json.loads((ROOT / C.MESSUNG_DATEI).read_text(encoding="utf-8"))
    assert messung["frisch"]["regel_pruefsumme"] == R.regel_pruefsumme()
    assert messung["rueckschau"]["regel_pruefsumme"] is None


def test_die_pruefsumme_haengt_am_quelltext():
    import hashlib
    import inspect
    quelle = "\n".join(inspect.getsource(f) for f in (R.lerner_trifft_demos, R.hauptverfahren, R.beziehung, R.ergebnis))
    assert R.regel_pruefsumme() == hashlib.sha256(quelle.encode("utf-8")).hexdigest() and len(R.regel_pruefsumme()) == 64
