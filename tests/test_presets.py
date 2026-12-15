"""Presets: Vollständigkeit, gültige Werte, Standard-Preset = Standardeinstellungen, Adresszeile."""

import ivw_constants as C
import ivw_presets as P
import ivw_rule as R


def test_every_preset_has_help_and_all_keys():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) == set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_preset_values_are_inside_the_bounds():
    for preset in C.PRESETS.values():
        assert C.RUTSCHEN_MIN <= preset["rutschen"] <= C.RUTSCHEN_MAX and C.LERNER_MIN <= preset["lerner"] <= C.LERNER_MAX
        assert all(isinstance(preset[k], bool) for k in ("abfragen", "modell", "vielgestaltig", "hinweis"))


def test_the_first_preset_equals_the_defaults_and_all_presets_differ():
    first = next(iter(C.PRESETS.values()))
    defaults = {key: P.SETTING_SPECS[state].default for key, state in P.PRESET_KEYS.items()}
    assert first == defaults
    assert len({tuple(sorted(p.items())) for p in C.PRESETS.values()}) == len(C.PRESETS)


def test_setting_specs_cover_every_preset_key():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_die_presets_zeigen_die_geplanten_hauptverfahren():
    def haupt(p):
        return R.hauptverfahren(R.Datenlage(streuen=p["rutschen"] > 0, abfragen=p["abfragen"], trifft_demos=R.lerner_trifft_demos(p["lerner"])))
    erwartet = {"Tabelle mit Rutschen (Voreinstellung)": R.MEHR_DEMOS, "Tabelle ohne Rutschen": R.KLONEN, "Baum Tiefe 5 ohne Rutschen": R.DAGGER,
                "Baum Tiefe 5 mit Rutschen": R.LERNER_WECHSELN, "Planungsproblem: anderer Lerner": R.DAGGER,
                "Hinweis im Eingang (Tabelle, Rutschen)": R.MEHR_DEMOS, "Modell bekannt (Tabelle, Rutschen)": R.MEHR_DEMOS}
    assert {name: haupt(p) for name, p in C.PRESETS.items()} == erwartet


def test_bool_aus_der_adresszeile():
    assert P._bool("True") and P._bool("1") and P._bool(" true ") and not P._bool("False") and not P._bool("0") and not P._bool("")
