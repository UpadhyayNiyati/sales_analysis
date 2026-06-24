"""
dashboard.py  ·  Superstore Sales Analytics
============================================
Run:      python data/scripts/dashboard.py
Open:     http://127.0.0.1:8050
Prod:     gunicorn "data.scripts.dashboard:server" --bind 0.0.0.0:8050 --workers 2
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

import pandas as pd
import numpy as np
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output, dash_table

from config import cfg, get_logger
from data.scripts.data_connection import get_engine

logger = get_logger(__name__)

# ─────────────────────────────────────────────────────────────────────────────
# DATA
# ─────────────────────────────────────────────────────────────────────────────
try:
    DF = pd.read_sql("SELECT * FROM superstore_sales", con=get_engine())
    DF["order_date"] = pd.to_datetime(DF["order_date"])
    logger.info("Loaded %s rows", f"{len(DF):,}")
except FileNotFoundError as e:
    logger.error(e); sys.exit(1)

YEARS   = sorted(DF["order_year"].dropna().unique().astype(int).tolist())
REGIONS = sorted(DF["region"].dropna().unique().tolist())
CATS    = sorted(DF["category"].dropna().unique().tolist())
SEGS    = sorted(DF["segment"].dropna().unique().tolist())
MONTHS  = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
BANDS   = ["0%","1-10%","11-20%","21-30%","31-50%",">50%"]

# ─────────────────────────────────────────────────────────────────────────────
# THEME
# ─────────────────────────────────────────────────────────────────────────────
BG     = "#0b0e1a"
CARD   = "#111827"
CARD2  = "#162032"
BORDER = "#1e2d40"
V      = "#7c83f7"
C      = "#22d3ee"
G      = "#34d399"
A      = "#fbbf24"
R      = "#f87171"
PK     = "#e879a0"
MU     = "#64748b"
MU2    = "#94a3b8"
FG     = "#f1f5f9"
FG2    = "#cbd5e1"

PALETTE = [V, C, G, A, R, PK]
GRAD    = [[0,"#7c83f7"],[0.5,"#22d3ee"],[1,"#34d399"]]

# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────
def filt(yr, rg, ct, sg):
    d = DF.copy()
    if yr != "all": d = d[d["order_year"] == int(yr)]
    if rg != "all": d = d[d["region"]     == rg]
    if ct != "all": d = d[d["category"]   == ct]
    if sg != "all": d = d[d["segment"]    == sg]
    return d

def disc_band(v):
    if v == 0:      return "0%"
    elif v <= 0.10: return "1-10%"
    elif v <= 0.20: return "11-20%"
    elif v <= 0.30: return "21-30%"
    elif v <= 0.50: return "31-50%"
    else:           return ">50%"

def CL(h=280, barmode=None, legend=False, lcfg=None,
       xpfx="", xtick="", xsfx="",
       ypfx="$", ytick=",.0f", ysfx="",
       yrev=False, ann=None):
    """Return a clean Plotly layout dict."""
    lo = dict(
        height=h,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color=FG2, family="Inter,system-ui,sans-serif", size=12),
        margin=dict(l=8, r=8, t=10, b=8),
        showlegend=legend,
        hoverlabel=dict(bgcolor=CARD2, font_color=FG, font_size=13,
                        bordercolor=BORDER),
        xaxis=dict(gridcolor=BORDER, zerolinecolor=BORDER, linecolor=BORDER,
                   tickfont=dict(color=MU2, size=11),
                   tickprefix=xpfx, ticksuffix=xsfx, tickformat=xtick, title=None),
        yaxis=dict(gridcolor=BORDER, zerolinecolor=BORDER, linecolor=BORDER,
                   tickfont=dict(color=MU2, size=11),
                   tickprefix=ypfx, ticksuffix=ysfx, tickformat=ytick, title=None,
                   autorange="reversed" if yrev else True),
    )
    if barmode: lo["barmode"] = barmode
    if lcfg:    lo["legend"]  = lcfg
    if ann:     lo["annotations"] = ann
    return lo

LEG = dict(orientation="h", x=0, y=1.18,
           bgcolor="rgba(0,0,0,0)", font=dict(color=MU2, size=11))

# ─────────────────────────────────────────────────────────────────────────────
# UI COMPONENTS
# ─────────────────────────────────────────────────────────────────────────────
def kpi(label, value, sub, color, icon):
    return html.Div(style={
        "background": f"linear-gradient(135deg,{CARD},{CARD2})",
        "border": f"1px solid {BORDER}",
        "borderTop": f"3px solid {color}",
        "borderRadius": "12px",
        "padding": "18px 20px",
        "boxShadow": "0 4px 20px rgba(0,0,0,0.4)",
    }, children=[
        html.Div(style={"display":"flex","alignItems":"center","gap":"8px","marginBottom":"10px"}, children=[
            html.Span(icon, style={"fontSize":"18px"}),
            html.Span(label, style={"color":MU2,"fontSize":"10px","textTransform":"uppercase",
                                    "letterSpacing":"0.1em","fontWeight":"700"}),
        ]),
        html.Div(value, style={"color":color,"fontSize":"28px","fontWeight":"800",
                               "lineHeight":"1","letterSpacing":"-0.02em"}),
        html.Div(sub, style={"color":MU,"fontSize":"11px","marginTop":"6px"}),
    ])

def card(title, child_id, span=1, h="280px", subtitle=""):
    return html.Div(style={
        "background": f"linear-gradient(145deg,{CARD},{CARD2})",
        "border": f"1px solid {BORDER}",
        "borderRadius": "12px",
        "padding": "18px 16px",
        "gridColumn": f"span {span}",
        "boxShadow": "0 4px 18px rgba(0,0,0,0.35)",
    }, children=[
        html.Div(style={"marginBottom":"12px"}, children=[
            html.P(title, style={"color":FG,"fontSize":"13px","fontWeight":"700","margin":"0"}),
            html.P(subtitle, style={"color":MU,"fontSize":"11px","margin":"2px 0 0"}) if subtitle else html.Span(),
        ]),
        dcc.Graph(id=child_id, config={"displayModeBar":False}, style={"height":h}),
    ])

def dropdown(gid, options, val="all", w="155px"):
    return dcc.Dropdown(id=gid, clearable=False, value=val,
        style={"backgroundColor":CARD2,"color":FG,"border":f"1px solid {BORDER}",
               "borderRadius":"8px","width":w,"fontSize":"13px","minWidth":w},
        options=options)

def label_dd(text, gid, options, val="all", w="155px"):
    return html.Div([
        html.Label(text, style={"color":MU2,"fontSize":"10px","fontWeight":"700",
                                "textTransform":"uppercase","letterSpacing":"0.08em",
                                "display":"block","marginBottom":"5px"}),
        dropdown(gid, options, val, w),
    ])

YR_O = [{"label":"All Years","value":"all"}]+[{"label":str(y),"value":y} for y in YEARS]
RG_O = [{"label":"All Regions","value":"all"}]+[{"label":r,"value":r} for r in REGIONS]
CT_O = [{"label":"All Categories","value":"all"}]+[{"label":c,"value":c} for c in CATS]
SG_O = [{"label":"All Segments","value":"all"}]+[{"label":s,"value":s} for s in SEGS]
