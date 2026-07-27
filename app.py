import streamlit as st
import pandas as pd
import os
import time
import io
import re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate
from langchain.agents import create_react_agent
from langchain.agents import AgentExecutor
from herramientas import crear_herramientas


def invocar_con_reintentos(orquestador, input_dict, max_reintentos=3):
    """Invoca al agente con reintentos automáticos en caso de rate limit."""
    for intento in range(max_reintentos):
        try:
            return orquestador.invoke(input_dict)
        except Exception as e:
            if "429" in str(e) or "rate_limit" in str(e).lower():
                espera = (intento + 1) * 5
                st.warning(f"⏳ Límite de tasa alcanzado. Reintentando en {espera}s...")
                time.sleep(espera)
            else:
                raise e
    st.error("❌ Se alcanzó el límite de reintentos. Esperá un minuto e intentá de nuevo.")
    return None


def markdown_a_word(texto_md, titulo="Reporte"):
    """Convierte texto markdown a un documento Word profesional."""
    doc = Document()

    # Configurar estilos
    style = doc.styles['Normal']
    style.font.name = 'Calibri'
    style.font.size = Pt(11)

    # Título principal
    titulo_parrafo = doc.add_heading(titulo, level=0)
    titulo_parrafo.alignment = WD_ALIGN_PARAGRAPH.LEFT

    # Procesar líneas del markdown
    lineas = texto_md.strip().split('\n')
    for linea in lineas:
        linea_strip = linea.strip()

        # Ignorar líneas vacías (agregar espacio)
        if not linea_strip:
            doc.add_paragraph('')
            continue

        # Headers
        if linea_strip.startswith('#### '):
            doc.add_heading(linea_strip[5:], level=4)
        elif linea_strip.startswith('### '):
            doc.add_heading(linea_strip[4:], level=3)
        elif linea_strip.startswith('## '):
            doc.add_heading(linea_strip[3:], level=2)
        elif linea_strip.startswith('# '):
            doc.add_heading(linea_strip[2:], level=1)
        # Listas
        elif linea_strip.startswith('- ') or linea_strip.startswith('* '):
            texto_limpio = re.sub(r'\*\*(.*?)\*\*', r'\1', linea_strip[2:])
            p = doc.add_paragraph(texto_limpio, style='List Bullet')
        elif re.match(r'^\d+\.\s', linea_strip):
            texto_limpio = re.sub(r'\*\*(.*?)\*\*', r'\1', re.sub(r'^\d+\.\s', '', linea_strip))
            p = doc.add_paragraph(texto_limpio, style='List Number')
        # Texto normal
        else:
            texto_limpio = re.sub(r'\*\*(.*?)\*\*', r'\1', linea_strip)
            texto_limpio = re.sub(r'\*(.*?)\*', r'\1', texto_limpio)
            doc.add_paragraph(texto_limpio)

    # Guardar a buffer
    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return buffer


# Configuración de página
st.set_page_config(
    page_title="DataLens AI | Análisis Inteligente",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS profesional con glassmorphism
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* Reset y base */
    .stApp {
        background: #0a0a0f;
        font-family: 'Inter', sans-serif;
    }

    .stApp::before {
        content: '';
        position: fixed;
        top: 0; left: 0; right: 0; bottom: 0;
        background: 
            radial-gradient(ellipse at 20% 50%, rgba(99, 102, 241, 0.08) 0%, transparent 50%),
            radial-gradient(ellipse at 80% 20%, rgba(139, 92, 246, 0.06) 0%, transparent 50%),
            radial-gradient(ellipse at 50% 80%, rgba(59, 130, 246, 0.05) 0%, transparent 50%);
        pointer-events: none;
        z-index: 0;
    }

    /* Sidebar profesional */
    [data-testid="stSidebar"] {
        background: rgba(13, 13, 20, 0.95) !important;
        border-right: 1px solid rgba(99, 102, 241, 0.15) !important;
        backdrop-filter: blur(20px);
    }

    [data-testid="stSidebar"] .stMarkdown p,
    [data-testid="stSidebar"] .stMarkdown li {
        color: #a1a1aa !important;
        font-size: 0.88rem;
        line-height: 1.6;
    }

    /* Títulos */
    h1 {
        color: #ffffff !important;
        font-weight: 800 !important;
        font-size: 2.2rem !important;
        letter-spacing: -1px;
        background: linear-gradient(135deg, #ffffff 0%, #a5b4fc 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    h2 {
        color: #e4e4e7 !important;
        font-weight: 700 !important;
        font-size: 1.4rem !important;
        letter-spacing: -0.5px;
        margin-top: 2rem !important;
        padding-bottom: 0.5rem;
        border-bottom: 1px solid rgba(99, 102, 241, 0.2);
    }

    h3 {
        color: #d4d4d8 !important;
        font-weight: 600 !important;
    }

    /* Texto general */
    .stMarkdown p, .stMarkdown li {
        color: #d4d4d8 !important;
    }

    .stCaption, [data-testid="stCaption"] {
        color: #71717a !important;
        font-size: 0.9rem !important;
    }

    /* Métricas con glass effect */
    [data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.03) !important;
        border: 1px solid rgba(99, 102, 241, 0.15) !important;
        border-radius: 16px !important;
        padding: 1.2rem 1rem !important;
        backdrop-filter: blur(10px);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }

    [data-testid="stMetric"]:hover {
        border-color: rgba(99, 102, 241, 0.4) !important;
        background: rgba(99, 102, 241, 0.05) !important;
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(99, 102, 241, 0.1);
    }

    [data-testid="stMetricLabel"] {
        color: #a1a1aa !important;
        font-size: 0.8rem !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        font-weight: 500 !important;
    }

    [data-testid="stMetricValue"] {
        color: #ffffff !important;
        font-size: 1.8rem !important;
        font-weight: 700 !important;
    }

    /* Botones principales */
    .stButton > button {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #a855f7 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.75rem 2rem !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        letter-spacing: 0.3px;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.2) !important;
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 50%, #9333ea 100%) !important;
        box-shadow: 0 8px 30px rgba(99, 102, 241, 0.35) !important;
        transform: translateY(-2px) !important;
    }

    .stButton > button:active {
        transform: translateY(0px) !important;
        box-shadow: 0 2px 10px rgba(99, 102, 241, 0.2) !important;
    }

    /* Expanders con glass */
    [data-testid="stExpander"] {
        background: rgba(255, 255, 255, 0.02) !important;
        border: 1px solid rgba(99, 102, 241, 0.12) !important;
        border-radius: 16px !important;
        backdrop-filter: blur(10px);
        overflow: hidden;
    }

    [data-testid="stExpander"] summary {
        color: #e4e4e7 !important;
        font-weight: 600 !important;
    }

    /* Inputs profesionales */
    .stTextInput > div > div > input {
        background: rgba(255, 255, 255, 0.04) !important;
        border: 1px solid rgba(99, 102, 241, 0.2) !important;
        border-radius: 12px !important;
        color: #e4e4e7 !important;
        padding: 0.8rem 1rem !important;
        font-size: 0.95rem !important;
        transition: all 0.3s ease !important;
    }

    .stTextInput > div > div > input:focus {
        border-color: #6366f1 !important;
        box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.1) !important;
        background: rgba(255, 255, 255, 0.06) !important;
    }

    .stTextInput > div > div > input::placeholder {
        color: #52525b !important;
    }

    /* File uploader */
    [data-testid="stFileUploader"] {
        background: rgba(255, 255, 255, 0.02) !important;
        border: 2px dashed rgba(99, 102, 241, 0.25) !important;
        border-radius: 16px !important;
        padding: 2rem !important;
        transition: all 0.3s ease !important;
    }

    [data-testid="stFileUploader"]:hover {
        border-color: rgba(99, 102, 241, 0.5) !important;
        background: rgba(99, 102, 241, 0.03) !important;
    }

    /* Dataframe */
    [data-testid="stDataFrame"] {
        border-radius: 12px !important;
        overflow: hidden !important;
        border: 1px solid rgba(99, 102, 241, 0.1) !important;
    }

    /* Separadores */
    hr {
        border: none !important;
        height: 1px !important;
        background: linear-gradient(90deg, transparent, rgba(99, 102, 241, 0.2), transparent) !important;
        margin: 2.5rem 0 !important;
    }

    /* Alertas */
    .stAlert {
        background: rgba(99, 102, 241, 0.08) !important;
        border: 1px solid rgba(99, 102, 241, 0.2) !important;
        border-radius: 12px !important;
        backdrop-filter: blur(10px);
    }

    /* Download button */
    .stDownloadButton > button {
        background: transparent !important;
        border: 1px solid rgba(99, 102, 241, 0.3) !important;
        color: #a5b4fc !important;
        border-radius: 10px !important;
        font-weight: 500 !important;
    }

    .stDownloadButton > button:hover {
        background: rgba(99, 102, 241, 0.08) !important;
        border-color: #6366f1 !important;
        box-shadow: 0 4px 15px rgba(99, 102, 241, 0.15) !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(255, 255, 255, 0.02);
        border-radius: 12px;
        padding: 4px;
    }

    .stTabs [data-baseweb="tab"] {
        border-radius: 8px !important;
        color: #71717a !important;
        font-weight: 500 !important;
        padding: 0.5rem 1.2rem !important;
    }

    .stTabs [aria-selected="true"] {
        background: rgba(99, 102, 241, 0.15) !important;
        color: #a5b4fc !important;
    }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 6px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: rgba(99, 102, 241, 0.3); border-radius: 3px; }
    ::-webkit-scrollbar-thumb:hover { background: rgba(99, 102, 241, 0.5); }
</style>
""", unsafe_allow_html=True)

# Sidebar profesional
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 1rem 0 1.5rem;">
        <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">◈</div>
        <div style="font-size: 1.3rem; font-weight: 700; color: #fff; letter-spacing: -0.5px;">DataLens AI</div>
        <div style="font-size: 0.75rem; color: #6366f1; text-transform: uppercase; letter-spacing: 2px; margin-top: 4px;">Analytics Engine</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("""
    <div style="background: rgba(99, 102, 241, 0.06); border: 1px solid rgba(99, 102, 241, 0.15); border-radius: 12px; padding: 1rem; margin-bottom: 1rem;">
        <div style="color: #a5b4fc; font-weight: 600; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 0.8rem;">⚡ Stack Tecnológico</div>
        <div style="color: #a1a1aa; font-size: 0.82rem; line-height: 1.8;">
            <div>◦ LLaMA 3.1 8B via Groq</div>
            <div>◦ LangChain Framework</div>
            <div>◦ ReAct Agent Pattern</div>
            <div>◦ Python + Pandas</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div style="background: rgba(255, 255, 255, 0.02); border: 1px solid rgba(255, 255, 255, 0.06); border-radius: 12px; padding: 1rem;">
        <div style="color: #d4d4d8; font-weight: 600; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 0.8rem;">💡 Cómo usar</div>
        <div style="color: #71717a; font-size: 0.82rem; line-height: 1.8;">
            <div>1. Sube un archivo CSV</div>
            <div>2. Explora las métricas automáticas</div>
            <div>3. Haz preguntas en lenguaje natural</div>
            <div>4. Genera reportes y gráficos</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# Header principal
st.markdown("""
<div style="padding: 1rem 0 0.5rem;">
    <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 4px;">
        <span style="font-size: 1.8rem;">◈</span>
        <span style="font-size: 2.2rem; font-weight: 800; background: linear-gradient(135deg, #ffffff, #a5b4fc); -webkit-background-clip: text; -webkit-text-fill-color: transparent; letter-spacing: -1px;">DataLens AI</span>
    </div>
    <p style="color: #52525b; font-size: 0.95rem; margin: 0; padding-left: 3.2rem;">Análisis de datos inteligente potenciado por IA generativa</p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# Sección de carga
st.markdown("""
<div style="margin-bottom: 0.5rem;">
    <span style="color: #a5b4fc; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1.5px; font-weight: 600;">01 — Datos</span>
    <h2 style="margin-top: 0.3rem !important; border: none !important;">Carga tu dataset</h2>
</div>
""", unsafe_allow_html=True)

archivo_cargado = st.file_uploader(
    "Arrastra o selecciona un archivo CSV",
    type="csv",
    help="Soporta archivos CSV de cualquier tamaño"
)

if archivo_cargado:
    df = pd.read_csv(archivo_cargado)

    # Métricas en cards
    st.markdown("")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Registros", f"{df.shape[0]:,}")
    with col2:
        st.metric("Variables", df.shape[1])
    with col3:
        st.metric("Valores nulos", f"{df.isnull().sum().sum():,}")
    with col4:
        st.metric("Vars. numéricas", df.select_dtypes(include='number').shape[1])

    # Preview con tabs
    st.markdown("")
    tab_preview, tab_tipos = st.tabs(["📋 Vista previa", "🔧 Tipos de datos"])

    with tab_preview:
        st.dataframe(df.head(10), use_container_width=True, height=300)

    with tab_tipos:
        tipos_df = pd.DataFrame({
            'Columna': df.columns,
            'Tipo': df.dtypes.astype(str).values,
            'No nulos': df.notnull().sum().values,
            '% Completitud': (df.notnull().sum().values / len(df) * 100).round(1)
        })
        st.dataframe(tipos_df, use_container_width=True, hide_index=True)

    # Configurar LLM y agente
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    llm = ChatGroq(
        api_key=GROQ_API_KEY,
        model_name="llama-3.1-8b-instant",
        temperature=0
    )

    tools = crear_herramientas(df)
    df_head = df.head().to_markdown()

    prompt_react_es = PromptTemplate(
        input_variables=["input", "agent_scratchpad", "tools", "tool_names"],
        partial_variables={"df_head": df_head},
        template="""
            Eres un asistente que responde en castellano.

            Tienes acceso a un dataframe pandas llamado `df`.
            Aquí están las primeras filas del DataFrame, obtenidas usando `df.head().to_markdown()`:
            
            {df_head}

            Responde a las siguientes preguntas de la mejor manera posible.
            Para este fin, tienes acceso a las siguientes herramientas:

            {tools}

            Usa el siguiente formato:

            Question: La pregunta de entrada que debes responder
            Thought: Debes siempre pensar en lo que debes hacer
            Action: La acción que será ejecutada, debe ser una de las [{tool_names}]
            Action Input: La entrada para la acción
            Observation: El resultado de la acción
            ... (este Thought/Action/Action Input/Observation puede repetirse N veces)
            Thought: Ahora sé la respuesta final
            Final Answer: La respuesta final para la pregunta de entrada inicial.

            Comienza!

            Question: {input}
            Thought: {agent_scratchpad}
        """
    )

    agente = create_react_agent(llm=llm, tools=tools, prompt=prompt_react_es)
    orquestador = AgentExecutor(
        agent=agente,
        tools=tools,
        verbose=True,
        handle_parsing_errors=True
    )

    # Sección de Reportes
    st.markdown("---")
    st.markdown("""
    <div style="margin-bottom: 0.5rem;">
        <span style="color: #a5b4fc; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1.5px; font-weight: 600;">02 — Reportes</span>
        <h2 style="margin-top: 0.3rem !important; border: none !important;">Reportes automáticos</h2>
    </div>
    """, unsafe_allow_html=True)

    col_btn1, col_btn2 = st.columns(2)

    with col_btn1:
        btn_reporte = st.button(
            "📋  Información General",
            use_container_width=True,
            key="boton_reporte_general"
        )
    with col_btn2:
        btn_estadisticas = st.button(
            "📈  Estadísticas Descriptivas",
            use_container_width=True,
            key="boton_reporte_estadisticas"
        )

    if btn_reporte:
        with st.spinner("Generando reporte de información general..."):
            respuesta = invocar_con_reintentos(orquestador, {"input": "Quiero un reporte con informaciones generales sobre los datos"})
            if respuesta:
                st.session_state['reporte_general'] = respuesta["output"]

    if 'reporte_general' in st.session_state:
        with st.expander("📋 Reporte de Información General", expanded=True):
            st.markdown(st.session_state['reporte_general'])
            word_buffer = markdown_a_word(st.session_state['reporte_general'], "Reporte de Información General")
            st.download_button(
                label="⬇ Descargar como Word (.docx)",
                data=word_buffer,
                file_name="reporte_informaciones_generales.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )

    if btn_estadisticas:
        with st.spinner("Generando reporte estadístico..."):
            respuesta = invocar_con_reintentos(orquestador, {"input": "Quiero un reporte de estadísticas descriptivas"})
            if respuesta:
                st.session_state['reporte_estadisticas'] = respuesta["output"]

    if 'reporte_estadisticas' in st.session_state:
        with st.expander("📈 Reporte de Estadísticas Descriptivas", expanded=True):
            st.markdown(st.session_state['reporte_estadisticas'])
            word_buffer = markdown_a_word(st.session_state['reporte_estadisticas'], "Reporte de Estadísticas Descriptivas")
            st.download_button(
                label="⬇ Descargar como Word (.docx)",
                data=word_buffer,
                file_name="reporte_estadisticas_descriptivas.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            )

    # Sección de Consultas
    st.markdown("---")
    st.markdown("""
    <div style="margin-bottom: 0.5rem;">
        <span style="color: #a5b4fc; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1.5px; font-weight: 600;">03 — Consultas</span>
        <h2 style="margin-top: 0.3rem !important; border: none !important;">Pregunta a tus datos</h2>
    </div>
    """, unsafe_allow_html=True)

    pregunta_sobre_datos = st.text_input(
        "Tu pregunta",
        placeholder="Ej: ¿Cuál es el promedio de tiempo de entrega por tipo de vehículo?",
        label_visibility="collapsed"
    )

    if st.button("Consultar →", key="responder_pregunta_datos", use_container_width=True):
        if pregunta_sobre_datos:
            with st.spinner("Analizando..."):
                respuesta = invocar_con_reintentos(orquestador, {"input": pregunta_sobre_datos})
                if respuesta:
                    st.markdown("""
                    <div style="background: rgba(99, 102, 241, 0.05); border: 1px solid rgba(99, 102, 241, 0.15); border-radius: 12px; padding: 1.2rem; margin-top: 1rem;">
                        <div style="color: #a5b4fc; font-size: 0.7rem; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 0.5rem; font-weight: 600;">Respuesta</div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.markdown(respuesta["output"])
        else:
            st.warning("Escribe una pregunta primero.")

    # Sección de Gráficos
    st.markdown("---")
    st.markdown("""
    <div style="margin-bottom: 0.5rem;">
        <span style="color: #a5b4fc; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 1.5px; font-weight: 600;">04 — Visualización</span>
        <h2 style="margin-top: 0.3rem !important; border: none !important;">Genera gráficos con IA</h2>
    </div>
    """, unsafe_allow_html=True)

    pregunta_grafico = st.text_input(
        "Descripción del gráfico",
        placeholder="Ej: Gráfico de barras del promedio de entrega por clima",
        label_visibility="collapsed"
    )

    if st.button("Generar gráfico →", key="generar_grafico", use_container_width=True):
        if pregunta_grafico:
            with st.spinner("Generando visualización..."):
                invocar_con_reintentos(orquestador, {"input": pregunta_grafico})
        else:
            st.warning("Describe el gráfico que deseas.")

else:
    # Estado vacío elegante
    st.markdown("""
    <div style="text-align: center; padding: 5rem 2rem;">
        <div style="font-size: 4rem; margin-bottom: 1rem; opacity: 0.6;">◈</div>
        <h3 style="color: #52525b !important; font-weight: 600; margin-bottom: 0.5rem;">Sin datos cargados</h3>
        <p style="color: #3f3f46; font-size: 0.95rem; max-width: 400px; margin: 0 auto;">
            Arrastra un archivo CSV o haz clic en el área de carga para comenzar tu análisis.
        </p>
    </div>
    """, unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; padding: 1rem 0; opacity: 0.4;">
    <span style="color: #52525b; font-size: 0.75rem;">DataLens AI v1.0 — Powered by LangChain + Groq</span>
</div>
""", unsafe_allow_html=True)
