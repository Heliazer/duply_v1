#!/usr/bin/env python3
"""
Motor de Clasificación PDF con OLLAMA Local
==========================================
Motor de clasificación que usa OLLAMA local en lugar de APIs externas.
Elimina completamente problemas de cuotas, límites y rotaciones de API.

Funcionalidades:
- Clasificación sin límites usando OLLAMA local
- Sin necesidad de API keys o tokens
- Procesamiento rápido y sin restricciones
- Integración con la arquitectura existente del ecosistema
- Soporte para múltiples modelos locales

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
"""

import json
import requests
import time
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

# Importar extractor de texto existente
import sys
sys.path.append(str(Path(__file__).parent / "2_clasificacion_mod"))

try:
    import fitz  # PyMuPDF
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# Importar sistema de logging
try:
    from ecosystem_logger import get_ecosystem_logger, log_info, log_debug, log_warning, log_error
except ImportError:
    def get_ecosystem_logger(): return None
    def log_info(*args, **kwargs): pass
    def log_debug(*args, **kwargs): pass
    def log_warning(*args, **kwargs): pass
    def log_error(*args, **kwargs): pass


class MotorClasificacionOLLAMA:
    """
    Motor de clasificación PDF usando OLLAMA local.

    Reemplaza completamente el sistema de APIs externas con un modelo local
    que no tiene límites de uso ni requiere API keys.
    """

    def __init__(self,
                 ollama_url: str = "http://localhost:11434",
                 modelo: str = "gemma3",
                 max_pages: int = 5,
                 max_chars: int = 10000,
                 enable_logging: bool = True):
        """
        Inicializa el motor de clasificación OLLAMA.

        Args:
            ollama_url: URL del servidor OLLAMA local
            modelo: Nombre del modelo a usar (ej: llama3.2, mistral, etc.)
            max_pages: Máximo número de páginas a analizar por PDF
            max_chars: Máximo número de caracteres a procesar
            enable_logging: Habilitar logging detallado
        """
        self.ollama_url = ollama_url.rstrip('/')
        self.modelo = modelo
        self.max_pages = max_pages
        self.max_chars = max_chars
        self.enable_logging = enable_logging

        # Configuración específica para modelos Gemma
        self.gemma_config = self._detectar_configuracion_gemma()

        # Configuración específica según el modelo
        self.model_config = self._configurar_modelo_especifico()

        # Inicializar sistema de logging
        if enable_logging:
            self.eco_logger = get_ecosystem_logger()
            if self.eco_logger:
                self.logger = self.eco_logger.get_logger("ollama_clasificacion", enable_console=False, enable_file=True)
            else:
                self.logger = None
        else:
            self.logger = None

        # Estadísticas de sesión
        self.stats = {
            'archivos_procesados': 0,
            'clasificaciones_exitosas': 0,
            'errores': 0,
            'tiempo_total': 0.0,
            'modelo_usado': modelo
        }

        log_info("ollama_clasificacion", f"[INIT] Motor OLLAMA inicializado",
                modelo=modelo, url=ollama_url)

    def _detectar_configuracion_gemma(self) -> Dict[str, Any]:
        """Detecta y configura parámetros específicos para modelos Gemma."""
        config = {
            'es_gemma': False,
            'variante': None,
            'tamaño': None,
            'optimizaciones': {}
        }

        modelo_lower = self.modelo.lower()

        if 'gemma' in modelo_lower:
            config['es_gemma'] = True

            # Detectar variante de Gemma
            if 'gemma3' in modelo_lower:
                config['variante'] = 'gemma3'
            elif 'gemma2' in modelo_lower:
                config['variante'] = 'gemma2'
            else:
                config['variante'] = 'gemma'

            # Detectar tamaño del modelo
            if '1b' in modelo_lower:
                config['tamaño'] = '1B'
                config['optimizaciones'] = {
                    'max_tokens': 1024,
                    'temperature': 0.1,
                    'top_p': 0.9,
                    'context_length': 2048
                }
            elif '4b' in modelo_lower:
                config['tamaño'] = '4B'
                config['optimizaciones'] = {
                    'max_tokens': 2048,
                    'temperature': 0.2,
                    'top_p': 0.95,
                    'context_length': 4096
                }
            elif '12b' in modelo_lower:
                config['tamaño'] = '12B'
                config['optimizaciones'] = {
                    'max_tokens': 3072,
                    'temperature': 0.3,
                    'top_p': 0.98,
                    'context_length': 8192
                }
            elif '27b' in modelo_lower:
                config['tamaño'] = '27B'
                config['optimizaciones'] = {
                    'max_tokens': 4096,
                    'temperature': 0.3,
                    'top_p': 0.98,
                    'context_length': 16384
                }
            else:
                # Configuración por defecto para Gemma sin especificar tamaño
                config['tamaño'] = 'default'
                config['optimizaciones'] = {
                    'max_tokens': 2048,
                    'temperature': 0.2,
                    'top_p': 0.95,
                    'context_length': 4096
                }

        return config

    def _configurar_modelo_especifico(self) -> Dict[str, Any]:
        """Configura parámetros específicos según el modelo detectado."""
        config = {
            'prompt_style': 'standard',
            'json_format': True,
            'system_prompt': '',
            'clasificacion_prompt': ''
        }

        if self.gemma_config['es_gemma']:
            # Configuración específica para modelos Gemma
            config['prompt_style'] = 'gemma'
            config['system_prompt'] = self._generar_system_prompt_gemma()
            config['clasificacion_prompt'] = self._generar_clasificacion_prompt_gemma()

            log_info("ollama_clasificacion",
                    f"[GEMMA] Configuración optimizada para {self.gemma_config['variante']} {self.gemma_config['tamaño']}")
        else:
            # Configuración para otros modelos (Llama, Mistral, etc.)
            config['system_prompt'] = self._generar_system_prompt_standard()
            config['clasificacion_prompt'] = self._generar_clasificacion_prompt_standard()

        return config

    def _generar_system_prompt_gemma(self) -> str:
        """Genera system prompt optimizado para modelos Gemma."""
        return """Eres un asistente experto en clasificación de documentos PDF usando Google Gemma.

Tu tarea es analizar contenido de documentos PDF y clasificarlos temáticamente en una estructura jerárquica de 3 niveles:
1. Tema General (categoría amplia)
2. Subtema (categoría específica dentro del tema general)
3. Tema Específico (clasificación muy detallada)

Características de tu análisis:
- Precisión: Analiza el contenido real, no solo títulos
- Coherencia: Mantén consistencia en las categorías
- Detalle: Proporciona clasificaciones específicas y útiles
- Formato: Responde ÚNICAMENTE en formato JSON válido

Estructura de respuesta requerida:
{
  "tema_general": "string",
  "subtema": "string",
  "tema_especifico": "string",
  "confianza": "alta|media|baja",
  "resumen": "breve descripción del contenido"
}"""

    def _generar_clasificacion_prompt_gemma(self) -> str:
        """Genera prompt de clasificación optimizado para Gemma."""
        return """Analiza el siguiente contenido PDF y clasifícalo temáticamente.

CONTENIDO PDF:
{texto_pdf}

INSTRUCCIONES:
- Analiza el contenido completo
- Determina el tema principal
- Asigna categorías jerárquicas precisas
- Evalúa tu nivel de confianza
- Proporciona un resumen breve

RESPUESTA (solo JSON válido):"""

    def _generar_system_prompt_standard(self) -> str:
        """Genera system prompt para modelos estándar (Llama, Mistral, etc.)."""
        return """You are an expert PDF document classifier.

Analyze PDF content and classify it into a 3-level hierarchical structure:
1. General Topic (broad category)
2. Subtopic (specific category within general topic)
3. Specific Topic (very detailed classification)

Respond ONLY in valid JSON format:
{
  "tema_general": "string",
  "subtema": "string",
  "tema_especifico": "string",
  "confianza": "alta|media|baja",
  "resumen": "brief content description"
}"""

    def _generar_clasificacion_prompt_standard(self) -> str:
        """Genera prompt de clasificación para modelos estándar."""
        return """Classify this PDF content:

{texto_pdf}

Provide classification in JSON format only:"""

    def obtener_modelos_gemma_recomendados(self) -> List[str]:
        """Retorna lista de modelos Gemma recomendados por tamaño."""
        return [
            "gemma3:1b",    # Más rápido, menor precisión
            "gemma3:4b",    # Balance óptimo (RECOMENDADO)
            "gemma3:12b",   # Alta precisión, más lento
            "gemma3:27b",   # Máxima precisión, más recursos
            "gemma2:9b",    # Alternativa Gemma 2
            "gemma2:27b"    # Gemma 2 grande
        ]

    def verificar_conexion(self) -> bool:
        """Verifica que OLLAMA esté funcionando y disponible."""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            if response.status_code == 200:
                modelos = response.json().get('models', [])
                log_info("ollama_clasificacion", f"[OK] OLLAMA conectado",
                        modelos_disponibles=len(modelos))
                return True
            else:
                log_error("ollama_clasificacion", f"[ERROR] OLLAMA respondió con código {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            log_error("ollama_clasificacion", "[ERROR] No se puede conectar a OLLAMA", e)
            return False

    def verificar_modelo(self) -> bool:
        """Verifica que el modelo especificado esté disponible."""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            if response.status_code == 200:
                modelos = response.json().get('models', [])
                modelos_nombres = [m.get('name', '').split(':')[0] for m in modelos]

                if self.modelo in modelos_nombres:
                    log_info("ollama_clasificacion", f"[OK] Modelo {self.modelo} disponible")
                    return True
                else:
                    log_warning("ollama_clasificacion", f"[WARN] Modelo {self.modelo} no encontrado",
                              modelos_disponibles=modelos_nombres)
                    return False
            return False
        except Exception as e:
            log_error("ollama_clasificacion", "Error verificando modelo", e)
            return False

    def extraer_texto_pdf(self, archivo_path: str) -> str:
        """Extrae texto de un archivo PDF."""
        if not PDF_AVAILABLE:
            return "ERROR: PyMuPDF no disponible"

        try:
            documento = fitz.open(archivo_path)
            texto_completo = ""

            # Procesar hasta max_pages
            max_paginas = min(len(documento), self.max_pages)

            for num_pagina in range(max_paginas):
                pagina = documento[num_pagina]
                texto_pagina = pagina.get_text()
                texto_completo += texto_pagina + "\n"

                # Limitar caracteres
                if len(texto_completo) > self.max_chars:
                    texto_completo = texto_completo[:self.max_chars]
                    break

            documento.close()

            log_debug("ollama_clasificacion", f"[TEXTO] Extraído de {Path(archivo_path).name}",
                     paginas_procesadas=max_paginas, caracteres=len(texto_completo))

            return texto_completo.strip()

        except Exception as e:
            log_error("ollama_clasificacion", f"Error extrayendo texto de {Path(archivo_path).name}", e)
            return "ERROR: No se pudo extraer texto"

    def generar_prompt_clasificacion(self, texto: str, nombre_archivo: str) -> str:
        """Genera el prompt para clasificación usando configuración específica del modelo."""

        # Limitar texto según configuración del modelo
        max_chars = self.max_chars
        if self.gemma_config['es_gemma'] and self.gemma_config['optimizaciones']:
            # Ajustar tamaño del contexto para Gemma
            context_length = self.gemma_config['optimizaciones'].get('context_length', 4096)
            # Reservar espacio para el prompt template y la respuesta
            max_chars = min(max_chars, context_length * 3)  # Aproximadamente 3 chars por token

        texto_truncado = texto[:max_chars]

        # Usar prompt específico según el modelo
        if self.gemma_config['es_gemma']:
            # Prompt optimizado para Gemma
            prompt_template = self.model_config['clasificacion_prompt']
            system_context = f"""
{self.model_config['system_prompt']}

Información adicional:
- Archivo: {nombre_archivo}
- Tamaño del contenido: {len(texto_truncado)} caracteres
- Modelo: {self.gemma_config['variante']} {self.gemma_config['tamaño']}
"""
            prompt = f"{system_context}\n\n{prompt_template.format(texto_pdf=texto_truncado)}"

        else:
            # Prompt estándar para otros modelos
            prompt_template = self.model_config['clasificacion_prompt']
            system_context = f"""
{self.model_config['system_prompt']}

File: {nombre_archivo}
Content length: {len(texto_truncado)} characters
"""
            prompt = f"{system_context}\n\n{prompt_template.format(texto_pdf=texto_truncado)}"

        log_debug("ollama_clasificacion", f"[PROMPT] Generado para {nombre_archivo}",
                 modelo=self.modelo, chars=len(texto_truncado),
                 es_gemma=self.gemma_config['es_gemma'])

        return prompt

    def clasificar_con_ollama(self, prompt: str) -> Optional[Dict]:
        """Envía el prompt a OLLAMA y obtiene la clasificación."""
        try:
            # Usar configuración específica del modelo si está disponible
            options = {
                "temperature": 0.1,  # Por defecto
                "top_p": 0.9,
                "num_predict": 500
            }

            # Aplicar optimizaciones específicas para Gemma
            if self.gemma_config['es_gemma'] and self.gemma_config['optimizaciones']:
                gemma_opts = self.gemma_config['optimizaciones']
                options.update({
                    "temperature": gemma_opts.get('temperature', 0.1),
                    "top_p": gemma_opts.get('top_p', 0.9),
                    "num_predict": gemma_opts.get('max_tokens', 500)
                })

                log_debug("ollama_clasificacion",
                         f"[GEMMA] Usando optimizaciones para {self.gemma_config['variante']} {self.gemma_config['tamaño']}")

            payload = {
                "model": self.modelo,
                "prompt": prompt,
                "stream": False,
                "format": "json",
                "options": options
            }

            log_debug("ollama_clasificacion", f"[PROMPT] Enviando a OLLAMA modelo {self.modelo}")

            start_time = time.time()
            # Timeout más largo para modelos Gemma que son más lentos
            timeout_segundos = 180  # Por defecto 3 minutos
            if self.gemma_config['es_gemma']:
                # Gemma necesita más tiempo, especialmente modelos grandes
                if '27b' in self.modelo.lower():
                    timeout_segundos = 600  # 10 minutos para 27B
                elif '12b' in self.modelo.lower():
                    timeout_segundos = 480  # 8 minutos para 12B
                else:
                    timeout_segundos = 360  # 6 minutos para 4B y 1B
            else:
                # Otros modelos como gemma:2b también necesitan tiempo extra
                timeout_segundos = 300  # 5 minutos para otros modelos

            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json=payload,
                timeout=timeout_segundos
            )
            processing_time = time.time() - start_time

            if response.status_code == 200:
                log_debug("ollama_clasificacion", f"[RESPUESTA] OLLAMA respondió en {processing_time:.2f}s")

                # Manejar respuesta según si es streaming o no
                if payload.get("stream", True):  # Por defecto Ollama usa streaming
                    # Procesar respuesta streaming
                    respuesta = ""
                    try:
                        for line in response.text.strip().split('\n'):
                            if line.strip():
                                chunk = json.loads(line)
                                respuesta += chunk.get("response", "")
                                if chunk.get("done", False):
                                    break
                    except json.JSONDecodeError as e:
                        log_error("ollama_clasificacion", f"[ERROR] Error parseando respuesta streaming: {e}")
                        return None
                else:
                    # Respuesta única (stream=false)
                    try:
                        result = response.json()
                        respuesta = result.get('response', '')
                    except json.JSONDecodeError as e:
                        log_error("ollama_clasificacion", f"[ERROR] Error parseando respuesta JSON: {e}")
                        return None

                # Intentar parsear la clasificación JSON de la respuesta del modelo
                try:
                    clasificacion = json.loads(respuesta)
                    log_debug("ollama_clasificacion", "[OK] JSON parseado correctamente")
                    return clasificacion
                except json.JSONDecodeError:
                    log_warning("ollama_clasificacion", "[WARN] Respuesta no es JSON válido", respuesta=respuesta[:200])
                    # Intentar extraer JSON de la respuesta si está mezclada con texto
                    try:
                        # Buscar JSON en la respuesta
                        start_idx = respuesta.find('{')
                        end_idx = respuesta.rfind('}')
                        if start_idx != -1 and end_idx != -1:
                            json_part = respuesta[start_idx:end_idx+1]
                            clasificacion = json.loads(json_part)
                            log_debug("ollama_clasificacion", "[OK] JSON extraído y parseado correctamente")
                            return clasificacion
                    except:
                        pass
                    return None
            else:
                log_error("ollama_clasificacion", f"[ERROR] OLLAMA error {response.status_code}: {response.text}")
                return None

        except requests.exceptions.Timeout:
            log_error("ollama_clasificacion", "[ERROR] Timeout esperando respuesta de OLLAMA")
            return None
        except Exception as e:
            log_error("ollama_clasificacion", "Error comunicándose con OLLAMA", e)
            return None

    def classify_single_pdf(self, archivo_path: str) -> Optional[Dict]:
        """
        Clasifica un único archivo PDF usando OLLAMA.

        Esta función mantiene compatibilidad con la arquitectura existente
        pero usa OLLAMA local en lugar de APIs externas.
        """
        start_time = time.time()

        try:
            archivo_path_obj = Path(archivo_path)

            if not archivo_path_obj.exists():
                log_error("ollama_clasificacion", f"[ERROR] Archivo no existe: {archivo_path}")
                return None

            log_info("ollama_clasificacion", f"[INICIO] Clasificando {archivo_path_obj.name}")

            # Extraer texto del PDF
            texto = self.extraer_texto_pdf(archivo_path)

            if not texto or texto.startswith("ERROR"):
                log_warning("ollama_clasificacion", f"[SKIP] No se pudo extraer texto: {archivo_path_obj.name}")
                return None

            # Generar prompt de clasificación
            prompt = self.generar_prompt_clasificacion(texto, archivo_path_obj.name)

            # Clasificar con OLLAMA
            clasificacion = self.clasificar_con_ollama(prompt)

            if clasificacion:
                # Añadir información adicional
                clasificacion.update({
                    'archivo': str(archivo_path),
                    'fecha_clasificacion': datetime.now().isoformat(),
                    'texto_extraido': texto[:500] + "..." if len(texto) > 500 else texto,
                    'motor_usado': 'OLLAMA_LOCAL',
                    'modelo': self.modelo
                })

                processing_time = time.time() - start_time
                self.stats['archivos_procesados'] += 1
                self.stats['clasificaciones_exitosas'] += 1
                self.stats['tiempo_total'] += processing_time

                log_info("ollama_clasificacion", f"[EXITO] Clasificación completada en {processing_time:.2f}s",
                        archivo=archivo_path_obj.name,
                        tema_general=clasificacion.get('tema_general'),
                        subtema=clasificacion.get('subtema'))

                return clasificacion
            else:
                self.stats['archivos_procesados'] += 1
                self.stats['errores'] += 1
                log_warning("ollama_clasificacion", f"[FALLO] No se pudo clasificar: {archivo_path_obj.name}")
                return None

        except Exception as e:
            self.stats['archivos_procesados'] += 1
            self.stats['errores'] += 1
            log_error("ollama_clasificacion", f"Error procesando {archivo_path}", e)
            return None

    def obtener_estadisticas(self) -> Dict:
        """Obtiene estadísticas de la sesión de clasificación."""
        stats = self.stats.copy()
        if stats['archivos_procesados'] > 0:
            stats['tiempo_promedio'] = stats['tiempo_total'] / stats['archivos_procesados']
            stats['tasa_exito'] = (stats['clasificaciones_exitosas'] / stats['archivos_procesados']) * 100
        else:
            stats['tiempo_promedio'] = 0
            stats['tasa_exito'] = 0

        return stats

    def sugerir_modelo_gemma_optimo(self) -> str:
        """Sugiere el modelo Gemma más apropiado según los recursos disponibles."""
        try:
            import psutil
            import platform

            # Obtener información del sistema
            memoria_gb = psutil.virtual_memory().total / (1024**3)
            cpu_count = psutil.cpu_count()
            sistema = platform.system()

            log_info("ollama_clasificacion", f"[SISTEMA] RAM: {memoria_gb:.1f}GB, CPUs: {cpu_count}, OS: {sistema}")

            # Recomendaciones basadas en recursos
            if memoria_gb >= 32:
                modelo_recomendado = "gemma3:27b"
                razon = "Sistema con alta memoria - modelo más preciso"
            elif memoria_gb >= 16:
                modelo_recomendado = "gemma3:12b"
                razon = "Sistema con memoria suficiente - balance óptimo"
            elif memoria_gb >= 8:
                modelo_recomendado = "gemma3:4b"
                razon = "Sistema estándar - buen rendimiento"
            else:
                modelo_recomendado = "gemma3:1b"
                razon = "Sistema con memoria limitada - modelo ligero"

            log_info("ollama_clasificacion", f"[RECOMENDACIÓN] {modelo_recomendado} - {razon}")
            return modelo_recomendado

        except ImportError:
            # Sin psutil, usar recomendación por defecto
            return "gemma3:4b"
        except Exception as e:
            log_warning("ollama_clasificacion", f"Error detectando sistema: {e}")
            return "gemma3:4b"

    def instalar_modelo_gemma(self, modelo: str = None) -> bool:
        """Instala un modelo Gemma específico usando OLLAMA."""
        if not modelo:
            modelo = self.sugerir_modelo_gemma_optimo()

        print(f"Instalando modelo Gemma: {modelo}")
        print("Esto puede tomar varios minutos dependiendo del tamaño del modelo...")

        try:
            import subprocess

            # Ejecutar comando de instalación
            resultado = subprocess.run(
                ["ollama", "pull", modelo],
                capture_output=True,
                text=True,
                timeout=1800  # 30 minutos timeout
            )

            if resultado.returncode == 0:
                print(f"✅ Modelo {modelo} instalado exitosamente")
                log_info("ollama_clasificacion", f"[INSTALACIÓN] Modelo {modelo} instalado exitosamente")

                # Actualizar configuración del motor
                self.modelo = modelo
                self.gemma_config = self._detectar_configuracion_gemma()
                self.model_config = self._configurar_modelo_especifico()

                return True
            else:
                print(f"❌ Error instalando {modelo}: {resultado.stderr}")
                log_error("ollama_clasificacion", f"Error instalando {modelo}", error=resultado.stderr)
                return False

        except subprocess.TimeoutExpired:
            print(f"⏰ Timeout instalando {modelo} - el modelo puede estar instalándose en segundo plano")
            return False
        except FileNotFoundError:
            print("❌ Comando 'ollama' no encontrado - verificar instalación de OLLAMA")
            return False
        except Exception as e:
            print(f"❌ Error inesperado: {e}")
            log_error("ollama_clasificacion", f"Error instalando modelo", error=str(e))
            return False

    def mostrar_informacion_gemma(self):
        """Muestra información detallada sobre los modelos Gemma disponibles."""
        print("\n🔍 INFORMACIÓN DE MODELOS GEMMA")
        print("="*50)

        modelos_info = {
            "gemma3:1b": {
                "tamaño": "~1.4 GB",
                "ram_requerida": "4 GB",
                "velocidad": "Muy rápida",
                "precision": "Buena",
                "uso_recomendado": "Clasificación rápida, sistemas con recursos limitados"
            },
            "gemma3:4b": {
                "tamaño": "~2.6 GB",
                "ram_requerida": "8 GB",
                "velocidad": "Rápida",
                "precision": "Muy buena",
                "uso_recomendado": "Balance óptimo - RECOMENDADO para la mayoría"
            },
            "gemma3:12b": {
                "tamaño": "~6.8 GB",
                "ram_requerida": "16 GB",
                "velocidad": "Moderada",
                "precision": "Excelente",
                "uso_recomendado": "Alta precisión, documentos complejos"
            },
            "gemma3:27b": {
                "tamaño": "~15 GB",
                "ram_requerida": "32 GB",
                "velocidad": "Lenta",
                "precision": "Máxima",
                "uso_recomendado": "Clasificación de máxima precisión, servidores potentes"
            }
        }

        for modelo, info in modelos_info.items():
            print(f"\n📦 {modelo}")
            print(f"   Tamaño de descarga: {info['tamaño']}")
            print(f"   RAM recomendada: {info['ram_requerida']}")
            print(f"   Velocidad: {info['velocidad']}")
            print(f"   Precisión: {info['precision']}")
            print(f"   Uso: {info['uso_recomendado']}")

        print(f"\n💡 Recomendación para su sistema: {self.sugerir_modelo_gemma_optimo()}")
        print("\n📥 Para instalar un modelo:")
        print("   ollama pull gemma3:4b")

        return modelos_info

    def listar_modelos_disponibles(self) -> List[str]:
        """Lista todos los modelos disponibles en OLLAMA."""
        try:
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
            if response.status_code == 200:
                modelos = response.json().get('models', [])
                return [m.get('name', '') for m in modelos]
            return []
        except:
            return []


def test_motor_ollama():
    """Función de test para verificar el motor OLLAMA."""
    print("="*60)
    print("TEST DEL MOTOR DE CLASIFICACIÓN OLLAMA")
    print("="*60)

    # Crear instancia del motor
    motor = MotorClasificacionOLLAMA()

    # Test 1: Verificar conexión
    print("\n1. Verificando conexión a OLLAMA...")
    if motor.verificar_conexion():
        print("[OK] OLLAMA está funcionando")
    else:
        print("[ERROR] OLLAMA no está disponible")
        return False

    # Test 2: Listar modelos
    print("\n2. Modelos disponibles:")
    modelos = motor.listar_modelos_disponibles()
    if modelos:
        for modelo in modelos:
            print(f"  - {modelo}")
    else:
        print("  [INFO] No hay modelos instalados")
        print("  [SUGERENCIA] Instale un modelo con: ollama pull llama3.2")

    # Test 3: Verificar modelo específico
    print(f"\n3. Verificando modelo '{motor.modelo}'...")
    if motor.verificar_modelo():
        print(f"[OK] Modelo {motor.modelo} disponible")
    else:
        print(f"[WARN] Modelo {motor.modelo} no disponible")
        if modelos:
            print(f"[SUGERENCIA] Use uno de los modelos disponibles: {modelos[0]}")
        else:
            print("[SUGERENCIA] Instale un modelo con: ollama pull llama3.2")

    # Test 4: Test de clasificación simple
    print("\n4. Test de clasificación simple...")
    prompt_test = motor.generar_prompt_clasificacion(
        "Este es un manual de programación en Python que explica conceptos básicos de programación orientada a objetos",
        "manual_python.pdf"
    )

    if motor.verificar_modelo():
        resultado = motor.clasificar_con_ollama(prompt_test)
        if resultado:
            print("[OK] Test de clasificación exitoso")
            print(f"  Tema general: {resultado.get('tema_general')}")
            print(f"  Subtema: {resultado.get('subtema')}")
        else:
            print("[WARN] Test de clasificación falló")
    else:
        print("[SKIP] Test omitido - modelo no disponible")

    # Mostrar estadísticas
    print("\n5. Estadísticas:")
    stats = motor.obtener_estadisticas()
    for key, value in stats.items():
        print(f"  {key}: {value}")

    return True


if __name__ == "__main__":
    test_motor_ollama()