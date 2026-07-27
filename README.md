<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/LangChain-0.3-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white" />
  <img src="https://img.shields.io/badge/Streamlit-1.44-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" />
  <img src="https://img.shields.io/badge/Groq-LLaMA_3.1-F55036?style=for-the-badge&logo=groq&logoColor=white" />
</p>

<h1 align="center">◈ DataLens AI</h1>
<p align="center">
  <strong>Tu asistente inteligente para analizar datos sin escribir código</strong><br>
  <em>Sube un CSV, haz preguntas, genera reportes y gráficos — todo con lenguaje natural</em>
</p>

<p align="center">
  <a href="#-qué-es-este-proyecto">Qué es</a> •
  <a href="#-cómo-funciona-por-dentro">Cómo funciona</a> •
  <a href="#-instalación-paso-a-paso">Instalación</a> •
  <a href="#-cómo-usarlo">Cómo usarlo</a> •
  <a href="#-estructura-del-proyecto">Estructura</a> •
  <a href="#-tecnologías-usadas">Tecnologías</a>
</p>

---

## 🧠 Qué es este proyecto

**DataLens AI** nació de una idea simple: ¿y si cualquier persona pudiera analizar datos complejos solo hablándole a una app?

Es una aplicación web construida con **Streamlit** que usa un agente de inteligencia artificial para entender lo que le pedís en español y ejecutar las acciones necesarias sobre tus datos. No necesitás saber Python, ni pandas, ni estadística — el agente se encarga de todo.

**¿Qué podés hacer con esto?**

- Subir cualquier archivo CSV y obtener al instante un panorama de tus datos
- Pedirle reportes completos con un solo clic (y descargarlos como Word)
- Hacerle preguntas como si hablaras con un analista: "¿Cuál es el promedio de entrega por clima?"
- Pedirle gráficos describiendo lo que querés ver: "Haceme un gráfico de barras de tiempo por vehículo"

Todo esto corre en tu máquina local, y la única conexión externa es hacia la API de Groq para el modelo de lenguaje.

---

## 🏗 Cómo funciona por dentro

El corazón de la app es un **agente ReAct** (Reasoning + Acting). Es un patrón de IA donde el modelo no solo responde, sino que _piensa_, _actúa_ y _observa_ en un ciclo hasta resolver tu consulta.

### El flujo completo cuando hacés una pregunta:

```
Vos escribís: "¿Cuál es el promedio de entrega por tipo de vehículo?"
                            │
                            ▼
               ┌─────────────────────────┐
               │   AGENTE ORQUESTADOR    │
               │   (AgentExecutor)       │
               └────────────┬────────────┘
                            │
            El agente piensa: "Necesito calcular
            promedios agrupados. Voy a usar la
            herramienta de códigos Python."
                            │
                            ▼
               ┌─────────────────────────┐
               │  HERRAMIENTA PYTHON     │
               │  df.groupby('vehiculo') │
               │  ['tiempo_entrega']     │
               │  .mean()                │
               └────────────┬────────────┘
                            │
            El agente observa el resultado
            y formula la respuesta final
                            │
                            ▼
               ┌─────────────────────────┐
               │  RESPUESTA AL USUARIO   │
               │  "El promedio de        │
               │   entrega por moto es   │
               │   de 120 min..."        │
               └─────────────────────────┘
```

### Las 4 herramientas que tiene el agente:

| Herramienta | ¿Para qué sirve? | Ejemplo de uso |
|-------------|-------------------|----------------|
| **Información General** | Te da un panorama completo del dataset: columnas, tipos, nulos, duplicados | "Dame un reporte general de los datos" |
| **Resumen Estadístico** | Interpreta promedios, desviaciones, mínimos, máximos y detecta outliers | "Quiero estadísticas descriptivas" |
| **Generar Gráfico** | Crea código matplotlib/seaborn y renderiza la visualización | "Gráfico de barras de entrega por clima" |
| **Códigos Python** | Ejecuta cálculos puntuales directamente sobre el DataFrame | "¿Cuántos pedidos hay por categoría?" |

El agente decide **automáticamente** cuál herramienta usar según lo que le pedís. Vos solo escribís en español normal.

### Diagrama de arquitectura completo:

```
┌──────────────────────────────────────────────────────────────┐
│                    FRONTEND (Streamlit)                        │
│  ┌─────────┐  ┌──────────────┐  ┌────────────┐  ┌────────┐ │
│  │ Upload  │  │   Métricas   │  │  Reportes  │  │Gráficos│ │
│  │  CSV    │  │  automáticas │  │   (.docx)  │  │  (plt) │ │
│  └─────────┘  └──────────────┘  └────────────┘  └────────┘ │
└──────────────────────────┬───────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                 AGENTE ReAct (LangChain)                       │
│                                                               │
│   Prompt (español) → LLM (Groq) → Decisión → Herramienta    │
│        ↑                                         │            │
│        └─────────── Observación ←────────────────┘            │
└──────────────────────────┬───────────────────────────────────┘
                           │
                           ▼
┌──────────────────────────────────────────────────────────────┐
│                    CAPA DE DATOS                               │
│              pandas DataFrame en memoria                       │
│         (tu CSV cargado, listo para consultar)                │
└──────────────────────────────────────────────────────────────┘
```

---

## 📦 Instalación paso a paso

No te preocupes si no tenés mucha experiencia con esto — te guío parte por parte.

### Lo que necesitás antes de empezar

- **Python 3.12 o superior** instalado ([descargalo acá](https://www.python.org/downloads/))
- **Git** instalado ([descargalo acá](https://git-scm.com/downloads))
- Una **cuenta gratuita en Groq** para obtener tu API key ([registrate acá](https://console.groq.com/))

### 1. Clonar el repositorio

Abrí una terminal y ejecutá:

```bash
git clone https://github.com/Harol-Medina/Automatizando_analisis_datos_agentes.git
cd Automatizando_analisis_datos_agentes
```

### 2. Crear el entorno virtual

Esto crea una "caja" aislada para las dependencias del proyecto, así no afecta nada más en tu sistema:

```bash
python -m venv venv
```

### 3. Activar el entorno virtual

Dependiendo de tu sistema operativo:

```bash
# Windows (PowerShell):
.\venv\Scripts\Activate.ps1

# Windows (CMD):
.\venv\Scripts\activate.bat

# Linux / Mac:
source venv/bin/activate
```

Vas a ver que aparece `(venv)` al inicio de tu terminal. Eso significa que está activo.

### 4. Instalar las dependencias

```bash
pip install -r requirements.txt
```

Esto instala todas las librerías necesarias (LangChain, Streamlit, pandas, etc.). Puede tardar un par de minutos.

### 5. Configurar las API keys

Este es el paso más importante. Copiá el archivo de ejemplo:

```bash
# Windows:
copy .env.example .env

# Linux/Mac:
cp .env.example .env
```

Ahora abrí el archivo `.env` con cualquier editor y reemplazá los valores con tus claves reales:

```env
# [REQUERIDA] Sin esta la app no funciona
GROQ_API_KEY=tu_clave_real_de_groq

# [OPCIONALES] Para funcionalidades extra
GEMINI_API_KEY=tu_clave_de_gemini
PINECONE_API_KEY=tu_clave_de_pinecone
LANGSMITH_API_KEY=tu_clave_de_langsmith
```

**¿De dónde saco cada clave?**

| Servicio | Dónde obtenerla | ¿Es obligatoria? |
|----------|----------------|-------------------|
| **Groq** | [console.groq.com/keys](https://console.groq.com/keys) | Si, es la principal |
| **Gemini** | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) | No, es para experimentar |
| **Pinecone** | [app.pinecone.io](https://app.pinecone.io/) | No, para uso futuro |
| **LangSmith** | [smith.langchain.com/settings](https://smith.langchain.com/settings) | No, para monitoreo |

> **Importante**: Nunca subas tu archivo `.env` a GitHub. Ya está incluido en el `.gitignore` para que no se suba por accidente.

### 6. Listo — ejecutar la app

```bash
streamlit run app.py
```

Se va a abrir automáticamente en tu navegador en `http://localhost:8501`. Si no se abre solo, copiá esa URL y pegala manualmente.

---

## 🎯 Cómo usarlo

### Paso 1: Subir tus datos

Al abrir la app, vas a ver un área para arrastrar o seleccionar un archivo CSV. Podés usar el que viene incluido en `Documentos/datos_entregas.csv` para probar, o subir cualquier CSV tuyo.

Al cargarlo, vas a ver automáticamente:
- Cantidad de filas y columnas
- Cuántos valores nulos hay
- Cuántas variables numéricas tiene
- Una vista previa de las primeras filas
- Una pestaña con los tipos de datos y porcentaje de completitud

### Paso 2: Generar reportes

Tenés dos botones de reportes automáticos:

- **Información General** — Te dice todo sobre la estructura: qué columnas hay, de qué tipo son, dónde hay nulos, si hay duplicados, y te da recomendaciones de qué análisis podés hacer.

- **Estadísticas Descriptivas** — Interpreta los promedios, desviaciones estándar, mínimos, máximos y percentiles. Identifica posibles outliers y te sugiere próximos pasos.

Ambos reportes se pueden **descargar como archivo Word (.docx)** para que los uses en presentaciones o informes.

### Paso 3: Hacer preguntas

Escribí cualquier pregunta en español sobre tus datos. Ejemplos:

- "¿Cuál es el promedio de tiempo de entrega?"
- "¿Qué tipo de vehículo es más rápido?"
- "¿Cuántos pedidos hay por categoría de producto?"
- "¿Existe correlación entre experiencia y tiempo de entrega?"

El agente va a pensar, elegir la herramienta correcta, ejecutar el cálculo y darte la respuesta.

### Paso 4: Crear gráficos

Describí en español el gráfico que querés:

- "Gráfico de barras del promedio de entrega por clima"
- "Distribución del tiempo de entrega"
- "Scatterplot entre experiencia del colaborador y tiempo de entrega"
- "Gráfico de líneas de pedidos por fecha"

El agente genera el código de visualización y lo renderiza directamente en la app.

---

## 📂 Estructura del proyecto

```
Automatizando_analisis_datos_agentes/
│
├── app.py                      # App principal — toda la interfaz y el agente
├── herramientas.py             # Las 4 herramientas que usa el agente
├── requirements.txt            # Lista de dependencias con versiones fijas
│
├── .env                        # Tus claves secretas (NO se sube a Git)
├── .env.example                # Plantilla para que otros sepan qué claves necesitan
├── .gitignore                  # Evita subir .env, venv, __pycache__, etc.
│
├── Documentos/
│   └── datos_entregas.csv      # Dataset de ejemplo para probar la app
│
├── agentes_con_langchain.ipynb # Notebook con el desarrollo exploratorio
│
├── README.md                   # Este archivo que estás leyendo
└── venv/                       # Entorno virtual (NO se sube a Git)
```

**¿Qué hace cada archivo?**

- `app.py` — Es el cerebro de la aplicación. Tiene la interfaz de Streamlit, la configuración del agente, el manejo de reintentos por rate limit, y la función para generar archivos Word.

- `herramientas.py` — Define las herramientas que el agente puede usar. Cada herramienta tiene un prompt interno que le dice al LLM cómo generar la respuesta a partir de los datos.

- `.env.example` — Es la plantilla segura de las variables de entorno. Cuando alguien clona el repo, copia este archivo como `.env` y pone sus propias claves.

---

## 📊 Sobre el dataset de ejemplo

El proyecto incluye un CSV real de entregas de pedidos. Tiene 16 columnas con datos como:

| Variable | Qué representa |
|----------|----------------|
| `ID_pedido` | Código único de cada pedido |
| `años_experiencia_colaborador` | Cuántos años lleva el repartidor |
| `clasificacion_colaborador` | Su rating (de 1 a 5 estrellas) |
| `latitud/longitud_tienda` | Dónde está la tienda |
| `latitud/longitud_entrega` | Dónde hay que entregar |
| `fecha_pedido` | Cuándo se hizo el pedido |
| `hora_pedido` / `hora_retirada` | Hora de orden y de despacho |
| `clima` | Soleado, Lluvioso, Nublado o Tormenta |
| `trafico` | Bajo, Medio, Alto o Congestion |
| `vehiculo` | Motocicleta, Scooter, etc. |
| `area` | Urbano o Metropolitano |
| `categoria_producto` | Ropa, Electrónicos, Deportes, Cosméticos, Juguetes... |
| `tiempo_entrega` | Cuántos minutos tardó la entrega |

Es un dataset para analizar qué factores afectan el tiempo de entrega de pedidos.

---

## 🔧 Tecnologías usadas

| Tecnología | Para qué la uso |
|-----------|-----------------|
| **Python 3.12** | El lenguaje base de todo |
| **LangChain 0.3** | Framework para crear el agente con herramientas |
| **Groq Cloud** | Servidor de inferencia — ejecuta el modelo LLaMA en la nube (es gratis) |
| **LLaMA 3.1 8B** | El modelo de lenguaje que "piensa" y decide |
| **Streamlit 1.44** | La interfaz web — todo lo visual |
| **Pandas 2.2** | Manipulación y análisis de los datos del CSV |
| **Matplotlib + Seaborn** | Generación de gráficos estadísticos |
| **python-docx** | Para crear los archivos Word descargables |
| **python-dotenv** | Lee las claves del archivo .env |

---

## ⚠️ Cosas a tener en cuenta

**Sobre la velocidad:**
- El tier gratuito de Groq tiene un límite de 12,000 tokens por minuto. Si hacés muchas preguntas seguidas, puede tardar unos segundos extra porque la app reintenta automáticamente.
- El agente hace 2-3 llamadas al LLM por cada pregunta (pensar + actuar + responder), así que es normal que no sea instantáneo.

**Sobre el modelo:**
- Se usa LLaMA 3.1 8B porque es rápido y consume pocos tokens. Si querés mejor calidad de respuestas, podés cambiar a `llama-3.3-70b-versatile` en `app.py` y `herramientas.py`, pero vas a necesitar el tier de pago de Groq o esperar más entre consultas.

**Sobre los gráficos:**
- El agente genera código Python dinámicamente para cada gráfico. Si tu pedido es muy ambiguo ("haceme algo lindo"), puede fallar. Sé específico: "gráfico de barras del promedio de X agrupado por Y".

---

## 🔒 Seguridad

- El `.env` está protegido por `.gitignore` — no se sube nunca
- Los datos que subís se procesan 100% en tu máquina local
- Lo único que viaja a internet son las consultas de texto al API de Groq (no tus datos crudos)
- Si por error exponés tus claves, regeneralas inmediatamente desde el dashboard correspondiente

---

## 🤝 Créditos

Proyecto basado en el entrenamiento de **LangChain: Automatizando el análisis de datos** de Alura Latam, extendido con mejoras de diseño, descarga en Word, manejo de errores y una interfaz profesional.

---

<p align="center">
  <strong>◈ DataLens AI</strong><br>
  <em>Hecho con LangChain + Groq + Streamlit</em>
</p>
