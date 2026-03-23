'''
Pablo Galván García

''''
import os
import requests
from bs4 import BeautifulSoup
from googleapiclient.discovery import build
from transformers import pipeline
import uuid

# Se agrega 'bart-large-cnn' para la tarea de resumen
# Este modelo es ideal para resumir textos de manera efectiva
class AgenteIA:
    def __init__(self, api_key, cse_id):
        self.api_key = api_key
        self.cse_id = cse_id
        self.search_service = build("customsearch", "v1", developerKey=api_key)
        
        # Pipeline para la generación de texto (GPT-2)
        self.generador = pipeline('text-generation', model='gpt2')
        
        # Pipeline para el resumen de texto (BART)
        self.resumidor = pipeline('summarization', model='facebook/bart-large-cnn')
        
    def buscar_en_internet(self, consulta, max_resultados=5):
        """
        Realiza una búsqueda en internet y devuelve los resultados.
        """
        try:
            res = self.search_service.cse().list(
                q=consulta,
                cx=self.cse_id,
                num=max_resultados
            ).execute()
            
            resultados = []
            if 'items' in res:
                for item in res['items']:
                    resultados.append({
                        'titulo': item.get('title', ''),
                        'resumen': item.get('snippet', ''),
                        'url': item.get('link', '')
                    })
            return resultados
        except Exception as e:
            print(f"Error en la búsqueda para '{consulta}': {e}")
            return []

    def extraer_texto_de_url(self, url):
        """
        Extrae el texto principal de una página web a partir de su URL.
        """
        try:
            headers = {'User-Agent': 'Mozilla/5.0'}
            response = requests.get(url, headers=headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                # Elimina scripts, estilos y otros elementos no deseados
                for script_or_style in soup(['script', 'style', 'header', 'footer', 'nav', 'aside']):
                    script_or_style.decompose()
                
                # Obtiene el texto principal del cuerpo del documento
                text = soup.get_text(separator=' ', strip=True)
                # Limita el texto para que no sea demasiado largo para el modelo
                return text[:4000] 
            return None
        except requests.exceptions.RequestException as e:
            print(f"Error al acceder a la URL {url}: {e}")
            return None
        except Exception as e:
            print(f"Error al parsear el contenido de la URL {url}: {e}")
            return None

    def resumir_texto(self, texto):
        """
        Genera un resumen de un texto largo.
        """
        # Se asegura de que el texto no exceda el límite del modelo (1024 tokens)
        max_length = min(len(texto.split()), 150)
        min_length = min(max_length, 30)

        try:
            resumen = self.resumidor(texto, max_length=max_length, min_length=min_length, do_sample=False)
            return resumen[0]['summary_text']
        except Exception as e:
            print(f"Error resumiendo el texto: {e}")
            return ""

    def procesar_tarea(self, consulta):
        """
        Busca información, extrae y resume el contenido de los resultados.
        """
        print(f"\nBuscando: {consulta}")
        resultados_busqueda = self.buscar_en_internet(consulta)
        
        if not resultados_busqueda:
            return f"No se encontraron resultados para '{consulta}'."
        
        # Procesa cada resultado de búsqueda
        resultados_procesados = []
        for res in resultados_busqueda:
            print(f"-> Analizando {res['url']}...")
            texto_articulo = self.extraer_texto_de_url(res['url'])
            if texto_articulo:
                resumen_articulo = self.resumir_texto(texto_articulo)
                resultados_procesados.append({
                    'titulo': res['titulo'],
                    'resumen': resumen_articulo if resumen_articulo else res['resumen'], # Usa el resumen generado o el snippet de la búsqueda
                    'url': res['url']
                })

        # Construye un prompt para el generador de texto basado en los resúmenes
        prompt = f"Basado en la siguiente información sobre '{consulta}':\n"
        for res in resultados_procesados:
            prompt += f"- {res['titulo']}: {res['resumen']} [Enlace: {res['url']}]\n"
        prompt += "\nEscribe un artículo corto y informativo en español:"
        
        print("Generando contenido final...")
        contenido_generado = self.generar_contenido(prompt, max_longitud=500)
        return contenido_generado

    def generar_contenido(self, prompt, max_longitud=200):
        """
        Genera contenido basado en un prompt usando un modelo de lenguaje.
        """
        try:
            resultado = self.generador(
                prompt,
                max_length=max_longitud,
                num_return_sequences=1,
                truncation=True,
                pad_token_id=self.generador.tokenizer.eos_token_id
            )
            return resultado[0]['generated_text']
        except Exception as e:
            print(f"Error generando contenido: {e}")
            return ""
    
    def procesar_array_consultas(self, consultas):
        """
        Procesa un array de consultas y genera contenido para cada una.
        """
        resultados_por_consulta = {}
        for consulta in consultas:
            contenido = self.procesar_tarea(consulta)
            resultados_por_consulta[consulta] = contenido
        return resultados_por_consulta

# El resto del código para mostrar instrucciones y generar HTML permanece igual
def mostrar_instrucciones():
    print("\n=== Instrucciones para usar el Agente de IA ===")
    print("Este programa crea un agente que busca en internet y genera contenido basado en temas que tú elijas.")
    print("Necesitarás proporcionar:")
    print("1. Clave API de Google: Obténla en Google Cloud Console[](https://console.cloud.google.com). Es necesaria para las búsquedas.")
    print("   - Nota: Manténla segura y no la compartas. Si no tienes una, crea una nueva.")
    print("2. ID del motor de búsqueda (CSE ID): Crea un motor en https://cse.google.com/cse y copia el ID.")
    print("3. Consultas (temas): Introduce una lista de temas separados por comas (ejemplo: 'Beneficios de la IA, Energía renovable').")
    print("   - Puedes introducir uno o varios temas. El agente procesará cada uno por separado.")
    print("   - Ejemplo: 'Beneficios de la inteligencia artificial, Ventajas de la energía renovable'")
    print("Los resultados se generarán en un archivo 'output.html' en el mismo directorio que este script.")
    print("==============================================\n")

def generar_html(resultados, script_dir):
    html_content = f"""
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Contenido Generado por el Agente de IA</title>
    <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-100 font-sans">
    <div class="container mx-auto p-6">
        <h1 class="text-3xl font-bold text-center mb-8">Contenido Generado por el Agente de IA</h1>
        {''.join(
            f'''
            <div class="bg-white p-6 rounded-lg shadow-md mb-6">
                <h2 class="text-2xl font-semibold mb-4">{consulta}</h2>
                <p class="text-gray-700">{contenido.replace('\n', '<br>')}</p>
            </div>
            '''
            for consulta, contenido in resultados.items()
        )}
    </div>
</body>
</html>
"""
    html_path = os.path.join(script_dir, "output.html")
    try:
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"Archivo HTML generado: {os.path.abspath(html_path)}")
    except Exception as e:
        print(f"Error al generar el archivo HTML: {e}")
    return html_path

if __name__ == "__main__":
    script_dir = os.path.dirname(os.path.abspath(__file__))
    mostrar_instrucciones()
    
    GOOGLE_API_KEY = input("Introduce tu clave API de Google: ").strip()
    if not GOOGLE_API_KEY:
        print("Error: Debes introducir una clave API válida.")
        exit(1)
    
    CSE_ID = input("Introduce el ID del motor de búsqueda (CSE ID): ").strip()
    if not CSE_ID:
        print("Error: Debes introducir un ID de motor de búsqueda válido.")
        exit(1)
    
    consultas_str = input("Introduce los temas (separados por comas): ").strip()
    if not consultas_str:
        print("Error: Debes introducir al menos un tema.")
        exit(1)
    
    consultas = [consulta.strip() for consulta in consultas_str.split(',')]
    
    try:
        agente = AgenteIA(api_key=GOOGLE_API_KEY, cse_id=CSE_ID)
    except Exception as e:
        print(f"Error al inicializar el agente: {e}")
        exit(1)
    
    resultados = agente.procesar_array_consultas(consultas)
    
    for consulta, contenido in resultados.items():
        print(f"\n=== Contenido generado para: {consulta} ===\n")
        print(contenido)
    
    generar_html(resultados, script_dir)