#!/usr/bin/env python3
"""
MOTOR DE CLASIFICACIÓN DE PDFs - MÓDULO REUTILIZABLE CON OLLAMA
================================================================
Módulo reutilizable que encapsula todos los algoritmos y técnicas de clasificación
de PDFs usando OLLAMA local, diseñado para ser importado por otros programas.

Este módulo proporciona:
- Extracción inteligente de texto de PDFs
- Clasificación jerárquica por IA usando OLLAMA local
- Sin necesidad de API keys ni restricciones
- Procesamiento en lotes sin límites
- Manejo robusto de errores
- Configuración flexible

Uso básico:
    from pdf_classification_engine import PDFClassificationEngine

    engine = PDFClassificationEngine(modelo="gemma2")
    resultado = engine.classify_single_pdf("/ruta/archivo.pdf")

    engine = PDFClassificationEngine()
    resultados = engine.classify_pdf_batch(["/ruta1.pdf", "/ruta2.pdf"])

Autor: Federico AGC
Fecha: 2025-09-21
Versión: 2.0 (OLLAMA)
"""

import os
import json
import requests
import time
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

try:
    import fitz  # PyMuPDF
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False


class PDFClassificationEngine:
    """
    Motor principal de clasificación de PDFs usando OLLAMA local.

    Reemplaza completamente el sistema de APIs externas con OLLAMA local,
    eliminando limitaciones de cuotas y API keys.
    """

    def __init__(self, modelo: str = "gemma2", max_pages: int = 5, max_chars: int = 10000,
                 enable_logging: bool = False):
        """
        Inicializa el motor de clasificación OLLAMA.

        Args:
            modelo: Modelo OLLAMA a usar (por defecto: gemma2)
            max_pages: Máximo número de páginas a extraer por PDF
            max_chars: Máximo número de caracteres a procesar
            enable_logging: Habilitar logging detallado
        """
        if not PDF_AVAILABLE:
            raise ImportError("PyMuPDF no está disponible. Instale con: pip install PyMuPDF")

        self.modelo = modelo
        self.max_pages = max_pages
        self.max_chars = max_chars
        self.enable_logging = enable_logging
        self.ollama_url = "http://localhost:11434"

        # Estadísticas del motor
        self.stats = {
            'archivos_procesados': 0,
            'archivos_exitosos': 0,
            'archivos_fallidos': 0,
            'tiempo_total': 0.0,
            'modelo_usado': self.modelo
        }

    def verificar_conexion(self) -> bool:
        """Verifica si OLLAMA está disponible."""
        try:
            response = requests.get(f"{self.ollama_url}/api/version", timeout=5)
            return response.status_code == 200
        except:
            return False

    def verificar_modelo(self) -> bool:
        """Verifica si el modelo especificado está disponible."""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=10)
            if response.status_code == 200:
                models = response.json().get('models', [])
                return any(self.modelo in model.get('name', '') for model in models)
            return False
        except:
            return False

    def listar_modelos_disponibles(self) -> List[str]:
        """Lista todos los modelos disponibles en OLLAMA."""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=10)
            if response.status_code == 200:
                models = response.json().get('models', [])
                return [model.get('name', '') for model in models if model.get('name')]
            return []
        except:
            return []

    def extraer_texto_pdf(self, pdf_path: str) -> Optional[str]:
        """
        Extrae texto de un archivo PDF.

        Args:
            pdf_path: Ruta al archivo PDF

        Returns:
            String con el texto extraído o None si hay error
        """
        try:
            pdf_path = Path(pdf_path)
            if not pdf_path.exists() or pdf_path.suffix.lower() != '.pdf':
                return None

            with fitz.open(str(pdf_path)) as doc:
                texto_extraido = []

                for i, page in enumerate(doc):
                    if i >= self.max_pages:
                        break

                    texto_pagina = page.get_text()
                    if texto_pagina.strip():
                        texto_extraido.append(texto_pagina.strip())

                texto_completo = ' '.join(texto_extraido)

                # Limitar caracteres
                if len(texto_completo) > self.max_chars:
                    texto_completo = texto_completo[:self.max_chars] + "..."

                return texto_completo if texto_completo.strip() else None

        except Exception as e:
            if self.enable_logging:
                print(f"[ERROR] Error extrayendo texto de {pdf_path}: {e}")
            return None

    def generar_prompt_clasificacion(self, texto: str, nombre_archivo: str) -> str:
        """
        Genera el prompt para clasificación jerárquica.

        Args:
            texto: Texto extraído del PDF
            nombre_archivo: Nombre del archivo

        Returns:
            Prompt formateado para OLLAMA
        """
        return f"""Analiza el siguiente texto extraído de un archivo PDF llamado "{nombre_archivo}" y clasifícalo en una estructura jerárquica de 3 niveles.

TEXTO A CLASIFICAR:
{texto[:8000]}...

INSTRUCCIONES:
1. Analiza el contenido y determina el tema principal
2. Proporciona una clasificación jerárquica de 3 niveles:
   - Tema General (categoría amplia)
   - Subtema (categoría intermedia)
   - Tema Específico (categoría detallada)

3. Responde ÚNICAMENTE en formato JSON como este ejemplo:
{{
  "tema_general": "Tecnología",
  "subtema": "Programación",
  "tema_especifico": "Python",
  "confidence_score": 0.95
}}

IMPORTANTE:
- Usa términos en español
- Sé específico pero conciso
- El confidence_score debe ser entre 0.0 y 1.0
- Responde SOLO el JSON, sin texto adicional"""

    def clasificar_con_ollama(self, prompt: str) -> Optional[Dict[str, Any]]:
        """
        Envía prompt a OLLAMA y procesa la respuesta.

        Args:
            prompt: Prompt para enviar a OLLAMA

        Returns:
            Diccionario con la clasificación o None si falla
        """
        try:
            payload = {
                "model": self.modelo,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.3,
                    "top_p": 0.9,
                    "top_k": 40
                }
            }

            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json=payload,
                timeout=60
            )

            if response.status_code == 200:
                response_data = response.json()
                respuesta_texto = response_data.get('response', '').strip()

                # Intentar extraer JSON de la respuesta
                try:
                    # Buscar JSON en la respuesta
                    start_idx = respuesta_texto.find('{')
                    end_idx = respuesta_texto.rfind('}') + 1

                    if start_idx != -1 and end_idx > start_idx:
                        json_str = respuesta_texto[start_idx:end_idx]
                        resultado = json.loads(json_str)

                        # Validar campos requeridos
                        if all(key in resultado for key in ['tema_general', 'subtema', 'tema_especifico']):
                            # Asegurar confidence_score
                            if 'confidence_score' not in resultado:
                                resultado['confidence_score'] = 0.8

                            return resultado

                    return None

                except json.JSONDecodeError:
                    if self.enable_logging:
                        print(f"[ERROR] Respuesta no es JSON válido: {respuesta_texto[:200]}")
                    return None

            return None

        except Exception as e:
            if self.enable_logging:
                print(f"[ERROR] Error en clasificación OLLAMA: {e}")
            return None

    def classify_single_pdf(self, pdf_path: str) -> Optional[Dict[str, Any]]:
        """
        Clasifica un único archivo PDF.

        Args:
            pdf_path: Ruta al archivo PDF

        Returns:
            Diccionario con la clasificación o None si falla
        """
        start_time = time.time()
        self.stats['archivos_procesados'] += 1

        try:
            pdf_path = Path(pdf_path)

            if self.enable_logging:
                print(f"[INFO] Procesando: {pdf_path.name}")

            # Extraer texto
            texto = self.extraer_texto_pdf(str(pdf_path))
            if not texto:
                if self.enable_logging:
                    print(f"[WARN] No se pudo extraer texto de: {pdf_path.name}")
                self.stats['archivos_fallidos'] += 1
                return None

            # Generar prompt
            prompt = self.generar_prompt_clasificacion(texto, pdf_path.name)

            # Clasificar con OLLAMA
            resultado = self.clasificar_con_ollama(prompt)

            if resultado:
                # Agregar metadatos
                resultado.update({
                    'archivo': str(pdf_path),
                    'nombre_archivo': pdf_path.name,
                    'timestamp': datetime.now().isoformat(),
                    'motor_usado': 'OLLAMA',
                    'modelo': self.modelo,
                    'tiempo_procesamiento': time.time() - start_time
                })

                self.stats['archivos_exitosos'] += 1

                if self.enable_logging:
                    print(f"[OK] Clasificado: {resultado['tema_general']} → {resultado['subtema']} → {resultado['tema_especifico']}")

                return resultado
            else:
                self.stats['archivos_fallidos'] += 1
                return None

        except Exception as e:
            if self.enable_logging:
                print(f"[ERROR] Error procesando {pdf_path}: {e}")
            self.stats['archivos_fallidos'] += 1
            return None

        finally:
            self.stats['tiempo_total'] += time.time() - start_time

    def classify_pdf_batch(self, pdf_paths: List[str]) -> List[Dict[str, Any]]:
        """
        Clasifica múltiples archivos PDF.

        Args:
            pdf_paths: Lista de rutas a archivos PDF

        Returns:
            Lista de diccionarios con las clasificaciones
        """
        resultados = []

        if self.enable_logging:
            print(f"[INFO] Procesando lote de {len(pdf_paths)} archivos")

        for i, pdf_path in enumerate(pdf_paths, 1):
            if self.enable_logging:
                print(f"[INFO] Procesando {i}/{len(pdf_paths)}: {Path(pdf_path).name}")

            resultado = self.classify_single_pdf(pdf_path)
            if resultado:
                resultados.append(resultado)

        if self.enable_logging:
            print(f"[OK] Lote completado: {len(resultados)}/{len(pdf_paths)} archivos clasificados")

        return resultados

    def obtener_estadisticas(self) -> Dict[str, Any]:
        """
        Obtiene estadísticas del motor.

        Returns:
            Diccionario con estadísticas de uso
        """
        tasa_exito = 0.0
        tiempo_promedio = 0.0

        if self.stats['archivos_procesados'] > 0:
            tasa_exito = (self.stats['archivos_exitosos'] / self.stats['archivos_procesados']) * 100
            tiempo_promedio = self.stats['tiempo_total'] / self.stats['archivos_procesados']

        return {
            'archivos_procesados': self.stats['archivos_procesados'],
            'archivos_exitosos': self.stats['archivos_exitosos'],
            'archivos_fallidos': self.stats['archivos_fallidos'],
            'tasa_exito': tasa_exito,
            'tiempo_total': self.stats['tiempo_total'],
            'tiempo_promedio': tiempo_promedio,
            'modelo_usado': self.stats['modelo_usado']
        }


# Funciones de conveniencia para compatibilidad
def classify_single_pdf(pdf_path: str, modelo: str = "gemma2") -> Optional[Dict[str, Any]]:
    """
    Función de conveniencia para clasificar un PDF individual.

    Args:
        pdf_path: Ruta al archivo PDF
        modelo: Modelo OLLAMA a usar

    Returns:
        Diccionario con la clasificación o None si falla
    """
    engine = PDFClassificationEngine(modelo=modelo)
    return engine.classify_single_pdf(pdf_path)


def classify_pdf_directory(directory_path: str, modelo: str = "gemma2") -> List[Dict[str, Any]]:
    """
    Función de conveniencia para clasificar todos los PDFs en un directorio.

    Args:
        directory_path: Ruta al directorio con PDFs
        modelo: Modelo OLLAMA a usar

    Returns:
        Lista de diccionarios con las clasificaciones
    """
    directory = Path(directory_path)
    if not directory.exists() or not directory.is_dir():
        return []

    pdf_paths = [str(pdf) for pdf in directory.rglob("*.pdf")]

    engine = PDFClassificationEngine(modelo=modelo, enable_logging=True)
    return engine.classify_pdf_batch(pdf_paths)


if __name__ == "__main__":
    # Ejemplo de uso del módulo
    print("Motor de Clasificación PDF con OLLAMA")
    print("=====================================")

    # Verificar disponibilidad
    engine = PDFClassificationEngine()

    print(f"Conexión OLLAMA: {'✓' if engine.verificar_conexion() else '✗'}")
    print(f"Modelo disponible: {'✓' if engine.verificar_modelo() else '✗'}")

    modelos = engine.listar_modelos_disponibles()
    print(f"Modelos instalados: {len(modelos)}")
    for modelo in modelos:
        print(f"  - {modelo}")