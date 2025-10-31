"""
Agente inteligente que revisa y finaliza borradores de artículos.
Autor: José Luis Álvarez Mánica
Fecha: 29/10/2025
"""

import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Cargar variables de entorno
load_dotenv()

class Editor_Agent:
    """Un agente editor que revisa, corrige y finaliza borradores de artículos"""
    
    def __init__(self, api_key=None):
        # Configuración básica
        import json as _json
        
        # Validar API key
        self._api_key = api_key or os.getenv('GEMINI_API_KEY')
        if not self._api_key:
            raise RuntimeError(
                "No se encontró clave API. Proporciona api_key al constructor o "
                "establece la variable de entorno GEMINI_API_KEY"
            )
        
        # Cliente LLM con temperatura baja para edición precisa
        self.cliente_llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=self._api_key,
            temperature=0.2  # temperatura muy baja: consistencia y precisión
        )
        
        # Estado interno
        self.borrador = None
        self.articulo_final = None
        self._json = _json

    def recibir_borrador(self, borrador):
        """Recibe el borrador en formato texto"""
        if isinstance(borrador, str):
            self.borrador = borrador.strip()
        else:
            self.borrador = str(borrador).strip()
        return True

    def revisar_y_corregir(self) -> str:
        """Revisa el borrador y genera la versión final del artículo"""
        if not self.borrador:
            raise RuntimeError("¡Hey! Primero debes proporcionarme un borrador para revisar")
        
        # El prompt que usará el agente para editar
        prompt = f"""
        Eres un editor experto en artículos de tecnología. Tu objetivo es revisar, corregir y finalizar un borrador de artículo,
        asegurando máxima calidad, coherencia y legibilidad.

        Borrador a editar:
        {self.borrador}

        Instrucciones de edición:
        1. Revisa y corrige:
           - Ortografía y gramática
           - Coherencia y fluidez entre párrafos
           - Estilo y tono consistente
           - Uso apropiado de transiciones
           - Citación correcta de fuentes

        2. Verifica:
           - Que las estadísticas estén bien integradas
           - Que las conclusiones sean sólidas
           - Que el nivel técnico sea apropiado para la audiencia

        3. Mejora:
           - Títulos y subtítulos para máximo impacto
           - Estructura para mejor flujo de lectura
           - Transiciones entre secciones

        No manténgas los marcadores [TITULO], [SUBTITULO], etc del documento original.
        Esta es la version final del articulo y debe de ser escrita en parrafos, con titulos y subtitulos.
        No pongas comentarios personales solo da el articulo.
        """
        
        try:
            # Llamar al modelo usando invoke
            respuesta = self.cliente_llm.invoke(prompt)
            articulo_texto = respuesta.content.strip()
            
            if not articulo_texto:
                raise RuntimeError("El modelo no generó ninguna respuesta")
            
            self.articulo_final = articulo_texto
            return self.articulo_final
                
        except Exception as e:
            raise RuntimeError(f"Error durante la revisión: {str(e)}")

    def entregar_articulo(self) -> str:
        """Entrega el artículo final revisado"""
        if self.articulo_final is None:
            raise RuntimeError("¡Ups! Primero debes llamar a revisar_y_corregir()")
        
        return self.articulo_final

