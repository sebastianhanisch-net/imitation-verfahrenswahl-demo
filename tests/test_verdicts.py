"""Verdikte (DEMO-PLAYBOOK §1c): jede Art von Urteil ist erreichbar, die Texte stimmen in den Grenzfällen (Gleichstand, Regret 0, leere Gruppe)."""

import ivw_evaluation as ev
import ivw_rule as R


def _z(regel, k1, k2, k3, kn=4, a=None):
    """Zählung wie R.zaehle sie liefert, mit gleichen Zellenzahlen für beide Maße."""
    return {"Regel": {"regret": regel, "zellen_regret": kn, "ausfaelle": regel, "zellen_ausfaelle": kn},
            "immer Klonen": {"regret": k1, "ausfaelle": k1}, "immer mehr Demos": {"regret": k2, "ausfaelle": k2}, "immer DAgger": {"regret": k3, "ausfaelle": k3}}


def test_zaehlung_regel_in_jedem_mass_vorn_ist_erfolg():
    art, text = ev.verdict_zaehlung("Vorhersage 2", _z(4, 1, 3, 0))
    assert art == "success" and "mehr Zellen als jede feste Strategie" in text and "Regel 4 von 4" in text


def test_zaehlung_feste_strategie_in_jedem_mass_vorn_ist_warnung():
    art, text = ev.verdict_zaehlung("Vorhersage 2", _z(2, 1, 3, 0))
    assert art == "warning" and "Eine feste Strategie trifft" in text


def test_zaehlung_gleichstand_mit_der_besten_festen_strategie_ist_info():
    art, text = ev.verdict_zaehlung("Vorhersage 2", _z(3, 1, 3, 0))
    assert art == "info" and "nicht in jedem gezählten Maß vor den festen Strategien" in text


def test_zaehlung_der_rueckschau_ist_nie_ein_erfolg_sondern_beschreibung():
    art, text = ev.verdict_zaehlung("Rückschau", _z(4, 1, 3, 0), abgeleitet=True)
    assert art == "info" and "keine Prüfung" in text


def test_zaehlung_ein_mass_ohne_ergebnis_wird_benannt():
    z = _z(3, 1, 2, 0)
    z["Regel"]["zellen_ausfaelle"] = 0
    art, text = ev.verdict_zaehlung("Vorhersage 2", z)
    assert art == "success" and "Ausfälle: kein Ergebnis in der Quelle" in text


def test_zaehlung_ohne_zellen_ist_info_und_stuerzt_nicht_ab():
    art, text = ev.verdict_zaehlung("Vorhersage 2", R.zaehle([]))
    assert art == "info" and "keine Zellen" in text


def test_planungsproblem_alle_vorn_gleichauf_hinten():
    assert ev.verdict_v1({"vorn": 6, "gleichauf": 0, "hinten": 0, "zellen": 6})[0] == "success"
    art, text = ev.verdict_v1({"vorn": 0, "gleichauf": 6, "hinten": 0, "zellen": 6})
    assert art == "info" and "vorn in 0, gleichauf in 6, hinten in 0 von 6" in text and "Nicht unabhängig" in text
    assert ev.verdict_v1({"vorn": 1, "gleichauf": 3, "hinten": 2, "zellen": 6})[0] == "warning"
    assert ev.verdict_v1({"vorn": 0, "gleichauf": 0, "hinten": 0, "zellen": 0})[0] == "info"


def test_gegenprobe_stimmt_weicht_ab_und_leer():
    g = ev.GEGENPROBEN[1]
    menge = {"a": {"regret": 11.1553, "ausfaelle": 38}, "b": {"regret": 2.33, "ausfaelle": 1}, "c": {"regret": 2.99, "ausfaelle": 7}, "d": {"regret": 0.35, "ausfaelle": 0}}
    assert ev.verdict_gegenprobe(ev.vergleich_gegenprobe(g, menge))[0] == "success"
    menge["c"]["ausfaelle"] = 8
    art, text = ev.verdict_gegenprobe(ev.vergleich_gegenprobe(g, menge))
    assert art == "warning" and "1 von 4 Werten weichen" in text and "(c)" in text
    assert ev.verdict_gegenprobe([])[0] == "info"


def test_empfehlung_art_folgt_dem_verfahren():
    assert ev.verdict_empfehlung(R.empfehle(R.Datenlage()))[0] == "success"                                   # Tabelle, keine Streuung: Klonen
    assert ev.verdict_empfehlung(R.empfehle(R.Datenlage(streuen=True)))[0] == "success"                         # mehr Demos
    assert ev.verdict_empfehlung(R.empfehle(R.Datenlage(trifft_demos=False, abfragen=True)))[0] == "info"                     # DAgger
    art, text = ev.verdict_empfehlung(R.empfehle(R.Datenlage(trifft_demos=False, abfragen=False)))
    assert art == "warning" and "Lerner oder Merkmale wechseln" in text and "ohne Abfragen" in text
    art, text = ev.verdict_empfehlung(R.empfehle(R.Datenlage(trifft_demos=False, streuen=True)))
    assert art == "warning" and "Hypothese" in text                                                            # eine Ursache nur als Hypothese


def test_die_texte_zu_klonen_nennen_die_voraussetzung():
    assert "ohne Rutschen" in R.GRUENDE[R.KLONEN] or "immer denselben Weg" in R.GRUENDE[R.KLONEN]
    assert "wenige Läufe" in R.GRUENDE[R.KLONEN]


def test_datenlage_text_nennt_alle_fuenf_fragen():
    t = ev.datenlage_text(R.Datenlage(streuen=True, abfragen=False))
    assert "streuen: ja" in t and "abfragbar: nein" in t and "Modell bekannt: nein" in t and "vielgestaltig: nein" in t and "Hinweis im Eingang: nein" in t


def test_zahl_und_prozent_formatieren_deutsch():
    assert ev.zahl(3.456) == "3,46" and ev.zahl(0.0) == "0,00" and ev.prozent(0.1234) == "12,3 %"
    assert ev.label_name(None) == "–" and ev.label_name(R.DAGGER) == "DAgger"
