"""
Agente inteligente que escribe un borrador según las estadisticas proporcionadas.
Autor: José Luis Álvarez Mánica
Fecha: 29/10/2025
"""

# Importación de bibliotecas necesarias
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Importación de variables de entorno
load_dotenv()

class Writer_Agent():
    # Un agente especializado en redacción que convierte datos de investigación 
    # en borradores de artículos estructurados
    
    def __init__(self, api_key=None):
        # Importaciones locales
        import json as _json
        
        # Validar y configurar la API key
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
            temperature=0.4  # temperatura media para creatividad en la redacción
        )
        
        # Variables de estado
        self.datos_investigacion = None
        self.borrador = None
        self._json = _json
    
    def recibir_investigacion(self, datos):
        """Recibe y valida los datos de investigación en formato texto"""
        try:
            # Si los datos son un string, los usamos directamente
            if isinstance(datos, str):
                datos = datos.strip()
            else:
                # Si no es string, intentar convertir a string
                datos = str(datos).strip()
            
            # Verificar que tenga la estructura requerida
            if "# TEMA" not in datos or "# HALLAZGOS CLAVE" not in datos or "# TENDENCIAS IDENTIFICADAS" not in datos:
                raise ValueError("Los datos de investigación no tienen el formato requerido")
            
            self.datos_investigacion = datos
            return True
            
        except Exception as e:
            raise RuntimeError(f"Error al procesar datos de investigación: {str(e)}")
    
    def redactar_borrador(self) -> dict:
        """Genera un borrador de artículo a partir de los datos de investigación"""
        # Validamos que tengamos datos para trabajar
        if not self.datos_investigacion:
            raise RuntimeError("¡Hey! Primero debes proporcionarme datos de investigación")
            
        # El prompt que usará el agente para redactar
        prompt = f"""
        Eres un redactor experto en artículos de tecnología. Tu objetivo es transformar los datos de investigación en un borrador de artículo atractivo y bien estructurado.

        DATOS DE INVESTIGACIÓN:
        {self.datos_investigacion}

        REGLAS PARA LA REDACCIÓN:
        - Usa un tono profesional pero accesible
        - Estructura el contenido con introducción, desarrollo y conclusión
        - Incorpora las estadísticas y tendencias de forma natural
        - Cita las fuentes de manera apropiada
        - Longitud aproximada: 800-1200 palabras

        FORMATO REQUERIDO (usar exactamente estos marcadores):
        <ARTICULO>
        # [TITULO]
        Título atractivo y descriptivo

        ## [SUBTITULO]
        Subtítulo que destaque el valor principal

        ## [METADATA]
        PALABRAS CLAVE: palabra1, palabra2, palabra3
        TIEMPO DE LECTURA: X minutos
        NIVEL: Principiante/Intermedio/Avanzado

        ## [INTRODUCCION]
        Párrafo introductorio...

        ## [DESARROLLO]
        ### Sección 1
        Párrafo 1...
        Párrafo 2...

        ### Sección 2
        Párrafo 3...
        Párrafo 4...

        ## [CONCLUSION]
        Párrafo de conclusión...
        </ARTICULO>

        IMPORTANTE: 
        1. Mantén EXACTAMENTE los marcadores entre corchetes [TITULO], [SUBTITULO], etc.
        2. Responde SOLO con el contenido del artículo usando el formato indicado
        3. NO agregues explicaciones adicionales ni marcas de código
        """
        
        try:
            # Llamamos al modelo usando invoke
            respuesta = self.cliente_llm.invoke(prompt)
            respuesta_texto = respuesta.content.strip()
            
            if not respuesta_texto:
                raise RuntimeError("El modelo no generó ninguna respuesta")
                
            # Verificamos que el texto tenga el formato esperado
            if "<ARTICULO>" in respuesta_texto and "</ARTICULO>" in respuesta_texto:
                # Extraemos solo el contenido entre las etiquetas
                contenido = respuesta_texto.split("<ARTICULO>")[1].split("</ARTICULO>")[0].strip()
                
                self.borrador = contenido
                return self.borrador
            else:
                raise ValueError("La respuesta no tiene el formato <ARTICULO> requerido")
                    
        except Exception as e:
            raise RuntimeError(f"Error al generar el borrador: {str(e)}")
    
    def entregar_borrador(self):
        """Devuelve el borrador actual en formato texto para revisión"""
        if self.borrador is None:
            raise RuntimeError("¡Ups! Primero debes llamar a redactar_borrador()")
        
        return self.borrador


