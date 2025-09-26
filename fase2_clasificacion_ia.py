#!/usr/bin/env python3
"""
FASE 2: CLASIFICACIÓN POR IA - PROGRAMA PRINCIPAL
================================================
Programa principal para la Fase 2 del Ecosistema de Gestión de Bibliotecas PDF.
Clasifica archivos PDF únicos usando IA local (OLLAMA) para generar categorías jerárquicas.

Funcionalidades:
- Clasificación automática usando OLLAMA local
- Procesamiento de lista de archivos únicos de Fase 1
- Clasificación de directorio completo
- Sin necesidad de API keys o tokens
- Manejo robusto de errores
- Generación de reportes en JSON y CSV
- Menú interactivo para diferentes opciones

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
"""

import os
import sys
import json
import time
import logging
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime
from colorama import init, Fore, Style

# Inicializar colorama para Windows
init()

# Verificar que el módulo de clasificación OLLAMA esté disponible
try:
    from motor_clasificacion_ollama import MotorClasificacionOLLAMA
except ImportError:
    print("ERROR: No se puede importar el motor OLLAMA")
    print("Asegúrese de que motor_clasificacion_ollama.py esté en el directorio actual")
    sys.exit(1)

# Importar sistema de logging
try:
    from ecosystem_logger import get_ecosystem_logger, log_info, log_debug, log_warning, log_error
except ImportError:
    print("WARNING: Sistema de logging no disponible - continuando sin logs")
    def get_ecosystem_logger(): return None
    def log_info(*args, **kwargs): pass
    def log_debug(*args, **kwargs): pass
    def log_warning(*args, **kwargs): pass
    def log_error(*args, **kwargs): pass


class GestorFase2:
    """
    Gestor principal para la Fase 2 usando OLLAMA local.

    Reemplaza completamente el sistema de APIs externas con OLLAMA local,
    manteniendo la misma funcionalidad pero sin limitaciones.
    """

    def __init__(self):
        # Inicializar sistema de logging
        self.eco_logger = get_ecosystem_logger()
        if self.eco_logger:
            self.logger = self.eco_logger.get_logger("fase2_clasificacion", level=logging.DEBUG, enable_console=False, enable_file=True)
            self.performance_logger = self.eco_logger.get_logger("fase2_performance", enable_console=False, enable_file=True)
            log_info("fase2_clasificacion", "[START] Iniciando GestorFase2 con OLLAMA")
        else:
            self.logger = None
            self.performance_logger = None

        # Variables de instancia
        self.motor_ollama = None
        self.resultados_clasificacion = []
        self.session_log = []
        self.directorio_entrada = None

        log_debug("fase2_clasificacion", "[OK] Inicialización completada con motor OLLAMA")

    def mostrar_banner(self):
        """Muestra el banner de inicio del programa."""
        banner = f"""
{Fore.GREEN}{Style.BRIGHT}================================================================
              ECOSISTEMA PDF - FASE 2: CLASIFICACIÓN IA (OLLAMA)
                    Clasificación Local Sin Límites con OLLAMA
================================================================{Style.RESET_ALL}

{Fore.WHITE}Esta versión usa OLLAMA local para clasificación:
✓ Sin límites de API ni cuotas
✓ Sin necesidad de API keys
✓ Procesamiento completamente local y privado
✓ Modelos open source de alta calidad{Style.RESET_ALL}
"""
        print(banner)

    def mostrar_menu_principal(self):
        """Muestra el menú principal de opciones de la Fase 2."""
        print(f"\n{Fore.GREEN}FASE 2 - MENÚ PRINCIPAL{Style.RESET_ALL}")
        print("="*50)
        print(f"{Fore.CYAN}1.{Style.RESET_ALL} Clasificar desde lista de archivos únicos (Fase 1)")
        print(f"{Fore.CYAN}2.{Style.RESET_ALL} Clasificar directorio completo")
        print(f"{Fore.CYAN}3.{Style.RESET_ALL} Clasificar archivo individual")
        print(f"{Fore.CYAN}4.{Style.RESET_ALL} Configurar OLLAMA y modelos")
        print(f"{Fore.CYAN}5.{Style.RESET_ALL} Ver estadísticas de sesión")
        print(f"{Fore.RED}0.{Style.RESET_ALL} Volver al menú anterior")

    def inicializar_motor_ollama(self, modelo: str = "gemma2") -> bool:
        """Inicializa el motor de clasificación OLLAMA."""
        try:
            log_info("fase2_clasificacion", f"[INICIO] Inicializando motor OLLAMA con modelo {modelo}")

            self.motor_ollama = MotorClasificacionOLLAMA(
                modelo=modelo,
                max_pages=5,
                max_chars=10000,
                enable_logging=True
            )

            # Verificar conexión
            if not self.motor_ollama.verificar_conexion():
                print(f"{Fore.RED}[ERROR] No se puede conectar a OLLAMA{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}[INFO] Asegúrese de que OLLAMA esté ejecutándose: http://localhost:11434{Style.RESET_ALL}")
                return False

            # Verificar modelo
            if not self.motor_ollama.verificar_modelo():
                print(f"{Fore.YELLOW}[WARN] Modelo {modelo} no disponible{Style.RESET_ALL}")

                # Listar modelos disponibles
                modelos = self.motor_ollama.listar_modelos_disponibles()
                if modelos:
                    print(f"{Fore.CYAN}[INFO] Modelos disponibles:{Style.RESET_ALL}")
                    for i, mod in enumerate(modelos, 1):
                        print(f"  {i}. {mod}")

                    try:
                        seleccion = input(f"{Fore.YELLOW}Seleccione modelo (1-{len(modelos)}) o Enter para continuar: {Style.RESET_ALL}").strip()
                        if seleccion and seleccion.isdigit():
                            idx = int(seleccion) - 1
                            if 0 <= idx < len(modelos):
                                nuevo_modelo = modelos[idx].split(':')[0]
                                self.motor_ollama.modelo = nuevo_modelo
                                print(f"{Fore.GREEN}[OK] Usando modelo: {nuevo_modelo}{Style.RESET_ALL}")
                    except:
                        pass
                else:
                    print(f"{Fore.YELLOW}[INFO] No hay modelos instalados. Instale uno con:{Style.RESET_ALL}")
                    print(f"  ollama pull llama3.2")
                    print(f"  ollama pull mistral")
                    return False

            print(f"{Fore.GREEN}[OK] Motor OLLAMA inicializado con modelo: {self.motor_ollama.modelo}{Style.RESET_ALL}")

            log_info("fase2_clasificacion", "[OK] Motor OLLAMA inicializado exitosamente",
                    modelo=self.motor_ollama.modelo)

            return True

        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error inicializando motor OLLAMA: {e}{Style.RESET_ALL}")
            log_error("fase2_clasificacion", "Error inicializando motor OLLAMA", e)
            return False

    def clasificar_desde_lista_fase1(self):
        """Clasifica archivos desde una lista generada por la Fase 1."""
        print(f"\n{Fore.CYAN}CLASIFICACIÓN DESDE LISTA DE FASE 1{Style.RESET_ALL}")
        print("Esta opción procesa la lista de archivos únicos generada por la Fase 1.")

        log_info("fase2_clasificacion", "[INICIO] Clasificación desde lista Fase 1")

        try:
            # Buscar archivos de lista de únicos
            current_dir = Path(__file__).parent
            lista_files = list(current_dir.glob("archivos_unicos_*.json"))

            if not lista_files:
                print(f"{Fore.RED}[ERROR] No se encontraron listas de archivos únicos{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}[INFO] Ejecute primero la Fase 1 para generar listas{Style.RESET_ALL}")
                return False

            # Ordenar por fecha (más reciente primero)
            lista_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)

            print(f"\n{Fore.GREEN}[OK] Encontradas {len(lista_files)} listas de archivos únicos{Style.RESET_ALL}")
            print("Listas disponibles (más recientes primero):")

            for i, lista_file in enumerate(lista_files[:5], 1):
                fecha_mod = datetime.fromtimestamp(lista_file.stat().st_mtime)
                print(f"  {i}. {lista_file.name} ({fecha_mod.strftime('%Y-%m-%d %H:%M:%S')})")

            # Seleccionar lista
            seleccion = input(f"\n{Fore.YELLOW}¿Usar la más reciente? (S/n): {Style.RESET_ALL}").strip().lower()

            if seleccion in ['n', 'no']:
                try:
                    indice = int(input(f"{Fore.YELLOW}Ingrese número de lista (1-{min(5, len(lista_files))}): {Style.RESET_ALL}")) - 1
                    if 0 <= indice < min(5, len(lista_files)):
                        lista_file = lista_files[indice]
                    else:
                        print(f"{Fore.RED}[ERROR] Índice inválido{Style.RESET_ALL}")
                        return False
                except ValueError:
                    print(f"{Fore.RED}[ERROR] Número inválido{Style.RESET_ALL}")
                    return False
            else:
                lista_file = lista_files[0]

            # Leer archivos de la lista JSON
            with open(lista_file, 'r', encoding='utf-8') as f:
                lista_data = json.load(f)

            # Extraer lista de archivos únicos
            if isinstance(lista_data, dict) and 'archivos_unicos' in lista_data:
                archivos = lista_data['archivos_unicos']
            elif isinstance(lista_data, list):
                archivos = lista_data
            else:
                print(f"{Fore.RED}[ERROR] Formato de archivo no reconocido{Style.RESET_ALL}")
                return False

            print(f"\n{Fore.CYAN}[OK] Cargados {len(archivos)} archivos de {lista_file.name}{Style.RESET_ALL}")

            # Procesar archivos
            return self._procesar_archivos(archivos, "lista_fase1")

        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error en clasificación desde lista: {e}{Style.RESET_ALL}")
            log_error("fase2_clasificacion", "Error en clasificación desde lista", e)
            return False

    def clasificar_directorio_completo(self):
        """Clasifica todos los PDFs en un directorio."""
        print(f"\n{Fore.CYAN}CLASIFICACIÓN DE DIRECTORIO COMPLETO{Style.RESET_ALL}")

        log_info("fase2_clasificacion", "[INICIO] Clasificación de directorio completo")

        try:
            # Solicitar directorio
            while True:
                directorio = input(f"\n{Fore.YELLOW}Ingrese la ruta del directorio: {Style.RESET_ALL}").strip()

                if not directorio:
                    print(f"{Fore.RED}[ERROR] Debe especificar un directorio{Style.RESET_ALL}")
                    continue

                directorio_path = Path(directorio)

                if not directorio_path.exists():
                    print(f"{Fore.RED}[ERROR] El directorio no existe{Style.RESET_ALL}")
                    continue

                if not directorio_path.is_dir():
                    print(f"{Fore.RED}[ERROR] La ruta no es un directorio{Style.RESET_ALL}")
                    continue

                # Buscar PDFs
                pdfs_encontrados = list(directorio_path.rglob("*.pdf"))
                if not pdfs_encontrados:
                    print(f"{Fore.YELLOW}[WARNING] No se encontraron archivos PDF{Style.RESET_ALL}")
                    continue

                print(f"{Fore.GREEN}[OK] Encontrados {len(pdfs_encontrados)} archivos PDF{Style.RESET_ALL}")
                break

            # Confirmar procesamiento
            print(f"\n{Fore.YELLOW}¿Procesar {len(pdfs_encontrados)} archivos? (s/n): {Style.RESET_ALL}", end="")
            confirmar = input().strip().lower()

            if confirmar not in ['s', 'si', 'sí', 'y', 'yes']:
                print(f"{Fore.YELLOW}[INFO] Operación cancelada{Style.RESET_ALL}")
                return False

            # Procesar archivos
            archivos_str = [str(pdf) for pdf in pdfs_encontrados]
            return self._procesar_archivos(archivos_str, "directorio_completo")

        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error en clasificación de directorio: {e}{Style.RESET_ALL}")
            log_error("fase2_clasificacion", "Error en clasificación de directorio", e)
            return False

    def clasificar_archivo_individual(self):
        """Clasifica un archivo PDF individual."""
        print(f"\n{Fore.CYAN}CLASIFICACIÓN DE ARCHIVO INDIVIDUAL{Style.RESET_ALL}")

        log_info("fase2_clasificacion", "[INICIO] Clasificación de archivo individual")

        try:
            # Solicitar archivo
            while True:
                archivo = input(f"\n{Fore.YELLOW}Ingrese la ruta del archivo PDF: {Style.RESET_ALL}").strip()

                if not archivo:
                    print(f"{Fore.RED}[ERROR] Debe especificar un archivo{Style.RESET_ALL}")
                    continue

                archivo_path = Path(archivo)

                if not archivo_path.exists():
                    print(f"{Fore.RED}[ERROR] El archivo no existe{Style.RESET_ALL}")
                    continue

                if not archivo_path.is_file():
                    print(f"{Fore.RED}[ERROR] La ruta no es un archivo{Style.RESET_ALL}")
                    continue

                if archivo_path.suffix.lower() != '.pdf':
                    print(f"{Fore.RED}[ERROR] El archivo no es un PDF{Style.RESET_ALL}")
                    continue

                break

            # Procesar archivo
            return self._procesar_archivos([str(archivo_path)], "archivo_individual")

        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error en clasificación individual: {e}{Style.RESET_ALL}")
            log_error("fase2_clasificacion", "Error en clasificación individual", e)
            return False

    def _procesar_archivos(self, archivos: List[str], tipo_procesamiento: str) -> bool:
        """Procesa una lista de archivos usando OLLAMA local."""
        if not self.motor_ollama:
            if not self.inicializar_motor_ollama():
                return False

        print(f"\n{Fore.CYAN}PROCESANDO ARCHIVOS CON OLLAMA...{Style.RESET_ALL}")

        start_time = time.time()
        resultados = []
        archivos_exitosos = 0
        archivos_fallidos = 0

        log_info("fase2_clasificacion", f"[INICIO] Procesamiento de {len(archivos)} archivos con OLLAMA",
                tipo=tipo_procesamiento, total_archivos=len(archivos))

        try:
            for i, archivo in enumerate(archivos, 1):
                print(f"\r{Fore.CYAN}Procesando: {i}/{len(archivos)} - {Path(archivo).name[:50]}...{Style.RESET_ALL}", end='', flush=True)

                log_debug("fase2_clasificacion", f"[PROCESO] Clasificando archivo {i}/{len(archivos)}: {Path(archivo).name}")

                # Clasificar con OLLAMA (sin límites ni restricciones)
                try:
                    log_debug("fase2_clasificacion", f"[INICIO] Iniciando clasificación de: {Path(archivo).name}")
                    resultado = self.motor_ollama.classify_single_pdf(archivo)

                    if resultado:
                        log_debug("fase2_clasificacion", f"[EXITO] Archivo clasificado: {Path(archivo).name}",
                                tema_general=resultado.get('tema_general', 'N/A'),
                                subtema=resultado.get('subtema', 'N/A'),
                                tema_especifico=resultado.get('tema_especifico', 'N/A'))
                        resultados.append(resultado)
                        archivos_exitosos += 1
                    else:
                        log_warning("fase2_clasificacion", f"[FALLO] No se pudo clasificar: {Path(archivo).name}")
                        archivos_fallidos += 1

                except Exception as e:
                    log_error("fase2_clasificacion", f"[ERROR] Error clasificando archivo: {Path(archivo).name}", error=str(e))
                    print(f"\n{Fore.RED}[ERROR] Error en {Path(archivo).name}: {e}{Style.RESET_ALL}")
                    archivos_fallidos += 1

                    # Continuar con el siguiente archivo
                    continue

            processing_time = time.time() - start_time

            print(f"\n\n{Fore.GREEN}[OK] CLASIFICACIÓN COMPLETADA{Style.RESET_ALL}")
            print(f"Archivos procesados exitosamente: {Fore.GREEN}{archivos_exitosos}{Style.RESET_ALL}")
            print(f"Archivos fallidos: {Fore.RED}{archivos_fallidos}{Style.RESET_ALL}")
            print(f"Tiempo de procesamiento: {Fore.CYAN}{processing_time:.2f}s{Style.RESET_ALL}")
            print(f"Velocidad promedio: {Fore.CYAN}{len(archivos)/processing_time:.2f} archivos/segundo{Style.RESET_ALL}")

            # Guardar resultados
            if resultados:
                self.resultados_clasificacion.extend(resultados)
                self._guardar_resultados(resultados, tipo_procesamiento)

            # Registrar en session log
            self.session_log.append({
                'timestamp': datetime.now().isoformat(),
                'action': f'clasificacion_{tipo_procesamiento}',
                'archivos_procesados': len(archivos),
                'archivos_exitosos': archivos_exitosos,
                'archivos_fallidos': archivos_fallidos,
                'tiempo_procesamiento': processing_time,
                'motor_usado': 'OLLAMA_LOCAL'
            })

            # Mostrar estadísticas del motor
            stats = self.motor_ollama.obtener_estadisticas()
            print(f"\nEstadísticas del motor OLLAMA:")
            print(f"  Modelo usado: {Fore.CYAN}{stats['modelo_usado']}{Style.RESET_ALL}")
            print(f"  Tasa de éxito: {Fore.GREEN}{stats['tasa_exito']:.1f}%{Style.RESET_ALL}")
            print(f"  Tiempo promedio por archivo: {Fore.CYAN}{stats['tiempo_promedio']:.2f}s{Style.RESET_ALL}")

            log_info("fase2_clasificacion", "[COMPLETADO] Procesamiento finalizado",
                    archivos_procesados=len(archivos),
                    archivos_exitosos=archivos_exitosos,
                    archivos_fallidos=archivos_fallidos,
                    tiempo_procesamiento=f"{processing_time:.2f}s",
                    motor_usado="OLLAMA_LOCAL")

            # Ofrecer ejecutar Fase 3 automáticamente
            if archivos_exitosos > 0:
                self._ofrecer_fase3_automatica(resultados, tipo_procesamiento)

            return True

        except Exception as e:
            print(f"\n{Fore.RED}[ERROR] Error durante procesamiento: {e}{Style.RESET_ALL}")
            log_error("fase2_clasificacion", "Error durante procesamiento de archivos", e)
            return False

    def _guardar_resultados(self, resultados: List[Dict], tipo: str):
        """Guarda los resultados de clasificación en archivos JSON y CSV."""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            base_filename = f"clasificacion_{tipo}_{timestamp}"

            log_debug("fase2_clasificacion", f"[GUARDADO] Guardando {len(resultados)} resultados",
                     tipo=tipo, base_filename=base_filename)

            # Guardar JSON
            json_file = Path(__file__).parent / f"{base_filename}.json"
            with open(json_file, 'w', encoding='utf-8') as f:
                json.dump(resultados, f, indent=2, ensure_ascii=False)

            # Guardar CSV
            csv_file = Path(__file__).parent / f"{base_filename}.csv"
            with open(csv_file, 'w', encoding='utf-8', newline='') as f:
                import csv
                writer = csv.writer(f)
                writer.writerow(['Archivo', 'Tema_General', 'Subtema', 'Tema_Especifico', 'Confianza', 'Motor_Usado', 'Modelo'])

                for resultado in resultados:
                    writer.writerow([
                        resultado.get('archivo', ''),
                        resultado.get('tema_general', ''),
                        resultado.get('subtema', ''),
                        resultado.get('tema_especifico', ''),
                        resultado.get('confidence_score', ''),
                        resultado.get('motor_usado', 'OLLAMA'),
                        resultado.get('modelo', '')
                    ])

            print(f"{Fore.GREEN}[OK] Resultados guardados:{Style.RESET_ALL}")
            print(f"  JSON: {json_file.name}")
            print(f"  CSV: {csv_file.name}")

            log_info("fase2_clasificacion", "[GUARDADO] Resultados guardados exitosamente",
                    archivos_guardados=len(resultados),
                    archivo_json=json_file.name,
                    archivo_csv=csv_file.name)

        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error guardando resultados: {e}{Style.RESET_ALL}")
            log_error("fase2_clasificacion", "Error guardando resultados", e)

    def _ofrecer_fase3_automatica(self, resultados: List[Dict], tipo_procesamiento: str):
        """Ofrece ejecutar automáticamente la Fase 3 después de completar la Fase 2."""
        try:
            print(f"\n{Fore.CYAN}{Style.BRIGHT}¿CONTINUAR CON FASE 3?{Style.RESET_ALL}")
            print("="*50)
            print(f"La clasificación con OLLAMA se ha completado exitosamente.")
            print(f"Archivos clasificados: {Fore.GREEN}{len(resultados)}{Style.RESET_ALL}")
            print()
            print(f"La Fase 3 puede:")
            print(f"  {Fore.CYAN}•{Style.RESET_ALL} Organizar los archivos en carpetas jerárquicas")
            print(f"  {Fore.CYAN}•{Style.RESET_ALL} Escribir metadatos en cada PDF")
            print(f"  {Fore.CYAN}•{Style.RESET_ALL} Crear estructura inteligente de biblioteca")
            print()

            respuesta = input(f"{Fore.YELLOW}¿Ejecutar Fase 3 automáticamente? (s/N): {Style.RESET_ALL}").strip().lower()

            if respuesta in ['s', 'si', 'sí', 'y', 'yes']:
                log_info("fase2_clasificacion", "[FASE3] Usuario acepta ejecutar Fase 3 automáticamente")
                print(f"\n{Fore.GREEN}[OK] Iniciando Fase 3...{Style.RESET_ALL}")

                try:
                    # Importar y ejecutar Fase 3
                    from fase3_organizacion_metadatos import GestorFase3

                    gestor_fase3 = GestorFase3()

                    # Buscar el archivo JSON más reciente generado
                    current_dir = Path(__file__).parent
                    json_files = list(current_dir.glob(f"clasificacion_{tipo_procesamiento}_*.json"))

                    if json_files:
                        # Usar el más reciente
                        json_files.sort(key=lambda x: x.stat().st_mtime, reverse=True)
                        json_file = json_files[0]

                        print(f"{Fore.CYAN}[INFO] Usando archivo de clasificación: {json_file.name}{Style.RESET_ALL}")

                        # Ejecutar organización directamente
                        resultado_fase3 = gestor_fase3._procesar_archivo_clasificacion(json_file)

                        if resultado_fase3:
                            print(f"\n{Fore.GREEN}{Style.BRIGHT}[OK] ¡ECOSISTEMA COMPLETO CON OLLAMA!{Style.RESET_ALL}")
                            print(f"  {Fore.GREEN}✓{Style.RESET_ALL} Fase 1: Duplicados detectados")
                            print(f"  {Fore.GREEN}✓{Style.RESET_ALL} Fase 2: Documentos clasificados con OLLAMA local")
                            print(f"  {Fore.GREEN}✓{Style.RESET_ALL} Fase 3: Biblioteca organizada")
                            log_info("fase2_clasificacion", "[COMPLETADO] Flujo Fase 2->3 ejecutado exitosamente")
                        else:
                            print(f"\n{Fore.YELLOW}[INFO] Fase 3 no se completó, pero Fase 2 fue exitosa{Style.RESET_ALL}")
                    else:
                        print(f"{Fore.RED}[ERROR] No se encontró el archivo JSON de clasificación{Style.RESET_ALL}")

                except ImportError:
                    print(f"{Fore.RED}[ERROR] No se puede importar la Fase 3{Style.RESET_ALL}")
                    print(f"{Fore.YELLOW}[INFO] Ejecute manualmente: python fase3_organizacion_metadatos.py{Style.RESET_ALL}")
                except Exception as e:
                    print(f"{Fore.RED}[ERROR] Error ejecutando Fase 3: {e}{Style.RESET_ALL}")
                    log_error("fase2_clasificacion", "Error en ejecución automática de Fase 3", e)

            else:
                print(f"\n{Fore.YELLOW}[INFO] Puede ejecutar la Fase 3 manualmente más tarde:{Style.RESET_ALL}")
                print(f"  python fase3_organizacion_metadatos.py")
                log_info("fase2_clasificacion", "[FASE3] Usuario omite ejecución automática de Fase 3")

        except Exception as e:
            log_error("fase2_clasificacion", "Error en oferta automática Fase 3", e)

    def configurar_ollama(self):
        """Configuración y diagnóstico de OLLAMA."""
        print(f"\n{Fore.GREEN}CONFIGURACIÓN Y DIAGNÓSTICO DE OLLAMA{Style.RESET_ALL}")
        print("="*60)

        try:
            # Crear motor temporal para diagnóstico
            motor_temp = MotorClasificacionOLLAMA()

            # Test 1: Conexión
            print(f"\n1. {Fore.CYAN}Verificando conexión a OLLAMA...{Style.RESET_ALL}")
            if motor_temp.verificar_conexion():
                print(f"   {Fore.GREEN}[OK] OLLAMA está funcionando en http://localhost:11434{Style.RESET_ALL}")
            else:
                print(f"   {Fore.RED}[ERROR] No se puede conectar a OLLAMA{Style.RESET_ALL}")
                print(f"   {Fore.YELLOW}[SOLUCIÓN] Verifique que OLLAMA esté ejecutándose{Style.RESET_ALL}")
                return False

            # Test 2: Modelos disponibles
            print(f"\n2. {Fore.CYAN}Modelos disponibles:{Style.RESET_ALL}")
            modelos = motor_temp.listar_modelos_disponibles()
            if modelos:
                for i, modelo in enumerate(modelos, 1):
                    print(f"   {i}. {modelo}")
            else:
                print(f"   {Fore.YELLOW}[INFO] No hay modelos instalados{Style.RESET_ALL}")
                print(f"   {Fore.YELLOW}[SOLUCIÓN] Instale un modelo con:{Style.RESET_ALL}")
                print(f"     ollama pull llama3.2")
                print(f"     ollama pull mistral")
                print(f"     ollama pull qwen2")

            # Test 3: Test de clasificación
            if modelos:
                print(f"\n3. {Fore.CYAN}Test de clasificación simple...{Style.RESET_ALL}")
                # Usar el primer modelo disponible
                motor_temp.modelo = modelos[0].split(':')[0]

                # Test simple
                prompt_test = motor_temp.generar_prompt_clasificacion(
                    "Este es un manual de programación en Python que explica conceptos básicos.",
                    "manual_python.pdf"
                )

                resultado = motor_temp.clasificar_con_ollama(prompt_test)
                if resultado:
                    print(f"   {Fore.GREEN}[OK] Test exitoso con modelo {motor_temp.modelo}{Style.RESET_ALL}")
                    print(f"   Resultado: {resultado.get('tema_general')} → {resultado.get('subtema')}")
                else:
                    print(f"   {Fore.YELLOW}[WARN] Test falló con modelo {motor_temp.modelo}{Style.RESET_ALL}")

            # Configuración del motor actual
            if self.motor_ollama:
                print(f"\n4. {Fore.CYAN}Configuración actual:{Style.RESET_ALL}")
                print(f"   Modelo: {self.motor_ollama.modelo}")
                print(f"   Máx. páginas: {self.motor_ollama.max_pages}")
                print(f"   Máx. caracteres: {self.motor_ollama.max_chars}")

                stats = self.motor_ollama.obtener_estadisticas()
                print(f"   Archivos procesados: {stats['archivos_procesados']}")
                print(f"   Tasa de éxito: {stats['tasa_exito']:.1f}%")

            return True

        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error en configuración: {e}{Style.RESET_ALL}")
            return False

    def mostrar_estadisticas_sesion(self):
        """Muestra estadísticas de la sesión actual."""
        if not self.session_log:
            print(f"\n{Fore.YELLOW}[INFO] No hay estadísticas registradas en esta sesión{Style.RESET_ALL}")
            return

        print(f"\n{Fore.GREEN}ESTADÍSTICAS DE SESIÓN{Style.RESET_ALL}")
        print("="*60)

        total_archivos = 0
        total_exitosos = 0
        total_fallidos = 0
        total_tiempo = 0

        for i, entrada in enumerate(self.session_log, 1):
            timestamp = entrada['timestamp'][:19].replace('T', ' ')
            accion = entrada['action'].replace('clasificacion_', '').replace('_', ' ').title()

            print(f"\n{i}. {timestamp} - {accion}")
            print(f"   Archivos procesados: {entrada['archivos_procesados']}")
            print(f"   Exitosos: {Fore.GREEN}{entrada['archivos_exitosos']}{Style.RESET_ALL}")
            print(f"   Fallidos: {Fore.RED}{entrada['archivos_fallidos']}{Style.RESET_ALL}")
            print(f"   Tiempo: {entrada['tiempo_procesamiento']:.2f}s")
            print(f"   Motor: {entrada.get('motor_usado', 'OLLAMA')}")

            total_archivos += entrada['archivos_procesados']
            total_exitosos += entrada['archivos_exitosos']
            total_fallidos += entrada['archivos_fallidos']
            total_tiempo += entrada['tiempo_procesamiento']

        print(f"\n{Fore.GREEN}TOTALES DE LA SESIÓN:{Style.RESET_ALL}")
        print(f"Total archivos procesados: {total_archivos}")
        print(f"Total exitosos: {Fore.GREEN}{total_exitosos}{Style.RESET_ALL}")
        print(f"Total fallidos: {Fore.RED}{total_fallidos}{Style.RESET_ALL}")
        print(f"Tiempo total: {total_tiempo:.2f}s")

        if total_archivos > 0:
            tasa_exito = (total_exitosos / total_archivos) * 100
            velocidad = total_archivos / total_tiempo if total_tiempo > 0 else 0
            print(f"Tasa de éxito: {Fore.CYAN}{tasa_exito:.1f}%{Style.RESET_ALL}")
            print(f"Velocidad promedio: {Fore.CYAN}{velocidad:.2f} archivos/segundo{Style.RESET_ALL}")

    def ejecutar(self):
        """Ejecuta el menú principal de la Fase 2."""
        session_start = time.time()
        log_info("fase2_clasificacion", "[INICIO] Ejecutando Fase 2 con menú interactivo")

        try:
            self.mostrar_banner()

            while True:
                self.mostrar_menu_principal()

                try:
                    opcion = input(f"\n{Fore.YELLOW}Seleccione una opción: {Style.RESET_ALL}").strip()

                    if opcion == "0":
                        print(f"{Fore.YELLOW}[INFO] Regresando al menú anterior{Style.RESET_ALL}")
                        return True

                    elif opcion == "1":
                        print(f"\n{Fore.CYAN}Ejecutando clasificación desde lista Fase 1...{Style.RESET_ALL}")
                        if self.clasificar_desde_lista_fase1():
                            print(f"\n{Fore.GREEN}[OK] Clasificación desde lista terminada exitosamente{Style.RESET_ALL}")
                        else:
                            print(f"\n{Fore.YELLOW}[WARNING] La clasificación no se completó correctamente{Style.RESET_ALL}")

                    elif opcion == "2":
                        print(f"\n{Fore.CYAN}Ejecutando clasificación de directorio...{Style.RESET_ALL}")
                        if self.clasificar_directorio_completo():
                            print(f"\n{Fore.GREEN}[OK] Clasificación de directorio terminada exitosamente{Style.RESET_ALL}")
                        else:
                            print(f"\n{Fore.YELLOW}[WARNING] La clasificación no se completó correctamente{Style.RESET_ALL}")

                    elif opcion == "3":
                        print(f"\n{Fore.CYAN}Ejecutando clasificación individual...{Style.RESET_ALL}")
                        if self.clasificar_archivo_individual():
                            print(f"\n{Fore.GREEN}[OK] Clasificación individual terminada exitosamente{Style.RESET_ALL}")
                        else:
                            print(f"\n{Fore.YELLOW}[WARNING] La clasificación no se completó correctamente{Style.RESET_ALL}")

                    elif opcion == "4":
                        self.configurar_ollama()

                    elif opcion == "5":
                        self.mostrar_estadisticas_sesion()

                    else:
                        print(f"{Fore.RED}[ERROR] Opción inválida{Style.RESET_ALL}")

                    if opcion in ['1', '2', '3', '4', '5']:
                        input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

                except KeyboardInterrupt:
                    print(f"\n{Fore.YELLOW}[INFO] Operación interrumpida{Style.RESET_ALL}")
                    break

            session_time = time.time() - session_start
            log_info("fase2_clasificacion", f"[FIN] Sesión completada en {session_time:.2f}s")
            return True

        except Exception as e:
            session_time = time.time() - session_start
            print(f"\n{Fore.RED}[ERROR] Error inesperado: {e}{Style.RESET_ALL}")
            log_error("fase2_clasificacion", f"Error inesperado después de {session_time:.2f}s", e)
            return False


def main():
    """Función principal del programa."""
    gestor = GestorFase2()

    if gestor.ejecutar():
        print(f"\n{Fore.GREEN}[OK] Fase 2 completada exitosamente!{Style.RESET_ALL}")
        return True
    else:
        print(f"\n{Fore.RED}[ERROR] La Fase 2 no se completó correctamente{Style.RESET_ALL}")
        return False


if __name__ == "__main__":
    if main():
        sys.exit(0)
    else:
        sys.exit(1)