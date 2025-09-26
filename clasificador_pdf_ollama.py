#!/usr/bin/env python3
"""
MÓDULO DE CLASIFICACIÓN DE PDFs CON OLLAMA
==========================================
Módulo funcional para extraer texto de PDFs, clasificar con Ollama
y obtener keywords para modificar los tags/metadata del PDF.

Este módulo proporciona:
- Extracción optimizada de texto de PDFs
- Clasificación usando Ollama (local)
- Generación de keywords/tags relevantes
- Integración con herramientas de modificación de PDF metadata

Uso básico:
    from clasificador_pdf_ollama import PDFOllamaClassifier

    classifier = PDFOllamaClassifier()
    keywords = classifier.extract_keywords_from_pdf("documento.pdf")
    classifier.apply_keywords_to_pdf("documento.pdf", keywords)

Autor: Generado por Claude Code
Fecha: 2025-09-24
"""

import os
import json
import re
import logging
from pathlib import Path
from typing import List, Dict, Optional, Union, Tuple
from datetime import datetime
import requests
import fitz  # PyMuPDF
import PyPDF2


class PDFOllamaClassifier:
    """
    Clasificador de PDFs usando Ollama para generar keywords y tags.
    """

    def __init__(self,
                 ollama_url: str = "http://localhost:11434",
                 model_name: str = "gemma2",
                 max_pages: int = 10,
                 max_chars: int = 8000,
                 enable_logging: bool = True):
        """
        Inicializa el clasificador.

        Args:
            ollama_url: URL del servidor Ollama
            model_name: Nombre del modelo a usar
            max_pages: Páginas máximas a extraer por PDF
            max_chars: Caracteres máximos a extraer por PDF
            enable_logging: Si habilitar logging
        """
        self.ollama_url = ollama_url.rstrip('/')
        self.model_name = model_name
        self.max_pages = max_pages
        self.max_chars = max_chars

        # Configurar logging
        if enable_logging:
            logging.basicConfig(level=logging.INFO)
            self.logger = logging.getLogger(__name__)
        else:
            self.logger = logging.getLogger('null')
            self.logger.addHandler(logging.NullHandler())

        # Verificar conexión con Ollama
        self._check_ollama_connection()

    def _check_ollama_connection(self) -> bool:
        """
        Verifica la conexión con Ollama.

        Returns:
            True si la conexión es exitosa
        """
        try:
            response = requests.get(f"{self.ollama_url}/api/version", timeout=5)
            if response.status_code == 200:
                self.logger.info(f"✅ Conexión exitosa con Ollama: {self.ollama_url}")
                return True
        except Exception as e:
            self.logger.error(f"❌ Error conectando con Ollama: {e}")
            self.logger.error(f"   Asegúrate de que Ollama esté corriendo en: {self.ollama_url}")
        return False

    def extract_text_sample_from_pdf(self, pdf_path: Union[str, Path]) -> Optional[str]:
        """
        Extrae una muestra representativa de texto de un PDF.

        Args:
            pdf_path: Ruta al archivo PDF

        Returns:
            Texto extraído o None si hay error
        """
        pdf_path = Path(pdf_path)

        if not pdf_path.exists():
            self.logger.error(f"Archivo no encontrado: {pdf_path}")
            return None

        try:
            with fitz.open(pdf_path) as document:
                total_pages = document.page_count
                text_content = ""

                # Estrategia de muestreo: primeras páginas + páginas del medio
                pages_to_extract = min(self.max_pages, total_pages)

                # Siempre incluir las primeras 3 páginas (índice, intro)
                start_pages = min(3, pages_to_extract)
                for i in range(start_pages):
                    try:
                        page_text = document.load_page(i).get_text()
                        text_content += page_text + "\n"

                        if len(text_content) >= self.max_chars:
                            break
                    except Exception as e:
                        self.logger.warning(f"Error en página {i+1}: {e}")

                # Si aún tenemos espacio, agregar páginas del medio
                if len(text_content) < self.max_chars and pages_to_extract > 3:
                    middle_start = total_pages // 2
                    remaining_pages = pages_to_extract - start_pages

                    for i in range(middle_start, min(middle_start + remaining_pages, total_pages)):
                        try:
                            page_text = document.load_page(i).get_text()
                            text_content += page_text + "\n"

                            if len(text_content) >= self.max_chars:
                                break
                        except Exception as e:
                            self.logger.warning(f"Error en página {i+1}: {e}")

                # Truncar si es necesario
                if len(text_content) > self.max_chars:
                    text_content = text_content[:self.max_chars]

                # Limpiar texto
                cleaned_text = self._clean_text(text_content)

                self.logger.info(f"📄 Texto extraído de {pdf_path.name}: {len(cleaned_text)} caracteres")
                return cleaned_text

        except Exception as e:
            self.logger.error(f"Error leyendo PDF {pdf_path.name}: {e}")
            return None

    def _clean_text(self, text: str) -> str:
        """
        Limpia y normaliza el texto extraído.

        Args:
            text: Texto a limpiar

        Returns:
            Texto limpio
        """
        if not text:
            return ""

        # Remover caracteres de control
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]', '', text)

        # Normalizar espacios en blanco
        text = re.sub(r'\s+', ' ', text)

        # Remover líneas muy cortas que suelen ser ruido
        lines = text.split('\n')
        meaningful_lines = [line.strip() for line in lines if len(line.strip()) > 10]

        return '\n'.join(meaningful_lines).strip()

    def classify_with_ollama(self, text: str, filename: str = "documento") -> Optional[Dict]:
        """
        Clasifica texto usando Ollama y genera keywords.

        Args:
            text: Texto a clasificar
            filename: Nombre del archivo para contexto

        Returns:
            Diccionario con clasificación y keywords
        """
        if not text or len(text.strip()) < 100:
            self.logger.warning(f"Texto muy corto para clasificar: {filename}")
            return None

        prompt = f"""Analiza el siguiente texto de un documento PDF y proporciona una clasificación temática con keywords.

DOCUMENTO: {filename}
CONTENIDO:
{text}

Por favor responde ÚNICAMENTE con un objeto JSON válido con esta estructura:
{{
    "tema_principal": "tema general del documento",
    "subtemas": ["subtema1", "subtema2", "subtema3"],
    "keywords": ["keyword1", "keyword2", "keyword3", "keyword4", "keyword5", "keyword6", "keyword7", "keyword8"],
    "categoria": "categoría principal (ej: Ciencia, Tecnología, Literatura, Historia, etc.)",
    "descripcion": "breve descripción del contenido en 1-2 frases",
    "confianza": "alta|media|baja"
}}

Las keywords deben ser términos específicos y relevantes que describan el contenido del documento.
Responde solo con el JSON, sin texto adicional."""

        try:
            # Preparar request para Ollama
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.3,
                    "top_p": 0.8,
                    "max_tokens": 1000
                }
            }

            self.logger.info(f"🤖 Clasificando con Ollama: {filename}")

            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json=payload,
                timeout=120
            )

            if response.status_code == 200:
                result = response.json()
                ollama_response = result.get('response', '').strip()

                # Limpiar respuesta si viene con markdown
                if ollama_response.startswith('```json'):
                    ollama_response = ollama_response[7:]
                if ollama_response.endswith('```'):
                    ollama_response = ollama_response[:-3]
                ollama_response = ollama_response.strip()

                # Parsear JSON
                classification = json.loads(ollama_response)

                # Agregar metadata
                classification['archivo'] = filename
                classification['timestamp'] = datetime.now().isoformat()
                classification['modelo_usado'] = self.model_name

                self.logger.info(f"✅ Clasificación exitosa: {classification.get('tema_principal', 'N/A')}")
                return classification
            else:
                self.logger.error(f"Error en Ollama: {response.status_code} - {response.text}")
                return None

        except json.JSONDecodeError as e:
            self.logger.error(f"Error parseando respuesta JSON de Ollama: {e}")
            self.logger.debug(f"Respuesta recibida: {ollama_response}")
            return None
        except requests.RequestException as e:
            self.logger.error(f"Error de conexión con Ollama: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Error inesperado en clasificación: {e}")
            return None

    def extract_keywords_from_pdf(self, pdf_path: Union[str, Path]) -> Optional[List[str]]:
        """
        Extrae keywords de un PDF usando el flujo completo.

        Args:
            pdf_path: Ruta al archivo PDF

        Returns:
            Lista de keywords o None si hay error
        """
        # Extraer texto
        text = self.extract_text_sample_from_pdf(pdf_path)
        if not text:
            return None

        # Clasificar con Ollama
        classification = self.classify_with_ollama(text, Path(pdf_path).name)
        if not classification:
            return None

        # Extraer keywords
        keywords = classification.get('keywords', [])
        if isinstance(keywords, list):
            return keywords
        return []

    def read_pdf_metadata(self, pdf_path: Union[str, Path]) -> Dict:
        """
        Lee los metadatos actuales de un PDF.

        Args:
            pdf_path: Ruta al archivo PDF

        Returns:
            Diccionario con metadatos
        """
        pdf_path = Path(pdf_path)
        metadata = {}

        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)

                if pdf_reader.metadata:
                    metadata = {
                        'title': pdf_reader.metadata.get('/Title', ''),
                        'author': pdf_reader.metadata.get('/Author', ''),
                        'subject': pdf_reader.metadata.get('/Subject', ''),
                        'creator': pdf_reader.metadata.get('/Creator', ''),
                        'producer': pdf_reader.metadata.get('/Producer', ''),
                        'keywords': pdf_reader.metadata.get('/Keywords', '')
                    }

                self.logger.info(f"📖 Metadatos leídos de {pdf_path.name}")
                return metadata

        except Exception as e:
            self.logger.error(f"Error leyendo metadatos de {pdf_path.name}: {e}")
            return {}

    def apply_keywords_to_pdf(self, pdf_path: Union[str, Path], keywords: List[str], backup: bool = True) -> bool:
        """
        Aplica keywords a los metadatos de un PDF.

        Args:
            pdf_path: Ruta al archivo PDF
            keywords: Lista de keywords a aplicar
            backup: Si crear backup antes de modificar

        Returns:
            True si la modificación fue exitosa
        """
        pdf_path = Path(pdf_path)

        if not pdf_path.exists():
            self.logger.error(f"Archivo no encontrado: {pdf_path}")
            return False

        if not keywords:
            self.logger.warning(f"No hay keywords para aplicar a {pdf_path.name}")
            return False

        try:
            # Crear backup si se solicita
            if backup:
                backup_path = pdf_path.with_suffix('.pdf.backup')
                if not backup_path.exists():
                    backup_path.write_bytes(pdf_path.read_bytes())
                    self.logger.info(f"💾 Backup creado: {backup_path.name}")

            # Leer PDF original
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                pdf_writer = PyPDF2.PdfWriter()

                # Copiar todas las páginas
                for page in pdf_reader.pages:
                    pdf_writer.add_page(page)

                # Preparar metadatos
                existing_metadata = pdf_reader.metadata or {}

                # Convertir keywords a string
                keywords_str = ', '.join(keywords)

                # Actualizar metadatos
                new_metadata = {
                    '/Title': existing_metadata.get('/Title', pdf_path.stem),
                    '/Author': existing_metadata.get('/Author', ''),
                    '/Subject': existing_metadata.get('/Subject', ''),
                    '/Keywords': keywords_str,
                    '/Creator': existing_metadata.get('/Creator', ''),
                    '/Producer': f"PDF Classifier Ollama - {datetime.now().strftime('%Y-%m-%d')}"
                }

                pdf_writer.add_metadata(new_metadata)

                # Escribir archivo temporal
                temp_path = pdf_path.with_suffix('.tmp.pdf')
                with open(temp_path, 'wb') as output_file:
                    pdf_writer.write(output_file)

                # Reemplazar archivo original
                temp_path.replace(pdf_path)

                self.logger.info(f"✅ Keywords aplicadas a {pdf_path.name}: {keywords_str}")
                return True

        except Exception as e:
            self.logger.error(f"Error aplicando keywords a {pdf_path.name}: {e}")
            return False

    def process_pdf_complete(self, pdf_path: Union[str, Path], apply_keywords: bool = True) -> Dict:
        """
        Procesa completamente un PDF: extrae texto, clasifica y aplica keywords.

        Args:
            pdf_path: Ruta al archivo PDF
            apply_keywords: Si aplicar las keywords al PDF

        Returns:
            Diccionario con resultados del procesamiento
        """
        pdf_path = Path(pdf_path)
        result = {
            'archivo': pdf_path.name,
            'exito': False,
            'clasificacion': None,
            'keywords_aplicadas': False,
            'error': None
        }

        try:
            # Extraer texto
            text = self.extract_text_sample_from_pdf(pdf_path)
            if not text:
                result['error'] = "No se pudo extraer texto del PDF"
                return result

            # Clasificar
            classification = self.classify_with_ollama(text, pdf_path.name)
            if not classification:
                result['error'] = "No se pudo clasificar el PDF"
                return result

            result['clasificacion'] = classification

            # Aplicar keywords si se solicita
            if apply_keywords:
                keywords = classification.get('keywords', [])
                if keywords:
                    success = self.apply_keywords_to_pdf(pdf_path, keywords)
                    result['keywords_aplicadas'] = success

            result['exito'] = True
            self.logger.info(f"🎯 Procesamiento completo exitoso: {pdf_path.name}")

        except Exception as e:
            result['error'] = str(e)
            self.logger.error(f"Error en procesamiento completo de {pdf_path.name}: {e}")

        return result

    def process_directory(self, directory_path: Union[str, Path], apply_keywords: bool = True) -> List[Dict]:
        """
        Procesa todos los PDFs en un directorio.

        Args:
            directory_path: Ruta al directorio
            apply_keywords: Si aplicar keywords a los PDFs

        Returns:
            Lista de resultados de procesamiento
        """
        directory_path = Path(directory_path)

        if not directory_path.exists() or not directory_path.is_dir():
            self.logger.error(f"Directorio no válido: {directory_path}")
            return []

        # Encontrar PDFs
        pdf_files = list(directory_path.glob("*.pdf"))
        if not pdf_files:
            self.logger.warning(f"No se encontraron archivos PDF en {directory_path}")
            return []

        self.logger.info(f"📁 Procesando {len(pdf_files)} archivos PDF en {directory_path}")

        results = []
        for pdf_file in pdf_files:
            self.logger.info(f"Procesando: {pdf_file.name}")
            result = self.process_pdf_complete(pdf_file, apply_keywords)
            results.append(result)

        # Estadísticas
        successful = sum(1 for r in results if r['exito'])
        self.logger.info(f"📊 Completado: {successful}/{len(results)} archivos procesados exitosamente")

        return results

    def export_results(self, results: List[Dict], output_file: Union[str, Path]) -> bool:
        """
        Exporta resultados a archivo JSON.

        Args:
            results: Lista de resultados
            output_file: Archivo de salida

        Returns:
            True si la exportación fue exitosa
        """
        if not results:
            self.logger.warning("No hay resultados para exportar")
            return False

        output_file = Path(output_file)

        try:
            export_data = {
                'timestamp': datetime.now().isoformat(),
                'total_archivos': len(results),
                'archivos_exitosos': sum(1 for r in results if r['exito']),
                'modelo_ollama': self.model_name,
                'resultados': results
            }

            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)

            self.logger.info(f"💾 Resultados exportados a: {output_file}")
            return True

        except Exception as e:
            self.logger.error(f"Error exportando resultados: {e}")
            return False


def classify_single_pdf(pdf_path: Union[str, Path], **kwargs) -> Optional[List[str]]:
    """
    Función de conveniencia para clasificar un PDF y obtener keywords.

    Args:
        pdf_path: Ruta al archivo PDF
        **kwargs: Argumentos para PDFOllamaClassifier

    Returns:
        Lista de keywords o None si hay error
    """
    classifier = PDFOllamaClassifier(**kwargs)
    return classifier.extract_keywords_from_pdf(pdf_path)


def process_pdf_directory(directory_path: Union[str, Path],
                         output_file: str = None,
                         apply_keywords: bool = True,
                         **kwargs) -> List[Dict]:
    """
    Función de conveniencia para procesar un directorio de PDFs.

    Args:
        directory_path: Ruta al directorio
        output_file: Archivo de salida (opcional)
        apply_keywords: Si aplicar keywords a los PDFs
        **kwargs: Argumentos para PDFOllamaClassifier

    Returns:
        Lista de resultados
    """
    classifier = PDFOllamaClassifier(**kwargs)
    results = classifier.process_directory(directory_path, apply_keywords)

    if output_file and results:
        classifier.export_results(results, output_file)

    return results


if __name__ == "__main__":
    # Ejemplo de uso directo
    import sys

    if len(sys.argv) < 2:
        print("Uso: python clasificador_pdf_ollama.py <archivo_o_directorio>")
        print("Ejemplo: python clasificador_pdf_ollama.py mi_documento.pdf")
        print("Ejemplo: python clasificador_pdf_ollama.py /mi/directorio/")
        sys.exit(1)

    target = sys.argv[1]
    target_path = Path(target)

    try:
        classifier = PDFOllamaClassifier()

        if target_path.is_file() and target_path.suffix.lower() == '.pdf':
            # Procesar archivo individual
            print(f"🔍 Procesando archivo: {target_path}")
            result = classifier.process_pdf_complete(target_path)

            if result['exito']:
                classification = result['clasificacion']
                print(f"\n✅ Resultado:")
                print(f"   Tema Principal: {classification['tema_principal']}")
                print(f"   Categoría: {classification['categoria']}")
                print(f"   Keywords: {', '.join(classification['keywords'])}")
                print(f"   Confianza: {classification['confianza']}")

                if result['keywords_aplicadas']:
                    print(f"   ✅ Keywords aplicadas al PDF")
            else:
                print(f"❌ Error: {result['error']}")

        elif target_path.is_dir():
            # Procesar directorio
            print(f"📁 Procesando directorio: {target_path}")
            results = classifier.process_directory(target_path)

            if results:
                successful = sum(1 for r in results if r['exito'])
                print(f"\n📊 Resultados: {successful}/{len(results)} archivos procesados")

                # Guardar resultados
                output_file = "resultados_clasificacion_ollama.json"
                classifier.export_results(results, output_file)
                print(f"💾 Resultados guardados en: {output_file}")
        else:
            print(f"❌ Archivo o directorio no válido: {target_path}")

    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)