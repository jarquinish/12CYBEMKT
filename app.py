import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from io import BytesIO

st.set_page_config(
    page_title="Modelo de Control de Concentración de Clientes PyME",
    page_icon="📊",
    layout="wide"
)

st.markdown("""
<style>
.main-title {
    font-size: 42px;
    font-weight: 800;
    margin-bottom: 0px;
}
.subtitle {
    font-size: 18px;
    color: #8a8f98;
    margin-bottom: 28px;
}
.upload-box {
    border: 2px dashed #5f6b7a;
    border-radius: 18px;
    padding: 28px;
    background-color: rgba(255,255,255,0.03);
    margin-bottom: 18px;
}
.success-box {
    border-radius: 14px;
    padding: 16px;
    background-color: rgba(46, 204, 113, 0.12);
    border: 1px solid rgba(46, 204, 113, 0.45);
}
</style>
""", unsafe_allow_html=True)

st.markdown("<div class='main-title'>📊 Modelo de Control de Concentración de Clientes para PyME</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Participación, concentración, rentabilidad, riesgo, potencial, Montecarlo y frontera eficiente de cartera.</div>", unsafe_allow_html=True)

# ==================================================
# Parámetros
# ==================================================
st.sidebar.header("Parámetros estratégicos")

limite_verde = st.sidebar.slider("Participación sana máxima por cliente (%)", 5, 50, 15)
limite_amarillo = st.sidebar.slider("Cliente estratégico con monitoreo desde (%)", 10, 70, 25)
limite_rojo = st.sidebar.slider("Alta dependencia desde (%)", 15, 90, 35)
limite_top5 = st.sidebar.slider("Límite de concentración Top 5 (%)", 20, 100, 65)
objetivo_clientes_activos = st.sidebar.number_input("Objetivo de clientes activos", min_value=1, value=25)

st.sidebar.markdown("---")
st.sidebar.subheader("Índice de Balance")

peso_participacion = st.sidebar.slider("Participación saludable", 0, 100, 30)
peso_rentabilidad = st.sidebar.slider("Rentabilidad", 0, 100, 25)
peso_potencial = st.sidebar.slider("Potencial", 0, 100, 20)
peso_recurrencia = st.sidebar.slider("Recurrencia", 0, 100, 15)
peso_bajo_riesgo = st.sidebar.slider("Bajo riesgo", 0, 100, 10)

total_pesos = peso_participacion + peso_rentabilidad + peso_potencial + peso_recurrencia + peso_bajo_riesgo

if total_pesos == 0:
    st.sidebar.error("Los ponderadores no pueden sumar cero.")
    st.stop()

st.sidebar.markdown("---")
st.sidebar.subheader("Montecarlo")

num_simulaciones = st.sidebar.number_input("Número de simulaciones", min_value=100, max_value=20000, value=3000, step=100)
volatilidad_base = st.sidebar.slider("Volatilidad base de ventas (%)", 1, 80, 18) / 100
impacto_perdida_base = st.sidebar.slider("Impacto si se pierde un cliente (%)", 10, 100, 100) / 100

st.sidebar.markdown("---")
st.sidebar.subheader("Frontera eficiente")

num_portafolios = st.sidebar.number_input("Portafolios simulados", min_value=500, max_value=50000, value=5000, step=500)
max_participacion_cliente = st.sidebar.slider("Máximo permitido por cliente en frontera (%)", 5, 60, 20) / 100
objetivo_rentabilidad = st.sidebar.slider("Rentabilidad objetivo mínima (%)", 0, 80, 20) / 100

# ==================================================
# Columnas
# ==================================================
columnas_requeridas = [
    "Cliente",
    "VentaActual",
    "ParticipacionIdeal",
    "MargenPorcentaje",
    "CostoAtencion",
    "RiesgoPerdida",
    "AntiguedadMeses",
    "RecurrenciaCompra",
    "VariacionMensualParticipacion",
    "DependenciaOperativa",
    "Segmento",
    "Zona",
    "Producto",
    "Canal",
    "PotencialCrecimiento",
    "CapacidadInstalada",
    "ProbabilidadRecompra",
    "RespuestaCampanas",
    "OportunidadCrossSell",
    "OportunidadUpSell",
    "NivelRelacionComercial",
    "MadurezDigitalComercial",
    "CrecimientoEsperado"
]

columnas_opcionales = [
    "Operaciones",
    "Colocacion",
    "TicketPromedio",
    "FrecuenciaCompra",
    "NPS",
    "Satisfaccion",
    "TiempoRespuesta",
    "SLA",
    "ChurnHistorico",
    "Morosidad",
    "DiasCobro",
    "CreditoOtorgado",
    "PipelinePotencial",
    "CompetenciaPresente",
    "PrioridadEstrategica",
    "Notas"
]

# ==================================================
# Datos demo
# ==================================================
def generar_datos_demo():
    return pd.DataFrame({
        "Cliente": [
            "Cliente A", "Cliente B", "Cliente C", "Cliente D", "Cliente E",
            "Cliente F", "Cliente G", "Cliente H", "Cliente I", "Cliente J",
            "Cliente K", "Cliente L"
        ],
        "VentaActual": [1200000, 780000, 430000, 310000, 260000, 210000, 180000, 120000, 95000, 80000, 65000, 40000],
        "ParticipacionIdeal": [14, 12, 10, 9, 8, 8, 7, 7, 6, 6, 5, 4],
        "MargenPorcentaje": [32, 28, 35, 22, 30, 26, 40, 33, 25, 31, 29, 20],
        "CostoAtencion": [180000, 90000, 50000, 85000, 40000, 45000, 30000, 18000, 26000, 17000, 15000, 12000],
        "RiesgoPerdida": [4, 3, 2, 4, 2, 3, 1, 2, 3, 1, 2, 5],
        "AntiguedadMeses": [48, 30, 24, 18, 36, 14, 40, 22, 8, 28, 16, 6],
        "RecurrenciaCompra": [5, 4, 5, 2, 4, 3, 5, 4, 2, 5, 3, 1],
        "VariacionMensualParticipacion": [2.1, -1.3, 0.8, -2.8, 1.1, 0.2, 1.7, -0.5, -1.1, 0.4, 0.9, -3.0],
        "DependenciaOperativa": [5, 4, 2, 4, 3, 3, 1, 2, 4, 1, 2, 5],
        "Segmento": ["Corporativo", "Mediano", "Mediano", "PyME", "PyME", "PyME", "Mediano", "PyME", "Micro", "PyME", "Micro", "Micro"],
        "Zona": ["CDMX", "Monterrey", "Guadalajara", "CDMX", "Bajío", "Norte", "CDMX", "Occidente", "Sur", "CDMX", "Bajío", "Sur"],
        "Producto": ["Servicio A", "Servicio B", "Servicio A", "Servicio C", "Servicio B", "Servicio A", "Servicio C", "Servicio B", "Servicio A", "Servicio C", "Servicio B", "Servicio A"],
        "Canal": ["Directo", "Referido", "Directo", "Digital", "Referido", "Digital", "Directo", "Referido", "Digital", "Directo", "Digital", "Referido"],
        "PotencialCrecimiento": [3, 4, 5, 3, 5, 4, 5, 4, 3, 5, 4, 2],
        "CapacidadInstalada": [4, 4, 5, 3, 5, 4, 5, 3, 2, 4, 3, 1],
        "ProbabilidadRecompra": [5, 4, 5, 2, 4, 3, 5, 4, 2, 5, 3, 1],
        "RespuestaCampanas": [3, 4, 5, 2, 5, 4, 4, 3, 2, 5, 3, 1],
        "OportunidadCrossSell": [3, 4, 5, 2, 4, 5, 4, 3, 2, 5, 3, 1],
        "OportunidadUpSell": [2, 4, 5, 3, 5, 4, 5, 3, 2, 4, 3, 1],
        "NivelRelacionComercial": [5, 4, 4, 3, 5, 3, 5, 4, 2, 4, 3, 1],
        "MadurezDigitalComercial": [4, 3, 5, 2, 4, 4, 5, 3, 2, 5, 3, 1],
        "CrecimientoEsperado": [3, 4, 5, 3, 5, 4, 5, 3, 2, 5, 3, 1],
        "Operaciones": [80, 62, 39, 24, 22, 18, 16, 11, 8, 7, 6, 4],
        "Colocacion": [900000, 600000, 380000, 250000, 220000, 150000, 130000, 85000, 65000, 60000, 45000, 25000],
        "TicketPromedio": [15000, 12580, 11025, 12916, 11818, 11666, 11250, 10909, 11875, 11428, 10833, 10000],
        "FrecuenciaCompra": [5, 4, 4, 2, 4, 3, 5, 3, 2, 5, 3, 1],
        "NPS": [75, 65, 80, 42, 70, 60, 88, 72, 40, 85, 55, 20],
        "Satisfaccion": [4, 4, 5, 3, 4, 3, 5, 4, 2, 5, 3, 1],
        "TiempoRespuesta": [12, 18, 9, 36, 16, 24, 10, 18, 40, 8, 22, 48],
        "SLA": [95, 90, 97, 78, 92, 85, 98, 90, 70, 99, 82, 60],
        "ChurnHistorico": [1, 2, 1, 3, 1, 2, 1, 2, 3, 1, 2, 4],
        "Morosidad": [2, 4, 1, 8, 3, 5, 1, 2, 7, 1, 4, 10],
        "DiasCobro": [28, 35, 20, 55, 32, 45, 18, 30, 60, 15, 42, 75],
        "CreditoOtorgado": [300000, 180000, 90000, 100000, 80000, 60000, 50000, 30000, 25000, 20000, 15000, 10000],
        "PipelinePotencial": [250000, 350000, 500000, 160000, 420000, 300000, 450000, 180000, 100000, 400000, 150000, 50000],
        "CompetenciaPresente": [3, 2, 1, 4, 2, 3, 1, 2, 4, 1, 3, 5],
        "PrioridadEstrategica": [5, 4, 5, 3, 5, 4, 5, 3, 2, 5, 3, 1],
        "Notas": ["Cuenta clave", "Buena expansión", "Alto potencial", "Rentabilidad débil", "Cross sell", "Upsell", "Cliente ideal", "Cuidar", "Reactivar", "Crecer", "Desarrollar", "Riesgo alto"]
    })

def crear_excel_bytes(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="BaseClientes")
    return output.getvalue()

# ==================================================
# Carga
# ==================================================
st.markdown("## 1. Carga de datos")

st.markdown("""
<div class="upload-box">
    <h3>📤 Carga tu archivo de clientes</h3>
    <p>Sube un archivo <b>CSV</b> o <b>Excel XLSX</b>. La plataforma validará columnas y correrá el modelo automáticamente.</p>
</div>
""", unsafe_allow_html=True)

demo_df = generar_datos_demo()

c1, c2, c3 = st.columns([1.2, 1.2, 1])

with c1:
    st.download_button(
        label="⬇️ Descargar plantilla CSV",
        data=demo_df.to_csv(index=False).encode("utf-8-sig"),
        file_name="plantilla_clientes_concentracion.csv",
        mime="text/csv",
        use_container_width=True
    )

with c2:
    st.download_button(
        label="⬇️ Descargar plantilla Excel",
        data=crear_excel_bytes(demo_df),
        file_name="plantilla_clientes_concentracion.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True
    )

with c3:
    usar_demo = st.toggle("Usar datos demo", value=False)

uploaded_file = st.file_uploader(
    "Selecciona o arrastra tu archivo aquí",
    type=["csv", "xlsx"],
    accept_multiple_files=False
)

if uploaded_file is not None:
    try:
        if uploaded_file.name.lower().endswith(".csv"):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)
        st.markdown(f"""
        <div class="success-box">
            ✅ Archivo cargado correctamente: <b>{uploaded_file.name}</b><br>
            Filas detectadas: <b>{len(df)}</b> | Columnas detectadas: <b>{len(df.columns)}</b>
        </div>
        """, unsafe_allow_html=True)
    except Exception as e:
        st.error(f"No pude leer el archivo. Error: {e}")
        st.stop()
elif usar_demo:
    df = demo_df.copy()
    st.info("Se están usando datos demo.")
else:
    st.warning("Carga un archivo o activa 'Usar datos demo' para correr el modelo.")
    st.stop()

with st.expander("Vista previa del archivo cargado", expanded=True):
    st.dataframe(df.head(20), use_container_width=True)

faltantes = [c for c in columnas_requeridas if c not in df.columns]
if faltantes:
    st.error("El archivo no contiene todas las columnas requeridas.")
    st.write("Columnas faltantes:", faltantes)
    st.stop()

# ==================================================
# Limpieza
# ==================================================
numericas = [
    "VentaActual", "ParticipacionIdeal", "MargenPorcentaje", "CostoAtencion",
    "RiesgoPerdida", "AntiguedadMeses", "RecurrenciaCompra",
    "VariacionMensualParticipacion", "DependenciaOperativa",
    "PotencialCrecimiento", "CapacidadInstalada", "ProbabilidadRecompra",
    "RespuestaCampanas", "OportunidadCrossSell", "OportunidadUpSell",
    "NivelRelacionComercial", "MadurezDigitalComercial", "CrecimientoEsperado"
]

for c in numericas:
    df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)

for c in columnas_opcionales:
    if c in df.columns and c != "Notas":
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0)

# ==================================================
# Funciones
# ==================================================
def minmax_score(series, invert=False):
    s = pd.to_numeric(series, errors="coerce").fillna(0)
    if s.max() == s.min():
        score = pd.Series([3] * len(s), index=s.index)
    else:
        score = 1 + 4 * (s - s.min()) / (s.max() - s.min())
    if invert:
        score = 6 - score
    return score.clip(1, 5)

def participacion_saludable_score(pct_actual):
    if pct_actual <= limite_verde:
        return 5
    elif pct_actual <= limite_amarillo:
        return 4
    elif pct_actual <= limite_rojo:
        return 2.5
    return 1

def semaforo(row):
    if row["ParticipacionActual"] >= limite_rojo:
        return "Rojo"
    if row["ParticipacionActual"] >= limite_amarillo:
        return "Amarillo"
    if row["PotencialScore"] >= 4 and row["ParticipacionActual"] < limite_verde:
        return "Azul"
    return "Verde"

def accion_recomendada(row):
    if row["Semaforo"] == "Rojo":
        return "Reducir dependencia"
    if row["Semaforo"] == "Amarillo" and row["RentabilidadScore"] >= 4:
        return "Mantener"
    if row["Semaforo"] == "Amarillo":
        return "Regular"
    if row["Semaforo"] == "Azul" and row["PotencialScore"] >= 4:
        return "Impulsar"
    if row["ScoreFinal"] >= 4:
        return "Desarrollar"
    if row["RentabilidadScore"] < 2.5:
        return "Reasignar esfuerzo comercial"
    return "Mantener"

# ==================================================
# Cálculos base
# ==================================================
total_ventas = df["VentaActual"].sum()
if total_ventas <= 0:
    st.error("La venta total debe ser mayor a cero.")
    st.stop()

df["ParticipacionActual"] = df["VentaActual"] / total_ventas * 100
df["Ranking"] = df["VentaActual"].rank(ascending=False, method="dense").astype(int)
df = df.sort_values("VentaActual", ascending=False).reset_index(drop=True)
df["ParticipacionAcumulada"] = df["ParticipacionActual"].cumsum()
df["Brecha"] = df["ParticipacionActual"] - df["ParticipacionIdeal"]
df["MargenValor"] = df["VentaActual"] * (df["MargenPorcentaje"] / 100)
df["UtilidadNeta"] = df["MargenValor"] - df["CostoAtencion"]
df["RentabilidadNetaPorcentaje"] = np.where(df["VentaActual"] > 0, df["UtilidadNeta"] / df["VentaActual"] * 100, 0)

df["ParticipacionSaludableScore"] = df["ParticipacionActual"].apply(participacion_saludable_score)
df["RentabilidadScore"] = minmax_score(df["RentabilidadNetaPorcentaje"])
df["PotencialScore"] = df[
    [
        "PotencialCrecimiento",
        "CapacidadInstalada",
        "ProbabilidadRecompra",
        "RespuestaCampanas",
        "OportunidadCrossSell",
        "OportunidadUpSell",
        "NivelRelacionComercial",
        "MadurezDigitalComercial",
        "CrecimientoEsperado"
    ]
].mean(axis=1).clip(1, 5)
df["RecurrenciaScore"] = df["RecurrenciaCompra"].clip(1, 5)
df["BajoRiesgoScore"] = (6 - df[["RiesgoPerdida", "DependenciaOperativa"]].mean(axis=1)).clip(1, 5)
df["CostoAtencionScore"] = minmax_score(df["CostoAtencion"], invert=True)
df["CrecimientoEsperadoScore"] = df["CrecimientoEsperado"].clip(1, 5)

df["IndiceBalanceCliente"] = (
    df["ParticipacionSaludableScore"] * peso_participacion +
    df["RentabilidadScore"] * peso_rentabilidad +
    df["PotencialScore"] * peso_potencial +
    df["RecurrenciaScore"] * peso_recurrencia +
    df["BajoRiesgoScore"] * peso_bajo_riesgo
) / total_pesos

df["ScoreFinal"] = (
    df["ParticipacionSaludableScore"] * 0.20 +
    df["RentabilidadScore"] * 0.20 +
    df["PotencialScore"] * 0.20 +
    df["RecurrenciaScore"] * 0.15 +
    df["BajoRiesgoScore"] * 0.15 +
    df["CostoAtencionScore"] * 0.05 +
    df["CrecimientoEsperadoScore"] * 0.05
)

# ==================================================
# Sharpe Comercial por cliente
# ==================================================
# El Sharpe Comercial adapta la lógica riesgo/rentabilidad a una cartera comercial:
# mide cuánta rentabilidad neta genera cada cliente por cada unidad de riesgo comercial.
# Mayor Sharpe Comercial = cliente más eficiente.
df["RiesgoComercialScore"] = (
    df["RiesgoPerdida"].clip(1, 5) * 0.40 +
    df["DependenciaOperativa"].clip(1, 5) * 0.25 +
    (6 - df["RecurrenciaCompra"].clip(1, 5)) * 0.20 +
    df["ParticipacionSaludableScore"].rsub(6).clip(1, 5) * 0.15
)

df["RiesgoComercialNormalizado"] = df["RiesgoComercialScore"] / 5

df["SharpeComercialCliente"] = np.where(
    df["RiesgoComercialNormalizado"] > 0,
    (df["RentabilidadNetaPorcentaje"] / 100) / df["RiesgoComercialNormalizado"],
    0
)

df["SharpeComercialScore"] = minmax_score(df["SharpeComercialCliente"])

df["Semaforo"] = df.apply(semaforo, axis=1)
df["AccionRecomendada"] = df.apply(accion_recomendada, axis=1)

top5 = df.head(5)["ParticipacionActual"].sum()
top10 = df.head(10)["ParticipacionActual"].sum()
top20 = df.head(20)["ParticipacionActual"].sum()
cliente_dominante = df.iloc[0]["Cliente"]
cliente_dominante_pct = df.iloc[0]["ParticipacionActual"]
hhi = ((df["ParticipacionActual"]) ** 2).sum()
desviacion_promedio = (df["ParticipacionActual"] - df["ParticipacionActual"].mean()).abs().mean()
clientes_80 = df[df["ParticipacionAcumulada"] <= 80].shape[0]
if clientes_80 == 0:
    clientes_80 = 1
rentabilidad_ponderada = (df["RentabilidadNetaPorcentaje"] * df["ParticipacionActual"] / 100).sum()

# ==================================================
# Dashboard
# ==================================================
st.markdown("## 2. Dashboard ejecutivo")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Venta total", f"${total_ventas:,.0f}")
col2.metric("Clientes activos", f"{df['Cliente'].nunique():,.0f}")
col3.metric("Cliente dominante", f"{cliente_dominante}")
col4.metric("% cliente dominante", f"{cliente_dominante_pct:.1f}%")

col5, col6, col7, col8 = st.columns(4)
col5.metric("Top 5", f"{top5:.1f}%")
col6.metric("Top 10", f"{top10:.1f}%")
col7.metric("Top 20", f"{top20:.1f}%")
col8.metric("HHI concentración", f"{hhi:,.0f}")

col9, col10, col11, col12 = st.columns(4)
col9.metric("Rentabilidad ponderada", f"{rentabilidad_ponderada:.1f}%")
col10.metric("Desviación promedio", f"{desviacion_promedio:.1f} pp")
col11.metric("Clientes que explican 80%", clientes_80)
col12.metric("Objetivo clientes", objetivo_clientes_activos)

sharpe_promedio_cliente = df["SharpeComercialCliente"].mean()
mejor_sharpe_cliente = df.sort_values("SharpeComercialCliente", ascending=False).iloc[0]["Cliente"]
mejor_sharpe_valor = df.sort_values("SharpeComercialCliente", ascending=False).iloc[0]["SharpeComercialCliente"]

col13, col14, col15, col16 = st.columns(4)
col13.metric("Sharpe comercial promedio", f"{sharpe_promedio_cliente:.2f}")
col14.metric("Mejor Sharpe comercial", mejor_sharpe_cliente)
col15.metric("Valor mejor Sharpe", f"{mejor_sharpe_valor:.2f}")
col16.metric("Eficiencia comercial", "Rentabilidad / Riesgo")

st.markdown("## 3. Diagnóstico ejecutivo")

if cliente_dominante_pct >= limite_rojo:
    st.error(f"Alta dependencia: {cliente_dominante} concentra {cliente_dominante_pct:.1f}% de la cartera.")
elif cliente_dominante_pct >= limite_amarillo:
    st.warning(f"Cliente estratégico con monitoreo: {cliente_dominante} concentra {cliente_dominante_pct:.1f}%.")
else:
    st.success(f"La participación del cliente dominante se mantiene dentro de un rango sano: {cliente_dominante_pct:.1f}%.")

if top5 >= limite_top5:
    st.warning(f"El Top 5 concentra {top5:.1f}% de la cartera. Conviene diversificar y desarrollar clientes de alto potencial.")
else:
    st.success(f"El Top 5 concentra {top5:.1f}%, dentro del límite configurado.")

if hhi > 2500:
    st.error("El índice HHI sugiere una cartera altamente concentrada.")
elif hhi > 1500:
    st.warning("El índice HHI sugiere concentración moderada.")
else:
    st.success("El índice HHI sugiere una cartera relativamente diversificada.")

# ==================================================
# Tabla
# ==================================================
st.markdown("## 4. Tabla modelo de clientes")

tabla = df[
    [
        "Ranking", "Cliente", "VentaActual", "ParticipacionActual",
        "ParticipacionIdeal", "Brecha", "MargenPorcentaje",
        "RentabilidadNetaPorcentaje", "RiesgoPerdida", "RiesgoComercialScore",
        "SharpeComercialCliente", "SharpeComercialScore", "PotencialScore",
        "RecurrenciaScore", "IndiceBalanceCliente", "ScoreFinal",
        "Semaforo", "AccionRecomendada", "Segmento", "Zona", "Producto", "Canal"
    ]
].copy()

st.dataframe(
    tabla.style.format({
        "VentaActual": "${:,.0f}",
        "ParticipacionActual": "{:.1f}%",
        "ParticipacionIdeal": "{:.1f}%",
        "Brecha": "{:.1f} pp",
        "MargenPorcentaje": "{:.1f}%",
        "RentabilidadNetaPorcentaje": "{:.1f}%",
        "RiesgoComercialScore": "{:.2f}",
        "SharpeComercialCliente": "{:.2f}",
        "SharpeComercialScore": "{:.2f}",
        "PotencialScore": "{:.1f}",
        "RecurrenciaScore": "{:.1f}",
        "IndiceBalanceCliente": "{:.2f}",
        "ScoreFinal": "{:.2f}"
    }),
    use_container_width=True
)

# ==================================================
# Visualizaciones
# ==================================================
st.markdown("## 5. Visualizaciones")

fig_participacion = px.bar(
    df,
    x="Cliente",
    y="ParticipacionActual",
    color="Semaforo",
    title="Participación actual por cliente",
    text="ParticipacionActual"
)
fig_participacion.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
st.plotly_chart(fig_participacion, use_container_width=True)

fig_pareto = px.line(
    df,
    x="Cliente",
    y="ParticipacionAcumulada",
    markers=True,
    title="Pareto: participación acumulada"
)
st.plotly_chart(fig_pareto, use_container_width=True)

fig_matriz = px.scatter(
    df,
    x="ParticipacionActual",
    y="RentabilidadNetaPorcentaje",
    size="VentaActual",
    color="AccionRecomendada",
    hover_name="Cliente",
    title="Matriz participación vs rentabilidad"
)
st.plotly_chart(fig_matriz, use_container_width=True)

fig_potencial = px.scatter(
    df,
    x="PotencialScore",
    y="IndiceBalanceCliente",
    size="VentaActual",
    color="Semaforo",
    hover_name="Cliente",
    title="Potencial vs Índice de Balance de Cliente"
)
st.plotly_chart(fig_potencial, use_container_width=True)

for agrupador, titulo in [
    ("Segmento", "Concentración por segmento"),
    ("Zona", "Concentración por zona"),
    ("Producto", "Concentración por producto"),
    ("Canal", "Concentración por canal")
]:
    if agrupador in df.columns:
        fig = px.bar(
            df.groupby(agrupador, as_index=False)["VentaActual"].sum().sort_values("VentaActual", ascending=False),
            x=agrupador,
            y="VentaActual",
            title=titulo
        )
        st.plotly_chart(fig, use_container_width=True)

# ==================================================
# Sharpe Comercial
# ==================================================
st.markdown("## 6. Sharpe comercial por cliente")

st.write(
    "El **Sharpe comercial** mide la eficiencia de cada cliente: cuánta rentabilidad neta genera por cada unidad de riesgo comercial. "
    "La lógica es: a mayor rentabilidad y menor riesgo, mejor eficiencia comercial."
)

st.latex(r"Sharpe\ Comercial = \frac{Rentabilidad\ Neta\ del\ Cliente}{Riesgo\ Comercial\ Normalizado}")

st.caption(
    "El riesgo comercial combina riesgo de pérdida, dependencia operativa, baja recurrencia y exceso de participación. "
    "Este indicador no es financiero puro; es una adaptación comercial para gestión de cartera de clientes."
)

tabla_sharpe = df[
    [
        "Cliente",
        "VentaActual",
        "ParticipacionActual",
        "RentabilidadNetaPorcentaje",
        "RiesgoPerdida",
        "DependenciaOperativa",
        "RecurrenciaCompra",
        "RiesgoComercialScore",
        "SharpeComercialCliente",
        "SharpeComercialScore",
        "Semaforo",
        "AccionRecomendada"
    ]
].sort_values("SharpeComercialCliente", ascending=False)

st.dataframe(
    tabla_sharpe.style.format({
        "VentaActual": "${:,.0f}",
        "ParticipacionActual": "{:.1f}%",
        "RentabilidadNetaPorcentaje": "{:.1f}%",
        "RiesgoComercialScore": "{:.2f}",
        "SharpeComercialCliente": "{:.2f}",
        "SharpeComercialScore": "{:.2f}"
    }),
    use_container_width=True
)

fig_sharpe = px.bar(
    tabla_sharpe,
    x="Cliente",
    y="SharpeComercialCliente",
    color="Semaforo",
    title="Ranking de Sharpe comercial por cliente",
    text="SharpeComercialCliente"
)
fig_sharpe.update_traces(texttemplate="%{text:.2f}", textposition="outside")
st.plotly_chart(fig_sharpe, use_container_width=True)

fig_sharpe_matriz = px.scatter(
    df,
    x="RiesgoComercialScore",
    y="RentabilidadNetaPorcentaje",
    size="VentaActual",
    color="SharpeComercialCliente",
    hover_name="Cliente",
    title="Matriz Sharpe comercial: riesgo comercial vs rentabilidad",
    labels={
        "RiesgoComercialScore": "Riesgo comercial",
        "RentabilidadNetaPorcentaje": "Rentabilidad neta (%)",
        "SharpeComercialCliente": "Sharpe comercial"
    }
)
st.plotly_chart(fig_sharpe_matriz, use_container_width=True)


# ==================================================
# Montecarlo
# ==================================================
st.markdown("## 7. Modelo Montecarlo de riesgo de cartera")

st.write(
    "Este módulo simula miles de escenarios donde las ventas de cada cliente pueden variar y algunos clientes pueden perderse según su riesgo. "
    "Sirve para estimar ventas esperadas, caída probable y escenarios extremos."
)

rng = np.random.default_rng(42)

clientes = df["Cliente"].values
ventas = df["VentaActual"].values.astype(float)
riesgo_perdida = df["RiesgoPerdida"].clip(1, 5).values.astype(float)
dependencia = df["DependenciaOperativa"].clip(1, 5).values.astype(float)

prob_perdida = np.clip((riesgo_perdida / 5) * 0.18 + (dependencia / 5) * 0.07, 0.01, 0.40)
vol_cliente = volatilidad_base * (1 + (riesgo_perdida - 3) * 0.12)
vol_cliente = np.clip(vol_cliente, 0.01, 1.00)

resultados = []
perdidas_clientes = np.zeros(len(clientes))

for _ in range(int(num_simulaciones)):
    factores = rng.normal(loc=1.0, scale=vol_cliente)
    factores = np.clip(factores, 0, None)
    eventos_perdida = rng.random(len(clientes)) < prob_perdida
    perdidas_clientes += eventos_perdida.astype(int)
    ventas_simuladas = ventas * factores
    ventas_simuladas[eventos_perdida] = ventas_simuladas[eventos_perdida] * (1 - impacto_perdida_base)
    total_simulado = ventas_simuladas.sum()
    resultados.append(total_simulado)

mc = pd.DataFrame({"VentaSimulada": resultados})
venta_esperada = mc["VentaSimulada"].mean()
p5 = mc["VentaSimulada"].quantile(0.05)
p50 = mc["VentaSimulada"].quantile(0.50)
p95 = mc["VentaSimulada"].quantile(0.95)
caida_esperada = (venta_esperada - total_ventas) / total_ventas * 100
caida_p5 = (p5 - total_ventas) / total_ventas * 100

m1, m2, m3, m4 = st.columns(4)
m1.metric("Venta actual", f"${total_ventas:,.0f}")
m2.metric("Venta esperada simulada", f"${venta_esperada:,.0f}", f"{caida_esperada:.1f}%")
m3.metric("Escenario pesimista P5", f"${p5:,.0f}", f"{caida_p5:.1f}%")
m4.metric("Escenario optimista P95", f"${p95:,.0f}")

fig_mc = px.histogram(
    mc,
    x="VentaSimulada",
    nbins=60,
    title="Distribución Montecarlo de ventas simuladas"
)
st.plotly_chart(fig_mc, use_container_width=True)

prob_perdida_df = pd.DataFrame({
    "Cliente": clientes,
    "ProbabilidadPerdidaModelo": prob_perdida,
    "PerdidasEnSimulaciones": perdidas_clientes,
    "FrecuenciaPerdidaSimulada": perdidas_clientes / num_simulaciones,
    "VentaActual": ventas,
    "ImpactoPotencial": ventas / total_ventas * 100
}).sort_values("ImpactoPotencial", ascending=False)

st.markdown("### Clientes con mayor impacto bajo simulación")
st.dataframe(
    prob_perdida_df.style.format({
        "ProbabilidadPerdidaModelo": "{:.1%}",
        "FrecuenciaPerdidaSimulada": "{:.1%}",
        "VentaActual": "${:,.0f}",
        "ImpactoPotencial": "{:.1f}%"
    }),
    use_container_width=True
)

# ==================================================
# Frontera eficiente
# ==================================================
st.markdown("## 8. Modelo de frontera eficiente de clientes")

st.write(
    "Este módulo trata a los clientes como una cartera. Busca mezclas alternativas de participación que maximicen rentabilidad esperada y reduzcan riesgo de concentración. "
    "No sustituye la estrategia comercial, pero ayuda a definir una participación ideal más objetiva."
)

n = len(df)

rentabilidad = df["RentabilidadNetaPorcentaje"].values / 100
riesgo_vector = (
    df["RiesgoPerdida"].clip(1,5).values / 5 * 0.55 +
    df["DependenciaOperativa"].clip(1,5).values / 5 * 0.25 +
    (1 - df["RecurrenciaScore"].clip(1,5).values / 5) * 0.20
)
riesgo_vector = np.clip(riesgo_vector, 0.01, 1.00)

portafolios = []
pesos_validos = []

for _ in range(int(num_portafolios)):
    pesos = rng.dirichlet(np.ones(n))

    # Se fuerza límite máximo por cliente redistribuyendo si un cliente excede el tope.
    for _ajuste in range(10):
        exceso = pesos > max_participacion_cliente
        if not exceso.any():
            break
        sobrante = pesos[exceso].sum() - max_participacion_cliente * exceso.sum()
        pesos[exceso] = max_participacion_cliente
        no_exceso = ~exceso
        if no_exceso.sum() > 0:
            pesos[no_exceso] += sobrante * (pesos[no_exceso] / pesos[no_exceso].sum())
    pesos = pesos / pesos.sum()

    ret = np.dot(pesos, rentabilidad)
    riesgo = np.sqrt(np.dot(pesos ** 2, riesgo_vector ** 2))
    concentracion = np.sum((pesos * 100) ** 2)
    balance = np.dot(pesos, df["IndiceBalanceCliente"].values)
    sharpe_comercial = ret / riesgo if riesgo > 0 else 0

    portafolios.append({
        "RentabilidadEsperada": ret,
        "RiesgoEstimado": riesgo,
        "ConcentracionHHI": concentracion,
        "IndiceBalancePromedio": balance,
        "SharpeComercial": sharpe_comercial
    })
    pesos_validos.append(pesos)

frontier = pd.DataFrame(portafolios)
pesos_validos = np.array(pesos_validos)

candidatos = frontier[frontier["RentabilidadEsperada"] >= objetivo_rentabilidad]

if candidatos.empty:
    idx_optimo = frontier["SharpeComercial"].idxmax()
    st.warning("No se encontraron portafolios que alcancen la rentabilidad objetivo. Se muestra el mejor balance riesgo-rentabilidad disponible.")
else:
    idx_optimo = candidatos["SharpeComercial"].idxmax()

portafolio_optimo = frontier.loc[idx_optimo]
pesos_optimos = pesos_validos[idx_optimo]

f1, f2, f3, f4 = st.columns(4)
f1.metric("Rentabilidad eficiente", f"{portafolio_optimo['RentabilidadEsperada']:.1%}")
f2.metric("Riesgo eficiente", f"{portafolio_optimo['RiesgoEstimado']:.1%}")
f3.metric("HHI eficiente", f"{portafolio_optimo['ConcentracionHHI']:,.0f}")
f4.metric("Sharpe comercial", f"{portafolio_optimo['SharpeComercial']:.2f}")

fig_frontier = px.scatter(
    frontier,
    x="RiesgoEstimado",
    y="RentabilidadEsperada",
    color="SharpeComercial",
    size="IndiceBalancePromedio",
    title="Frontera eficiente simulada: riesgo vs rentabilidad",
    labels={
        "RiesgoEstimado": "Riesgo estimado",
        "RentabilidadEsperada": "Rentabilidad esperada",
        "SharpeComercial": "Eficiencia"
    }
)
fig_frontier.add_scatter(
    x=[portafolio_optimo["RiesgoEstimado"]],
    y=[portafolio_optimo["RentabilidadEsperada"]],
    mode="markers",
    marker=dict(size=16, symbol="star"),
    name="Portafolio óptimo"
)
st.plotly_chart(fig_frontier, use_container_width=True)

df_optimo = pd.DataFrame({
    "Cliente": df["Cliente"],
    "ParticipacionActual_%": df["ParticipacionActual"],
    "ParticipacionEficiente_%": pesos_optimos * 100,
    "Diferencia_%": (pesos_optimos * 100) - df["ParticipacionActual"],
    "RentabilidadNeta_%": df["RentabilidadNetaPorcentaje"],
    "RiesgoPerdida": df["RiesgoPerdida"],
    "IndiceBalanceCliente": df["IndiceBalanceCliente"],
    "AccionSugeridaFrontera": np.where(
        (pesos_optimos * 100) > df["ParticipacionActual"] + 2,
        "Crecer participación",
        np.where(
            (pesos_optimos * 100) < df["ParticipacionActual"] - 2,
            "Regular participación",
            "Mantener participación"
        )
    )
}).sort_values("ParticipacionEficiente_%", ascending=False)

st.markdown("### Participación actual vs participación eficiente")
st.dataframe(
    df_optimo.style.format({
        "ParticipacionActual_%": "{:.1f}%",
        "ParticipacionEficiente_%": "{:.1f}%",
        "Diferencia_%": "{:.1f} pp",
        "RentabilidadNeta_%": "{:.1f}%",
        "IndiceBalanceCliente": "{:.2f}"
    }),
    use_container_width=True
)

fig_optimo = px.bar(
    df_optimo,
    x="Cliente",
    y=["ParticipacionActual_%", "ParticipacionEficiente_%"],
    barmode="group",
    title="Comparativo: participación actual vs participación eficiente"
)
st.plotly_chart(fig_optimo, use_container_width=True)

# ==================================================
# Matriz de decisión
# ==================================================
st.markdown("## 9. Matriz de decisión estratégica")

acciones = df.groupby("AccionRecomendada").agg(
    Clientes=("Cliente", "count"),
    Venta=("VentaActual", "sum"),
    Participacion=("ParticipacionActual", "sum"),
    ScorePromedio=("ScoreFinal", "mean")
).reset_index()

st.dataframe(
    acciones.style.format({
        "Venta": "${:,.0f}",
        "Participacion": "{:.1f}%",
        "ScorePromedio": "{:.2f}"
    }),
    use_container_width=True
)

# ==================================================
# Simulador pérdida individual
# ==================================================
st.markdown("## 10. Simulador de pérdida de cliente")

cliente_simulado = st.selectbox("Selecciona un cliente", df["Cliente"])
fila = df[df["Cliente"] == cliente_simulado].iloc[0]

venta_perdida = fila["VentaActual"]
impacto_pct = fila["ParticipacionActual"]
nuevo_total = total_ventas - venta_perdida

col_a, col_b, col_c = st.columns(3)
col_a.metric("Venta perdida", f"${venta_perdida:,.0f}")
col_b.metric("Impacto en cartera", f"{impacto_pct:.1f}%")
col_c.metric("Venta restante", f"${nuevo_total:,.0f}")

if impacto_pct >= limite_rojo:
    st.error("La pérdida de este cliente tendría impacto crítico.")
elif impacto_pct >= limite_amarillo:
    st.warning("La pérdida de este cliente tendría impacto relevante.")
else:
    st.success("La pérdida de este cliente sería manejable.")

# ==================================================
# Conclusión
# ==================================================
st.markdown("## 11. Conclusión ejecutiva automática")

clientes_crecer = df[(df["Semaforo"] == "Azul") | ((df["PotencialScore"] >= 4) & (df["ParticipacionActual"] < limite_verde))]
clientes_cuidar = df[(df["RentabilidadScore"] >= 4) & (df["RecurrenciaScore"] >= 4)]
clientes_riesgo = df[(df["Semaforo"] == "Rojo") | (df["RiesgoPerdida"] >= 4)]
clientes_regular = df[(df["ParticipacionActual"] >= limite_amarillo) & (df["RentabilidadScore"] < 4)]

st.write("**Clientes que conviene crecer:**")
st.write(", ".join(clientes_crecer["Cliente"].head(10).tolist()) if not clientes_crecer.empty else "No se detectaron clientes claros para crecer.")

st.write("**Clientes que conviene cuidar:**")
st.write(", ".join(clientes_cuidar["Cliente"].head(10).tolist()) if not clientes_cuidar.empty else "No se detectaron clientes prioritarios para cuidar.")

st.write("**Clientes que representan riesgo:**")
st.write(", ".join(clientes_riesgo["Cliente"].head(10).tolist()) if not clientes_riesgo.empty else "No se detectaron clientes críticos.")

st.write("**Clientes que deben regularse:**")
st.write(", ".join(clientes_regular["Cliente"].head(10).tolist()) if not clientes_regular.empty else "No se detectaron clientes que requieran regulación inmediata.")

st.markdown("""
### Lectura del Montecarlo y la frontera eficiente

- **Montecarlo** muestra qué tan vulnerable es la cartera ante variaciones de ventas o pérdida de clientes.
- **Frontera eficiente** propone una distribución de participación más balanceada entre rentabilidad y riesgo.
- Si un cliente aparece con participación eficiente menor a la actual, conviene regular dependencia.
- Si aparece con participación eficiente mayor a la actual, conviene desarrollarlo o impulsar cross sell/up sell.
""")

# ==================================================
# Descargas
# ==================================================
st.markdown("## 12. Descarga de resultados")

col_d1, col_d2, col_d3, col_d4 = st.columns(4)

with col_d1:
    st.download_button(
        label="⬇️ Análisis completo CSV",
        data=df.to_csv(index=False).encode("utf-8-sig"),
        file_name="analisis_concentracion_clientes.csv",
        mime="text/csv",
        use_container_width=True
    )

with col_d2:
    st.download_button(
        label="⬇️ Tabla ejecutiva CSV",
        data=tabla.to_csv(index=False).encode("utf-8-sig"),
        file_name="tabla_ejecutiva_concentracion.csv",
        mime="text/csv",
        use_container_width=True
    )

with col_d3:
    st.download_button(
        label="⬇️ Montecarlo CSV",
        data=mc.to_csv(index=False).encode("utf-8-sig"),
        file_name="montecarlo_ventas_simuladas.csv",
        mime="text/csv",
        use_container_width=True
    )

with col_d4:
    st.download_button(
        label="⬇️ Frontera eficiente CSV",
        data=df_optimo.to_csv(index=False).encode("utf-8-sig"),
        file_name="frontera_eficiente_clientes.csv",
        mime="text/csv",
        use_container_width=True
    )

st.download_button(
    label="⬇️ Sharpe comercial CSV",
    data=tabla_sharpe.to_csv(index=False).encode("utf-8-sig"),
    file_name="sharpe_comercial_clientes.csv",
    mime="text/csv",
    use_container_width=True
)
