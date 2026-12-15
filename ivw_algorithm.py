"""Messung einer Zelle: Verhaltensklonen mit einem Lauf (A), mit 11 Läufen (B), mit 55 Läufen (D) und DAgger nach zehn Runden (C) im Labyrinth.

Eine **Zelle** ist eine Datenlage im Labyrinth: Rutschen in Prozent (streuen die Demonstrationen?) und ein Lerner. Gemessen wird in **Mengen** zu je 40 Labyrinthen (10 × 10, 22 % Regale):
je Menge der mittlere Regret und die Zahl der Ausfälle (Regret über 5). B hat so viele Läufe des Experten wie DAgger nach zehn Runden (1 + 10); das ist das „gleiche Budget in Läufen“
der Stücke 3 und 4. Die Kerne (`labyrinth.py`, `experte.py`, `lerner.py`, `bewertung.py`, `dagger.py`) sind Kopien der gemeinsamen Vehikel-Module; die Läufe ziehen aus demselben
Zufallsstrom wie dort (SplitMix64, Zufalls-Seed + 1 000 000)."""

import numpy as np

import bewertung as B
import dagger as D
import ivw_constants as C
from lerner import lerne

VERFAHREN = ("a", "b", "c", "d")
VERFAHREN_NAMEN = {
    "a": "Klonen, 1 Lauf",
    "b": f"Klonen, {C.LAUEFE_B} Läufe",
    "c": f"DAgger, {C.RUNDEN_DAGGER} Runden",
    "d": f"Klonen, {C.LAUEFE_D} Läufe",
}


def bewerte_laeufe(inst: D.Instanz, laeufe: list, art: str, tiefe: int) -> B.Bewertung:
    """Verhaltensklonen: der Lerner lernt aus allen Paaren der Läufe; exakt bewertet."""
    daten = [paar for lauf in laeufe for paar in lauf]
    politik = lerne(inst.lab, daten, art, tiefe)
    return B.bewerte(inst.lab, politik, inst.aktion, inst.experte, inst.T)


def labyrinth_ergebnis(inst: D.Instanz, seed: int, art: str, tiefe: int) -> dict:
    """Die vier Bewertungen in einem Labyrinth; die Läufe des Experten werden einmal gezogen, ein kleineres N nimmt die ersten."""
    laeufe = D.experten_laeufe(inst, seed, C.LAUEFE_D)
    runden = D.dagger(inst, seed, art, tiefe, C.RUNDEN_DAGGER, 1)
    return {
        "a": bewerte_laeufe(inst, laeufe[: C.LAUEFE_A], art, tiefe),
        "b": bewerte_laeufe(inst, laeufe[: C.LAUEFE_B], art, tiefe),
        "d": bewerte_laeufe(inst, laeufe[: C.LAUEFE_D], art, tiefe),
        "c": runden[C.RUNDEN_DAGGER].bew,
        "c_paare": runden[C.RUNDEN_DAGGER].n_etiketten,
        "a_paare": sum(len(lauf) for lauf in laeufe[: C.LAUEFE_A]),
        "b_paare": sum(len(lauf) for lauf in laeufe[: C.LAUEFE_B]),
    }


def menge_messen(rutschen: int, lerner: int, start: int, anzahl: int = C.MENGE_GROESSE, groesse: int = C.GROESSE, regal: int = C.REGAL) -> dict:
    """Eine Menge: `anzahl` Labyrinthe mit den Zufalls-Seeds start … start + anzahl − 1; je Verfahren mittlerer Regret und Zahl der Ausfälle."""
    _name, art, tiefe = C.LERNER_LABYRINTH[lerner]
    zeilen = []
    for seed in range(start, start + anzahl):
        inst = D.baue_labyrinth(groesse, regal, seed, rutschen)
        zeilen.append(labyrinth_ergebnis(inst, seed, art, tiefe))
    aus = {"start": start, "labyrinthe": anzahl}
    for v in VERFAHREN:
        regrets = [z[v].regret for z in zeilen]
        aus[v] = {"regret": float(np.mean(regrets)), "ausfaelle": int(sum(1 for z in zeilen if z[v].ausfall))}
    aus["paare"] = {"a": float(np.mean([z["a_paare"] for z in zeilen])), "b": float(np.mean([z["b_paare"] for z in zeilen])), "c": float(np.mean([z["c_paare"] for z in zeilen]))}
    return aus


def zelle_messen(rutschen: int, lerner: int, mengen=C.MENGEN_RUECKSCHAU, anzahl: int = C.MENGE_GROESSE) -> dict:
    """Alle Mengen einer Zelle: {rutschen, lerner, mengen: [Menge, …]}."""
    return {"rutschen": rutschen, "lerner": lerner, "mengen": [menge_messen(rutschen, lerner, s, anzahl) for s in mengen]}
