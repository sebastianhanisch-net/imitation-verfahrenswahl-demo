"""Messskript: rechnet die Zellen im Labyrinth mit den Kernen dieser Demo und schreibt `ivw_messreihe.json`.

    python ivw_messung.py rueckschau     # Zellen der Stücke 3 und 4 (Mengen 100000, 200000, 300000), vor dem Einfrieren der Regel
    python ivw_messung.py frisch         # Vorhersage 2: Rutschen 5 und 15 % und die Zusatzzelle (Mengen 400000, 500000, 600000), erst NACH dem Einfrieren der Regel

Die Datei wird je Gruppe ergänzt, nie überschrieben; die Gruppe „frisch“ trägt die Prüfsumme der Regel, mit der sie gelaufen ist (`ivw_rule.regel_pruefsumme`)."""

import json
import sys
import time
from pathlib import Path

import ivw_algorithm as A
import ivw_constants as C

DATEI = Path(__file__).with_name(C.MESSUNG_DATEI)

# Zellen: (Rutschen in %, Lerner-Index); die Reihenfolge ist die der Karte
RUECKSCHAU = ((0, 0), (0, 1), (0, 2), (0, 3), (10, 0), (10, 1), (10, 3))
FRISCH = ((5, 0), (5, 1), (5, 2), (5, 3), (15, 0), (15, 1), (15, 2), (15, 3), (10, 2))


def lade() -> dict:
    return json.loads(DATEI.read_text(encoding="utf-8")) if DATEI.exists() else {}


def messe_gruppe(name: str, zellen, mengen) -> dict:
    daten = lade()
    if name in daten:
        raise SystemExit(f"Gruppe {name!r} steht schon in {DATEI.name}; zum Neurechnen die Gruppe von Hand entfernen.")
    ergebnis = []
    for rutschen, lerner in zellen:
        t = time.time()
        z = A.zelle_messen(rutschen, lerner, mengen)
        ergebnis.append(z)
        print(f"{name}: Rutschen {rutschen} %, Lerner {C.LERNER_NAMEN[lerner]}: {time.time() - t:.1f} s", flush=True)
    pruefsumme = None
    if name == "frisch":   # nur die frischen Zellen sind eine Vorhersage: sie tragen die Prüfsumme der eingefrorenen Regel
        import ivw_rule as R
        pruefsumme = R.regel_pruefsumme()
    daten[name] = {"regel_pruefsumme": pruefsumme, "mengen": list(mengen), "zellen": ergebnis}
    DATEI.write_text(json.dumps(daten, indent=1, ensure_ascii=False), encoding="utf-8")
    return daten


if __name__ == "__main__":
    gruppe = sys.argv[1] if len(sys.argv) > 1 else ""
    if gruppe == "rueckschau":
        messe_gruppe("rueckschau", RUECKSCHAU, C.MENGEN_RUECKSCHAU)
    elif gruppe == "frisch":
        messe_gruppe("frisch", FRISCH, C.MENGEN_FRISCH)
    else:
        raise SystemExit(__doc__)
