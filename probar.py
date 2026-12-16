import json
from datetime import datetime
from pathlib import Path
import pandas as pd
import streamlit as st

DB_FILE = Path("patio_minerales_db.json")
FILAS = ["C", "B", "A"]  # C = fondo (hacia contenedor azul), A = frente (losa/pasillo)
COLS = [1, 2, 3, 4]
COORDS = [f"{f}-{c:02d}" for f in ["A", "B", "C"] for c in COLS]
ESTADOS = ["Libre", "Recepción / Muestreo", "Bajo Lona / Lab", "Validado / Despacho"]

ESTILO_ESTADO = {
    "Libre": {"bg": "#DCFCE7", "border": "#16A34A", "text": "#14532D", "badge": "🟢 LIBRE"},
    "Recepción / Muestreo": {"bg": "#FEF3C7", "border": "#D97706", "text": "#78350F", "badge": "🟡 RECEPCIÓN"},
    "Bajo Lona / Lab": {"bg": "#FEE2E2", "border": "#DC2626", "text": "#7F1D1D", "badge": "🔴 BAJO LONA / LAB"},
    "Validado / Despacho": {"bg": "#DBEAFE", "border": "#2563EB", "text": "#1E3A8A", "badge": "🔵 LISTO DESPACHO"},
}


def cargar_db() -> dict:
    if DB_FILE.exists():
        return json.loads(DB_FILE.read_text(encoding="utf-8"))
    datos = {
        "bahias": {
            "A-01": {
                "lote": "LOTE-095",
                "mineral": "Calcopirita / Cu",
                "peso_t": 1.8,
                "bolsas": 12,
                "lona": "Lona Azul",
                "estado": "Validado / Despacho",
                "ley": "1.65% Cu",
                "operario": "J. Pérez",
                "fecha": "2026-12-10",
            },
            "A-02": {
                "lote": "LOTE-102",
                "mineral": "Óxido / Cu",
                "peso_t": 1.4,
                "bolsas": 9,
                "lona": "Lona Amarilla",
                "estado": "Bajo Lona / Lab",
                "ley": "Pendiente",
                "operario": "M. Rojas",
                "fecha": "2026-12-14",
            },
            "B-01": {
                "lote": "LOTE-104",
                "mineral": "Sulfuro / Au-Cu",
                "peso_t": 2.2,
                "bolsas": 15,
                "lona": "Lona Naranja",
                "estado": "Recepción / Muestreo",
                "ley": "Pendiente",
                "operario": "C. Soto",
                "fecha": "2026-12-15",
            },
        }
    }
    for c in COORDS:
        datos["bahias"].setdefault(
            c,
            {
                "lote": None,
                "mineral": "",
                "peso_t": 0.0,
                "bolsas": 0,
                "lona": "Sin lona",
                "estado": "Libre",
                "ley": "-",
                "operario": "-",
                "fecha": "-",
            },
        )
    guardar_db(datos)
    return datos


def guardar_db(datos: dict) -> None:
    DB_FILE.write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")


st.set_page_config(page_title="Mapa de Patio de Minerales", layout="wide")

if "bahia_activa" not in st.session_state:
    st.session_state.bahia_activa = "A-01"

db = cargar_db()
bahias = db["bahias"]

st.title("Diagrama Visual del Patio de Minerales")

# KPIs compactos arriba
ocupadas = sum(1 for c in COORDS if bahias[c]["estado"] != "Libre")
tonelaje = sum(bahias[c]["peso_t"] for c in COORDS if bahias[c]["estado"] != "Libre")
pend_lab = sum(1 for c in COORDS if bahias[c]["estado"] == "Bajo Lona / Lab")

m1, m2, m3, m4 = st.columns(4)
m1.metric("Bahías Ocupadas", f"{ocupadas} / {len(COORDS)}")
m2.metric("Tonelaje Total en Patio", f"{tonelaje:.2f} t")
m3.metric("Pendiente Laboratorio", pend_lab)
m4.metric("Espacios Disponibles", len(COORDS) - ocupadas)

# Leyenda de colores
st.markdown(
    """
    <div style="display:flex; gap:14px; flex-wrap:wrap; margin:8px 0 14px 0; font-size:13px;">
      <span style="background:#DCFCE7; border:1.5px solid #16A34A; color:#14532D; padding:3px 10px; border-radius:6px; font-weight:600;">🟢 Libre / Disponible</span>
      <span style="background:#FEF3C7; border:1.5px solid #D97706; color:#78350F; padding:3px 10px; border-radius:6px; font-weight:600;">🟡 Recepción / Muestreo</span>
      <span style="background:#FEE2E2; border:1.5px solid #DC2626; color:#7F1D1D; padding:3px 10px; border-radius:6px; font-weight:600;">🔴 Bajo Lona / Pendiente Lab</span>
      <span style="background:#DBEAFE; border:1.5px solid #2563EB; color:#1E3A8A; padding:3px 10px; border-radius:6px; font-weight:600;">🔵 Validado / Listo Despacho</span>
    </div>
    """,
    unsafe_allow_html=True,
)

# Layout principal: Diagrama espacial a la izquierda (70%) y panel de edición a la derecha (30%)
col_mapa, col_panel = st.columns([2.2, 1], gap="large")

with col_mapa:
    # Referencia superior del patio (Fondo hacia contenedor azul)
    st.markdown(
        """
        <div style="background:#1E293B; color:#F8FAFC; text-align:center; padding:6px; border-radius:8px; font-size:12px; font-weight:700; letter-spacing:0.5px; margin-bottom:10px;">
            ⬆️ FONDO DEL PATIO (SECTOR CONTENEDOR AZUL / ACOPIOS MAYORES) ⬆️
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Cuadrícula de bahías
    for fila in FILAS:
        columnas_ui = st.columns(4)
        for idx, col_num in enumerate(COLS):
            coord = f"{fila}-{col_num:02d}"
            info = bahias[coord]
            est = ESTILO_ESTADO[info["estado"]]
            seleccionada = st.session_state.bahia_activa == coord
            borde_extra = "3.5px solid #111827" if seleccionada else f"2px solid {est['border']}"
            sombra = "0 0 0 3px rgba(17,24,39,0.22)" if seleccionada else "none"

            titulo_lote = info["lote"] if info["lote"] else "LIBRE"
            detalle_min = info["mineral"] if info["mineral"] else "Sin material"
            detalle_peso = (
                f"{info['peso_t']:.1f} t • {info['bolsas']} bolsas"
                if info["estado"] != "Libre"
                else "Disponible para ingreso"
            )
            detalle_lona = f"{info['lona']} | Ley: {info['ley']}" if info["estado"] != "Libre" else "—"

            with columnas_ui[idx]:
                st.markdown(
                    f"""
                    <div style="
                        background:{est['bg']};
                        border:{borde_extra};
                        box-shadow:{sombra};
                        border-radius:10px;
                        padding:10px 12px;
                        min-height:142px;
                        color:{est['text']};
                        margin-bottom:4px;
                    ">
                        <div style="display:flex; justify-content:space-between; align-items:center; font-size:12px; font-weight:800;">
                            <span>📍 {coord}</span>
                            <span>{est['badge']}</span>
                        </div>
                        <div style="font-size:17px; font-weight:900; margin:6px 0 2px 0; color:#111827;">
                            {titulo_lote}
                        </div>
                        <div style="font-size:13px; font-weight:700; white-space:nowrap; overflow:hidden; text-overflow:ellipsis;">
                            {detalle_min}
                        </div>
                        <div style="font-size:12px; margin-top:4px; opacity:0.9;">
                            {detalle_peso}
                        </div>
                        <div style="font-size:11px; margin-top:2px; opacity:0.8;">
                            {detalle_lona}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                if st.button(
                    f"Seleccionar {coord}",
                    key=f"btn_{coord}",
                    width="stretch",
                ):
                    st.session_state.bahia_activa = coord
                    st.rerun()

    # Referencia inferior del patio (Losa de hormigón / acceso)
    st.markdown(
        """
        <div style="background:#E5E7EB; border:1.5px dashed #6B7280; color:#374151; text-align:center; padding:8px; border-radius:8px; font-size:12px; font-weight:700; margin-top:8px;">
            🚧 PASILLO DE ACCESO / LOSA DE HORMIGÓN Y CONOS DE SEGURIDAD (FRENTE) 🚧
        </div>
        """,
        unsafe_allow_html=True,
    )

with col_panel:
    sel = st.session_state.bahia_activa
    actual = bahias[sel]
    st.subheader(f"Ficha de Bahía {sel}")

    with st.form("form_edicion_bahia"):
        lote = st.text_input("Código de Lote", value=actual["lote"] or "")
        mineral = st.text_input("Mineral / Tipo", value=actual["mineral"])
        c1, c2 = st.columns(2)
        peso_t = c1.number_input("Peso (t)", min_value=0.0, step=0.1, value=float(actual["peso_t"]))
        bolsas = c2.number_input("Bolsas", min_value=0, step=1, value=int(actual["bolsas"]))

        opciones_lona = ["Sin lona", "Lona Azul", "Lona Amarilla", "Lona Naranja", "Lona Gris"]
        idx_lona = opciones_lona.index(actual["lona"]) if actual["lona"] in opciones_lona else 0
        lona = st.selectbox("Lona / Cobertura", opciones_lona, index=idx_lona)

        estado = st.selectbox("Estado", ESTADOS, index=ESTADOS.index(actual["estado"]))
        ley = st.text_input("Ley Lab (% Cu / g/t Au)", value=actual["ley"])
        operario = st.text_input("Responsable", value=actual["operario"] if actual["operario"] != "-" else "")

        b_guardar, b_liberar = st.columns(2)
        guardar = b_guardar.form_submit_button("💾 Guardar", width="stretch")
        liberar = b_liberar.form_submit_button("🧹 Liberar", width="stretch")

    if guardar:
        bahias[sel] = {
            "lote": lote.strip() or None,
            "mineral": mineral.strip(),
            "peso_t": float(peso_t),
            "bolsas": int(bolsas),
            "lona": lona,
            "estado": "Libre" if not lote.strip() else estado,
            "ley": ley.strip() or "-",
            "operario": operario.strip() or "-",
            "fecha": datetime.now().strftime("%Y-%m-%d"),
        }
        guardar_db(db)
        st.rerun()

    if liberar:
        bahias[sel] = {
            "lote": None,
            "mineral": "",
            "peso_t": 0.0,
            "bolsas": 0,
            "lona": "Sin lona",
            "estado": "Libre",
            "ley": "-",
            "operario": "-",
            "fecha": "-",
        }
        guardar_db(db)
        st.rerun()

st.divider()

# Tabla resumen y descarga CSV abajo
with st.expander("📋 Ver listado completo y descargar CSV", expanded=False):
    df = pd.DataFrame([{"Bahía": c, **bahias[c]} for c in COORDS])
    st.dataframe(df, width="stretch", hide_index=True)
    st.download_button(
        "Descargar Inventario (.csv)",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name="inventario_patio_minerales.csv",
        mime="text/csv",
    )