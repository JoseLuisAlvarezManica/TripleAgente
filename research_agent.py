"""
Agente inteligente que investiga datos sobre el tema de tecnologia proporcionado.
Autor: José Luis Álvarez Mánica
Fecha: 29/10/2025
"""

# Importación de bibliotecas para un asistente de IA con Google Gemini usando LangChain
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Importación de variables de entorno (útil si el usuario quiere usar .env)
load_dotenv()

class Research_Agent():
    # Un agente simple que usa Gemini para investigar temas y devolver datos estructurados
    # Para usarlo necesitas una clave API de Google (Gemini). Puedes:
    #   - Pasarla directamente: Research_Agent(api_key='tu-clave')
    #   - O ponerla en variable de entorno: export GEMINI_API_KEY=tu-clave

  def __init__(self, api_key=None):
    """Inicializa el agente con una clave API opcional.
    
    Si no se proporciona api_key, intenta usar GEMINI_API_KEY del entorno.
    Lanza RuntimeError si no encuentra una clave API válida.
    """
    # Importaciones locales para mantener limpias las globales
    import json as _json
    from datetime import datetime, timezone

    # Obtener clave API (prioridad: parámetro -> entorno)
    self._api_key = api_key or os.getenv('GEMINI_API_KEY')
    if not self._api_key:
      raise RuntimeError(
        "No se encontró clave API. Proporciona api_key al constructor o "
        "establece la variable de entorno GEMINI_API_KEY"
      )

    # Crear cliente LLM con la clave
    self.cliente_llm = ChatGoogleGenerativeAI(
      model="gemini-2.5-flash",
      google_api_key=self._api_key,
      temperature=0.2  # baja temperatura: respuestas consistentes
    )
    # Lugar donde se guarda el resultado (dict)
    self.resultado = None
    # Utilidades internas
    self._json = _json
    self._datetime = datetime
    self._timezone = timezone

  def realizar_prompt(self, contexto):
    # Validamos que nos den un tema válido para investigar
    if not isinstance(contexto, str) or not contexto.strip():
      raise ValueError("Oye, necesito un tema válido para investigar (texto no vacío)")

    # Fecha de generación en ISO-8601 (UTC)
    fecha_iso = self._datetime.now(self._timezone.utc).isoformat()

    # El prompt que usará el agente para investigar
    prompt = f"""
    Eres un asistente de investigación para un blog de tecnología. Tu objetivo es encontrar datos concretos, estadísticas y tendencias sobre: {contexto}.

    Reglas:
    - Cita siempre fuentes con URL, editor/autor y fecha.
    - No inventes. Si no hay dato verificable, omítelo.
    - Usa unidades claras (%, USD, ms, GB, CAGR, etc.).
    - Usa EXACTAMENTE el siguiente formato:

    <INVESTIGACION>
    # TEMA
    {contexto}

    # FECHA DE GENERACIÓN
    {fecha_iso}

    # HALLAZGOS CLAVE
    1. [HALLAZGO]
    Resumen: hallazgo breve y concreto
    Métrica: nombre_metrica = valor unidad (año)
    Fuente: título | https://... | YYYY-MM-DD

    2. [HALLAZGO]
    ...

    # TENDENCIAS IDENTIFICADAS
    1. [TENDENCIA]
    Nombre: nombre de la tendencia
    Señal: dato o indicador puntual que la sustenta
    Fuente: https://... | YYYY-MM-DD

    2. [TENDENCIA]
    ...
    </INVESTIGACION>

    Instrucciones:
    - Entrega 5–7 hallazgos clave, cada uno con al menos una métrica.
    - Usa al menos 4 fuentes de 2 o más dominios distintos.
    - Responde SOLO con el texto usando EXACTAMENTE el formato indicado.
    - NO agregues explicaciones adicionales ni marcas de código.
    """

    respuesta_texto = None
    # Intentar llamar al LLM de forma segura si está disponible
    if self.cliente_llm is not None:
      try:
        # Usar invoke directamente con el prompt
        respuesta = self.cliente_llm.invoke(prompt)
        respuesta_texto = respuesta.content.strip()
      except Exception as e:
        print(f"Error al obtener respuesta del modelo: {e}")

    # Si obtuvimos texto del LLM y tiene el formato esperado
    if respuesta_texto and "<INVESTIGACION>" in respuesta_texto and "</INVESTIGACION>" in respuesta_texto:
      # Extraer solo el contenido entre las etiquetas
      self.resultado = respuesta_texto.split("<INVESTIGACION>")[1].split("</INVESTIGACION>")[0].strip()
      return self.resultado
    else:
      # Si no hay respuesta válida o no tiene el formato correcto, lanzar error
      raise RuntimeError("Error: No se pudo obtener una respuesta válida del modelo o el formato no es correcto")

  def entregar_json(self) -> str:
    # No podemos entregar resultados si no se ha hecho la investigación
    if self.resultado is None:
      raise RuntimeError("¡Hey! Primero debes llamar a realizar_prompt() para investigar algo")
    
    # Devolvemos el texto directamente
    return self.resultado
