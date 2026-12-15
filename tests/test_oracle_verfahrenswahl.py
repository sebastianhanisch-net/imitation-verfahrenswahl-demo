"""Orakel (DEMO-PLAYBOOK §5): die Einstufung und das Ergebnis einer Zelle in unabhängiger Schreibweise, über viele zufällige Mengen."""

import random

import pytest

import ivw_rule as R


def orakel_beziehung(x, y):
    """Paarweise: vorn, wenn jeder Wert von x unter jedem von y liegt (mit der Toleranz); hinten umgekehrt."""
    tol = 1e-9
    if all(xi < yj - tol for xi in x for yj in y):
        return "vorn"
    if all(xi > yj + tol for xi in x for yj in y):
        return "hinten"
    return "gleichauf"


def orakel_ergebnis(a, b, c, a_aus):
    for name, bedingung in (("dagger", orakel_beziehung(c, b) == "vorn"), ("mehr_demos", orakel_beziehung(b, a) == "vorn"), ("klonen", sum(a_aus) == 0)):
        if bedingung:
            return name
    return "lerner_wechseln"


def _menge(rng, n, ganz):
    return [rng.randint(0, 6) if ganz else round(rng.uniform(0, 6), 1) for _ in range(n)]


@pytest.mark.parametrize("ganz", [True, False])
def test_beziehung_gegen_das_orakel(ganz):
    rng = random.Random(7)
    for _ in range(2000):
        n = rng.randint(1, 4)
        x, y = _menge(rng, n, ganz), _menge(rng, n, ganz)
        assert R.beziehung(x, y) == orakel_beziehung(x, y), (x, y)


def test_beziehung_ist_spiegelsymmetrisch():
    rng = random.Random(11)
    spiegel = {"vorn": "hinten", "hinten": "vorn", "gleichauf": "gleichauf"}
    for _ in range(1000):
        x, y = _menge(rng, 3, False), _menge(rng, 3, False)
        assert R.beziehung(x, y) == spiegel[R.beziehung(y, x)]


@pytest.mark.parametrize("ganz", [True, False])
def test_ergebnis_gegen_das_orakel(ganz):
    rng = random.Random(3)
    for _ in range(2000):
        a, b, c = (_menge(rng, 3, ganz) for _ in range(3))
        a_aus = [rng.randint(0, 2) if rng.random() < 0.6 else 0 for _ in range(3)]
        assert R.ergebnis(a, b, c, a_aus) == orakel_ergebnis(a, b, c, a_aus), (a, b, c, a_aus)
