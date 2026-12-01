"""
charts.py — Reusable Plotly charts with one consistent look.

Every chart function returns a Plotly figure. Pages show it with
st.plotly_chart(fig).
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from src.config import COLORS as C, FEATURE_LABELS

FONT = "Inter, -apple-system, Segoe UI, Roboto, sans-serif"
MIN_GROUP_SIZE = 30  # groups smaller than this are shown faded


def _layout(fig: go.Figure, title: str, height: int = 380) -> go.Figure:
    fig.update_layout(
        title=dict(text=title, font=dict(size=15, color=C["text"]), x=0.01, xanchor="left"),
        font=dict(family=FONT, size=12, color=C["text"]),
        paper_bgcolor="white",
        plot_bgcolor="white",
        height=height,
        margin=dict(l=10, r=20, t=55, b=10),
        hoverlabel=dict(bgcolor="white", font_size=12, font_family=FONT),
        showlegend=False,
    )
    fig.update_xaxes(showgrid=False, linecolor=C["border"], tickfont=dict(color=C["muted"]))
    fig.update_yaxes(gridcolor="#EEF2F7", linecolor=C["border"], tickfont=dict(color=C["muted"]),
                     zeroline=False)
    return fig


def attrition_donut(stayed: int, left: int) -> go.Figure:
    total = stayed + left
    fig = go.Figure(go.Pie(
        labels=["Stayed", "Left"],
        values=[stayed, left],
        hole=0.65,
        marker=dict(colors=[C["soft_blue"], C["red"]], line=dict(color="white", width=2)),
        textinfo="label+percent",
        hovertemplate="%{label}: %{value:,} employees (%{percent})<extra></extra>",
        sort=False,
        direction="clockwise",
    ))
    fig.add_annotation(text=f"<b>{left / total * 100:.1f}%</b><br>attrition",
                       showarrow=False, font=dict(size=18, color=C["text"]))
    return _layout(fig, "Overall attrition", height=340)


def count_bar(rate_df: pd.DataFrame, title: str, horizontal: bool = False) -> go.Figure:
    """Employees per group, split into stayed / left (counts, not rates)."""
    fig = go.Figure()
    for name, column, colour in (("Stayed", "Stayed", C["soft_blue"]), ("Left", "Left", C["red"])):
        kwargs = dict(x=rate_df[column], y=rate_df["Group"], orientation="h") if horizontal \
            else dict(x=rate_df["Group"], y=rate_df[column])
        fig.add_trace(go.Bar(
            name=name, marker_color=colour, **kwargs,
            hovertemplate="%{" + ("y" if horizontal else "x") + "}<br>" + name +
                          ": %{" + ("x" if horizontal else "y") + ":,} employees<extra></extra>",
        ))
    fig.update_layout(barmode="stack", showlegend=True)
    fig = _layout(fig, title, height=340)
    fig.update_layout(showlegend=True,
                      legend=dict(orientation="h", y=1.02, x=1, xanchor="right", yanchor="bottom"))
    axis_title = "Employees"
    if horizontal:
        fig.update_xaxes(title_text=axis_title)
    else:
        fig.update_yaxes(title_text=axis_title)
    return fig


def rate_bar(rate_df: pd.DataFrame, title: str, reference_rate: float = None,
             horizontal: bool = False, sort: bool = False, height: int = 380) -> go.Figure:
    """Attrition rate (%) per group.

    - Bars above the reference rate are red, the rest are navy.
    - Groups with fewer than MIN_GROUP_SIZE employees are faded.
    - The tooltip always shows the raw numbers (left / employees).
    """
    data = rate_df.copy()
    if sort:
        data = data.sort_values("Rate", ascending=horizontal)

    above = data["Rate"] > reference_rate if reference_rate is not None else np.zeros(len(data), bool)
    colours = [C["red"] if a else C["navy_light"] for a in above]
    opacity = [1.0 if n >= MIN_GROUP_SIZE else 0.4 for n in data["Employees"]]
    text = [f"{r:.1f}%" for r in data["Rate"]]
    custom = np.stack([data["Left"], data["Employees"]], axis=-1)

    if horizontal:
        bar = go.Bar(x=data["Rate"], y=data["Group"], orientation="h")
        hover = "<b>%{y}</b><br>Attrition rate: %{x:.1f}%"
    else:
        bar = go.Bar(x=data["Group"], y=data["Rate"])
        hover = "<b>%{x}</b><br>Attrition rate: %{y:.1f}%"

    bar.update(
        marker=dict(color=colours, opacity=opacity),
        text=text, textposition="outside", cliponaxis=False,
        customdata=custom,
        hovertemplate=hover + "<br>%{customdata[0]:,} of %{customdata[1]:,} employees left<extra></extra>",
    )
    fig = go.Figure(bar)
    fig = _layout(fig, title, height=height)

    max_rate = float(data["Rate"].max()) if len(data) else 0
    axis_range = [0, max(max_rate * 1.25, (reference_rate or 0) * 1.25, 5)]
    if horizontal:
        fig.update_xaxes(title_text="Attrition rate (%)", range=axis_range, ticksuffix="%",
                         showgrid=True, gridcolor="#EEF2F7")
        fig.update_yaxes(showgrid=False)
    else:
        fig.update_yaxes(title_text="Attrition rate (%)", range=axis_range, ticksuffix="%")

    if reference_rate is not None:
        line = dict(line_dash="dot", line_color=C["muted"], line_width=1.5,
                    annotation_text=f"Overall {reference_rate:.1f}%",
                    annotation_font=dict(size=11, color=C["muted"]))
        if horizontal:
            fig.add_vline(x=reference_rate, annotation_position="top", **line)
        else:
            fig.add_hline(y=reference_rate, annotation_position="top right", **line)
    return fig


def risk_gauge(probability: float, threshold: float) -> go.Figure:
    value = probability * 100
    if probability >= threshold:
        colour = C["red"]
    elif probability >= 0.20:
        colour = C["amber"]
    else:
        colour = C["green"]
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        number=dict(suffix="%", valueformat=".1f", font=dict(size=40, color=C["text"])),
        gauge=dict(
            axis=dict(range=[0, 100], ticksuffix="%", tickcolor=C["muted"]),
            bar=dict(color=colour, thickness=0.3),
            bgcolor="white",
            borderwidth=0,
            steps=[
                dict(range=[0, 20], color="#E8F5ED"),
                dict(range=[20, threshold * 100], color="#FDF5DE"),
                dict(range=[threshold * 100, 100], color="#FBE9E9"),
            ],
            threshold=dict(line=dict(color=C["navy"], width=3), thickness=0.85,
                           value=threshold * 100),
        ),
    ))
    fig = _layout(fig, "Estimated attrition probability", height=290)
    fig.update_layout(margin=dict(l=25, r=25, t=55, b=10))
    return fig


def contribution_bar(contrib_df: pd.DataFrame, top_n: int = 8) -> go.Figure:
    """Diverging bars: which inputs pushed this estimate up (red) or down (green)."""
    data = contrib_df.head(top_n).iloc[::-1].copy()
    data["Label"] = data["Feature"].map(lambda f: FEATURE_LABELS.get(f, f))
    colours = [C["red"] if v > 0 else C["green"] for v in data["Contribution"]]
    fig = go.Figure(go.Bar(
        x=data["Contribution"], y=data["Label"], orientation="h",
        marker_color=colours,
        hovertemplate="<b>%{y}</b><br>Effect on log-odds: %{x:+.2f}<extra></extra>",
    ))
    fig = _layout(fig, f"Top {len(data)} inputs that moved this estimate", height=360)
    fig.update_xaxes(title_text="← lowers estimate  |  raises estimate →",
                     zeroline=True, zerolinecolor=C["muted"], showgrid=True, gridcolor="#EEF2F7")
    fig.update_yaxes(showgrid=False)
    return fig


def scenario_bar(original: float, hypothetical: float, threshold: float) -> go.Figure:
    labels = ["Original profile", "Hypothetical scenario"]
    values = [original * 100, hypothetical * 100]
    colours = [C["red"] if v >= threshold * 100 else C["navy_light"] for v in values]
    fig = go.Figure(go.Bar(
        x=labels, y=values, marker_color=colours,
        text=[f"{v:.1f}%" for v in values], textposition="outside", cliponaxis=False,
        hovertemplate="%{x}: %{y:.1f}%<extra></extra>", width=0.45,
    ))
    fig = _layout(fig, "Model estimate: original vs hypothetical", height=340)
    fig.update_yaxes(title_text="Estimated probability (%)", ticksuffix="%",
                     range=[0, max(max(values) * 1.25, threshold * 100 * 1.25)])
    fig.add_hline(y=threshold * 100, line_dash="dot", line_color=C["muted"],
                  annotation_text=f"Flag threshold {threshold * 100:.0f}%",
                  annotation_position="top right",
                  annotation_font=dict(size=11, color=C["muted"]))
    return fig


def confusion_matrix_chart(tn: int, fp: int, fn: int, tp: int) -> go.Figure:
    z = [[tn, fp], [fn, tp]]
    text = [[f"<b>{tn}</b><br>Correctly not flagged", f"<b>{fp}</b><br>False alarm"],
            [f"<b>{fn}</b><br>Missed leaver", f"<b>{tp}</b><br>Correctly flagged"]]
    fig = go.Figure(go.Heatmap(
        z=z, x=["Predicted: Stay", "Predicted: Leave"], y=["Actual: Stayed", "Actual: Left"],
        text=text, texttemplate="%{text}", textfont=dict(size=13),
        colorscale=[[0, "#F2F6FB"], [1, C["soft_blue"]]], showscale=False,
        hovertemplate="%{y} / %{x}: %{z}<extra></extra>", xgap=4, ygap=4,
    ))
    fig = _layout(fig, "Confusion matrix (test set, threshold 0.4)", height=340)
    fig.update_yaxes(autorange="reversed", showgrid=False)
    return fig
