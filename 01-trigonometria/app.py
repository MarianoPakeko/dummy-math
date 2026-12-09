import json
from pathlib import Path
import numpy as np
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components
from textostri import TEXTOS

st.set_page_config(page_title="Dummy Math | Trigonometry", layout="wide")

col_t, col_lang = st.columns([0.85, 0.15])
with col_lang:
    idioma = st.selectbox("🌐", list(TEXTOS.keys()), label_visibility="collapsed")

T = TEXTOS[idioma]
with col_t:
    st.title(T["title"])

with st.expander(T["exp_title"], expanded=False):
    st.markdown(T["defs"])

st.caption(T["cap"])

# ==========================================
# PARTE 1: ANIMACIÓN PERPETUA
# ==========================================
c1, c2, c3, c4, c5, c6 = st.columns(6)
active_waves = {
    "sin": c1.toggle(f"🟢 {T['sin']}", value=True),
    "cos": c2.toggle(f"🔵 {T['cos']}", value=True),
    "tan": c3.toggle(f"🔴 {T['tan']}", value=False),
    "csc": c4.toggle(f"🟩 {T['csc']}", value=False),
    "sec": c5.toggle(f"🟦 {T['sec']}", value=False),
    "cot": c6.toggle(f"🟣 {T['cot']}", value=False),
}

ruta_html = Path(__file__).parent / "animacion.html"
html_code = ruta_html.read_text(encoding="utf-8")
html_code = html_code.replace("__ACTIVE_JSON__", json.dumps(active_waves))
html_code = html_code.replace("__BTN_PAUSE__", T.get("pause", "⏸️ Pausar"))
html_code = html_code.replace("__BTN_PLAY__", T.get("play", "▶️ Reanudar"))
html_code = html_code.replace("__BTN_VSIN__", T.get("v_sin", "🟢 Vista Seno"))
html_code = html_code.replace("__BTN_VCOS__", T.get("v_cos", "🔵 Vista Coseno"))
html_code = html_code.replace("__BTN_VTAN__", T.get("v_tan", "🔴 Vista Tangente"))

components.html(html_code, height=400)

st.divider()

# ==========================================
# PARTE 2: CALCULADORA BIDIRECCIONAL Y PITÁGORAS
# ==========================================
st.subheader(T["calc_title"])

col_left, col_right = st.columns([1.1, 1.3])

opciones_modo = {
    "angle": T["angle_opt"],
    "sin": T["sin"],
    "cos": T["cos"],
    "tan": T["tan"],
    "csc": T["csc"],
    "sec": T["sec"],
    "cot": T["cot"],
}

with col_left:
    c_m1, c_m2 = st.columns(2)
    with c_m1:
        modo = st.selectbox(T["calc_mode"], list(opciones_modo.keys()), format_func=lambda k: opciones_modo[k])
    with c_m2:
        default_val = 45.0 if modo == "angle" else (1.5 if modo in ["csc", "sec"] else 0.5)
        step_val = 15.0 if modo == "angle" else 0.1
        val_in = st.number_input(T["calc_input_val"], value=default_val, step=step_val, format="%.4f")

    valido = True
    rad = 0.0

    if modo == "angle":
        rad = np.deg2rad(val_in)
    elif modo == "sin":
        if -1.0 <= val_in <= 1.0:
            rad = np.arcsin(val_in)
        else:
            valido = False
    elif modo == "cos":
        if -1.0 <= val_in <= 1.0:
            rad = np.arccos(val_in)
        else:
            valido = False
    elif modo == "tan":
        rad = np.arctan(val_in)
    elif modo == "csc":
        if abs(val_in) >= 1.0:
            rad = np.arcsin(1.0 / val_in)
        else:
            valido = False
    elif modo == "sec":
        if abs(val_in) >= 1.0:
            rad = np.arccos(1.0 / val_in)
        else:
            valido = False
    elif modo == "cot":
        rad = np.pi / 2.0 if np.isclose(val_in, 0.0, atol=1e-9) else np.arctan(1.0 / val_in)

    if not valido:
        st.error(T["err_domain"])
    else:
        angulo = np.rad2deg(rad)
        c_val = np.cos(rad)
        s_val = np.sin(rad)
        t_val = np.tan(rad) if not np.isclose(c_val, 0, atol=1e-4) else np.nan
        csc_v = 1.0 / s_val if not np.isclose(s_val, 0, atol=1e-4) else np.nan
        sec_v = 1.0 / c_val if not np.isclose(c_val, 0, atol=1e-4) else np.nan
        cot_v = c_val / s_val if not np.isclose(s_val, 0, atol=1e-4) else np.nan

        st.info(f"**{T['calc_angle']}** `{angulo:.2f}°`  |  **{T['calc_rad']}** `{rad:.4f} rad` (`{rad/np.pi:.2f} π`)")

        m1, m2, m3 = st.columns(3)
        m1.metric(T["cos"], f"{c_val:.4f}")
        m2.metric(T["sin"], f"{s_val:.4f}")
        m3.metric(T["tan"], f"{t_val:.4f}" if not np.isnan(t_val) else T["inf"])

        m4, m5, m6 = st.columns(3)
        m4.metric(T["sec"], f"{sec_v:.4f}" if not np.isnan(sec_v) else T["inf"])
        m5.metric(T["csc"], f"{csc_v:.4f}" if not np.isnan(csc_v) else T["inf"])
        m6.metric(T["cot"], f"{cot_v:.4f}" if not np.isnan(cot_v) else T["inf"])

        # Identidad Pitagórica numérica
        st.markdown(f"**{T['pyth_title']}** $\\cos^2(\\theta) + \\sin^2(\\theta) = 1$")
        st.code(f"({c_val:.3f})² + ({s_val:.3f})²  =  {c_val**2:.4f} + {s_val**2:.4f}  =  {c_val**2 + s_val**2:.4f}", language="text")

with col_right:
    if valido:
        theta_c = np.linspace(0, 2 * np.pi, 200)
        fig = go.Figure()

        # Círculo base
        fig.add_trace(go.Scatter(x=np.cos(theta_c), y=np.sin(theta_c), mode="lines",
                                 line=dict(color="#8b949e", width=2), name=T["unit_circle"]))

        # Signos para proyectar los cuadrados siempre hacia AFUERA del triángulo
        sx_dir = 1.0 if c_val >= 0 else -1.0
        sy_dir = 1.0 if s_val >= 0 else -1.0
        orient = sx_dir * sy_dir  # +1 en Q1/Q3, -1 en Q2/Q4

        # 1. Cuadrado del Cateto Adyacente: cos²(θ) (Azul, hacia afuera en Y)
        if abs(c_val) > 1e-3:
            dy_cos = -sy_dir * abs(c_val)
            fig.add_trace(go.Scatter(
                x=[0, c_val, c_val, 0, 0],
                y=[0, 0, dy_cos, dy_cos, 0],
                fill="toself",
                fillcolor="rgba(88, 166, 255, 0.22)",
                line=dict(color="#58a6ff", width=1.5),
                name=f"cos² = {c_val**2:.2f}"
            ))

        # 2. Cuadrado del Cateto Opuesto: sin²(θ) (Verde, hacia afuera en X)
        if abs(s_val) > 1e-3:
            dx_sin = sx_dir * abs(s_val)
            fig.add_trace(go.Scatter(
                x=[c_val, c_val + dx_sin, c_val + dx_sin, c_val, c_val],
                y=[0, 0, s_val, s_val, 0],
                fill="toself",
                fillcolor="rgba(63, 185, 80, 0.22)",
                line=dict(color="#3fb950", width=1.5),
                name=f"sin² = {s_val**2:.2f}"
            ))

        # 3. Cuadrado de la Hipotenusa: r² = 1 (Naranja, perpendicular hacia afuera)
        nx = -orient * s_val
        ny = orient * c_val
        fig.add_trace(go.Scatter(
            x=[0, c_val, c_val + nx, nx, 0],
            y=[0, s_val, s_val + ny, ny, 0],
            fill="toself",
            fillcolor="rgba(240, 136, 62, 0.22)",
            line=dict(color="#f0883e", width=1.5),
            name="r² = 1.00"
        ))

        # Área sombreada central del Triángulo Rectángulo
        fig.add_trace(go.Scatter(
            x=[0, c_val, c_val, 0],
            y=[0, 0, s_val, 0],
            fill="toself",
            fillcolor="rgba(255, 255, 255, 0.08)",
            line=dict(width=0),
            hoverinfo="skip",
            showlegend=False
        ))

        # Cuadro de ángulo recto (90°) en el vértice (cos, 0)
        if abs(c_val) > 0.12 and abs(s_val) > 0.12:
            sq = 0.09
            fig.add_trace(go.Scatter(
                x=[c_val - sx_dir * sq, c_val - sx_dir * sq, c_val],
                y=[0, sy_dir * sq, sy_dir * sq],
                mode="lines",
                line=dict(color="#c9d1d9", width=1.5),
                hoverinfo="skip",
                showlegend=False
            ))

        # Cateto Adyacente: Coseno (Horizontal Azul)
        fig.add_trace(go.Scatter(x=[0, c_val], y=[0, 0], mode="lines",
                                 line=dict(color="#58a6ff", width=4), name=f"{T['cos']} = {c_val:.2f}"))

        # Cateto Opuesto: Seno (Vertical Verde)
        fig.add_trace(go.Scatter(x=[c_val, c_val], y=[0, s_val], mode="lines",
                                 line=dict(color="#3fb950", width=4), name=f"{T['sin']} = {s_val:.2f}"))

        # Hipotenusa: Radio = 1 (Naranja)
        fig.add_trace(go.Scatter(x=[0, c_val], y=[0, s_val], mode="lines+markers",
                                 line=dict(color="#f0883e", width=3), marker=dict(size=9), name=T["hyp"]))

        fig.update_xaxes(range=[-2.15, 2.15], fixedrange=True, zeroline=True, zerolinecolor="#30363d")
        fig.update_yaxes(range=[-2.15, 2.15], fixedrange=True, scaleanchor="x", scaleratio=1, zeroline=True, zerolinecolor="#30363d")
        fig.update_layout(template="plotly_dark", height=420, margin=dict(l=10, r=10, t=10, b=10))

        st.plotly_chart(fig, use_container_width=True)
