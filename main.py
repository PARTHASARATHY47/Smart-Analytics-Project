# app/main.py  —  Smart Data Processing & Analytics Assistant
import os, re
import pandas as pd
import numpy as np
import streamlit as st
import streamlit.components.v1 as components
import plotly.express as px
import plotly.graph_objects as go
import time

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Smart Analytics Assistant",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Session Init ─────────────────────────────────────────────────────────────
DEFAULTS = {
    "page": "splash",
    "logged_in": False,
    "raw_df": None,
    "cleaned_df": None,
    "uploaded_name": None,
    "theme": "dark",
    "active_section": "upload"
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── Theme palettes ────────────────────────────────────────────────────────────
IS_DARK = st.session_state.theme == "dark"

DARK = dict(
    bg="#0a0c10", bg2="#10141c", bg3="#161b26", card="#12171f",
    border="#1e2535", border2="#2a3248",
    text="#e2e8f0", muted="#64748b", muted2="#94a3b8",
    input_bg="#161b26", input_border="#2a3248",
    section_bg="#12171f", section_border="#1e2535",
    kpi_bg="#161b26", kpi_border="#1e2535",
    tbl_head_bg="#161b26", tbl_head_color="#00d4aa",
    tbl_td_color="#e2e8f0", tbl_border="#1e2535",
    plot_bg="#10141c", plot_paper="rgba(0,0,0,0)",
    plot_grid="#1e2535",
    legend_bg="rgba(18,23,31,0.95)",
    btn_color="#0a0c10",
    scrollbar_track="#10141c", scrollbar_thumb="#2a3248",
    dqs_bar_bg="#161b26",
    nav_hover="rgba(0,212,170,0.08)", nav_active="rgba(0,212,170,0.12)",
    nav_color="#94a3b8", nav_active_color="#00d4aa",
    fill_opacity="0.08",
    login_shadow="0 24px 60px rgba(0,0,0,0.5)",
)
LIGHT = dict(
    bg="#f0f4f8", bg2="#ffffff", bg3="#f8fafc", card="#ffffff",
    border="#e2e8f0", border2="#cbd5e1",
    text="#0f172a", muted="#64748b", muted2="#475569",
    input_bg="#ffffff", input_border="#cbd5e1",
    section_bg="#ffffff", section_border="#e2e8f0",
    kpi_bg="#f8fafc", kpi_border="#e2e8f0",
    tbl_head_bg="#f1f5f9", tbl_head_color="#0284c7",
    tbl_td_color="#1e293b", tbl_border="#e2e8f0",
    plot_bg="#ffffff", plot_paper="rgba(255,255,255,0)",
    plot_grid="#e2e8f0",
    legend_bg="rgba(255,255,255,0.97)",
    btn_color="#ffffff",
    scrollbar_track="#f0f4f8", scrollbar_thumb="#cbd5e1",
    dqs_bar_bg="#e2e8f0",
    nav_hover="rgba(2,132,199,0.06)", nav_active="rgba(2,132,199,0.10)",
    nav_color="#64748b", nav_active_color="#0284c7",
    fill_opacity="0.06",
    login_shadow="0 20px 50px rgba(0,0,0,0.10)",
)

T       = DARK if IS_DARK else LIGHT
ACCENT  = "#00d4aa" if IS_DARK else "#0284c7"
ACCENT2 = "#0090ff" if IS_DARK else "#7c3aed"
ACCENT3 = "#b06cff" if IS_DARK else "#0ea5e9"
BTNG    = f"linear-gradient(135deg,{ACCENT},{'#00b38f' if IS_DARK else '#0369a1'})"

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600;700&display=swap');
:root{{--bg:{T['bg']};--bg2:{T['bg2']};--bg3:{T['bg3']};--card:{T['card']};
--border:{T['border']};--border2:{T['border2']};
--accent:{ACCENT};--accent2:{ACCENT2};--accent3:{ACCENT3};
--text:{T['text']};--muted:{T['muted']};--muted2:{T['muted2']};
--mono:'Space Mono',monospace;--sans:'DM Sans',sans-serif;}}

html,body,[data-testid="stAppViewContainer"],[data-testid="stApp"],.main,.block-container{{
  background:var(--bg)!important;color:var(--text)!important;font-family:var(--sans)!important;}}
[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stDecoration"]{{display:none!important;}}

/* Sidebar toggle button injected via JS */
#dp-sidebar-toggle{{
  position:fixed;top:12px;left:12px;z-index:999999;
  width:38px;height:38px;
  background:{T['bg3']};
  border:1px solid {T['border2']};
  border-radius:8px;
  display:flex;align-items:center;justify-content:center;
  cursor:pointer;
  box-shadow:0 2px 10px rgba(0,0,0,0.35);
  transition:all .2s;
  font-size:18px;line-height:1;
  color:{T['text']};
  user-select:none;
}}
#dp-sidebar-toggle:hover{{
  border-color:{ACCENT};
  background:{T['bg2']};
  box-shadow:0 2px 14px rgba(0,212,170,0.25);
  color:{ACCENT};
}}

/* FIX #1 – remove ALL top padding so login/splash sit at the very top */
.block-container{{
  padding-top:8px!important;
  padding-bottom:0!important;
  max-width:100%!important;
}}
/* Also kill any extra top margin from the main container */
[data-testid="stMainBlockContainer"]{{padding-top:0!important;margin-top:0!important;}}
section.main > div:first-child{{padding-top:0!important;}}

p,span,div,label,li{{color:{T['text']}!important;}}
h1,h2,h3,h4,h5,h6{{color:{T['text']}!important;font-family:var(--sans)!important;}}

/* Sidebar */
[data-testid="stSidebar"]{{background:{T['bg2']}!important;border-right:1px solid {T['border']}!important;}}
[data-testid="stSidebar"] *{{color:{T['text']}!important;font-family:var(--sans)!important;}}
[data-testid="stSidebar"] h2{{font-family:var(--mono)!important;font-size:10px!important;letter-spacing:3px!important;text-transform:uppercase!important;color:var(--accent)!important;}}
[data-testid="stSidebar"] hr{{border-color:{T['border']}!important;}}

/* FIX #1 – inputs, placeholders and upload area all fully visible */
input,textarea,[data-testid="stTextInput"] input{{
  background:{T['input_bg']}!important;border:1px solid {T['input_border']}!important;
  color:{T['text']}!important;border-radius:8px!important;font-family:var(--sans)!important;font-size:14px!important;}}
input::placeholder,textarea::placeholder{{color:{T['muted']}!important;opacity:1!important;}}
input:focus{{border-color:var(--accent)!important;box-shadow:0 0 0 2px rgba(0,212,170,.15)!important;}}

[data-testid="stTextInput"] label,[data-testid="stSelectbox"] label,
[data-testid="stSlider"] label,[data-testid="stCheckbox"] label,
[data-testid="stFileUploader"] label,[data-testid="stFileUploader"] small{{
  color:{T['muted2']}!important;font-size:11px!important;font-weight:600!important;
  letter-spacing:1.5px!important;text-transform:uppercase!important;font-family:var(--mono)!important;}}

/* FIX #3 – file uploader: every text element forced visible */
[data-testid="stFileUploader"] section,
[data-testid="stFileUploaderDropzone"]{{
  background:{T['input_bg']}!important;border:2px dashed {T['input_border']}!important;border-radius:10px!important;}}
[data-testid="stFileUploader"] section:hover,
[data-testid="stFileUploaderDropzone"]:hover{{border-color:var(--accent)!important;}}

/* All text inside the dropzone */
[data-testid="stFileUploader"] *,
[data-testid="stFileUploaderDropzone"] *,
[data-testid="stFileUploaderDropzoneInstructions"] *,
[data-testid="stFileUploader"] span,
[data-testid="stFileUploader"] p,
[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] div{{
  color:{T['text']}!important;opacity:1!important;}}

/* "Drag and drop" instruction text specifically */
[data-testid="stFileUploaderDropzoneInstructions"] span,
[data-testid="stFileUploaderDropzoneInstructions"] div,
[data-testid="stFileUploaderDropzoneInstructions"] p{{
  color:{T['muted2']}!important;opacity:1!important;}}

/* Browse files button */
[data-testid="stFileUploader"] button,
[data-testid="stFileUploaderDropzone"] button{{
  background:{T['bg3']}!important;color:{T['text']}!important;
  border:1px solid {T['border2']}!important;border-radius:6px!important;}}
[data-testid="stFileUploader"] button *,
[data-testid="stFileUploaderDropzone"] button *{{color:{T['text']}!important;opacity:1!important;}}

/* Uploaded file name row */
[data-testid="stFileUploader"] [data-testid="stFileUploaderFileName"],
[data-testid="stFileUploader"] [data-testid="stFileUploaderFileData"]{{
  background:{T['bg3']}!important;border:1px solid {T['border']}!important;border-radius:8px!important;}}
[data-testid="stFileUploader"] [data-testid="stFileUploaderFileName"] *,
[data-testid="stFileUploader"] [data-testid="stFileUploaderFileData"] *{{color:{T['text']}!important;opacity:1!important;}}

[data-testid="stSelectbox"]>div>div{{
  background:{T['input_bg']}!important;border:1px solid {T['input_border']}!important;
  border-radius:8px!important;color:{T['text']}!important;}}
[data-testid="stSelectbox"] svg{{fill:{T['muted2']}!important;}}

/* ── Selectbox dropdown popover — fixes invisible options in dark mode ── */
/* The popover container */
[data-baseweb="popover"],
[data-baseweb="popover"] *,
div[data-baseweb="popover"]>div,
div[data-baseweb="popover"]>div>div{{
  background:{T['input_bg']}!important;
  border:1px solid {T['border2']}!important;
}}
/* Each option list item */
[data-baseweb="menu"],
[data-baseweb="menu"] ul,
[data-baseweb="menu"] li,
[role="listbox"],
[role="listbox"] li,
[role="option"]{{
  background:{T['input_bg']}!important;
  color:{T['text']}!important;
  font-family:'DM Sans',sans-serif!important;
  font-size:14px!important;
}}
/* Option text spans */
[role="option"] span,
[role="option"] div,
[data-baseweb="menu"] li span,
[data-baseweb="menu"] li div{{
  color:{T['text']}!important;
  opacity:1!important;
}}
/* Hover state on option */
[role="option"]:hover,
[data-baseweb="menu"] li:hover,
li[aria-selected="false"]:hover{{
  background:{T['bg3']}!important;
  color:{ACCENT}!important;
}}
/* Selected/active option */
[role="option"][aria-selected="true"],
li[aria-selected="true"]{{
  background:{T['bg3']}!important;
  color:{ACCENT}!important;
  font-weight:600!important;
}}
[role="option"][aria-selected="true"] *,
li[aria-selected="true"] *{{
  color:{ACCENT}!important;
}}

/* FIX #1 – buttons have fully visible text in both modes */
.stButton>button{{
  background:{BTNG}!important;color:{T['btn_color']}!important;
  border:none!important;border-radius:8px!important;font-family:var(--sans)!important;
  font-weight:700!important;font-size:13px!important;padding:10px 20px!important;
  transition:all .2s!important;box-shadow:0 4px 14px rgba(0,212,170,.18)!important;width:100%!important;}}
.stButton>button:hover{{transform:translateY(-1px)!important;box-shadow:0 6px 20px rgba(0,212,170,.28)!important;}}
.stButton>button p,.stButton>button span{{color:{T['btn_color']}!important;font-weight:700!important;font-size:13px!important;}}

[data-testid="stCheckbox"] span{{color:{T['text']}!important;font-size:13px!important;}}
[data-testid="stCheckbox"] input[type="checkbox"]{{accent-color:var(--accent)!important;}}

/* Dataframe */
[data-testid="stDataFrame"]{{border-radius:10px!important;overflow:hidden!important;border:1px solid {T['border']}!important;}}
[data-testid="stDataFrame"] th{{background:{T['tbl_head_bg']}!important;color:{T['tbl_head_color']}!important;font-family:var(--mono)!important;font-size:11px!important;letter-spacing:1px!important;}}
[data-testid="stDataFrame"] td{{color:{T['tbl_td_color']}!important;background:{T['card']}!important;border-bottom:1px solid {T['tbl_border']}!important;font-size:13px!important;}}
[data-testid="stAlert"]{{border-radius:8px!important;}}
div[data-testid="stAlert"] p{{font-size:13px!important;color:{T['text']}!important;}}
[data-baseweb="slider"] [role="slider"]{{background:var(--accent)!important;border-color:var(--accent)!important;}}

::-webkit-scrollbar{{width:6px;height:6px;}}
::-webkit-scrollbar-track{{background:{T['scrollbar_track']};}}
::-webkit-scrollbar-thumb{{background:{T['scrollbar_thumb']};border-radius:3px;}}
::-webkit-scrollbar-thumb:hover{{background:var(--accent);}}

/* FIX #3 – Plotly legend and axis labels fully bright */
.js-plotly-plot .plotly .legend text,
.js-plotly-plot .plotly .legendtext,
.js-plotly-plot .plotly .legend .scrollbox text{{fill:{T['text']}!important;opacity:1!important;}}
.js-plotly-plot .plotly .gtitle{{fill:{T['text']}!important;}}
.js-plotly-plot .plotly .xtitle,.js-plotly-plot .plotly .ytitle{{fill:{T['muted2']}!important;}}
.js-plotly-plot .plotly .xtick text,.js-plotly-plot .plotly .ytick text{{fill:{T['muted2']}!important;opacity:1!important;}}
.js-plotly-plot .plotly .colorbar text{{fill:{T['text']}!important;opacity:1!important;}}
.js-plotly-plot .plotly .legend .bg{{fill:{T['legend_bg']}!important;}}

/* ── Custom Components ── */
.dp-topbar{{display:flex;align-items:center;justify-content:space-between;padding:14px 0 18px 0;margin-bottom:8px;}}
.dp-brand-title{{font-family:var(--mono);font-size:20px;font-weight:700;color:{T['text']};letter-spacing:1px;}}
.dp-brand-title span{{color:var(--accent);}}
.dp-tagline{{font-size:12px;color:{T['muted']};margin-top:3px;}}
.dp-status-pill{{background:rgba(0,212,170,.1);border:1px solid rgba(0,212,170,.3);color:var(--accent);
  padding:6px 14px;border-radius:20px;font-size:11px;font-family:var(--mono);display:flex;align-items:center;gap:6px;}}
.dp-status-dot{{width:7px;height:7px;background:var(--accent);border-radius:50%;animation:pdot 2s infinite;}}
@keyframes pdot{{0%,100%{{opacity:1;transform:scale(1);}}50%{{opacity:.4;transform:scale(.8);}}}}

/* FIX #6 – thin divider line only */
.dp-divider{{height:1px;background:{T['border']};margin:10px 0;border:none;}}

.dp-section{{background:{T['section_bg']};border:1px solid {T['section_border']};
  border-radius:12px;padding:22px;margin-bottom:16px;position:relative;overflow:hidden;}}
.dp-section::before{{content:'';position:absolute;top:0;left:0;right:0;height:2px;
  background:linear-gradient(90deg,{ACCENT},{ACCENT2},transparent);}}
.dp-section-title{{font-family:var(--mono);font-size:11px;font-weight:700;letter-spacing:3px;
  text-transform:uppercase;color:var(--accent);margin-bottom:16px;display:flex;align-items:center;gap:10px;}}
/* FIX #6 – simple thin line after section title */
.dp-section-title::after{{content:'';flex:1;height:1px;background:{T['border']};}}

.dp-kpi{{background:{T['kpi_bg']};border:1px solid {T['kpi_border']};
  border-radius:10px;padding:16px 20px;flex:1;min-width:130px;transition:border-color .2s,transform .2s;}}
.dp-kpi:hover{{border-color:var(--accent);transform:translateY(-2px);}}
.dp-kpi-label{{font-size:10px;font-family:var(--mono);letter-spacing:2px;text-transform:uppercase;color:{T['muted']};margin-bottom:8px;}}
.dp-kpi-value{{font-size:24px;font-weight:700;font-family:var(--mono);color:{T['text']};line-height:1;}}
.dp-kpi-sub{{font-size:11px;color:{T['muted']};margin-top:4px;}}
.dp-kpi-accent{{border-color:rgba(0,212,170,.3);}}
.dp-kpi-accent .dp-kpi-value{{color:var(--accent);}}

.dqs-bar-row{{display:flex;align-items:center;gap:12px;margin-bottom:10px;}}
.dqs-bar-label{{width:110px;font-size:11px;color:{T['muted2']};font-family:var(--mono);}}
.dqs-bar-bg{{flex:1;height:5px;background:{T['dqs_bar_bg']};border-radius:3px;overflow:hidden;}}
.dqs-bar-fill{{height:100%;border-radius:3px;}}
.dqs-bar-val{{width:44px;font-size:11px;font-family:var(--mono);color:{T['text']};text-align:right;}}

.dp-tag{{display:inline-flex;align-items:center;background:rgba(0,212,170,.08);
  border:1px solid rgba(0,212,170,.25);color:var(--accent);font-family:var(--mono);
  font-size:11px;letter-spacing:1px;padding:3px 10px;border-radius:4px;margin-right:6px;}}
.dp-tag.blue{{background:rgba(0,144,255,.08);border-color:rgba(0,144,255,.25);color:{ACCENT2};}}
.dp-tag.purple{{background:rgba(176,108,255,.08);border-color:rgba(176,108,255,.25);color:{ACCENT3};}}

/* Splash */
.dp-splash-wrap{{display:flex;flex-direction:column;align-items:center;justify-content:center;min-height:85vh;text-align:center;}}
.dp-splash-orb{{width:150px;height:150px;background:radial-gradient(circle,rgba(0,212,170,.2) 0%,transparent 70%);
  border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:60px;margin-bottom:26px;
  animation:forb 3s ease-in-out infinite;}}
@keyframes forb{{0%,100%{{transform:translateY(0);}}50%{{transform:translateY(-12px);}}}}
.dp-splash-title{{font-family:var(--mono);font-size:30px;font-weight:700;
  background:linear-gradient(135deg,{ACCENT} 0%,{ACCENT2} 50%,{ACCENT3} 100%);
  -webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;
  line-height:1.3;margin-bottom:10px;}}
.dp-splash-sub{{font-size:14px;color:{T['muted2']};letter-spacing:1px;margin-bottom:30px;}}

/* Login — FIX 1+2: title and form both inside middle column, no wrapper needed */
.dp-login-outer{{display:none;}}  /* no longer used */
.dp-login-card{{background:transparent;border:none;box-shadow:none;padding:0;width:100%;}}
.dp-login-heading{{font-family:var(--mono);font-size:22px;font-weight:700;color:{T['text']};margin-bottom:4px;}}
.dp-login-sub{{font-size:13px;color:{T['muted']};margin-bottom:20px;}}
.dp-login-hint{{text-align:center;font-size:11px;color:{T['muted']};font-family:var(--mono);}}

/* Kill any Streamlit column/block ghost backgrounds */
[data-testid="column"]{{background:transparent!important;}}
[data-testid="stVerticalBlock"]{{background:transparent!important;}}
[data-testid="stHorizontalBlock"]{{background:transparent!important;}}
[data-testid="stBlock"]{{background:transparent!important;}}
/* Remove the specific gray box Streamlit renders above form elements */
div[data-testid="stForm"],
div[data-testid="stFormSubmitButton"]{{background:transparent!important;border:none!important;box-shadow:none!important;}}
.dp-nav-section{{font-family:var(--mono);font-size:10px;letter-spacing:2px;color:{T['muted']};
  text-transform:uppercase;margin:16px 0 8px 4px;}}
[data-testid="stSidebar"] .stButton>button{{
  background:{T['bg3']}!important;color:{T['nav_color']}!important;
  border:1px solid {T['border']}!important;border-radius:8px!important;
  font-weight:500!important;font-size:12px!important;
  box-shadow:none!important;padding:8px 12px!important;
  margin-bottom:3px!important;text-align:left!important;}}
[data-testid="stSidebar"] .stButton>button:hover{{
  background:{T['nav_hover']}!important;border-color:var(--accent)!important;
  color:{T['nav_active_color']}!important;transform:none!important;box-shadow:none!important;}}
[data-testid="stSidebar"] .stButton>button p,
[data-testid="stSidebar"] .stButton>button span{{
  color:{T['nav_color']}!important;font-weight:500!important;font-size:12px!important;}}
[data-testid="stSidebar"] .stButton>button:hover p,
[data-testid="stSidebar"] .stButton>button:hover span{{color:{T['nav_active_color']}!important;}}
</style>
""", unsafe_allow_html=True)

# ── Plotly theming ────────────────────────────────────────────────────────────
def dark_fig(fig):
    fig.update_layout(
        paper_bgcolor=T['plot_paper'], plot_bgcolor=T['plot_bg'],
        font=dict(family="DM Sans", color=T['text'], size=12),
        title_font=dict(family="Space Mono", size=13, color=T['text']),
        xaxis=dict(gridcolor=T['plot_grid'], linecolor=T['plot_grid'],
                   tickfont=dict(color=T['muted2']), title_font=dict(color=T['muted2'])),
        yaxis=dict(gridcolor=T['plot_grid'], linecolor=T['plot_grid'],
                   tickfont=dict(color=T['muted2']), title_font=dict(color=T['muted2'])),
        # FIX #3: legend text fully visible
        legend=dict(font=dict(color=T['text'], size=13), bgcolor=T['legend_bg'],
                    bordercolor=T['border'], borderwidth=1),
        colorway=[ACCENT,ACCENT2,ACCENT3,"#f59e0b","#ef4444","#10b981","#ec4899"],
        margin=dict(l=10,r=10,t=40,b=10),
    )
    return fig

# ── Data helpers ──────────────────────────────────────────────────────────────
def standardize_columns(df):
    df = df.copy()
    df.columns = [str(c).strip().replace(" ","_").lower() for c in df.columns]
    return df

def simple_clean(df):
    df = standardize_columns(df)
    df = df.drop_duplicates().reset_index(drop=True)
    for col in df.columns:
        try:
            if pd.api.types.is_numeric_dtype(df[col]):
                df[col].fillna(df[col].mean(), inplace=True)
            else:
                df[col].fillna(df[col].mode()[0] if not df[col].mode().empty else "", inplace=True)
        except: df[col].fillna("", inplace=True)
    return df

def compute_quality_score(df_local):
    n=len(df_local); tc=df_local.size; nn=df_local.count().sum()
    completeness=(nn/tc*100) if tc>0 else 0
    dup=df_local.duplicated().sum()
    uniqueness=(1-(dup/n))*100 if n>0 else 100
    cs=[]
    for col in df_local.columns:
        ser=df_local[col]
        if pd.api.types.is_numeric_dtype(ser): cs.append(100)
        else:
            p=pd.to_datetime(ser,errors='coerce'); cs.append((p.notna().sum()/len(ser)*100) if len(ser)>0 else 100)
    consistency=np.mean(cs) if cs else 100
    vs=[]
    for col in df_local.select_dtypes(include=[np.number]).columns:
        ser=df_local[col].dropna()
        if len(ser)<2: vs.append(100); continue
        m,s=ser.mean(),ser.std(); within=ser[(ser>=m-4*s)&(ser<=m+4*s)].count(); vs.append((within/len(ser))*100)
    validity=np.mean(vs) if vs else 100
    w={"c":0.35,"u":0.15,"co":0.25,"v":0.25}
    overall=completeness*w["c"]+uniqueness*w["u"]+consistency*w["co"]+validity*w["v"]
    return round(overall,1),{"completeness":round(completeness,1),"uniqueness":round(uniqueness,1),
                              "consistency":round(consistency,1),"validity":round(validity,1)}

def is_id_like(c):
    return isinstance(c,str) and any(p in c.lower() for p in ['id','row','index','sr','serial','no','order_no','orderid'])

BKW=['sales','profit','amount','amt','revenue','price','total','quantity','qty','count','value']

def choose_preferred(cols,df_local):
    if not cols: return None
    lower=[c.lower() for c in cols]
    for kw in BKW:
        for i,c in enumerate(lower):
            if kw in c: return cols[i]
    cands=[c for c in cols if not is_id_like(c)]
    if cands:
        vs={c:(df_local[c].var() if pd.api.types.is_numeric_dtype(df_local[c]) else 0) for c in cands}
        try: return max(vs,key=vs.get)
        except: return cands[0]
    return cols[0]

def find_best_columns(df_local):
    numeric=[c for c in df_local.select_dtypes(include=['number']).columns if not is_id_like(c)]
    categorical=[c for c in df_local.select_dtypes(include=['object','category']).columns if not is_id_like(c)]
    date_cols=[]
    for c in df_local.columns:
        try:
            p=pd.to_datetime(df_local[c],errors='coerce')
            if p.notna().sum()>len(df_local)*0.3: date_cols.append(c)
        except: pass
    main_num=choose_preferred(numeric,df_local)
    second_num=next((c for c in numeric if c!=main_num),None)
    main_cat=None
    for k in ['category','segment','region','state','city','country','sub_category','department']:
        for c in categorical:
            if k in c.lower(): main_cat=c; break
        if main_cat: break
    if not main_cat and categorical:
        f={c:df_local[c].nunique() for c in categorical}
        fok={k:v for k,v in f.items() if v<=50}
        main_cat=max(fok,key=fok.get) if fok else max(f,key=f.get)
    return {"date":date_cols,"numeric":numeric,"categorical":categorical,
            "main_num":main_num,"second_num":second_num,"main_cat":main_cat}

def recommend_mappings(info):
    r={}
    dp=next((d for d in info.get('date',[]) if any(k in d.lower() for k in ['order','date','time','year','month','timestamp'])),None)
    if not dp and info.get('date'): dp=info['date'][0]
    if dp and info['main_num']: r['Line']=(dp,info['main_num']); r['Area']=(dp,info['main_num'])
    if info['main_cat'] and info['main_num']: r['Bar']=(info['main_cat'],info['main_num']); r['Box']=(info['main_cat'],info['main_num'])
    if info['main_num'] and info['second_num']: r['Scatter']=(info['main_num'],info['second_num'])
    if info['main_num']: r['Histogram']=(info['main_num'],)
    if info['main_cat']: r['Pie']=(info['main_cat'],)
    if len(info['numeric'])>=2: r['Heatmap']=(info['numeric'][0],info['numeric'][1])
    return r

# ════════════════════════════════════════════════════════════════════════════
# FIX #4: Splash uses correct name; FIX #5: goes direct to login
# ════════════════════════════════════════════════════════════════════════════
def splash_screen():
    st.markdown(f"""
    <div class="dp-splash-wrap">
        <div class="dp-splash-orb">📊</div>
        <div class="dp-splash-title">Smart Data Processing<br>&amp; Analytics Assistant</div>
        <div class="dp-splash-sub">Professional Analytics · AI Insights · Smart Charts</div>
        <div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;">
            <span class="dp-tag">UPLOAD</span><span class="dp-tag blue">CLEAN</span>
            <span class="dp-tag purple">ANALYZE</span><span class="dp-tag">VISUALIZE</span><span class="dp-tag blue">ASK AI</span>
        </div>
    </div>""", unsafe_allow_html=True)
    time.sleep(2.5)
    st.session_state.page="login"   # FIX #5 – straight to login, no empty page
    st.rerun()

def login_screen():
    # FIX 1: Use columns for EVERYTHING (title + form) so there is no separate
    # HTML block above the columns that causes a big empty gap.
    # FIX 2: Title lives INSIDE the middle column so no ghost box appears above it.
    _, mid, _ = st.columns([1, 1.6, 1])
    with mid:
        # Title + subtitle inside the same column — no separate st.markdown outside
        st.markdown(f"""
        <div style="text-align:center;padding-top:80px;margin-bottom:28px;">
            <div style="font-family:'Space Mono',monospace;font-size:28px;font-weight:700;
                background:linear-gradient(135deg,{ACCENT},{ACCENT2});
                -webkit-background-clip:text;-webkit-text-fill-color:transparent;
                background-clip:text;margin-bottom:6px;">Smart Analytics</div>
            <div style="font-size:12px;color:{T['muted']};letter-spacing:1px;">Secure access portal</div>
        </div>
        <div class="dp-login-card">
            <div class="dp-login-heading">🔐 Sign In</div>
            <div class="dp-login-sub">Enter your credentials to continue</div>
        </div>
        """, unsafe_allow_html=True)
        username = st.text_input("Username", placeholder="Enter username", key="login_user")
        password = st.text_input("Password", type="password", placeholder="Enter password", key="login_pass")
        st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
        if st.button("Access Dashboard →", use_container_width=True, key="login_btn"):
            if username == "sara" and password == "sara":
                st.session_state.logged_in = True
                st.session_state.page = "dashboard"
                st.rerun()
            else:
                st.error("⚠️  Invalid credentials. Try: sara / sara")
        st.markdown(f'<div style="height:1px;background:{T["border"]};margin:18px 0;"></div>', unsafe_allow_html=True)
        st.markdown('<div class="dp-login-hint">Demo credentials: sara / sara</div>', unsafe_allow_html=True)

# Router
if   st.session_state.page=="splash":    splash_screen()
elif st.session_state.page=="login":     login_screen()
elif st.session_state.page=="dashboard":
    if not st.session_state.logged_in: st.session_state.page="login"; st.rerun()

if st.session_state.page!="dashboard": st.stop()

try:
    from sklearn.linear_model import LinearRegression; SKLEARN_AVAILABLE=True
except: SKLEARN_AVAILABLE=False
try:
    from gtts import gTTS; GTTS_AVAILABLE=True
except: GTTS_AVAILABLE=False

os.makedirs("data",exist_ok=True); os.makedirs("reports",exist_ok=True)

# ════════════════════════════════════════════════════════════════════════════
# SIDEBAR  FIX #7: working nav   FIX #8: theme toggle
# ════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown(f"""<div style="padding:10px 0 14px 0;border-bottom:1px solid {T['border']};margin-bottom:14px;">
        <div style="display:flex;align-items:center;gap:10px;">
            <div style="width:34px;height:34px;background:linear-gradient(135deg,{ACCENT},{ACCENT2});
                border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:18px;">📊</div>
            <div>
                <div style="font-family:'Space Mono',monospace;font-size:13px;font-weight:700;color:{T['text']};">Smart Analytics</div>
                <div style="font-size:10px;color:{T['muted']};letter-spacing:1px;">ASSISTANT</div>
            </div></div></div>""", unsafe_allow_html=True)

    # FIX #8 – theme toggle
    theme_lbl="☀️  Switch to Light Mode" if IS_DARK else "🌙  Switch to Dark Mode"
    if st.button(theme_lbl,use_container_width=True,key="theme_btn"):
        st.session_state.theme="light" if IS_DARK else "dark"; st.rerun()

    st.markdown(f'<div style="height:1px;background:{T["border"]};margin:12px 0;"></div>', unsafe_allow_html=True)
    st.markdown("## Data Source")
    uploaded_file=st.file_uploader("Upload CSV / XLSX",type=["csv","xlsx"])
    st.markdown(f'<div style="height:1px;background:{T["border"]};margin:12px 0;"></div>', unsafe_allow_html=True)
    st.markdown("## Options")
    auto_clean     =st.checkbox("Auto-clean on upload",       value=True)
    show_recommend =st.checkbox("Show chart recommendations", value=True)
    use_browser_tts=st.checkbox("Prefer browser TTS",         value=True)
    st.markdown(f'<div style="height:1px;background:{T["border"]};margin:12px 0;"></div>', unsafe_allow_html=True)

    # FIX #7 – navigation buttons scroll to section anchors via JS
    st.markdown(f'<div class="dp-nav-section">Navigation</div>', unsafe_allow_html=True)
    NAV=[("upload","⬆️ Upload & Clean"),("quality","📈 Data Quality"),
         ("charts","💡 Chart Recommendations"),("builder","🔧 Chart Builder"),("ask","🤖 Ask AI")]
    for sid,lbl in NAV:
        if st.button(lbl,key=f"nav_{sid}",use_container_width=True):
            st.session_state.active_section=sid; st.rerun()

    st.markdown(f'<div style="height:1px;background:{T["border"]};margin:12px 0;"></div>', unsafe_allow_html=True)
    if st.button("🚪  Log Out",use_container_width=True,key="logout_btn"):
        st.session_state.logged_in=False; st.session_state.page="login"
        st.session_state.raw_df=None; st.session_state.cleaned_df=None; st.rerun()

# ────────────────────────────────────────────────────────────────────────────
# Scroll-to-section JS  (FIX #7)
# ────────────────────────────────────────────────────────────────────────────
active=st.session_state.active_section
st.markdown(f"""<script>
(function(){{
  var el=document.getElementById("{active}");
  if(el){{setTimeout(function(){{el.scrollIntoView({{behavior:"smooth",block:"start"}});}},300);}}
}})();
</script>""", unsafe_allow_html=True)

# ────────────────────────────────────────────────────────────────────────────
# Sidebar Toggle Button — injects a ☰/✕ button fixed top-left that
# clicks Streamlit's own sidebar toggle button reliably.
# ────────────────────────────────────────────────────────────────────────────
st.components.v1.html("""
<script>
(function() {
  // Remove any existing toggle we already injected
  var existing = window.parent.document.getElementById('dp-sidebar-toggle');
  if (existing) existing.remove();

  var btn = window.parent.document.createElement('div');
  btn.id = 'dp-sidebar-toggle';
  btn.title = 'Toggle Sidebar';
  btn.innerHTML = '&#9776;'; // ☰ hamburger icon

  // Inject CSS into parent document
  var style = window.parent.document.createElement('style');
  style.textContent = `
    #dp-sidebar-toggle {
      position: fixed;
      top: 12px;
      left: 12px;
      z-index: 999999;
      width: 38px;
      height: 38px;
      background: #161b26;
      border: 1px solid #2a3248;
      border-radius: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      box-shadow: 0 2px 10px rgba(0,0,0,0.4);
      transition: all 0.2s;
      font-size: 18px;
      line-height: 1;
      color: #e2e8f0;
      user-select: none;
      font-family: sans-serif;
    }
    #dp-sidebar-toggle:hover {
      border-color: #00d4aa;
      background: #10141c;
      box-shadow: 0 2px 14px rgba(0,212,170,0.3);
      color: #00d4aa;
    }
  `;
  window.parent.document.head.appendChild(style);

  btn.addEventListener('click', function() {
    // Try clicking Streamlit's native sidebar toggle button
    var toggleBtn =
      window.parent.document.querySelector('[data-testid="collapsedControl"]') ||
      window.parent.document.querySelector('[data-testid="stSidebarCollapseButton"] button') ||
      window.parent.document.querySelector('button[kind="header"]') ||
      window.parent.document.querySelector('[aria-label="Close sidebar"]') ||
      window.parent.document.querySelector('[aria-label="open sidebar"]');

    if (toggleBtn) {
      toggleBtn.click();
    } else {
      // Fallback: toggle sidebar visibility directly
      var sidebar = window.parent.document.querySelector('[data-testid="stSidebar"]');
      if (sidebar) {
        var isHidden = sidebar.style.display === 'none' ||
                       getComputedStyle(sidebar).transform.includes('matrix') ||
                       sidebar.getAttribute('aria-expanded') === 'false';
        // Try finding any collapse/expand button inside sidebar
        var sidebarBtn = sidebar.querySelector('button');
        if (sidebarBtn) sidebarBtn.click();
      }
    }

    // Toggle the icon between ☰ and ✕
    btn.innerHTML = btn.innerHTML === '&#9776;' ? '&#10005;' : '&#9776;';
    setTimeout(function() {
      // Reset icon to match actual sidebar state after transition
      var sb = window.parent.document.querySelector('[data-testid="stSidebar"]');
      if (sb) {
        var rect = sb.getBoundingClientRect();
        btn.innerHTML = rect.width > 50 ? '&#10005;' : '&#9776;';
      }
    }, 400);
  });

  window.parent.document.body.appendChild(btn);
})();
</script>
""", height=0)

# ════════════════════════════════════════════════════════════════════════════
# TOP BAR   FIX #2: title = "Smart Analytics Assistant"
# ════════════════════════════════════════════════════════════════════════════
st.markdown(f"""
<div class="dp-topbar">
    <div style="display:flex;align-items:center;gap:12px;">
        <div style="width:42px;height:42px;background:linear-gradient(135deg,{ACCENT},{ACCENT2});
            border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:20px;
            box-shadow:0 0 18px rgba(0,212,170,.2);">📊</div>
        <div>
            <div class="dp-brand-title">Smart <span>Analytics</span> Assistant</div>
            <div class="dp-tagline">Upload → Clean → Inspect → Visualize → Ask</div>
        </div>
    </div>
    <div><div class="dp-status-pill"><div class="dp-status-dot"></div>SYSTEM LIVE</div></div>
</div>
<div class="dp-divider"></div>
""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════
# SECTION 1 — Upload & Clean
# ════════════════════════════════════════════════════════════════════════════
uploaded=False
if uploaded_file:
    st.session_state.uploaded_name=uploaded_file.name
    try:
        df=pd.read_csv(uploaded_file) if uploaded_file.name.lower().endswith(".csv") else pd.read_excel(uploaded_file)
        st.session_state.raw_df=df; uploaded=True
        if auto_clean:
            st.session_state.cleaned_df=simple_clean(df); st.success("✅  Uploaded and auto-cleaned.")
        else: st.success("✅  Uploaded. Click Clean Data to preprocess.")
    except Exception as e:
        st.error(f"❌  Upload error: {e}"); st.session_state.raw_df=None

st.markdown('<div id="upload"></div>', unsafe_allow_html=True)
st.markdown('<div class="dp-section">', unsafe_allow_html=True)
st.markdown('<div class="dp-section-title">01 — Data Preview &amp; Cleaning</div>', unsafe_allow_html=True)

if st.session_state.raw_df is None:
    st.markdown(f"""<div style="text-align:center;padding:52px 20px;">
        <div style="font-size:44px;margin-bottom:14px;opacity:.3;">📂</div>
        <div style="font-size:15px;color:{T['muted']};">Upload a CSV or XLSX file from the sidebar</div>
        <div style="font-size:12px;color:{T['muted']};opacity:.7;margin-top:6px;">Supported: .csv, .xlsx — max 200 MB</div>
    </div>""", unsafe_allow_html=True)
else:
    r=len(st.session_state.raw_df); c=len(st.session_state.raw_df.columns)
    ca,cb,cc=st.columns([3,1,1])
    with ca:
        st.markdown(f"""<div style="display:flex;align-items:center;gap:12px;margin-bottom:14px;">
            <span style="font-size:22px;">📄</span>
            <div><div style="font-size:14px;font-weight:600;color:{T['text']};">{st.session_state.uploaded_name}</div>
            <div style="font-size:12px;color:{T['muted']};">{r:,} rows · {c} columns</div></div></div>""", unsafe_allow_html=True)
    with cb: st.markdown(f'<div class="dp-kpi dp-kpi-accent"><div class="dp-kpi-label">Rows</div><div class="dp-kpi-value">{r:,}</div></div>',unsafe_allow_html=True)
    with cc: st.markdown(f'<div class="dp-kpi"><div class="dp-kpi-label">Cols</div><div class="dp-kpi-value">{c}</div></div>',unsafe_allow_html=True)
    st.dataframe(st.session_state.raw_df.head(8),use_container_width=True,height=220)
    if st.button("🧹  Clean Data",key="clean_btn"):
        try:
            st.session_state.cleaned_df=simple_clean(st.session_state.raw_df)
            base=(st.session_state.uploaded_name or "data").split('.')[0]
            try: st.session_state.cleaned_df.to_csv(f"data/cleaned_{base}.csv",index=False)
            except: pass
            st.success("✅  Cleaning complete — duplicates removed, nulls filled.")
        except Exception as e: st.error(f"❌  Cleaning failed: {e}")

st.markdown('</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════
# SECTION 2 — DQS
# ════════════════════════════════════════════════════════════════════════════
if st.session_state.cleaned_df is not None:
    cleaned_df=st.session_state.cleaned_df
    overall_score,dqs=compute_quality_score(cleaned_df)
    rows_n=len(cleaned_df); cols_n=len(cleaned_df.columns)
    nunique_total=sum(cleaned_df.nunique())
    null_pct=round(cleaned_df.isnull().mean().mean()*100,1)

    st.markdown('<div id="quality"></div>', unsafe_allow_html=True)
    st.markdown('<div class="dp-section">', unsafe_allow_html=True)
    st.markdown('<div class="dp-section-title">02 — Data Quality &amp; Key Metrics</div>', unsafe_allow_html=True)

    k1,k2,k3,k4,k5=st.columns(5)
    sc="#00d4aa" if overall_score>=85 else ("#f59e0b" if overall_score>=70 else "#ef4444")
    with k1: st.markdown(f'<div class="dp-kpi dp-kpi-accent"><div class="dp-kpi-label">DQS Score</div><div class="dp-kpi-value" style="color:{sc};">{overall_score}</div><div class="dp-kpi-sub">out of 100</div></div>',unsafe_allow_html=True)
    with k2: st.markdown(f'<div class="dp-kpi"><div class="dp-kpi-label">Rows</div><div class="dp-kpi-value">{rows_n:,}</div></div>',unsafe_allow_html=True)
    with k3: st.markdown(f'<div class="dp-kpi"><div class="dp-kpi-label">Columns</div><div class="dp-kpi-value">{cols_n}</div></div>',unsafe_allow_html=True)
    with k4: st.markdown(f'<div class="dp-kpi"><div class="dp-kpi-label">Unique Values</div><div class="dp-kpi-value">{nunique_total:,}</div></div>',unsafe_allow_html=True)
    with k5:
        nc="#ef4444" if null_pct>10 else ("#f59e0b" if null_pct>5 else "#10b981")
        st.markdown(f'<div class="dp-kpi"><div class="dp-kpi-label">Null %</div><div class="dp-kpi-value" style="color:{nc};">{null_pct}%</div></div>',unsafe_allow_html=True)

    # FIX #6 – thin line separator
    st.markdown(f'<div style="height:1px;background:{T["border"]};margin:16px 0;"></div>', unsafe_allow_html=True)
    st.markdown(f'<div style="font-family:Space Mono,monospace;font-size:10px;letter-spacing:2px;color:{T["muted"]};text-transform:uppercase;margin-bottom:12px;">DQS Breakdown</div>', unsafe_allow_html=True)

    bh='<div>'
    for lbl,val,col in [("Completeness",dqs['completeness'],ACCENT),("Uniqueness",dqs['uniqueness'],ACCENT2),("Consistency",dqs['consistency'],ACCENT3),("Validity",dqs['validity'],"#f59e0b")]:
        bh+=f'<div class="dqs-bar-row"><div class="dqs-bar-label">{lbl}</div><div class="dqs-bar-bg"><div class="dqs-bar-fill" style="width:{val}%;background:{col};"></div></div><div class="dqs-bar-val" style="color:{col};">{val}%</div></div>'
    bh+='</div>'
    st.markdown(bh, unsafe_allow_html=True)

    tips=[]
    if dqs['completeness']<90: tips.append("💡  Fill missing values or remove empty rows")
    if dqs['uniqueness']<95:   tips.append("💡  Remove duplicates / check key columns")
    if dqs['consistency']<90:  tips.append("💡  Standardize date formats")
    if dqs['validity']<90:     tips.append("💡  Check numeric outliers")
    if tips:
        st.markdown("<br>",unsafe_allow_html=True)
        for t in tips: st.info(t)
    st.markdown('</div>', unsafe_allow_html=True)

    # ═══ Section 3 ──────────────────────────────────────────────────────────
    col_info=find_best_columns(cleaned_df)
    mappings=recommend_mappings(col_info)

    if show_recommend:
        st.markdown('<div id="charts"></div>', unsafe_allow_html=True)
        st.markdown('<div class="dp-section">', unsafe_allow_html=True)
        st.markdown('<div class="dp-section-title">03 — Smart Chart Recommendations</div>', unsafe_allow_html=True)
        CL=["Line","Bar","Scatter","Histogram","Pie","Area","Box","Heatmap"]
        CI={"Line":"📈","Bar":"📊","Scatter":"⚬","Histogram":"▬","Pie":"◉","Area":"◺","Box":"▣","Heatmap":"▦"}
        WY={"Line":"Trend over time","Bar":"Compare categories","Scatter":"Correlation","Histogram":"Distribution","Pie":"Proportion","Area":"Cumulative trend","Box":"Distribution & outliers","Heatmap":"Numeric density"}
        TC={"Line":"","Bar":"blue","Scatter":"blue","Histogram":"purple","Pie":"","Area":"","Box":"purple","Heatmap":"blue"}
        st.markdown(f'<div style="display:grid;grid-template-columns:28px 90px 1fr 1fr;gap:10px;padding:8px 10px;font-family:Space Mono,monospace;font-size:10px;letter-spacing:2px;color:{T["muted"]};text-transform:uppercase;border-bottom:1px solid {T["border"]};margin-bottom:4px;"><div></div><div>Chart</div><div>Suggested Mapping</div><div>Why</div></div>', unsafe_allow_html=True)
        for ch in CL:
            mp=mappings.get(ch); mt=", ".join(mp) if mp and isinstance(mp,(list,tuple)) else "No automatic mapping"
            st.markdown(f'<div style="display:grid;grid-template-columns:28px 90px 1fr 1fr;gap:10px;padding:9px 10px;border-bottom:1px solid {T["border"]};align-items:center;opacity:{"1" if mp else "0.35"};"><div style="font-size:14px;">{CI.get(ch,"📊")}</div><div><span class="dp-tag {TC.get(ch,"")}">{ch}</span></div><div style="font-size:12px;color:{T["muted2"]};font-family:Space Mono,monospace;">{mt}</div><div style="font-size:12px;color:{T["muted"]};">{WY.get(ch,"")}</div></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # ═══ Section 4 ──────────────────────────────────────────────────────────
    st.markdown('<div id="builder"></div>', unsafe_allow_html=True)
    st.markdown('<div class="dp-section">', unsafe_allow_html=True)
    st.markdown('<div class="dp-section-title">04 — Build &amp; Preview Chart</div>', unsafe_allow_html=True)

    CL2=["Line","Bar","Scatter","Histogram","Pie","Area","Box","Heatmap"]
    num_opts=col_info['numeric'] or list(cleaned_df.select_dtypes(include=[np.number]).columns)
    cat_opts=col_info['categorical'] or list(cleaned_df.select_dtypes(include=['object','category']).columns)
    date_opts=col_info['date'] or []

    def si(lst,val):
        try: return lst.index(val)
        except: return 0

    cb1,cb2=st.columns([1,2])
    with cb1: chosen_chart=st.selectbox("Chart Type",CL2)

    x_sel=y_sel=None; nbins=30; agg="sum"; heatmap_bins=10

    with cb2:
        if chosen_chart=="Line":
            xc=date_opts or num_opts or list(cleaned_df.columns); yc=num_opts or list(cleaned_df.columns)
            d=mappings.get("Line",(None,None)); c1,c2=st.columns(2)
            with c1: x_sel=st.selectbox("X (date)",xc,index=si(xc,d[0]))
            with c2: y_sel=st.selectbox("Y (numeric)",yc,index=si(yc,d[1]))
        elif chosen_chart=="Bar":
            xc=cat_opts or list(cleaned_df.columns); yc=num_opts or list(cleaned_df.columns)
            d=mappings.get("Bar",(None,None)); c1,c2,c3=st.columns(3)
            with c1: x_sel=st.selectbox("X (category)",xc,index=si(xc,d[0]))
            with c2: y_sel=st.selectbox("Y (numeric)",yc,index=si(yc,d[1]))
            with c3: agg=st.selectbox("Aggregation",["sum","mean","count"])
        elif chosen_chart=="Scatter":
            xc=yc=num_opts or list(cleaned_df.columns); d=mappings.get("Scatter",(None,None)); c1,c2=st.columns(2)
            with c1: x_sel=st.selectbox("X (numeric)",xc,index=si(xc,d[0]))
            with c2: y_sel=st.selectbox("Y (numeric)",yc,index=si(yc,d[1]))
        elif chosen_chart=="Histogram":
            xc=num_opts or list(cleaned_df.columns); c1,c2=st.columns(2)
            with c1: x_sel=st.selectbox("Column (numeric)",xc)
            with c2: nbins=st.slider("Bins",5,100,30)
        elif chosen_chart=="Pie":
            x_sel=st.selectbox("Category column",cat_opts or list(cleaned_df.columns))
        elif chosen_chart=="Area":
            xc=date_opts or num_opts or list(cleaned_df.columns); yc=num_opts or list(cleaned_df.columns); c1,c2=st.columns(2)
            with c1: x_sel=st.selectbox("X (date)",xc)
            with c2: y_sel=st.selectbox("Y (numeric)",yc)
        elif chosen_chart=="Box":
            c1,c2=st.columns(2)
            with c1: x_sel=st.selectbox("X (category)",cat_opts or list(cleaned_df.columns))
            with c2: y_sel=st.selectbox("Y (numeric)",num_opts or list(cleaned_df.columns))
        elif chosen_chart=="Heatmap":
            nc=col_info['numeric'] or list(cleaned_df.select_dtypes(include=[np.number]).columns)
            if len(nc)>=2:
                c1,c2,c3=st.columns(3)
                with c1: x_sel=st.selectbox("X (numeric)",nc,index=0)
                with c2: y_sel=st.selectbox("Y (numeric)",nc,index=1 if len(nc)>1 else 0)
                with c3: heatmap_bins=st.slider("Bins/axis",5,50,10)
            else: st.info("Need at least 2 numeric columns.")

    if st.button("⚡  Generate Chart",key="gen_chart"):
        try:
            fig=None
            if chosen_chart=="Line" and x_sel and y_sel:
                tmp=cleaned_df.copy(); tmp['_time']=pd.to_datetime(tmp[x_sel],errors='coerce'); tmp=tmp.dropna(subset=['_time'])
                if tmp.empty: st.error("X column cannot be parsed as dates.")
                else:
                    tmpm=tmp.set_index('_time').resample('M')[y_sel].sum().reset_index()
                    fig=dark_fig(px.line(tmpm,x='_time',y=y_sel,title=f"{y_sel} over time"))
                    fig.update_traces(line=dict(color=ACCENT,width=2.5),fill='tozeroy',fillcolor=f"rgba(0,212,170,{T['fill_opacity']})")
            elif chosen_chart=="Bar" and x_sel and y_sel:
                if agg=="sum": dft=cleaned_df.groupby(x_sel)[y_sel].sum().reset_index()
                elif agg=="mean": dft=cleaned_df.groupby(x_sel)[y_sel].mean().reset_index()
                else: dft=cleaned_df.groupby(x_sel)[y_sel].count().reset_index(name='count'); y_sel='count'
                fig=dark_fig(px.bar(dft,x=x_sel,y=y_sel,title=f"{y_sel} by {x_sel}",color_discrete_sequence=[ACCENT]))
            elif chosen_chart=="Scatter" and x_sel and y_sel:
                fig=dark_fig(px.scatter(cleaned_df,x=x_sel,y=y_sel,trendline="ols",title=f"{y_sel} vs {x_sel}",color_discrete_sequence=[ACCENT2]))
            elif chosen_chart=="Histogram" and x_sel:
                fig=dark_fig(px.histogram(cleaned_df,x=x_sel,nbins=nbins,title=f"Distribution of {x_sel}",color_discrete_sequence=[ACCENT3]))
            elif chosen_chart=="Pie" and x_sel:
                tmp=cleaned_df[x_sel].value_counts().reset_index(); tmp.columns=[x_sel,'count']
                fig=dark_fig(px.pie(tmp,names=x_sel,values='count',title=f"Proportion of {x_sel}",hole=0.4))
                fig.update_traces(textfont=dict(color=T['text'],size=12))  # FIX #3 pie labels
            elif chosen_chart=="Area" and x_sel and y_sel:
                tmp=cleaned_df.copy(); tmp['_time']=pd.to_datetime(tmp[x_sel],errors='coerce'); tmp=tmp.dropna(subset=['_time'])
                tmpm=tmp.set_index('_time').resample('M')[y_sel].sum().reset_index()
                fig=dark_fig(px.area(tmpm,x='_time',y=y_sel,title=f"{y_sel} area over time",color_discrete_sequence=[ACCENT2]))
            elif chosen_chart=="Box" and x_sel and y_sel:
                fig=dark_fig(px.box(cleaned_df,x=x_sel,y=y_sel,title=f"Box plot of {y_sel} by {x_sel}"))
            elif chosen_chart=="Heatmap" and x_sel and y_sel:
                xb=pd.cut(cleaned_df[x_sel],bins=heatmap_bins); yb=pd.cut(cleaned_df[y_sel],bins=heatmap_bins)
                pivot=pd.crosstab(xb,yb)
                fig=dark_fig(px.imshow(pivot.values,labels=dict(x=str(y_sel),y=str(x_sel)),
                    x=[str(i) for i in pivot.columns],y=[str(i) for i in pivot.index],
                    title=f"Heatmap: {x_sel} vs {y_sel}",color_continuous_scale="Teal"))
                fig.update_layout(coloraxis_colorbar=dict(tickfont=dict(color=T['text']),title=dict(font=dict(color=T['text']))))
            else:
                if x_sel or y_sel: st.error("Cannot build chart with chosen columns.")

            if fig is not None:
                # FIX #3 – final legend override for every chart type
                fig.update_layout(legend=dict(font=dict(color=T['text'],size=13),bgcolor=T['legend_bg'],bordercolor=T['border'],borderwidth=1))
                st.markdown(f'<div style="background:{T["card"]};border:1px solid {T["border"]};border-radius:12px;padding:16px;margin-top:10px;">',unsafe_allow_html=True)
                st.plotly_chart(fig,use_container_width=True)
                st.markdown('</div>',unsafe_allow_html=True)
        except Exception as e: st.error(f"Chart error: {e}")

    st.markdown('</div>', unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════════════════
# SECTION 5 — Ask AI
# ════════════════════════════════════════════════════════════════════════════
cleaned_df=st.session_state.get("cleaned_df",None)
st.markdown('<div id="ask"></div>', unsafe_allow_html=True)
st.markdown('<div class="dp-section">', unsafe_allow_html=True)
st.markdown('<div class="dp-section-title">05 — Ask AI (Dataset-Aware)</div>', unsafe_allow_html=True)

if cleaned_df is None or cleaned_df.empty:
    st.markdown(f'<div style="text-align:center;padding:40px;color:{T["muted"]};"><div style="font-size:38px;margin-bottom:12px;opacity:.3;">🤖</div><div>Upload and clean a dataset to enable AI Q&A</div></div>',unsafe_allow_html=True)
    st.markdown('</div>',unsafe_allow_html=True); st.stop()

MM={"jan":1,"january":1,"feb":2,"february":2,"mar":3,"march":3,"apr":4,"april":4,"may":5,"jun":6,"june":6,"jul":7,"july":7,"aug":8,"august":8,"sep":9,"september":9,"oct":10,"october":10,"nov":11,"november":11,"dec":12,"december":12}
DM={"monday":0,"tuesday":1,"wednesday":2,"thursday":3,"friday":4,"saturday":5,"sunday":6}
def ey(t): return [int(y) for y in re.findall(r"\b(19\d{2}|20\d{2})\b",t)]
def em(t): return [v for k,v in MM.items() if k in t]
def ed(t): return [v for k,v in DM.items() if k in t]
def dsc(df):
    nc=df.select_dtypes(include=[np.number]).columns
    for c in nc:
        if any(k in c.lower() for k in ["sale","revenue","amount","price","profit"]): return c
    return nc[0] if len(nc)>0 else None
def ddc(df):
    for c in df.columns:
        try: pd.to_datetime(df[c]); return c
        except: continue
    return None
def avf(df,text):
    words=set(re.findall(r"\b\w+\b",text.lower()))
    for col in df.select_dtypes(include=["object","category"]).columns:
        for v in sorted(df[col].dropna().astype(str).unique(),key=lambda x:-len(x)):
            if set(re.findall(r"\b\w+\b",v.lower())).issubset(words):
                return df[df[col].astype(str).str.lower()==v.lower()],v
    return df,None

st.markdown(f'<div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px;"><span class="dp-tag">total sales</span><span class="dp-tag blue">march sales</span><span class="dp-tag purple">2019 vs 2020 sales</span><span class="dp-tag">sales in india</span><span class="dp-tag blue">thursday sales</span></div>',unsafe_allow_html=True)
question=st.text_input("Ask a question about your data",placeholder="e.g. total sales in Q3 2021 ...",key="ask_input")

if st.button("🤖  Get Answer",key="ask_btn"):
    q=question.lower().strip(); df=cleaned_df.copy()
    dc=ddc(df); sc=dsc(df)
    if sc is None: st.error("No numeric column found."); st.stop()
    if dc:
        df["_dt"]=pd.to_datetime(df[dc],errors="coerce"); df=df.dropna(subset=["_dt"])
    df,mv=avf(df,q)
    years=ey(q); months=em(q); days=ed(q)
    if years  and "_dt" in df.columns: df=df[df["_dt"].dt.year.isin(years)]
    if months and "_dt" in df.columns: df=df[df["_dt"].dt.month.isin(months)]
    if days   and "_dt" in df.columns: df=df[df["_dt"].dt.weekday.isin(days)]

    if "compare" not in q and "vs" not in q:
        total=df[sc].sum(); label=f"Total {sc}"+(f" in {mv}" if mv else "")
        st.markdown(f"""<div style="background:rgba(0,212,170,.06);border:1px solid rgba(0,212,170,.25);
            border-radius:12px;padding:32px;text-align:center;margin-top:16px;">
            <div style="font-family:'Space Mono',monospace;font-size:11px;letter-spacing:3px;color:{ACCENT};text-transform:uppercase;margin-bottom:14px;">{label}</div>
            <div style="font-family:'Space Mono',monospace;font-size:40px;font-weight:700;color:{T['text']};letter-spacing:2px;">{total:,.2f}</div>
            <div style="font-size:12px;color:{T['muted']};margin-top:10px;">Calculated dynamically from dataset</div>
        </div>""",unsafe_allow_html=True); st.stop()

    if ("compare" in q or "vs" in q) and len(years)>=2:
        y1,y2=years[:2]
        if "_dt" not in df.columns: st.error("No date column found."); st.stop()
        v1=df[df["_dt"].dt.year==y1][sc].sum(); v2=df[df["_dt"].dt.year==y2][sc].sum()
        diff=v2-v1; dco="#10b981" if diff>=0 else "#ef4444"; ds="▲" if diff>=0 else "▼"
        c1,c2,c3=st.columns(3)
        with c1: st.markdown(f'<div class="dp-kpi"><div class="dp-kpi-label">{y1}</div><div class="dp-kpi-value" style="color:{ACCENT2};">{v1:,.2f}</div></div>',unsafe_allow_html=True)
        with c2: st.markdown(f'<div class="dp-kpi"><div class="dp-kpi-label">{y2}</div><div class="dp-kpi-value" style="color:{ACCENT3};">{v2:,.2f}</div></div>',unsafe_allow_html=True)
        with c3: st.markdown(f'<div class="dp-kpi dp-kpi-accent"><div class="dp-kpi-label">Difference</div><div class="dp-kpi-value" style="color:{dco};">{ds} {abs(diff):,.2f}</div></div>',unsafe_allow_html=True)
        st.stop()

    st.warning("Question understood, but required values were not found in the dataset.")

st.markdown('</div>', unsafe_allow_html=True)
