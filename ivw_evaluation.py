"""Kennzahlen, Zählungen und Verdikt-Logik der Demo „Imitation Learning: Welches Verfahren bei welcher Datenlage?“. Jedes Verdikt ist eine reine Funktion (Art, Text).

Zeilen der Karte kommen aus zwei Quellen: `ivw_messreihe.json` (mit den Kernen dieser Demo gerechnet, `ivw_messung.py`) und `ivw_bands.json` (Zahlen der Schwester-Demos mit wörtlichen Zitaten)."""

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import ivw_constants as C
import ivw_rule as R

ROOT = Path(__file__).resolve().parent

GRUPPEN = {
    "rueckschau": "Rückschau: Zellen, aus denen die Regel abgeleitet ist (dazu zwei Zeilen aus Stück 6)",
    "vorhersage1": "Vorhersage 1: Planungsproblem (Stück 10), nicht unabhängig",
    "vorhersage2": "Vorhersage 2: frische Zellen, Regel seit der Messung unverändert",
    "weitere": "Weitere Zeilen: nicht gezählt",
}
MASSE = ("regret", "ausfaelle")
MASS_NAMEN = {"regret": "Regret", "ausfaelle": "Ausfälle"}


def zahl(x: float, stellen: int = 2) -> str:
    return f"{x:.{stellen}f}".replace(".", ",")


def prozent(x: float, stellen: int = 1) -> str:
    return f"{100 * x:.{stellen}f} %".replace(".", ",")


def label_name(label: str | None) -> str:
    return "–" if label is None else R.LABEL_KURZ[label]


@lru_cache(maxsize=1)
def lade_baender() -> dict:
    return json.loads((ROOT / C.BAENDER_DATEI).read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def lade_messreihe() -> dict:
    pfad = ROOT / C.MESSUNG_DATEI
    return json.loads(pfad.read_text(encoding="utf-8")) if pfad.exists() else {}


# ----------------------------------------------------------------------------------------------------------------------------------- Zeilen

def datenlage_der_zelle(rutschen: int, lerner: int) -> R.Datenlage:
    """Datenlage einer gerechneten Zelle im Labyrinth: Rutschen > 0 streuen, der Experte ist abfragbar (DAgger wird ja gemessen), der Lerner trifft die Beschriftungen je nach Art."""
    return R.Datenlage(streuen=rutschen > 0, abfragen=True, trifft_demos=R.lerner_trifft_demos(lerner))


def _je_mass(zelle: dict, v: str, mass: str) -> list:
    return [m[v][mass] for m in zelle["mengen"]]


def gerechnete_zeile(zelle: dict, zid: str, gruppe: str) -> dict:
    """Zeile einer in dieser Demo gerechneten Zelle (3 Mengen zu je 40 Labyrinthen)."""
    d = datenlage_der_zelle(zelle["rutschen"], zelle["lerner"])
    a_aus = _je_mass(zelle, "a", "ausfaelle")
    werte = {mass: {v: _je_mass(zelle, v, mass) for v in "abcd"} for mass in MASSE}
    return {
        "id": zid, "gruppe": gruppe, "gezaehlt": True, "quelle": "gerechnet", "stueck": None,
        "titel": f"Labyrinth, Rutschen {zelle['rutschen']} %, {C.LERNER_NAMEN[zelle['lerner']]}",
        "datenlage": d, "vorhersage": R.hauptverfahren(d), "mengen": len(zelle["mengen"]), "mengen_roh": zelle["mengen"], "werte": werte, "rutschen": zelle["rutschen"], "lerner": zelle["lerner"],
        "ergebnis_regret": R.ergebnis(werte["regret"]["a"], werte["regret"]["b"], werte["regret"]["c"], a_aus),
        "ergebnis_ausfaelle": R.ergebnis(werte["ausfaelle"]["a"], werte["ausfaelle"]["b"], werte["ausfaelle"]["c"], a_aus),
        "beziehung_c_b": {mass: R.beziehung(werte[mass]["c"], werte[mass]["b"]) for mass in MASSE},
    }


def zitierte_zeile(zelle: dict) -> dict:
    """Zeile einer Zelle aus den Zahlen der Schwester-Demos (`ivw_bands.json`)."""
    dl = zelle["datenlage"]
    d = R.Datenlage(streuen=dl["streuen"], abfragen=dl["abfragen"], trifft_demos=dl["trifft_demos"], modell=dl.get("modell", False),
                    vielgestaltig=dl.get("vielgestaltig", False), hinweis=dl.get("hinweis", False))
    zeile = {"id": zelle["id"], "gruppe": zelle["gruppe"], "gezaehlt": zelle["gezaehlt"], "quelle": "zitiert", "stueck": zelle["stueck"], "titel": zelle["titel"],
             "datenlage": d, "vorhersage": R.hauptverfahren(d), "mengen": len(zelle["mengen"]), "werte": zelle.get("werte"), "ergebnis_regret": None, "ergebnis_ausfaelle": None,
             "text": zelle["text"], "hinweis": zelle["hinweis"], "einheit": zelle["einheit"], "mengen_namen": zelle["mengen"]}
    w = zelle.get("werte")
    if w and "a" in w["regret"]:
        if w["ausfaelle"] is not None:
            zeile["ergebnis_regret"] = R.ergebnis(w["regret"]["a"], w["regret"]["b"], w["regret"]["c"], w["ausfaelle"]["a"])
            zeile["ergebnis_ausfaelle"] = R.ergebnis(w["ausfaelle"]["a"], w["ausfaelle"]["b"], w["ausfaelle"]["c"], w["ausfaelle"]["a"])
        else:
            # Ausfälle von a stehen in der Quelle nicht: nur die Stufen 1 und 2 der Ergebnisregel lassen sich auswerten (Stufe 3 braucht sie)
            zeile["ergebnis_regret"] = (R.DAGGER if R.beziehung(w["regret"]["c"], w["regret"]["b"]) == R.VORN
                                        else R.MEHR_DEMOS if R.beziehung(w["regret"]["b"], w["regret"]["a"]) == R.VORN else None)
    if w:
        zeile["beziehung_c_b"] = {"regret": R.beziehung(w["regret"]["c"], w["regret"]["b"])}
    return zeile


def alle_zeilen() -> list:
    """Alle Zeilen der Karte in der Reihenfolge der Gruppen."""
    mess = lade_messreihe()
    zeilen = []
    for i, z in enumerate(mess.get("rueckschau", {}).get("zellen", []), 1):
        zeilen.append(gerechnete_zeile(z, f"R{i}", "rueckschau"))
    baender = {z["id"]: z for z in lade_baender()["zellen"]}
    for zid in ("Q1", "Q2"):
        zeilen.append(zitierte_zeile(baender[zid]))
    for zid in sorted(i for i in baender if i.startswith("V")):
        zeilen.append(zitierte_zeile(baender[zid]))
    for i, z in enumerate(mess.get("frisch", {}).get("zellen", []), 1):
        zeilen.append(gerechnete_zeile(z, f"F{i}", "vorhersage2"))
    for zid in sorted(i for i in baender if i[0] in "GHM"):
        zeilen.append(zitierte_zeile(baender[zid]))
    return zeilen


def zeilen_der_gruppe(gruppe: str, zeilen=None) -> list:
    return [z for z in (alle_zeilen() if zeilen is None else zeilen) if z["gruppe"] == gruppe]


def zaehlzeilen(gruppe: str, zeilen=None) -> list:
    """Zeilen, die in die Trefferzählung der Gruppe eingehen (Vorhersage 2: die acht Zellen der Planung, ohne die Zusatzzelle F9)."""
    rows = [z for z in zeilen_der_gruppe(gruppe, zeilen) if z["gezaehlt"]]
    return [z for z in rows if z["id"] != "F9"] if gruppe == "vorhersage2" else rows


# ----------------------------------------------------------------------------------------------------------------------------------- Zählung und Verdikte

def zaehlung_v1(zeilen) -> dict:
    """Stück 10: Lage von DAgger gegen Verhaltensklonen mit sechsmal so vielen Instanzen in den sechs Zellen."""
    lagen = [z["beziehung_c_b"]["regret"] for z in zeilen]
    return {R.VORN: lagen.count(R.VORN), R.GLEICHAUF: lagen.count(R.GLEICHAUF), R.HINTEN: lagen.count(R.HINTEN), "zellen": len(lagen)}


def verdict_zaehlung(titel: str, z: dict, abgeleitet: bool = False) -> tuple:
    """z = R.zaehle(...). Die Regel gegen „immer Klonen“, „immer mehr Demos“ und „immer DAgger“, je Maß. Ehrlich in beide Richtungen: nur „besser“, wenn sie in beiden Maßen mehr Zellen trifft als jede feste Strategie."""
    if not z or z["Regel"]["zellen_regret"] == 0:
        return "info", f"{titel}: keine Zellen in dieser Gruppe."
    teile, besser, schlechter = [], 0, 0
    for mass in MASSE:
        n = z["Regel"][f"zellen_{mass}"]
        if n == 0:
            teile.append(f"{MASS_NAMEN[mass]}: kein Ergebnis in der Quelle")
            continue
        regel = z["Regel"][mass]
        beste = max(z["immer Klonen"][mass], z["immer mehr Demos"][mass], z["immer DAgger"][mass])
        teile.append(f"{MASS_NAMEN[mass]}: Regel {regel} von {n}, immer Klonen {z['immer Klonen'][mass]}, immer mehr Demos {z['immer mehr Demos'][mass]}, immer DAgger {z['immer DAgger'][mass]}")
        besser += regel > beste
        schlechter += regel < beste
    gemessene = sum(1 for mass in MASSE if z["Regel"][f"zellen_{mass}"] > 0)
    if besser == gemessene:
        art, fazit = "success", "Die Regel trifft in jedem gezählten Maß mehr Zellen als jede feste Strategie."
    elif schlechter == gemessene:
        art, fazit = "warning", "Eine feste Strategie trifft in jedem gezählten Maß mehr Zellen als die Regel."
    else:
        art, fazit = "info", "Die Regel liegt nicht in jedem gezählten Maß vor den festen Strategien."
    if abgeleitet:
        art, fazit = "info", fazit + " Die Regel ist aus diesen Zellen abgeleitet: Das ist eine Beschreibung, keine Prüfung."
    return art, f"{titel}. {'; '.join(teile)}. {fazit}"


def verdict_v1(z: dict) -> tuple:
    n = z["zellen"]
    if n == 0:
        return "info", "Keine Zellen."
    nicht_hinten = z[R.VORN] + z[R.GLEICHAUF]
    text = (f"DAgger gegen Verhaltensklonen mit sechsmal so vielen Instanzen: vorn in {z[R.VORN]}, gleichauf in {z[R.GLEICHAUF]}, hinten in {z[R.HINTEN]} von {n} Zellen; nicht hinten in {nicht_hinten} von {n}. "
            "Die Regel sagt in allen Zellen „DAgger“. Nicht unabhängig: Die Zahlen von Stück 10 lagen beim Aufschreiben der Regel vor.")
    return ("success" if z[R.VORN] == n else "info" if z[R.HINTEN] == 0 else "warning"), text


# ----------------------------------------------------------------------------------------------------------------------------------- Gegenprobe (live)

@dataclass(frozen=True)
class Gegenprobe:
    zid: str
    name: str
    rutschen: int
    lerner: int
    erwartet: dict      # {verfahren: (Regret als Text der README, Ausfälle)} für die Menge ab Zufalls-Seed 100000, wörtlich aus den README der Stücke 3 und 4


GEGENPROBEN = (
    Gegenprobe("R4", "Baum Tiefe 5, ohne Rutschen (Zelle R4)", 0, 3, {"a": ("23,25", 13), "b": ("23,25", 13), "c": ("0,00", 0), "d": ("23,25", 13)}),
    Gegenprobe("R5", "Tabelle, Rutschen 10 % (Zelle R5)", 10, 0, {"a": ("11,16", 38), "b": ("2,33", 1), "c": ("2,99", 7), "d": ("0,35", 0)}),
)


def vergleich_gegenprobe(g: Gegenprobe, menge: dict) -> list:
    """Zeilen {verfahren, neu, erwartet, gleich}: die neu gerechnete Menge gegen die Zahl der Quelle (Regret gerundet auf zwei Stellen, Ausfälle exakt)."""
    zeilen = []
    for v, (reg, aus) in g.erwartet.items():
        neu = (zahl(menge[v]["regret"]), menge[v]["ausfaelle"])
        zeilen.append({"verfahren": v, "neu": neu, "erwartet": (reg, aus), "gleich": neu == (reg, aus)})
    return zeilen


def verdict_gegenprobe(zeilen: list) -> tuple:
    if not zeilen:
        return "info", "Noch nichts gerechnet."
    falsch = [z["verfahren"] for z in zeilen if not z["gleich"]]
    if not falsch:
        return "success", f"Alle {len(zeilen)} Werte stimmen mit den Zahlen der Stücke 3 und 4 überein."
    return "warning", f"{len(falsch)} von {len(zeilen)} Werten weichen von den Zahlen der Stücke 3 und 4 ab ({', '.join(falsch)})."


# ----------------------------------------------------------------------------------------------------------------------------------- Verdikt zur Datenlage

def verdict_empfehlung(e: R.Empfehlung) -> tuple:
    """Die Empfehlung als Satz; die Art zeigt, wie viel Messung dahinter steht (Tabelle und 1-NN: „success“ bei Klonen und mehr Demonstrationen; sonst „info“, bei „Lerner wechseln“ „warning“)."""
    name = R.LABEL_NAMEN[e.label]
    art = "success" if e.label in (R.KLONEN, R.MEHR_DEMOS) else "warning" if e.label == R.LERNER_WECHSELN else "info"
    return art, f"**Empfehlung: {name}.** {e.grund}"


def datenlage_text(d: R.Datenlage) -> str:
    ja = lambda b: "ja" if b else "nein"  # noqa: E731
    return (f"Demonstrationen streuen: {ja(d.streuen)}; Experte abfragbar: {ja(d.abfragen)}; Lerner trifft jede Beschriftung: {ja(d.trifft_demos)}; "
            f"Modell bekannt: {ja(d.modell)}; Experte vielgestaltig: {ja(d.vielgestaltig)}; Hinweis im Eingang: {ja(d.hinweis)}")


# ----------------------------------------------------------------------------------------------------------------------------------- Aufbereitung für die App

def zaehlungen_fuer_diagramm(zeilen=None) -> dict:
    """{Beschriftung: {"Regel": k, "immer Klonen": k, "immer mehr Demos": k, "immer DAgger": k, "zellen": m}} für Rückschau und Vorhersage 2, je Maß."""
    aus = {}
    for gruppe, kurz in (("rueckschau", "Rückschau"), ("vorhersage2", "Vorhersage 2")):
        z = R.zaehle(zaehlzeilen(gruppe, zeilen))
        for mass in MASSE:
            aus[f"{kurz}: {MASS_NAMEN[mass]}"] = {name: z[name][mass] for name in z} | {"zellen": z["Regel"][f"zellen_{mass}"]}
    return aus


def gerechnete_zellen(zeilen=None) -> list:
    return [z for z in (alle_zeilen() if zeilen is None else zeilen) if z["quelle"] == "gerechnet"]


def passende_zeile(rutschen: int, lerner: int, zeilen=None):
    """Die gerechnete Zelle mit genau diesen Einstellungen (Rückschau oder frisch), sonst None."""
    for z in gerechnete_zellen(zeilen):
        if z["rutschen"] == rutschen and z["lerner"] == lerner:
            return z
    return None


def tabelle_gerechnet(zeilen) -> list:
    """Zeilen für st.dataframe: gerechnete Zellen mit der Aussage der Regel und dem Ergebnis je Maß."""
    aus = []
    for z in zeilen:
        aus.append({"Zelle": z["id"], "Datenlage": z["titel"], "Regel sagt": label_name(z["vorhersage"]),
                    "Ergebnis Regret": label_name(z["ergebnis_regret"]), "Treffer Regret": treffer_text(z, "ergebnis_regret"),
                    "Ergebnis Ausfälle": label_name(z["ergebnis_ausfaelle"]), "Treffer Ausfälle": treffer_text(z, "ergebnis_ausfaelle")})
    return aus


def treffer_text(z: dict, schluessel: str) -> str:
    if z[schluessel] is None:
        return "–"
    return "ja" if R.treffer(z["vorhersage"], z[schluessel]) else "nein"


def tabelle_dispatching(zeilen) -> list:
    return [{"Zelle": z["id"], "Datenlage": z["titel"].replace("Dispatching (wT): ", ""), "Klonen (sechsmal so viele Instanzen)": z["text"]["b"], "DAgger": z["text"]["c"],
             "DAgger gegen Klonen": z["beziehung_c_b"]["regret"]} for z in zeilen]


def tabelle_zitiert(zeilen) -> list:
    return [{"Zelle": z["id"], "Stück": f"{z['stueck']}: {C.STUECKE[z['stueck']][1]}", "Zeile": z["titel"], "Gemessen (Zahl der Quelle)": _text_zeile(z), "Anmerkung": z["hinweis"]} for z in zeilen]


def _text_zeile(z: dict) -> str:
    t = z["text"]
    if "urteil" in t:
        return t["urteil"]
    return "; ".join(f"{v}: {t[v]}" for v in ("a", "b", "c") if v in t)


def preisschild(zeile: dict | None) -> list:
    """Was jedes Verfahren kostet: Läufe des Experten, Läufe des Lerners, beschriftete Paare (Mittel der gerechneten Zelle, falls vorhanden). Keine Rechenzeiten (nicht gemessen)."""
    laeufe = {"a": (C.LAUEFE_A, 0), "b": (C.LAUEFE_B, 0), "c": (1, C.RUNDEN_DAGGER), "d": (C.LAUEFE_D, 0)}
    namen = {"a": "Klonen, 1 Lauf", "b": "Klonen, 11 Läufe", "c": "DAgger, 10 Runden", "d": "Klonen, 55 Läufe (nur zur Auskunft)"}
    zeilen = []
    for v in "abcd":
        paare = "–"
        if zeile is not None and v != "d":
            mittel = [m["paare"][v] for m in zeile.get("mengen_roh", [])]
            if mittel:
                paare = zahl(sum(mittel) / len(mittel), 1)
        zeilen.append({"Verfahren": namen[v], "Läufe des Experten": laeufe[v][0], "Läufe des Lerners (Experte beschriftet)": laeufe[v][1], "Beschriftete Paare im Mittel": paare,
                       "Vorwissen": "Läufe eines Experten" if v != "c" else "Experte als Orakel, das beliebige Zustände beschriftet"})
    return zeilen
