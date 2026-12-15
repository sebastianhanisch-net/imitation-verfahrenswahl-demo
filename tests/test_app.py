"""End-to-end Smoke-Test via Streamlits AppTest: lädt app.py, klickt jeden Button, fährt jeden Regler an seine Grenzen, wählt jeden Lerner und schaltet jede Frage um.
Dazu die Inhalte: Empfehlung je Datenlage, Karte, Gegenprobe, Footer. Prüft vor allem, dass kein Python-Fehler auftritt (auch kein StreamlitDuplicateElementId bei mehreren Diagrammen)."""

import itertools
import os

import pytest
from streamlit.testing.v1 import AppTest

import ivw_constants as C

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))
CHECKS = ("abfragen_check", "modell_check", "vielgestaltig_check", "hinweis_check")


def _fresh_app() -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    at.run()
    assert not at.exception, [str(e) for e in at.exception]
    return at


def _empfehlung(at) -> str:
    return next(s.value for s in list(at.success) + list(at.info) + list(at.warning) if s.value.startswith("**Empfehlung"))


def test_app_loads_without_exception_and_shows_the_default_recommendation():
    at = _fresh_app()
    assert "mehr Demonstrationen" in _empfehlung(at)
    assert [t.value for t in at.title] and not at.error


def test_every_button_click_does_not_raise():
    labels = [b.label for b in _fresh_app().button]
    assert labels and len(labels) == 2 + len(C.PRESETS)
    for index, label in enumerate(labels):
        at = _fresh_app()
        at.button[index].click().run()
        assert not at.exception, (label, [str(e) for e in at.exception])


def test_every_slider_at_its_min_and_max_does_not_raise():
    sliders = _fresh_app().slider
    assert [s.key for s in sliders] == ["rutschen_slider"]
    for edge in ("min", "max"):
        at = _fresh_app()
        at.slider[0].set_value(int(at.slider[0].min if edge == "min" else at.slider[0].max)).run()
        assert not at.exception, (edge, [str(e) for e in at.exception])


@pytest.mark.parametrize("lerner", range(C.LERNER_MIN, C.LERNER_MAX + 1))
def test_every_lerner_at_min_and_max_slider_does_not_raise(lerner):
    for rutschen in (C.RUTSCHEN_MIN, C.RUTSCHEN_MAX):
        at = _fresh_app()
        at.selectbox(key="lerner_select").set_value(lerner)
        at.slider(key="rutschen_slider").set_value(rutschen).run()
        assert not at.exception, (lerner, rutschen, [str(e) for e in at.exception])


def test_every_check_toggled_alone_and_all_extremes_together_do_not_raise():
    for key in CHECKS:
        at = _fresh_app()
        at.checkbox(key=key).set_value(not at.checkbox(key=key).value).run()
        assert not at.exception, (key, [str(e) for e in at.exception])
    at = _fresh_app()
    at.slider(key="rutschen_slider").set_value(C.RUTSCHEN_MAX)
    at.selectbox(key="lerner_select").set_value(C.LERNER_MAX)
    for key in CHECKS:
        at.checkbox(key=key).set_value(key != "abfragen_check")
    at.run()
    assert not at.exception, [str(e) for e in at.exception]


def test_empfehlung_folgt_der_regel_bei_den_acht_hauptkombinationen():
    erwartet = {(0, 0): "Verhaltensklonen mit wenigen", (10, 0): "mehr Demonstrationen", (0, 3): "DAgger", (10, 3): "Lerner oder Merkmale wechseln", (0, 4): "DAgger"}
    for (rutschen, lerner), text in erwartet.items():
        at = _fresh_app()
        at.selectbox(key="lerner_select").set_value(lerner)
        at.slider(key="rutschen_slider").set_value(rutschen).run()
        assert text in _empfehlung(at), (rutschen, lerner)
    at = _fresh_app()
    at.selectbox(key="lerner_select").set_value(3)
    at.slider(key="rutschen_slider").set_value(0)
    at.checkbox(key="abfragen_check").set_value(False).run()
    assert "Lerner oder Merkmale wechseln" in _empfehlung(at)


def test_zellen_der_karte_erscheinen_nur_fuer_gerechnete_einstellungen():
    at = _fresh_app()
    assert not [i for i in at.info if "keine gerechnete Zelle" in i.value]
    at.slider(key="rutschen_slider").set_value(20).run()
    assert [i for i in at.info if "keine gerechnete Zelle" in i.value]


def test_die_gegenprobe_rechnet_nach_und_stimmt():
    at = _fresh_app()
    at.button(key="gegenprobe_R4").click().run()
    assert not at.exception and any("Alle 4 Werte stimmen" in s.value for s in at.success)


def test_preset_setzt_die_empfehlung():
    at = _fresh_app()
    at.button(key="preset_Tabelle ohne Rutschen").click().run()
    assert "Verhaltensklonen mit wenigen" in _empfehlung(at)


def test_alle_zahlen_der_zaehlung_stehen_in_der_app():
    at = _fresh_app()
    texte = " ".join(s.value for s in list(at.success) + list(at.info) + list(at.warning))
    assert "Regel 6 von 8" in texte and "Regel 4 von 8" in texte and "Regel 8 von 9" in texte and "Regel 7 von 8" in texte
