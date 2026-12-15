"""Imitation Learning: Welches Verfahren bei welcher Datenlage? - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Elftes Stück der Reihe „Imitation Learning“. Fünf Fragen zur Datenlage, eine Regel, deren Wortlaut seit der Messung der frischen Zellen unverändert ist, eine Karte der gemessenen Zellen, in der die Regel gegen die
festen Strategien „immer Klonen“ und „immer DAgger“ gezählt wird, und eine Gegenprobe, die zwei Zellen live nachrechnet.

Lauffähig mit: streamlit run app.py
"""

import streamlit as st

import ivw_algorithm as A
import ivw_constants as C
import ivw_evaluation as ev
import ivw_rule as R
from ivw_layout import dunkles_design, kopf_css
from ivw_presets import (
    bounds,
    init_session_state_defaults,
    load_permalink_settings,
    sidebar_presets,
    sync_query_params,
)
from ivw_visualization import build_treffer, build_zelle

st.set_page_config(page_title="Imitation Learning: Welches Verfahren? – Sebastian Hanisch", layout="wide")


@st.cache_data(show_spinner=False)
def _zeilen():
    return ev.alle_zeilen()


@st.cache_data(show_spinner=False, max_entries=4)
def _gegenprobe(rutschen, lerner):
    return A.menge_messen(rutschen, lerner, C.MENGEN_RUECKSCHAU[0])


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in ivw_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🧭 Imitation Learning: Welches Verfahren bei welcher Datenlage?")
st.markdown(
    """
Nach zehn Stücken über **Verhaltensklonen**, **DAgger**, mehr Demonstrationen, verdeckte Ursachen, vielgestaltige Experten und das Rückrechnen eines Ziels fragt dieses Stück: **Welches Verfahren nimmt man bei welcher Datenlage?**
Fünf Fragen zur Datenlage ergeben ein Hauptverfahren und Zusätze mit Quelle. Die Regel dahinter ist aus den Zellen der ersten Stücke abgeleitet und **seit** der Messung frischer Zellen unverändert (die Prüfsumme zeigt das; die Reihenfolge davor kann die Demo nicht belegen);
die **Karte der Zellen** weiter unten zählt getrennt, was die Regel auf den Zellen traf, aus denen sie stammt (Rückschau), und was auf den frischen (Vorhersage), jeweils gegen „immer Klonen“, „immer mehr Demos“ und „immer DAgger“.

Weiter unten: **🔬 Gegenprobe** (zwei Zellen live nachgerechnet), **🧮 Beispiel von Hand**, **🚧 Wo die Annahmen enden** und **📐 Mathematische Formulierung**.
"""
)

with st.expander("So ist die Demo aufgebaut", expanded=True):
    st.markdown(
        """
1. **Fünf Fragen (Seitenleiste):** Streuen die Demonstrationen (Rutschen > 0)? Kann der Experte weitere Zustände beschriften? Welcher Lerner? Ist das Übergangsmodell bekannt? Ist der Experte vielgestaltig? Hängt ein Merkmal im Eingang mit der Aktion zusammen?
2. **Das Hauptverfahren** hängt nur an drei Antworten: Streuen die Demonstrationen, trifft der Lerner jede Beschriftung (Tabelle und 1-NN: ja; flache Bäume und andere Lerner: nicht immer), ist der Experte abfragbar.
   Die anderen drei Fragen liefern **Zusätze** mit Quelle und der Angabe, ob die Aussage gemessen ist; sie ändern das Hauptverfahren nicht.
3. **Gemessen** ist im Labyrinth (10 × 10, 22 % Regale, Rutschen 0 bis 20 %) mit vier Lernern in Mengen zu je 40 Labyrinthen: Klonen mit einem Lauf (A), Klonen mit 11 Läufen (B, so viele Läufe wie DAgger nach zehn Runden), DAgger nach zehn Runden (C).
   Ein **Ausfall** ist ein Regret über 5 (eine Messkonvention dieser Demo). Welches Verfahren vorn liegt, entscheidet eine feste Einstufung (siehe Mathematische Formulierung), kein Test.

*Abgrenzung:* Die Stücke 1 bis 10 sind die Quelle; hier wird nichts neu erklärt, sondern gezählt, wo die Regel stimmte.
        """
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, das aktive Preset ist hervorgehoben
    st.header("❓ Datenlage")
    rutschen = st.slider("1. Rutschen in % der Schritte (0 = die Demonstrationen streuen nicht)", *bounds("rutschen_slider"), key="rutschen_slider",
                         help="Mit dieser Wahrscheinlichkeit läuft der Roboter statt in die gewählte Richtung in eine der beiden Querrichtungen. Ohne Rutschen läuft der Experte jedes Mal denselben Weg; mit Rutschen streuen die Läufe. Gemessen sind 0, 5, 10 und 15 % (und 20 % in einzelnen Zeilen).")
    abfragen = st.checkbox("2. Der Experte kann weitere Zustände beschriften", key="abfragen_check",
                           help="Nötig für DAgger: Der Experte beschriftet die Zustände, in die der Lerner selbst gerät.")
    lerner = st.selectbox("Lerner", options=list(range(C.LERNER_MIN, C.LERNER_MAX + 1)), format_func=lambda i: C.LERNER_NAMEN[i], key="lerner_select",
                          help="Tabelle und 1-NN treffen jede Beschriftung der Demonstrationen, flache Bäume und jeder andere Lerner nicht immer. „Anderer Lerner“ ist im Labyrinth nicht gemessen.")
    modell = st.checkbox("3. Übergangsmodell und Belohnung sind bekannt", key="modell_check", help="Nötig für Rückschluss aufs Ziel, Maximale Entropie und Verteilungsabgleich (Stücke 7 bis 9).")
    vielgestaltig = st.checkbox("4. Der Experte wählt zwischen gleich guten Wegen", key="vielgestaltig_check", help="Stück 6: der vielgestaltige Experte.")
    hinweis = st.checkbox("5. Ein Merkmal im Eingang hängt mit der Aktion zusammen", key="hinweis_check", help="Stück 5: ein Hinweis, der der Aktion folgt, ohne sie zu verursachen (die letzte Aktion, ein Schrittzähler).")

sync_query_params({"rutschen_slider": int(rutschen), "abfragen_check": bool(abfragen), "lerner_select": int(lerner), "modell_check": bool(modell),
                   "vielgestaltig_check": bool(vielgestaltig), "hinweis_check": bool(hinweis)})

datenlage = R.Datenlage(streuen=int(rutschen) > 0, abfragen=bool(abfragen), trifft_demos=R.lerner_trifft_demos(int(lerner)), modell=bool(modell),
                        vielgestaltig=bool(vielgestaltig), hinweis=bool(hinweis))
empfehlung = R.empfehle(datenlage)
zeilen = _zeilen()

# --- 1. Empfehlung --------------------------------------------------------------------------------------------------------------------------

st.markdown("## 1️⃣ Empfehlung für diese Datenlage")
kind, text = ev.verdict_empfehlung(empfehlung)
getattr(st, kind)(text)
st.caption(ev.datenlage_text(datenlage) + ". „Trifft jede Beschriftung“ folgt aus dem Lerner (Tabelle, 1-NN: ja).")

if empfehlung.zusaetze:
    st.markdown("**Zusätze zu den Fragen 3 bis 5**")
    for z in empfehlung.zusaetze:
        st.markdown(f"* *Frage {z.frage}, {'gemessen' if z.gemessen else 'nicht gemessen'}:* {z.text} (Quelle: {z.quelle})")
st.markdown("**Wo das nicht gemessen ist**")
for g in empfehlung.grenzen:
    st.markdown(f"* {g}")

zelle = ev.passende_zeile(int(rutschen), int(lerner), zeilen)
st.markdown("### Diese Einstellung in der Karte")
if zelle is None:
    st.info(f"Rutschen {int(rutschen)} % mit „{C.LERNER_NAMEN[int(lerner)]}“ ist keine gerechnete Zelle der Karte (gerechnet: Rutschen 0, 5, 10 und 15 % mit Tabelle, 1-NN und Bäumen; nicht alle Paare). Die Empfehlung ist dann eine Übertragung der Regel, keine Messung.")
else:
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Regret im Mittel (Bereich: kleinste bis größte Menge)**")
        st.plotly_chart(build_zelle(zelle, "regret"), width="stretch", key="zelle_regret")
    with c2:
        st.markdown("**Ausfälle (Bereich: kleinste bis größte Menge)**")
        st.plotly_chart(build_zelle(zelle, "ausfaelle"), width="stretch", key="zelle_ausfaelle")
    hit_r, hit_a = R.treffer(zelle["vorhersage"], zelle["ergebnis_regret"]), R.treffer(zelle["vorhersage"], zelle["ergebnis_ausfaelle"])
    st.markdown(
        f"Zelle **{zelle['id']}** ({zelle['mengen']} Mengen zu je {C.MENGE_GROESSE} Labyrinthen; {ev.GRUPPEN[zelle['gruppe']].split(':')[0]}). Die Regel sagt **{ev.label_name(zelle['vorhersage'])}**; "
        f"gemessen war beim Regret **{ev.label_name(zelle['ergebnis_regret'])}** ({'getroffen' if hit_r else 'nicht getroffen'}), bei den Ausfällen **{ev.label_name(zelle['ergebnis_ausfaelle'])}** ({'getroffen' if hit_a else 'nicht getroffen'})."
    )
    st.caption("A: Klonen mit einem Lauf, B: Klonen mit 11 Läufen, C: DAgger nach zehn Runden, 55 Läufe zur Auskunft. Die Ergebnisse sind Einstufungen dieser Demo (siehe Mathematische Formulierung), keine Tests.")

st.markdown("### Was die Verfahren kosten")
st.dataframe(ev.preisschild(zelle), hide_index=True, width="stretch")
st.caption("Läufe und beschriftete Paare sind gezählt (Mittel der gewählten Zelle, falls gerechnet); **Rechenzeiten sind nicht gemessen** und stehen deshalb nicht in der Tabelle.")

st.markdown("---")

# --- 2. Karte der Zellen --------------------------------------------------------------------------------------------------------------------

st.subheader("🗺️ Karte der Zellen: Wo traf die Regel?")
st.caption("Ein Treffer heißt: Die Regel sagte dasselbe Verfahren voraus, das in der Zelle (nach der festen Einstufung) vorn lag. Gleiche Zählung für „immer Klonen“, „immer mehr Demos“ und „immer DAgger“. Zellen, die in der Quelle kein Ergebnis für ein Maß haben, zählen dort nicht mit.")
st.plotly_chart(build_treffer(ev.zaehlungen_fuer_diagramm(zeilen)), width="stretch", key="treffer")

for gruppe in ("rueckschau", "vorhersage2"):
    st.markdown(f"**{ev.GRUPPEN[gruppe]}**")
    gerechnet = [z for z in ev.zeilen_der_gruppe(gruppe, zeilen) if z["quelle"] == "gerechnet"]
    st.dataframe(ev.tabelle_gerechnet(gerechnet), hide_index=True, width="stretch")
    zitiert = [z for z in ev.zeilen_der_gruppe(gruppe, zeilen) if z["quelle"] == "zitiert"]
    if zitiert:
        st.caption("Aus den Zahlen von Stück 6 (zwei Mengen: Hauptmenge und Hold-out):")
        st.dataframe(ev.tabelle_gerechnet(zitiert), hide_index=True, width="stretch")
    kind, text = ev.verdict_zaehlung(ev.GRUPPEN[gruppe].split(":")[0], R.zaehle(ev.zaehlzeilen(gruppe, zeilen)), abgeleitet=gruppe == "rueckschau")
    getattr(st, kind)(text)
    if gruppe == "vorhersage2":
        st.warning(C.HINWEIS_VORHERSAGE2)

st.markdown(f"**{ev.GRUPPEN['vorhersage1']}**")
v1 = ev.zeilen_der_gruppe("vorhersage1", zeilen)
st.dataframe(ev.tabelle_dispatching(v1), hide_index=True, width="stretch")
kind, text = ev.verdict_v1(ev.zaehlung_v1(v1))
getattr(st, kind)(text)
st.caption("Die Bereiche sind kleinster bis größter Wert über fünf Pools, die Einstufung folgt derselben Regel wie im Labyrinth. Aus den Zahlen von Stück 10 (README, Zeile „Zählung der sechs Zellen“).")

with st.expander("Weitere Zeilen aus den Stücken 3 und 5 bis 9 (nicht gezählt)"):
    st.dataframe(ev.tabelle_zitiert(ev.zeilen_der_gruppe("weitere", zeilen)), hide_index=True, width="stretch")
    st.caption("Diese Zeilen beantworten andere Fragen (Hinweis, Ziel, Modell) oder haben keine Zahl für jedes Verfahren; sie stehen als Quelle der Zusätze da. Zahlen wörtlich aus den README der Stücke.")

st.markdown("---")

# --- 3. Gegenprobe --------------------------------------------------------------------------------------------------------------------------

st.subheader("🔬 Gegenprobe: zwei Zellen live nachgerechnet")
st.caption(f"{C.MENGE_GROESSE} Labyrinthe ab dem Zufalls-Seed {C.MENGEN_RUECKSCHAU[0]}, mit den Kernen dieser Demo (SplitMix64) neu gerechnet und mit den Zahlen der Stücke 3 und 4 verglichen. Nach einem Klick dauert die Rechnung einige Sekunden.")
cols = st.columns(len(ev.GEGENPROBEN))
for col, g in zip(cols, ev.GEGENPROBEN):
    with col:
        if st.button(f"Nachrechnen: {g.name}", key=f"gegenprobe_{g.zid}", width="stretch"):
            with st.spinner("Rechne …"):
                menge = _gegenprobe(g.rutschen, g.lerner)
            vergleich = ev.vergleich_gegenprobe(g, menge)
            st.dataframe([{"Verfahren": A.VERFAHREN_NAMEN[z["verfahren"]], "Regret neu": z["neu"][0], "Ausfälle neu": z["neu"][1], "Regret Quelle": z["erwartet"][0],
                           "Ausfälle Quelle": z["erwartet"][1], "gleich": "ja" if z["gleich"] else "nein"} for z in vergleich], hide_index=True, width="stretch")
            kind, text = ev.verdict_gegenprobe(vergleich)
            getattr(st, kind)(text)

st.markdown("---")

# --- Von Hand -------------------------------------------------------------------------------------------------------------------------------

beispiel = next(z for z in ev.gerechnete_zellen(zeilen) if z["id"] == "R5")
reg = beispiel["werte"]["regret"]
a_text, b_text, c_text = (" | ".join(ev.zahl(x) for x in reg[v]) for v in "abc")
with st.expander("🧮 Beispiel von Hand: wie die Einstufung entscheidet"):
    st.markdown(
        f"""
Zelle **R5** (Tabelle, Rutschen 10 %, Mengen ab den Zufalls-Seeds 100000, 200000 und 300000, Regret im Mittel über 40 Labyrinthe je Menge):

* A (Klonen, 1 Lauf): {a_text}
* B (Klonen, 11 Läufe): {b_text}
* C (DAgger, 10 Runden): {c_text}

**Einstufung.** Ein Verfahren liegt „vorn“, wenn sein **größter** Wert unter dem **kleinsten** Wert des anderen liegt, „hinten“ im umgekehrten Fall, sonst „gleichauf“.
C gegen B: größter Wert von C {ev.zahl(max(reg['c']))}, kleinster von B {ev.zahl(min(reg['b']))}; kleinster von C {ev.zahl(min(reg['c']))} liegt über dem größten von B {ev.zahl(max(reg['b']))}: **{R.beziehung(reg['c'], reg['b'])}**.
B gegen A: größter Wert von B {ev.zahl(max(reg['b']))} liegt unter dem kleinsten von A {ev.zahl(min(reg['a']))}: **{R.beziehung(reg['b'], reg['a'])}**.
Also lag DAgger nicht vorn vor Klonen mit gleich vielen Läufen, mehr Läufe aber vor einem Lauf: Ergebnis **{ev.label_name(R.ergebnis(reg['a'], reg['b'], reg['c'], [x['a']['ausfaelle'] for x in beispiel['mengen_roh']]))}**.
Die Regel sagt für diese Datenlage {ev.label_name(beispiel['vorhersage'])}: Treffer. Der Test `tests/test_rule.py` rechnet die Einstufung an Handmengen nach.
        """
    )

# --- Grenzen --------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
st.markdown(
    """
| Annahme | Was passiert, wenn sie verletzt ist | Wer setzt an |
|---|---|---|
| **Die Regel gilt für andere Lerner** | Gemessen sind im Labyrinth Tabelle, 1-NN und zwei flache Bäume, im Planungsproblem (Stück 10) Logit und Bäume ohne Rutschen. Für alles andere überträgt die Regel nur. | – |
| **Mit Rutschen und flachem Baum ist „Lerner wechseln“ richtig** | Nicht durchweg: Bei den Ausfällen lag DAgger in 4 von 6 Zellen vorn, im Regret (Einstufung nach Bereichen über drei Mengen) nur in einer; im Mittel liegt DAgger im Regret in vier dieser sechs Zellen unter Klonen mit 11 Läufen. Die vier Funktionen der Regel wurden danach nicht geändert (Prüfsumme). | – |
| **Die Zählung beweist die Regel** | Acht frische Zellen, drei Mengen je Zelle, ein Labyrinthtyp; die Einstufung ist eine feste Regel dieser Demo, kein Test. Der Vorsprung gegen „immer mehr Demos“ beim Regret (6 gegen 5) hängt an dieser Einstufung: je Menge gepaart liegt die Regel mit 4 hinter 5. Die Rückschau ist keine Prüfung, die Zählung der Dispatching-Zellen nicht unabhängig. | – |
| **Der Hinweis (Frage 5) ändert das Verfahren** | Er ändert es nicht, er ändert die Zuverlässigkeit: Mit Hinweis im Eingang war der Regret der Tabelle schlechter; mit dem Schrittzähler heilten mehr Läufe es nicht (N = 55: 10,42 gegen 0,35), mit der letzten Aktion war der Schaden bei N = 55 nicht mehr klar (Stück 5). | Stück 5 |
| **Das Modell (Frage 3) lohnt immer** | Nur gegen die Tabelle gemessen und bei Rutschen; ohne Rutschen war nichts zu gewinnen. Der Vergleich ist kein fairer Wettkampf. | Stücke 7 bis 9 |
| **Ein Experte, ein Labyrinthtyp** | 10 × 10 mit 22 % Regalen, ein Experte mit Value Iteration; ein Experte, der sich irrt, ist nicht untersucht. | – |
| **Kosten** | Läufe und beschriftete Paare sind gezählt; Rechenzeiten und der Preis eines Experten-Etiketts sind nicht gemessen. | – |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Datenlage.** Fünf Angaben: $\sigma \in \{0, 1\}$ (die Demonstrationen streuen: Rutschen $> 0$), $q \in \{0, 1\}$ (der Experte ist abfragbar), $\tau \in \{0, 1\}$ (der Lerner trifft jede Beschriftung der Demonstrationen; Tabelle und 1-NN: 1)
sowie Modell, Vielgestaltigkeit und Hinweis (nur Zusätze).

**Regel (seit der Messung der frischen Zellen unverändert).**
$$h(\sigma, q, \tau) = \begin{cases} \text{Klonen} & \tau = 1,\ \sigma = 0 \\ \text{mehr Demonstrationen} & \tau = 1,\ \sigma = 1 \\ \text{Lerner wechseln} & \tau = 0,\ \sigma = 1 \\ \text{DAgger} & \tau = 0,\ \sigma = 0,\ q = 1 \\ \text{Lerner wechseln} & \tau = 0,\ \sigma = 0,\ q = 0 \end{cases}$$

**Einstufung.** Mit je Menge $m$ einem Wert $x_m$ (Verfahren X) und $y_m$ (Verfahren Y), kleiner ist besser:
$$X \text{ vorn vor } Y \iff \max_m x_m < \min_m y_m,\qquad X \text{ hinten} \iff \min_m x_m > \max_m y_m,\qquad \text{sonst gleichauf.}$$

**Ergebnis einer Zelle** (A: Klonen mit einem Lauf, B: Klonen mit 11 Läufen, C: DAgger nach zehn Runden): C vorn vor B: „DAgger“; sonst B vorn vor A: „mehr Demonstrationen“;
sonst, wenn A in keiner Menge einen Ausfall hat: „Klonen“; sonst „Lerner wechseln“ (kein Verfahren außerhalb der Streuung vorn). Die Zählung vergleicht $h$ mit dem Ergebnis, getrennt für den mittleren Regret und die Ausfälle.

**Regret.** $\text{Regret} = J_T(\pi^*) - J_T(\hat\pi)$ mit der Rückgabe $J_T$ über den Horizont $T$, exakt aus Zustandsverteilungen berechnet (wie in den Stücken 1 bis 4); ein Ausfall ist ein Regret über 5.

**Literatur.** Ross, Gordon und Bagnell (2011) führen DAgger ein und geben für Verhaltensklonen eine Worst-Case-Schranke der Größenordnung $T^2 \epsilon$ an; welches Verfahren bei welcher Datenlage das bessere ist, sagt diese Schranke nicht,
und diese Demo behauptet keine Aussage der Literatur dazu.
        """
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html)."
)
