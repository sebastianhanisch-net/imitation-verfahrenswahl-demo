"""Plotly-Abbildungen. Alle Achsen sind gesperrt (fixedrange), damit Touch-Geräte beim Scrollen nicht am Diagramm hängen bleiben."""

import numpy as np
import plotly.graph_objects as go

import ivw_constants as C

VERFAHREN_TEXT = {"a": "Klonen, 1 Lauf", "b": "Klonen, 11 Läufe", "c": "DAgger, 10 Runden", "d": "Klonen, 55 Läufe"}
VERFAHREN_FARBE = {"a": C.COLOR_UNBEKANNT, "b": C.COLOR_KLONEN, "c": C.COLOR_DAGGER, "d": C.COLOR_MEHR}


def lock_axes(fig):
    fig.update_xaxes(fixedrange=True)
    fig.update_yaxes(fixedrange=True)
    return fig


def _base(fig, height=340):
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.25), plot_bgcolor="rgba(0,0,0,0)")
    return lock_axes(fig)


def build_zelle(zeile: dict, mass: str):
    """Ein Maß (Regret oder Ausfälle) der vier Verfahren in einer gerechneten Zelle: Mittel über die drei Mengen, Balken von der kleinsten bis zur größten Menge."""
    fig = go.Figure()
    for v in "abcd":
        werte = zeile["werte"][mass][v]
        mittel = float(np.mean(werte))
        fig.add_trace(go.Bar(x=[VERFAHREN_TEXT[v]], y=[mittel], marker_color=VERFAHREN_FARBE[v], name=VERFAHREN_TEXT[v],
                             error_y=dict(type="data", symmetric=False, array=[max(werte) - mittel], arrayminus=[mittel - min(werte)]),
                             hovertemplate="%{x}: Mittel %{y:.2f}<extra></extra>"))
    fig.update_yaxes(title="Regret im Mittel über 40 Labyrinthe" if mass == "regret" else "Ausfälle von 40 Labyrinthen (Mittel der Mengen)", rangemode="tozero")
    fig.update_layout(showlegend=False)
    return _base(fig)


def build_treffer(zaehlungen: dict):
    """Trefferzählung: je Gruppe und Maß die Zahl der getroffenen Zellen für die Regel und die beiden festen Strategien.
    `zaehlungen`: {Beschriftung: {"Regel": k, "immer Klonen": k, "immer mehr Demos": k, "immer DAgger": k, "zellen": m}}."""
    fig = go.Figure()
    farben = {"Regel": C.COLOR_KLONEN, "immer Klonen": C.COLOR_UNBEKANNT, "immer mehr Demos": C.COLOR_MEHR, "immer DAgger": C.COLOR_DAGGER}
    kategorien = list(zaehlungen)
    for name in ("Regel", "immer Klonen", "immer mehr Demos", "immer DAgger"):
        y = [zaehlungen[k][name] / zaehlungen[k]["zellen"] if zaehlungen[k]["zellen"] else 0 for k in kategorien]
        text = [f"{zaehlungen[k][name]} von {zaehlungen[k]['zellen']}" for k in kategorien]
        fig.add_trace(go.Bar(x=kategorien, y=y, name=name, marker_color=farben[name], text=text, textposition="outside", hovertemplate="%{x}: %{text}<extra>" + name + "</extra>"))
    fig.update_yaxes(title="Anteil getroffener Zellen", range=[0, 1.15], tickformat=".0%")
    fig.update_layout(barmode="group")
    return _base(fig, 360)
