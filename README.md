# Agente de IA: Búsqueda, Resumen y Generación de HTML

Agente automatizado en Python que busca información en internet mediante **Google Custom Search API**, extrae el contenido principal de las páginas encontradas, resume cada artículo con **BART (`facebook/bart-large-cnn`)**, genera un texto final con **GPT-2** y exporta el resultado en un informe HTML estilizado con **Tailwind CSS**.

## Características principales

- Búsqueda web automatizada: consulta múltiples temas separados por comas usando Google Custom Search API (`customsearch v1`).
- Extracción de contenido: descarga las páginas y limpia etiquetas no deseadas (`script`, `style`, `header`, `footer`, `nav`, `aside`) con `BeautifulSoup` para extraer el texto principal (limitado a 4.000 caracteres por URL).
- Resumen automático: resume cada artículo extraído usando el pipeline de `summarization` con `facebook/bart-large-cnn` (y utiliza el *snippet* de búsqueda como respaldo si el resumen falla).
- Generación de artículo final: construye un prompt con los resúmenes y enlaces obtenidos y genera contenido con el modelo `gpt2` de Hugging Face.
- Exportación a HTML: genera un archivo `output.html` en el mismo directorio del script con diseño responsivo usando Tailwind CSS (vía CDN).

## Requisitos previos

- Python 3.8+ (recomendado un entorno virtual `venv` o `conda`).
- Clave API de Google con la *Custom Search API* habilitada desde [Google Cloud Console](https://console.cloud.google.com).
- ID del motor de búsqueda (CSE ID) creado en [Google Programmable Search Engine](https://cse.google.com/cse).
- Conexión a internet (la primera ejecución descargará automáticamente los modelos `gpt2` y `facebook/bart-large-cnn` desde Hugging Face).

## Instalación

1. Clona el repositorio o descarga el script:
   ```bash
   git clone <URL_DE_TU_REPOSITORIO>
   cd <NOMBRE_DE_LA_CARPETA>

   Crea y activa un entorno virtual:
python -m venv .venv
# En Linux/macOS:
source .venv/bin/activate
# En Windows (PowerShell):
.venv\Scripts\Activate.ps1
Instala las dependencias fijadas en requirements.txt:
pip install -r requirements.txt
Contenido de requirements.txt:
beautifulsoup4==4.12.2
google-api-python-client==2.100.0
lxml==4.9.3
requests==2.31.0
torch==2.1.0
transformers==4.34.0
uuid==1.30
