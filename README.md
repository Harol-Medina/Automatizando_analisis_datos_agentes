<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/LangChain-0.3-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white" />
  <img src="https://img.shields.io/badge/Streamlit-1.44-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" />
  <img src="https://img.shields.io/badge/Groq-LLaMA_3.1-F55036?style=for-the-badge&logo=groq&logoColor=white" />
</p>

<h1 align="center">◈ DataLens AI</h1>
<p align="center">
  <strong>Asistente inteligente de análisis de datos con agentes de IA</strong><br>
  <em>Automatiza reportes, responde preguntas y genera gráficos a partir de cualquier CSV</em>
</p>

<p align="center">
  <a href="#-demo">Demo</a> •
  <a href="#-arquitectura">Arquitectura</a> •
  <a href="#-instalación">Instalación</a> •
  <a href="#-uso">Uso</a> •
  <a href="#-estructura-del-proyecto">Estructura</a> •
  <a href="#-tecnologías">Tecnologías</a>
</p>

---

## 📋 Descripción

**DataLens AI** es una aplicación web que utiliza agentes de IA basados en el patrón **ReAct** (Reasoning + Acting) para analizar datos de forma autónoma. El usuario sube un archivo CSV y puede:

- Obtener reportes automáticos de información general y estadísticas descriptivas
- Hacer preguntas en lenguaje natural sobre los datos
- Generar gráficos inteligentes describiendo lo que quiere ver
- Descargar los reportes generados en formato **Word (.docx)**

Todo esto sin escribir una sola línea de código.

---

## 🏗 Arquitectura

```
┌─────────────────────────────────────────────────────────────┐
│                      USUARIO (Browser)                       │
│                    Streamlit Frontend                        │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                    ORQUESTADOR (AgentExecutor)               │
│              Patrón ReAct: Think → Act → Observe            │
│                                                             │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │   Prompt    │  │  LLM (Groq)  │  │  Output Parser   │   │
│  │  Template   │→ │ LLaMA 3.1 8B │→ │  (ReAct format)  │   │
│  └─────────────┘  └──────────────┘  └──────────────────┘   │
└──────────────────────────┬──────────────────────────────────┘
                           │
              ┌────────────┼────────────┬───────────────┐
              ▼            ▼            ▼               ▼
     ┌──────────────┐ ┌─────────┐ ┌──────────┐ ┌────────────┐
     │ Información  │ │ Resumen │ │ Generar  │ │  Códigos   │
     │   General    │ │ Estadís.│ │ Gráfico  │ │  Python    │
     │              │ │         │ │          │ │ (PythonAST)│
     └──────┬───────┘ └────┬────┘ └────┬─────┘ └─────┬──────┘
            │              │           │              │
            ▼              ▼           ▼              ▼
     ┌─────────────────────────────────────────────────────┐
     │              DataFrame (pandas)                      │
     │           Datos cargados por el usuario              │
     └─────────────────────────────────────────────────────┘
```

### Flujo de ejecución

1. El usuario sube un CSV → se carga como DataFrame de pandas
2. El usuario hace una consulta (texto libre, botón de reporte, o solicitud de gráfico)
3. El **AgentExecutor** recibe la consulta y activa el ciclo ReAct:
   - **Thought**: El LLM razona sobre qué herramienta usar
   - **Action**: Selecciona y ejecuta la herramienta adecuada
   - **Observation**: Recibe el resultado de la herramienta
   - Repite hasta llegar a una respuesta final
4. La respuesta se muestra en la UI (texto, reporte descargable, o gráfico)

---

## 🛠 Herramientas del Agente

| Herramienta | Descripción | Cuándo se usa |
|-------------|-------------|---------------|
| **Información DF** | Genera un reporte completo sobre estructura, tipos, nulos y duplicados | "Dame información general del dataset" |
| **Resumen Estadístico** | Interpreta estadísticas descriptivas (media, std, min, max, etc.) | "Quiero un resumen estadístico" |
| **Generar Gráfico** | Genera código matplotlib/seaborn y renderiza el gráfico | "Crea un gráfico de barras de X por Y" |
| **Códigos Python** | Ejecuta código Python arbitrario sobre el DataFrame | "¿Cuál es el promedio de X?" |

---

## 💻 Instalación

### Prerrequisitos

- Python 3.12 o superior
- Git
- Una cuenta en [Groq](https://console.groq.com/) (tier gratuito funciona)

### Paso a paso

```bash
# 1. Clonar el repositorio
git clone https://github.com/Harol-Medina/Automatizando_analisis_datos_agentes.git
cd Automatizando_analisis_datos_agentes

# 2. Crear entorno virtual
python -m venv venv

# 3. Activar entorno virtual
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# Windows (CMD):
.\venv\Scripts\activate.bat
# Linux/Mac:
source venv/bin/activate

# 4. Instalar dependencias
pip install -r requirements.txt

# 5. Configurar variables de entorno
# Crear archivo .env en la raíz del proyecto con:
```

### Configuración del `.env`

Crea un archivo `.env` en la raíz del proyecto:

```env
GROQ_API_KEY=tu_api_key_de_groq_aquí
```

> **Nota**: Obtén tu API key gratuita en [console.groq.com](https://console.groq.com/keys)

---

## 🚀 Uso

### Iniciar la aplicación

```bash
streamlit run app.py
```

La app se abrirá automáticamente en `http://localhost:8501`

### Funcionalidades

#### 1. Cargar datos
Arrastra o selecciona un archivo CSV. Se mostrarán métricas automáticas (filas, columnas, nulos, variables numéricas) y una vista previa con tabs.

#### 2. Reportes automáticos
- **Información General**: Estructura del dataset, tipos de datos, nulos, duplicados y recomendaciones
- **Estadísticas Descriptivas**: Interpretación detallada de media, desviación estándar, percentiles, outliers

Ambos reportes se pueden **descargar como Word (.docx)**.

#### 3. Preguntas libres
Escribe cualquier pregunta en lenguaje natural:
- "¿Cuál es el promedio de tiempo de entrega por tipo de vehículo?"
- "¿Qué clima tiene más entregas?"
- "¿Existe correlación entre experiencia y tiempo de entrega?"

#### 4. Gráficos con IA
Describe el gráfico que necesitas:
- "Gráfico de barras del tiempo promedio de entrega por clima"
- "Distribución del tiempo de entrega"
- "Scatterplot de experiencia vs tiempo de entrega"

---

## 📂 Estructura del Proyecto

```
Automatizando_analisis_datos_agentes/
│
├── app.py                          # Aplicación principal (Streamlit + Agente)
├── herramientas.py                 # Definición de herramientas del agente
├── requirements.txt                # Dependencias del proyecto
├── .env                            # Variables de entorno (NO se sube a Git)
├── .gitignore                      # Archivos ignorados por Git
├── README.md                       # Este archivo
│
├── Documentos/
│   └── datos_entregas.csv          # Dataset de ejemplo (entregas de pedidos)
│
├── agentes_con_langchain.ipynb     # Notebook exploratorio del desarrollo
│
└── venv/                           # Entorno virtual (NO se sube a Git)
```

---

## 📊 Dataset de Ejemplo

El proyecto incluye un CSV de entregas con las siguientes variables:

| Columna | Tipo | Descripción |
|---------|------|-------------|
| ID_pedido | string | Identificador único del pedido |
| años_experiencia_colaborador | int | Años de experiencia del repartidor |
| clasificacion_colaborador | float | Rating del repartidor (1-5) |
| latitud_tienda / longitud_tienda | float | Coordenadas de la tienda |
| latitud_entrega / longitud_entrega | float | Coordenadas del destino |
| fecha_pedido | date | Fecha del pedido |
| hora_pedido / hora_retirada | time | Hora de orden y de retiro |
| clima | string | Soleado, Lluvioso, Nublado, Tormenta |
| trafico | string | Bajo, Medio, Alto, Congestion |
| vehiculo | string | Motocicleta, Scooter, etc. |
| area | string | Urbano, Metropolitano, etc. |
| categoria_producto | string | Ropa, Electrónicos, Deportes, etc. |
| tiempo_entrega | int | Tiempo de entrega en minutos |

---

## 🔧 Tecnologías

| Tecnología | Versión | Rol |
|-----------|---------|-----|
| **Python** | 3.12+ | Lenguaje base |
| **LangChain** | 0.3.22 | Framework de agentes y cadenas |
| **Groq** | Cloud API | Proveedor de inferencia LLM |
| **LLaMA 3.1** | 8B Instant | Modelo de lenguaje |
| **Streamlit** | 1.44.1 | Framework web/frontend |
| **Pandas** | 2.2.3 | Manipulación de datos |
| **Matplotlib** | 3.10.1 | Generación de gráficos |
| **Seaborn** | 0.13.2 | Gráficos estadísticos |
| **python-docx** | 1.2.0 | Generación de archivos Word |
| **python-dotenv** | 1.0.1 | Gestión de variables de entorno |

---

## ⚠️ Limitaciones conocidas

- **Rate Limit (Tier Gratuito de Groq)**: 12,000 tokens/minuto. La app incluye reintentos automáticos, pero si haces muchas consultas seguidas puede haber esperas de 5-15 segundos.
- **Modelo 8B**: Se usa LLaMA 3.1 8B por eficiencia con el rate limit. Para mejor calidad, se puede cambiar a `llama-3.3-70b-versatile` en `app.py` y `herramientas.py` (requiere tier de pago o esperar entre consultas).
- **Gráficos**: El agente genera código dinámicamente; en ocasiones puede fallar si la solicitud es muy ambigua.

---

## 🔑 Notas de Seguridad

- El archivo `.env` está en `.gitignore` y **no se sube al repositorio**
- Si accidentalmente expusiste tus keys, regeneralas desde los dashboards correspondientes
- La app funciona 100% en local; los datos no se envían a ningún servidor externo (excepto las consultas al LLM vía Groq API)

---

## 📄 Licencia

Este proyecto es de uso educativo y personal.

---

<p align="center">
  <em>Desarrollado con LangChain + Groq + Streamlit</em>
</p>
