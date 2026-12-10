import json
import os
import subprocess
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="LOLIGO-HH // Bio-Containment Lab",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Session State & Passkey Override Dialog
# ---------------------------------------------------------------------------
if "ui_mode" not in st.session_state:
    st.session_state.ui_mode = "wetlab"  # "wetlab" | "xmas" | "npd"
if "override_msg" not in st.session_state:
    st.session_state.override_msg = ""

CHRISTMAS_KEYS = {"1225", "natal", "xmas", "christmas", "santa"}
NPD_KEYS = {"npd", "maincharacter", "slay", "iconic", "king"}
RESET_KEYS = {"reset", "normal", "wetlab", "0000"}


@st.dialog("CHAMBER SECURITY OVERRIDE")
def system_override_dialog():
    st.markdown(
        "Enter clearance passkey to reconfigure containment chamber environment:"
    )
    with st.form("override_form", clear_on_submit=True):
        passkey = st.text_input(
            "Passkey",
            type="password",
            placeholder="Enter override code...",
        )
        submitted = st.form_submit_button("EXECUTE OVERRIDE", use_container_width=True)

    if submitted:
        code = passkey.strip().lower().replace(" ", "")
        if code in CHRISTMAS_KEYS:
            st.session_state.ui_mode = "xmas"
            st.session_state.override_msg = "Cryo-Festive Protocol Engaged (1225)."
            st.rerun()
        elif code in NPD_KEYS:
            st.session_state.ui_mode = "npd"
            st.session_state.override_msg = "Main-Character Ego Protocol Unlocked."
            st.rerun()
        elif code in RESET_KEYS:
            st.session_state.ui_mode = "wetlab"
            st.session_state.override_msg = "Standard Wet-Lab Containment Restored."
            st.rerun()
        else:
            st.error("ACCESS DENIED // Invalid clearance passkey.")


# ---------------------------------------------------------------------------
# Theme Tokens & CSS Injection (Wet-Lab Default, Christmas Snow, Gen Z NPD)
# ---------------------------------------------------------------------------
THEMES = {
    "wetlab": {
        "bg": "#060B0E",
        "panel": "rgba(11, 24, 30, 0.85)",
        "border": "rgba(29, 233, 182, 0.28)",
        "accent": "#1DE9B6",
        "accent2": "#FFB300",
        "danger": "#FF5252",
        "text": "#E0F2F1",
        "muted": "#80CBC4",
        "grid": "rgba(29, 233, 182, 0.08)",
        "plotly_tpl": "plotly_dark",
        "title": "SPECIMEN CHAMBER // LOLIGO-HH-1952",
        "subtitle": "Sub-Surface Electrophysiology & Hodgkin-Huxley C89 Numerical Core",
        "badge": "CONTAINMENT: NOMINAL | 6.3°C FORMALIN BATH",
    },
    "xmas": {
        "bg": "#07130E",
        "panel": "rgba(16, 36, 26, 0.88)",
        "border": "rgba(255, 82, 82, 0.45)",
        "accent": "#00E676",
        "accent2": "#FF5252",
        "danger": "#FFD740",
        "text": "#FFF8E1",
        "muted": "#A5D6A7",
        "grid": "rgba(255, 215, 64, 0.10)",
        "plotly_tpl": "plotly_dark",
        "title": "NORTH POLE CRYO-LAB // LOLIGO-XMAS-1952",
        "subtitle": "Festive Action Potential Telemetry & Holiday Ion Flux Monitor",
        "badge": "OVERRIDE ACTIVE // SANTA CLAUS AXON PROTOCOL",
    },
    "npd": {
        "bg": "#120418",
        "panel": "rgba(34, 8, 46, 0.90)",
        "border": "rgba(255, 0, 170, 0.65)",
        "accent": "#FF00AA",
        "accent2": "#CCFF00",
        "danger": "#00F0FF",
        "text": "#FFF0FB",
        "muted": "#FF80DF",
        "grid": "rgba(255, 0, 170, 0.14)",
        "plotly_tpl": "plotly_dark",
        "title": "POV: I AM LITERALLY THE NEURON (GENIUS ERA)",
        "subtitle": "Honestly carrying this entire Numerical Methods class single-handedly ngl",
        "badge": "MAIN CHARACTER ENERGY: 1000% | NO CRUMBS LEFT",
    },
}

mode = st.session_state.ui_mode
T = THEMES[mode]


def inject_theme_css(theme_key: str, tokens: dict):
    snow_html = ""
    snow_css = ""
    if theme_key == "xmas":
        flakes = []
        for idx in range(28):
            left = (idx * 3.6) % 100
            delay = (idx * 0.43) % 8.0
            dur = 6.0 + (idx % 6) * 1.4
            size = 11 + (idx % 4) * 4
            glyph = "❄" if idx % 2 == 0 else "❅"
            flakes.append(
                f'<div class="snowflake" style="left:{left:.1f}%;animation-delay:{delay:.2f}s;'
                f'animation-duration:{dur:.1f}s;font-size:{size}px;">{glyph}</div>'
            )
        snow_html = f'<div class="snow-container">{"".join(flakes)}</div>'
        snow_css = """
        .snow-container {
            position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
            pointer-events: none; z-index: 9999; overflow: hidden;
        }
        .snowflake {
            position: absolute; top: -5%; color: rgba(255, 255, 255, 0.82);
            text-shadow: 0 0 6px rgba(180, 245, 255, 0.8);
            animation-name: snowfall; animation-timing-function: linear;
            animation-iteration-count: infinite;
        }
        @keyframes snowfall {
            0%   { transform: translateY(-5vh) rotate(0deg); opacity: 0.9; }
            100% { transform: translateY(105vh) rotate(360deg); opacity: 0.25; }
        }
        """

    st.markdown(
        f"""
        <style>
        {snow_css}
        .stApp {{
            background-color: {tokens["bg"]};
            background-image:
                linear-gradient({tokens["grid"]} 1px, transparent 1px),
                linear-gradient(90deg, {tokens["grid"]} 1px, transparent 1px),
                radial-gradient(circle at 85% 12%, {tokens["border"]}, transparent 42%);
            background-size: 28px 28px, 28px 28px, 100% 100%;
            color: {tokens["text"]};
        }}
        section[data-testid="stSidebar"] {{
            background-color: rgba(5, 10, 14, 0.95);
            border-right: 1px solid {tokens["border"]};
        }}
        .specimen-banner {{
            background: {tokens["panel"]};
            border: 1px solid {tokens["border"]};
            border-left: 5px solid {tokens["accent"]};
            border-radius: 10px;
            padding: 16px 22px;
            margin-bottom: 16px;
            box-shadow: 0 0 24px rgba(0, 0, 0, 0.55);
            backdrop-filter: blur(8px);
        }}
        .specimen-badge {{
            display: inline-block;
            font-family: monospace;
            font-size: 0.76rem;
            letter-spacing: 0.09em;
            color: {tokens["accent"]};
            border: 1px solid {tokens["border"]};
            padding: 2px 10px;
            border-radius: 999px;
            margin-bottom: 6px;
        }}
        .specimen-title {{
            font-family: monospace;
            font-size: 1.55rem;
            font-weight: 700;
            color: {tokens["text"]};
            margin: 0;
        }}
        .specimen-sub {{
            font-size: 0.92rem;
            color: {tokens["muted"]};
            margin: 4px 0 0 0;
        }}
        div[data-testid="stMetric"] {{
            background: {tokens["panel"]};
            border: 1px solid {tokens["border"]};
            border-radius: 8px;
            padding: 10px 14px;
        }}
        </style>
        {snow_html}
        """,
        unsafe_allow_html=True,
    )


inject_theme_css(mode, T)

# ---------------------------------------------------------------------------
# C89 Binary Compilation & Execution Helper
# ---------------------------------------------------------------------------
BIN_PATH = "../Engine/hh_sim"
SRC_PATH = "../Engine/hh_sim.c"
DATA_DIR = "../Data"

def ensure_binary() -> tuple[bool, str]:
    if os.path.exists(BIN_PATH) and os.access(BIN_PATH, os.X_OK):
        return True, "Binary ready."
    if not os.path.exists(SRC_PATH):
        return False, f"Source file '{SRC_PATH}' not found in current directory."
    cmd = ["gcc", "-std=c89", "-Wall", "-Wextra", "-pedantic", "-O2", SRC_PATH, "-o", BIN_PATH, "-lm"]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        return False, f"GCC C89 compilation failed:\n{res.stderr}"
    return True, "Compiled hh_sim.c with -std=c89 -pedantic."


def run_c_solver(dt: float, istim: float, t_start: float, t_end: float, t_max: float, out_dir: str) -> tuple[bool, str]:
    ok, msg = ensure_binary()
    if not ok:
        return False, msg
    os.makedirs(out_dir, exist_ok=True)
    cmd = [BIN_PATH, f"{dt}", f"{istim}", f"{t_start}", f"{t_end}", f"{t_max}", out_dir]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        return False, f"Solver runtime error:\n{res.stderr}"
    return True, res.stdout


# ---------------------------------------------------------------------------
# Sidebar Controls & System Override Button
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### 🧪 WET-LAB CONTROLS")
    st.caption("Parameters are passed straight to the C89 `./hh_sim` core.")

    dt_val = st.number_input("Time Step Δt (ms)", min_value=0.001, max_value=0.200, value=0.010, step=0.005, format="%.3f")
    istim_val = st.slider("Pulse Amplitude I_stim (μA/cm²)", min_value=0.0, max_value=50.0, value=10.0, step=0.5)
    t_start_val = st.number_input("Pulse Start t_start (ms)", min_value=0.0, max_value=25.0, value=5.0, step=0.5)
    t_end_val = st.number_input("Pulse End t_end (ms)", min_value=0.5, max_value=30.0, value=6.0, step=0.5)
    t_max_val = st.number_input("Simulation Horizon T_max (ms)", min_value=10.0, max_value=100.0, value=30.0, step=5.0)

    col_run1, col_run2 = st.columns(2)
    run_clicked = col_run1.button("▶ RUN C89", type="primary", use_container_width=True)
    reset_params = col_run2.button("↺ SPEC DEFAULT", use_container_width=True)

    if reset_params:
        dt_val, istim_val, t_start_val, t_end_val, t_max_val = 0.01, 10.0, 5.0, 6.0, 30.0
        run_clicked = True

    st.divider()
    st.markdown("### 🔐 CHAMBER SECURITY")
    if st.button("⚡ SYSTEM OVERRIDE", use_container_width=True):
        system_override_dialog()

    if mode != "wetlab":
        if st.button("Restore Standard Wet-Lab", use_container_width=True):
            st.session_state.ui_mode = "wetlab"
            st.session_state.override_msg = "Standard Wet-Lab Containment Restored."
            st.rerun()

# Run solver on first load or when button clicked
if run_clicked or not os.path.exists(os.path.join(DATA_DIR, "part_c_rk4.csv")):
    ok, log_out = run_c_solver(dt_val, istim_val, t_start_val, t_end_val, t_max_val, DATA_DIR)
    if not ok:
        st.error(log_out)
        st.stop()
    st.session_state.last_log = log_out

# ---------------------------------------------------------------------------
# Header Banner
# ---------------------------------------------------------------------------
st.markdown(
    f"""
    <div class="specimen-banner">
        <div class="specimen-badge">{T["badge"]}</div>
        <h1 class="specimen-title">{T["title"]}</h1>
        <p class="specimen-sub">{T["subtitle"]}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if st.session_state.override_msg:
    st.toast(st.session_state.override_msg)
    st.session_state.override_msg = ""

# Load generated CSVs
df_a = pd.read_csv(os.path.join(DATA_DIR, "part_a_gating.csv"))
df_b = pd.read_csv(os.path.join(DATA_DIR, "part_b_roots.csv"))
df_euler = pd.read_csv(os.path.join(DATA_DIR, "part_c_euler.csv"))
df_rk4 = pd.read_csv(os.path.join(DATA_DIR, "part_c_rk4.csv"))

# Top KPI Telemetry Strip
newton_row = df_b[df_b["method"] == "newton_raphson"].iloc[0]
bis_row = df_b[df_b["method"] == "bisection"].iloc[0]
v_peak_rk4 = df_rk4["V_mV"].max()
v_peak_euler = df_euler["V_mV"].max()

k1, k2, k3, k4 = st.columns(4)
if mode == "npd":
    k1.metric("Resting Slay Voltage (V_rest)", f"{newton_row['V_rest_mV']:.4f} mV", f"{int(newton_row['iterations'])} Newton iters (effortless)")
    k2.metric("RK4 Peak Era (V_max)", f"{v_peak_rk4:.2f} mV", "Literally unmatched accuracy")
    k3.metric("Euler Peak (Tryhard)", f"{v_peak_euler:.2f} mV", f"Δ = {abs(v_peak_rk4 - v_peak_euler):.3f} mV flop")
    k4.metric("Bisection Iters", f"{int(bis_row['iterations'])} steps", "Slow but steady bestie")
else:
    k1.metric("Resting Potential V_rest", f"{newton_row['V_rest_mV']:.6f} mV", f"Newton: {int(newton_row['iterations'])} iters")
    k2.metric("RK4 Spike Peak", f"{v_peak_rk4:.3f} mV", f"at t = {df_rk4.loc[df_rk4['V_mV'].idxmax(), 't_ms']:.2f} ms")
    k3.metric("Euler Spike Peak", f"{v_peak_euler:.3f} mV", f"ΔPeak = {v_peak_euler - v_peak_rk4:+.3f} mV")
    k4.metric("Bisection vs Newton", f"{int(bis_row['iterations'])} vs {int(newton_row['iterations'])} iters", "tol = 1e-6 mV")

# ---------------------------------------------------------------------------
# Main Navigation Tabs
# ---------------------------------------------------------------------------
tab_a, tab_b, tab_c, tab_2d, tab_extra = st.tabs([
    "📊 Bagian A: Gating & τ(V)",
    "🎯 Bagian B: V_rest Root-Finding",
    "⚡ Bagian C: Euler vs RK4",
    "🧬 2D Axon Chamber (Playback)",
    "🔬 Extra Credit: Stiffness & Phase",
])


def style_fig(fig: go.Figure, title_text: str, height: int = 430) -> go.Figure:
    fig.update_layout(
        template=T["plotly_tpl"],
        title=dict(text=title_text, font=dict(family="monospace", size=15, color=T["text"])),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(8, 16, 22, 0.72)",
        height=height,
        margin=dict(l=55, r=25, t=52, b=48),
        hovermode="x unified",
        legend=dict(bgcolor="rgba(0,0,0,0.45)", bordercolor=T["border"], borderwidth=1),
    )
    fig.update_xaxes(gridcolor=T["grid"], zerolinecolor=T["border"])
    fig.update_yaxes(gridcolor=T["grid"], zerolinecolor=T["border"])
    return fig


# === TAB A ===
with tab_a:
    st.markdown("#### Steady-State Gating Variables ($n_\\infty, m_\\infty, h_\\infty$) & Time Constants ($\\tau_n, \\tau_m, \\tau_h$)")
    c1, c2 = st.columns(2)
    with c1:
        fig_inf = go.Figure()
        fig_inf.add_trace(go.Scatter(x=df_a["V_mV"], y=df_a["m_inf"], name="m_∞ (Na+ act)", line=dict(color=T["accent2"], width=2.5)))
        fig_inf.add_trace(go.Scatter(x=df_a["V_mV"], y=df_a["h_inf"], name="h_∞ (Na+ inact)", line=dict(color=T["danger"], width=2.5, dash="dash")))
        fig_inf.add_trace(go.Scatter(x=df_a["V_mV"], y=df_a["n_inf"], name="n_∞ (K+ act)", line=dict(color=T["accent"], width=2.5)))
        fig_inf.add_vline(x=-55.0, line_dash="dot", line_color="#90A4AE", annotation_text="V=-55 (L'Hôpital)")
        fig_inf.add_vline(x=-40.0, line_dash="dot", line_color="#90A4AE", annotation_text="V=-40 (L'Hôpital)")
        fig_inf.update_xaxes(title_text="Membrane Voltage V (mV)")
        fig_inf.update_yaxes(title_text="Steady-State Open Fraction", range=[-0.02, 1.05])
        st.plotly_chart(style_fig(fig_inf, "Nilai Tunak Gerbang Ion vs V"), use_container_width=True)

    with c2:
        fig_tau = go.Figure()
        fig_tau.add_trace(go.Scatter(x=df_a["V_mV"], y=df_a["tau_m_ms"], name="τ_m (ms)", line=dict(color=T["accent2"], width=2.5)))
        fig_tau.add_trace(go.Scatter(x=df_a["V_mV"], y=df_a["tau_h_ms"], name="τ_h (ms)", line=dict(color=T["danger"], width=2.5, dash="dash")))
        fig_tau.add_trace(go.Scatter(x=df_a["V_mV"], y=df_a["tau_n_ms"], name="τ_n (ms)", line=dict(color=T["accent"], width=2.5)))
        fig_tau.update_xaxes(title_text="Membrane Voltage V (mV)")
        fig_tau.update_yaxes(title_text="Time Constant τ (ms)")
        st.plotly_chart(style_fig(fig_tau, "Konstanta Waktu τ(V) vs V"), use_container_width=True)

    with st.expander("Inspect Raw CSV (`part_a_gating.csv` — 301 rows)"):
        st.dataframe(df_a, use_container_width=True, height=240)

# === TAB B ===
with tab_b:
    st.markdown("#### Resting Membrane Potential $V_{rest}$ Root-Finding Comparison (`tol = 1e-6 mV`)")
    st.dataframe(df_b, use_container_width=True)

    # Plot F(V) around [-80, -50] mV
    v_grid = np.linspace(-80.0, -50.0, 200)
    # Interpolate from Part A steady-state curves to visualize F(V) = 0 cleanly
    ni_g = np.interp(v_grid, df_a["V_mV"], df_a["n_inf"])
    mi_g = np.interp(v_grid, df_a["V_mV"], df_a["m_inf"])
    hi_g = np.interp(v_grid, df_a["V_mV"], df_a["h_inf"])
    f_grid = (
        -120.0 * (mi_g ** 3) * hi_g * (v_grid - 50.0)
        - 36.0 * (ni_g ** 4) * (v_grid - (-77.0))
        - 0.3 * (v_grid - (-54.4))
    )

    fig_f = go.Figure()
    fig_f.add_trace(go.Scatter(x=v_grid, y=f_grid, name="F(V) Net Steady Current", line=dict(color=T["accent"], width=2.5)))
    fig_f.add_hline(y=0.0, line_dash="dash", line_color="#90A4AE")
    fig_f.add_trace(
        go.Scatter(
            x=[newton_row["V_rest_mV"]],
            y=[0.0],
            mode="markers+text",
            name="V_rest Root",
            text=[f"V_rest = {newton_row['V_rest_mV']:.4f} mV"],
            textposition="top right",
            marker=dict(size=12, color=T["accent2"], symbol="diamond"),
        )
    )
    fig_f.update_xaxes(title_text="Membrane Voltage V (mV)")
    fig_f.update_yaxes(title_text="F(V) (μA/cm²)")
    st.plotly_chart(style_fig(fig_f, "Kurva Fungsi Arus Tunak F(V) = 0 pada Selang [-80, -50] mV", height=380), use_container_width=True)

    with st.expander("C89 Solver Terminal Output (`stdout`)"):
        st.code(st.session_state.get("last_log", ""), language="text")

# === TAB C ===
with tab_c:
    st.markdown("#### Action Potential Simulation: Explicit Euler vs. RK4")
    fig_v = go.Figure()
    fig_v.add_trace(go.Scatter(x=df_rk4["t_ms"], y=df_rk4["V_mV"], name="RK4 V(t)", line=dict(color=T["accent"], width=2.8)))
    fig_v.add_trace(go.Scatter(x=df_euler["t_ms"], y=df_euler["V_mV"], name="Euler V(t)", line=dict(color=T["accent2"], width=2.0, dash="dash")))
    fig_v.add_vrect(x0=t_start_val, x1=t_end_val, fillcolor=T["accent2"], opacity=0.14, line_width=0, annotation_text="I_stim Pulse")
    fig_v.update_xaxes(title_text="Time t (ms)")
    fig_v.update_yaxes(title_text="Membrane Potential V (mV)")
    st.plotly_chart(style_fig(fig_v, "Potensial Membran V(t): Perbandingan Euler vs RK4", height=400), use_container_width=True)

    col_g1, col_g2 = st.columns(2)
    with col_g1:
        fig_gates = go.Figure()
        fig_gates.add_trace(go.Scatter(x=df_rk4["t_ms"], y=df_rk4["m"], name="m (RK4)", line=dict(color=T["accent2"], width=2.3)))
        fig_gates.add_trace(go.Scatter(x=df_rk4["t_ms"], y=df_rk4["h"], name="h (RK4)", line=dict(color=T["danger"], width=2.3)))
        fig_gates.add_trace(go.Scatter(x=df_rk4["t_ms"], y=df_rk4["n"], name="n (RK4)", line=dict(color=T["accent"], width=2.3)))
        fig_gates.add_trace(go.Scatter(x=df_euler["t_ms"], y=df_euler["m"], name="m (Euler)", line=dict(color=T["accent2"], width=1.4, dash="dot")))
        fig_gates.add_trace(go.Scatter(x=df_euler["t_ms"], y=df_euler["h"], name="h (Euler)", line=dict(color=T["danger"], width=1.4, dash="dot")))
        fig_gates.add_trace(go.Scatter(x=df_euler["t_ms"], y=df_euler["n"], name="n (Euler)", line=dict(color=T["accent"], width=1.4, dash="dot")))
        fig_gates.update_xaxes(title_text="Time t (ms)")
        fig_gates.update_yaxes(title_text="Gating Probability [0, 1]", range=[-0.02, 1.05])
        st.plotly_chart(style_fig(fig_gates, "Variabel Gerbang m(t), h(t), n(t)", height=380), use_container_width=True)

    with col_g2:
        fig_cond = go.Figure()
        fig_cond.add_trace(go.Scatter(x=df_rk4["t_ms"], y=df_rk4["g_Na_mScm2"], name="g_Na (RK4)", line=dict(color=T["accent2"], width=2.4)))
        fig_cond.add_trace(go.Scatter(x=df_rk4["t_ms"], y=df_rk4["g_K_mScm2"], name="g_K (RK4)", line=dict(color=T["accent"], width=2.4)))
        fig_cond.add_trace(go.Scatter(x=df_euler["t_ms"], y=df_euler["g_Na_mScm2"], name="g_Na (Euler)", line=dict(color=T["accent2"], width=1.5, dash="dash")))
        fig_cond.add_trace(go.Scatter(x=df_euler["t_ms"], y=df_euler["g_K_mScm2"], name="g_K (Euler)", line=dict(color=T["accent"], width=1.5, dash="dash")))
        fig_cond.update_xaxes(title_text="Time t (ms)")
        fig_cond.update_yaxes(title_text="Conductance (mS/cm²)")
        st.plotly_chart(style_fig(fig_cond, "Konduktansi Kanal Ion g_Na(t) dan g_K(t)", height=380), use_container_width=True)

# === TAB 2D: OFFLINE TIER 1 AXON & ION GATE VISUALIZER ===
with tab_2d:
    st.markdown("#### Offline 2D Membrane & Ion-Gate Playback (Driven by Precomputed CSV)")
    solver_choice = st.radio("Playback Data Source:", ["RK4 (`part_c_rk4.csv`)", "Euler (`part_c_euler.csv`)"], horizontal=True)
    df_play = df_rk4 if "RK4" in solver_choice else df_euler

    # Downsample to max ~600 frames for ultra-snappy JSON payload while preserving spike peak
    stride = max(1, len(df_play) // 600)
    df_sub = df_play.iloc[::stride].reset_index(drop=True)
    payload = {
        "t": df_sub["t_ms"].round(3).tolist(),
        "V": df_sub["V_mV"].round(2).tolist(),
        "n": df_sub["n"].round(4).tolist(),
        "m": df_sub["m"].round(4).tolist(),
        "h": df_sub["h"].round(4).tolist(),
        "gNa": df_sub["g_Na_mScm2"].round(2).tolist(),
        "gK": df_sub["g_K_mScm2"].round(2).tolist(),
        "Istim": df_sub["I_stim_uAcm2"].round(2).tolist(),
        "mode": mode,
    }

    canvas_html = f"""
    <div style="background:#070E13;border:1px solid {T['border']};border-radius:10px;padding:14px;font-family:monospace;color:{T['text']};">
      <div style="display:flex;flex-wrap:wrap;gap:12px;align-items:center;margin-bottom:10px;">
        <button id="btnPlay" style="background:{T['accent']};color:#041014;border:none;padding:6px 14px;border-radius:6px;font-weight:bold;cursor:pointer;">▶ PLAY</button>
        <button id="btnReset" style="background:#1B2B34;color:{T['text']};border:1px solid {T['border']};padding:6px 12px;border-radius:6px;cursor:pointer;">↺ RESET</button>
        <label style="font-size:12px;">Speed:
          <select id="speedSel" style="background:#0E1B24;color:{T['text']};border:1px solid {T['border']};padding:4px 8px;border-radius:4px;">
            <option value="0.1">0.1x (Ultra Slow-Mo)</option>
            <option value="0.25">0.25x (Slow-Mo)</option>
            <option value="0.5">0.5x</option>
            <option value="1" selected>1.0x (Normal)</option>
            <option value="2">2.0x (Fast)</option>
            <option value="5">5.0x (Turbo)</option>
          </select>
        </label>
        <div style="flex:1;min-width:220px;display:flex;align-items:center;gap:8px;">
          <span style="font-size:12px;">t:</span>
          <input id="scrubber" type="range" min="0" max="{len(df_sub)-1}" value="0" style="flex:1;accent-color:{T['accent']};">
          <span id="timeLabel" style="font-size:12px;min-width:74px;">0.00 ms</span>
        </div>
      </div>
      <canvas id="axonCanvas" width="880" height="340" style="width:100%;height:auto;border-radius:8px;background:#04090C;border:1px solid rgba(255,255,255,0.08);"></canvas>
    </div>

    <script>
    const DATA = {json.dumps(payload)};
    const canvas = document.getElementById("axonCanvas");
    const ctx = canvas.getContext("2d");
    const scrubber = document.getElementById("scrubber");
    const timeLabel = document.getElementById("timeLabel");
    const speedSel = document.getElementById("speedSel");
    const btnPlay = document.getElementById("btnPlay");
    const btnReset = document.getElementById("btnReset");

    let frameFloat = 0.0;
    let playing = true;
    const totalFrames = DATA.t.length;

    // Color palette per theme
    const isXmas = DATA.mode === "xmas";
    const isNpd  = DATA.mode === "npd";
    const naColor = isNpd ? "#CCFF00" : (isXmas ? "#FF5252" : "#FFB300");
    const kColor  = isNpd ? "#FF00AA" : (isXmas ? "#00E676" : "#00E5FF");

    // Pre-spawn ion particles
    const ions = [];
    for (let i = 0; i < 65; i++) {{
      ions.push({{
        type: i % 2 === 0 ? "Na" : "K",
        x: Math.random() * canvas.width,
        y: Math.random() * canvas.height,
        vx: (Math.random() - 0.5) * 1.2,
        vy: (Math.random() - 0.5) * 1.2,
      }});
    }}

    btnPlay.onclick = () => {{
      playing = !playing;
      btnPlay.textContent = playing ? "⏸ PAUSE" : "▶ PLAY";
    }};
    btnReset.onclick = () => {{
      frameFloat = 0;
      scrubber.value = 0;
    }};
    scrubber.oninput = () => {{
      frameFloat = parseFloat(scrubber.value);
    }};

    function voltageToBg(V) {{
      // Map -77 mV (hyperpolarized blue) -> -65 mV (dark slate) -> +40 mV (warm glow)
      const norm = Math.max(0, Math.min(1, (V + 77) / 117));
      if (isNpd) {{
        const r = Math.round(18 + norm * 95);
        const g = Math.round(4 + norm * 12);
        const b = Math.round(28 + norm * 75);
        return `rgb(${{r}},${{g}},${{b}})`;
      }}
      const r = Math.round(6 + norm * 68);
      const g = Math.round(18 + (1 - Math.abs(norm - 0.3)) * 22);
      const b = Math.round(36 - norm * 16);
      return `rgb(${{r}},${{g}},${{b}})`;
    }}

    function drawFrame() {{
      const idx = Math.min(totalFrames - 1, Math.max(0, Math.floor(frameFloat)));
      const t = DATA.t[idx];
      const V = DATA.V[idx];
      const n = DATA.n[idx];
      const m = DATA.m[idx];
      const h = DATA.h[idx];
      const gNa = DATA.gNa[idx];
      const gK = DATA.gK[idx];
      const istim = DATA.Istim[idx];

      timeLabel.textContent = t.toFixed(2) + " ms";
      scrubber.value = idx;

      // Intracellular vs Extracellular split
      const memY = 170;
      ctx.fillStyle = "#050B10";
      ctx.fillRect(0, 0, canvas.width, memY);
      ctx.fillStyle = voltageToBg(V);
      ctx.fillRect(0, memY, canvas.width, canvas.height - memY);

      // Zone labels
      ctx.fillStyle = "rgba(255,255,255,0.45)";
      ctx.font = "11px monospace";
      ctx.fillText("EXTRACELLULAR SPACE (High [Na+], Low [K+])", 16, 22);
      ctx.fillText("INTRACELLULAR AXOPLASM (Membrane Potential V = " + V.toFixed(2) + " mV)", 16, memY + 26);

      // Lipid Bilayer Membrane
      ctx.fillStyle = "#1E323D";
      ctx.fillRect(0, memY - 12, canvas.width, 24);

      // Channel positions
      const naX = 270;
      const kX  = 610;
      const poreW = 54;

      // Carve channel pores
      ctx.fillStyle = "#03070A";
      ctx.fillRect(naX - poreW/2, memY - 14, poreW, 28);
      ctx.fillRect(kX  - poreW/2, memY - 14, poreW, 28);

      // Na+ Activation Gate (m^3) - sliding doors at top of pore
      const mOpen = Math.pow(m, 3);
      const mDoorW = (poreW / 2) * (1 - Math.min(1, mOpen * 1.4));
      ctx.fillStyle = naColor;
      ctx.fillRect(naX - poreW/2, memY - 13, mDoorW, 8);
      ctx.fillRect(naX + poreW/2 - mDoorW, memY - 13, mDoorW, 8);

      // Na+ Inactivation Gate (h) - ball-and-chain plug at bottom of pore
      const hPlugRadius = 14 * (1 - h);
      ctx.beginPath();
      ctx.arc(naX, memY + 13, Math.max(3, hPlugRadius), 0, Math.PI * 2);
      ctx.fillStyle = "#FF5252";
      ctx.fill();

      // K+ Activation Gate (n^4) - sliding doors
      const nOpen = Math.pow(n, 4);
      const nDoorW = (poreW / 2) * (1 - Math.min(1, nOpen * 1.8));
      ctx.fillStyle = kColor;
      ctx.fillRect(kX - poreW/2, memY - 13, nDoorW, 8);
      ctx.fillRect(kX + poreW/2 - nDoorW, memY - 13, nDoorW, 8);

      // Channel labels
      ctx.fillStyle = naColor;
      ctx.fillText(`Na+ CHANNEL (m³=${{mOpen.toFixed(3)}}, h=${{h.toFixed(3)}})`, naX - 95, memY - 22);
      ctx.fillStyle = kColor;
      ctx.fillText(`K+ CHANNEL (n⁴=${{nOpen.toFixed(3)}})`, kX - 75, memY - 22);

      // Update & draw color-coded ions
      const naFlux = Math.min(8.0, (gNa / 120.0) * 14.0);
      const kFlux  = Math.min(8.0, (gK  / 36.0)  * 12.0);

      for (const p of ions) {{
        if (p.type === "Na") {{
          // Driven inward (downward) through Na+ channel when g_Na is high
          if (Math.abs(p.x - naX) < 36 && naFlux > 0.25) {{
            p.x += (naX - p.x) * 0.12;
            p.y += 1.2 + naFlux;
            if (p.y > canvas.height - 10) {{ p.y = 30; p.x = naX + (Math.random() - 0.5) * 90; }}
          }} else {{
            p.x += p.vx; p.y += p.vy;
            if (p.y > memY - 18 && p.y < memY + 18) p.vy *= -1;
          }}
        }} else {{
          // Driven outward (upward) through K+ channel when g_K is high
          if (Math.abs(p.x - kX) < 36 && kFlux > 0.25) {{
            p.x += (kX - p.x) * 0.12;
            p.y -= 1.2 + kFlux;
            if (p.y < 15) {{ p.y = canvas.height - 25; p.x = kX + (Math.random() - 0.5) * 90; }}
          }} else {{
            p.x += p.vx; p.y += p.vy;
            if (p.y > memY - 18 && p.y < memY + 18) p.vy *= -1;
          }}
        }}
        if (p.x < 8) p.x = canvas.width - 8;
        if (p.x > canvas.width - 8) p.x = 8;
        if (p.y < 8) p.y = 8;
        if (p.y > canvas.height - 8) p.y = canvas.height - 8;

        ctx.beginPath();
        ctx.arc(p.x, p.y, isXmas ? 5 : 4, 0, Math.PI * 2);
        ctx.fillStyle = p.type === "Na" ? naColor : kColor;
        ctx.fill();
      }}

      // Telemetry HUD Overlay
      ctx.fillStyle = "rgba(4, 10, 14, 0.78)";
      ctx.fillRect(14, canvas.height - 54, 852, 42);
      ctx.fillStyle = "#E0F2F1";
      ctx.font = "12px monospace";
      ctx.fillText(
        `t=${{t.toFixed(2)}}ms | V=${{V.toFixed(2)}}mV | I_stim=${{istim.toFixed(1)}} | g_Na=${{gNa.toFixed(2)}} mS/cm² | g_K=${{gK.toFixed(2)}} mS/cm²`,
        26,
        canvas.height - 28
      );

      if (playing) {{
        const speed = parseFloat(speedSel.value);
        frameFloat += speed * 1.4;
        if (frameFloat >= totalFrames) frameFloat = 0;
      }}
      requestAnimationFrame(drawFrame);
    }}

    btnPlay.textContent = "⏸ PAUSE";
    requestAnimationFrame(drawFrame);
    </script>
    """
    components.html(canvas_html, height=415)

# === TAB EXTRA CREDIT ===
with tab_extra:
    st.markdown("#### Extra Credit: Numerical Error Scaling, Phase-Plane Limit Cycle & Stiffness Demo")
    col_e1, col_e2 = st.columns(2)

    with col_e1:
        # Phase plane V vs n
        fig_phase = go.Figure()
        fig_phase.add_trace(go.Scatter(x=df_rk4["V_mV"], y=df_rk4["n"], name="RK4 Trajectory", line=dict(color=T["accent"], width=2.4)))
        fig_phase.add_trace(go.Scatter(x=df_euler["V_mV"], y=df_euler["n"], name="Euler Trajectory", line=dict(color=T["accent2"], width=1.8, dash="dash")))
        fig_phase.update_xaxes(title_text="Membrane Potential V (mV)")
        fig_phase.update_yaxes(title_text="K+ Activation Gate n")
        st.plotly_chart(style_fig(fig_phase, "Bidang Fase (Phase Portrait): V vs n", height=380), use_container_width=True)

    with col_e2:
        # Pointwise absolute difference |V_RK4 - V_Euler|
        err_v = np.abs(df_rk4["V_mV"] - df_euler["V_mV"])
        fig_err = go.Figure()
        fig_err.add_trace(go.Scatter(x=df_rk4["t_ms"], y=err_v, name="|V_RK4 - V_Euler|", line=dict(color=T["danger"], width=2.2)))
        fig_err.update_xaxes(title_text="Time t (ms)")
        fig_err.update_yaxes(title_text="Absolute Voltage Discrepancy (mV)")
        st.plotly_chart(style_fig(fig_err, "Galat Absolut Euler Relatif terhadap RK4", height=380), use_container_width=True)

    st.divider()
    st.markdown("**Live Stiffness Stress-Test (`Δt = 0.01 ms` vs `Δt = 0.055 ms`)**")
    st.caption("Demonstrates Section 1 of the assignment brief: Explicit Euler loses stability on stiff ODEs when step size increases, while RK4 remains bounded.")
    if st.button("🧪 Run Live Stiffness Comparison (Δt = 0.055 ms)"):
        stiff_dir = os.path.join(DATA_DIR, "stiff_test")
        ok_s, msg_s = run_c_solver(0.055, 10.0, 5.0, 6.0, 30.0, stiff_dir)
        if ok_s:
            df_eu_stiff = pd.read_csv(os.path.join(stiff_dir, "part_c_euler.csv"))
            df_rk_stiff = pd.read_csv(os.path.join(stiff_dir, "part_c_rk4.csv"))
            fig_stiff = go.Figure()
            fig_stiff.add_trace(go.Scatter(x=df_rk_stiff["t_ms"], y=df_rk_stiff["V_mV"], name="RK4 (Δt = 0.055 ms)", line=dict(color=T["accent"], width=2.5)))
            fig_stiff.add_trace(go.Scatter(x=df_eu_stiff["t_ms"], y=df_eu_stiff["V_mV"], name="Euler (Δt = 0.055 ms — Unstable)", line=dict(color=T["danger"], width=2.0)))
            fig_stiff.update_xaxes(title_text="Time t (ms)")
            fig_stiff.update_yaxes(title_text="V (mV)", range=[-120, 120])
            st.plotly_chart(style_fig(fig_stiff, "Stiffness Instability Demo at Δt = 0.055 ms", height=360), use_container_width=True)