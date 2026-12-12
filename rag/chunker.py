"""
Módulo de Chunking Semántico para DISAFY Bot.
Divide documentos markdown respetando encabezados jerárquicos (## y ###) y filas de tablas,
asegurando que ningún plan o servicio pierda su título, precio o contexto.
"""

import os
import re
from typing import Dict, List, Any


def cargar_documento(ruta_archivo: str) -> str:
    """Lee el archivo markdown desde disco en UTF-8."""
    if not os.path.exists(ruta_archivo):
        raise FileNotFoundError(f"No se encontró el archivo de conocimiento: {ruta_archivo}")
    with open(ruta_archivo, "r", encoding="utf-8") as f:
        return f.read()


def chunkear_markdown_semantico(contenido_md: str, fuente: str = "informacion_oficial_disafy.md") -> List[Dict[str, Any]]:
    """
    Divide el documento markdown en fragmentos semánticos coherentes.
    Preserva el encabezado en cada fragmento para no perder contexto semántico.
    """
    fragmentos: List[Dict[str, Any]] = []
    
    # Separar por encabezados principales ##
    secciones = re.split(r'\n(?=##\s+)', contenido_md)
    chunk_id = 0

    for seccion in secciones:
        seccion = seccion.strip()
        if not seccion:
            continue
        
        # Extraer el título de la sección
        primer_linea = seccion.split('\n')[0].strip()
        titulo_seccion = primer_linea.replace('#', '').strip()

        # Si es la sección de la tabla de precios (Sección 1), fragmentar por planes individuales
        if "Tabla Canónica" in titulo_seccion or "Servicios, Precios" in titulo_seccion:
            lineas = seccion.split('\n')
            cabecera_tabla = ""
            for linea in lineas:
                if linea.startswith("|") and ("Servicio" in linea or "---" in linea):
                    cabecera_tabla += linea + "\n"
                elif linea.startswith("|") and not ("Servicio" in linea or "---" in linea):
                    # Fila de un plan individual
                    partes = [p.strip() for p in linea.split("|")[1:-1]]
                    if len(partes) >= 5:
                        servicio, plan, precio, mant, plazo = partes[0], partes[1], partes[2], partes[3], partes[4]
                        incluye = partes[5] if len(partes) > 5 else ""
                        garantia = partes[6] if len(partes) > 6 else ""
                        
                        texto_chunk = (
                            f"SERVICIO: {servicio} | PLAN: {plan}\n"
                            f"PRECIO IMPLEMENTACIÓN: {precio}\n"
                            f"MANTENIMIENTO MENSUAL: {mant}\n"
                            f"PLAZO DE ENTREGA: {plazo}\n"
                            f"QUÉ INCLUYE: {incluye}\n"
                            f"GARANTÍA: {garantia}"
                        )
                        chunk_id += 1
                        fragmentos.append({
                            "id": chunk_id,
                            "titulo": f"{servicio} - {plan}",
                            "texto": texto_chunk,
                            "fuente": fuente
                        })
            
            # Agregar la tabla completa también como visión global
            chunk_id += 1
            fragmentos.append({
                "id": chunk_id,
                "titulo": "Tabla Completa de Tarifas y Plazos Oficiales DISAFY",
                "texto": seccion,
                "fuente": fuente
            })

        # Si es la sección del Test Canónico (Sección 7 con preguntas y respuestas), fragmentar pregunta por pregunta
        elif "10 Preguntas y Respuestas" in titulo_seccion:
            # Dividir por cada pregunta numerada (ej. "1. **¿...")
            preguntas = re.split(r'\n(?=\d+\.\s+\*\*)', seccion)
            for item in preguntas:
                item = item.strip()
                if item and not item.startswith("##"):
                    chunk_id += 1
                    # Extraer el texto de la pregunta como título
                    match_pregunta = re.search(r'\*\*(.*?)\*\*', item)
                    titulo_item = match_pregunta.group(1) if match_pregunta else "Pregunta Frecuente"
                    fragmentos.append({
                        "id": chunk_id,
                        "titulo": f"FAQ: {titulo_item}",
                        "texto": item,
                        "fuente": fuente
                    })

        # Para las demás secciones (políticas, mensualidades, condiciones, lo que no hace, horarios)
        else:
            chunk_id += 1
            fragmentos.append({
                "id": chunk_id,
                "titulo": titulo_seccion,
                "texto": seccion,
                "fuente": fuente
            })

    return fragmentos
