"""
Sistema que coordina tres agentes (investigador, redactor y editor) 
para generar artículos sobre tecnología.
Autor: José Luis Álvarez Mánica
Fecha: 29/10/2025
"""

from dotenv import load_dotenv
from research_agent import Research_Agent
from writer_agent import Writer_Agent
from editor_agent import Editor_Agent

# Cargar API key desde .env si existe
load_dotenv()

def generar_articulo(tema):
    """Genera un artículo completo sobre el tema dado"""
    try:
        # 1. Investigar
        print("\nInvestigando datos...")
        investigador = Research_Agent()
        datos_json = investigador.realizar_prompt(tema)
        print("\nResultados de la investigación:")
        print(datos_json)
        
        # 2. Escribir borrador
        print("\nRedactando borrador...")
        redactor = Writer_Agent()
        redactor.recibir_investigacion(datos_json)
        borrador = redactor.redactar_borrador()
        print("\nBorrador inicial:")
        print(borrador)
        
        # 3. Revisar y finalizar
        print("\nRevisando y finalizando...")
        editor = Editor_Agent()
        editor.recibir_borrador(borrador)
        articulo_final = editor.revisar_y_corregir()
        print("\nCambios del editor aplicados.")
        return articulo_final
        
    except Exception as e:
        print(f"\nError: {e}")
        return None

if __name__ == "__main__":
    while True:
        tema = input("\nTema a investigar (o 'salir' para terminar): ")
        if tema.lower() == 'salir':
            break
            
        if not tema:
            print("Por favor ingresa un tema.")
            continue
            
        articulo = generar_articulo(tema)
        
        if articulo:
            print("\nARTÍCULO GENERADO:\n")
            print(articulo)
            
            if input("\nGuardar artículo? (s/n): ").lower().startswith('s'):
                nombre = f"articulo_{tema[:30].replace(' ', '_')}.txt"
                with open(nombre, 'w', encoding='utf-8') as f:
                    f.write(articulo)
                print(f"Guardado como: {nombre}")