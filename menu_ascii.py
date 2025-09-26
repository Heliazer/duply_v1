#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ECOSISTEMA DE GESTION DE BIBLIOTECAS PDF - MENU PRINCIPAL (ASCII)
================================================================
Programa principal con menu interactivo para gestionar bibliotecas PDF.
Version ASCII compatible con Windows.

Funcionalidades integradas:
- Fase 1: Deteccion y gestion de duplicados
- Fase 2: Clasificacion por IA local con OLLAMA
- Fase 3: Organizacion y metadatos (proximamente)
- Utilidades y configuracion

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
Version: 1.0
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any

# Configuracion de colores para la terminal
try:
    from colorama import init, Fore, Style, Back
    init(autoreset=True)
    COLORS_AVAILABLE = True
except ImportError:
    COLORS_AVAILABLE = False
    # Definir colores vacios si colorama no esta disponible
    class Fore:
        RED = GREEN = YELLOW = CYAN = MAGENTA = BLUE = WHITE = LIGHTBLUE_EX = LIGHTGREEN_EX = ""
    class Style:
        BRIGHT = RESET_ALL = DIM = ""
    class Back:
        RED = GREEN = YELLOW = BLUE = ""


class EcosistemaPDFMenu:
    """
    Clase principal del menu interactivo del Ecosistema PDF.

    Proporciona una interfaz unificada para acceder a todas las funcionalidades
    del sistema de gestion de bibliotecas PDF.
    """

    def __init__(self):
        self.version = "1.0"
        self.config_file = Path(__file__).parent / "ecosystem_config.json"
        self.config = self.cargar_configuracion()
        self.session_data = {
            'inicio_sesion': datetime.now().isoformat(),
            'operaciones_realizadas': []
        }

    def cargar_configuracion(self) -> Dict[str, Any]:
        """Carga la configuracion del ecosistema desde archivo JSON."""
        config_default = {
            'ultimo_directorio': '',
            'directorio_preferido_salida': '',
            'metodo_deteccion_preferido': 'hybrid',
            'usar_colores': COLORS_AVAILABLE,
            'ollama_configurado': False,
            'historial_directorios': []
        }

        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # Combinar con valores por defecto
                    for key, value in config_default.items():
                        if key not in config:
                            config[key] = value
                    return config
            except Exception:
                pass

        return config_default

    def guardar_configuracion(self):
        """Guarda la configuracion actual en archivo JSON."""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Advertencia: No se pudo guardar la configuracion: {e}")

    def mostrar_banner_principal(self):
        """Muestra el banner principal del ecosistema."""
        ancho = 80
        print(f"\n{Fore.CYAN}{Style.BRIGHT}{'='*ancho}")
        print(f"{' '*15}ECOSISTEMA DE GESTION DE BIBLIOTECAS PDF")
        print(f"{' '*25}Version {self.version}")
        print(f"{'='*ancho}{Style.RESET_ALL}")

        print(f"Transforme su biblioteca PDF desorganizada en una coleccion inteligente")
        print(f"Deteccion de duplicados + Clasificacion por IA + Organizacion automatica\n")

    def mostrar_estado_sistema(self):
        """Muestra el estado actual del sistema."""
        print(f"{Fore.YELLOW}{Style.BRIGHT}ESTADO DEL SISTEMA{Style.RESET_ALL}")
        print("-"*50)

        # Estado de configuracion
        config_status = f"{Fore.GREEN}[OK] Configurado{Style.RESET_ALL}" if self.config.get('api_keys_configuradas') else f"{Fore.YELLOW}[!] Pendiente{Style.RESET_ALL}"
        print(f"API Keys (Gemini):     {config_status}")

        # Ultimo directorio usado
        ultimo_dir = self.config.get('ultimo_directorio', 'Ninguno')
        if ultimo_dir and ultimo_dir != 'Ninguno':
            print(f"Ultimo directorio:     {Fore.CYAN}{ultimo_dir}{Style.RESET_ALL}")
        else:
            print(f"Ultimo directorio:     {Fore.YELLOW}Ninguno{Style.RESET_ALL}")

        # Metodo preferido
        metodo = self.config.get('metodo_deteccion_preferido', 'hybrid')
        print(f"Metodo de deteccion:   {Fore.CYAN}{metodo.title()}{Style.RESET_ALL}")

        # Colores disponibles
        colores_status = f"{Fore.GREEN}Habilitados{Style.RESET_ALL}" if COLORS_AVAILABLE else f"{Fore.YELLOW}No disponibles{Style.RESET_ALL}"
        print(f"Colores terminal:      {colores_status}")

        print()

    def mostrar_menu_principal(self):
        """Muestra el menu principal de opciones."""
        print(f"{Fore.CYAN}{Style.BRIGHT}MENU PRINCIPAL{Style.RESET_ALL}")
        print("-"*50)
        print(f"{Fore.WHITE}FLUJO COMPLETO:{Style.RESET_ALL}")
        print(f"  {Fore.LIGHTGREEN_EX}1.{Style.RESET_ALL} Ejecutar flujo completo (Fases 1->2->3)")
        print()

        print(f"{Fore.WHITE}FASES INDIVIDUALES:{Style.RESET_ALL}")
        print(f"  {Fore.LIGHTBLUE_EX}2.{Style.RESET_ALL} Fase 1: Deteccion de duplicados")
        print(f"  {Fore.LIGHTBLUE_EX}3.{Style.RESET_ALL} Fase 2: Clasificacion por IA {Fore.GREEN}[DISPONIBLE]{Style.RESET_ALL}")
        print(f"  {Fore.LIGHTBLUE_EX}3b.{Style.RESET_ALL} Fase 2: Clasificacion con OLLAMA {Fore.CYAN}[LOCAL - SIN LIMITES]{Style.RESET_ALL}")
        print(f"  {Fore.LIGHTBLUE_EX}4.{Style.RESET_ALL} Fase 3: Organizacion y metadatos {Fore.GREEN}[DISPONIBLE]{Style.RESET_ALL}")
        print()

        print(f"{Fore.WHITE}UTILIDADES:{Style.RESET_ALL}")
        print(f"  {Fore.MAGENTA}5.{Style.RESET_ALL} Configuracion del sistema")
        print(f"  {Fore.MAGENTA}6.{Style.RESET_ALL} Ver historial de operaciones")
        print(f"  {Fore.MAGENTA}7.{Style.RESET_ALL} Ayuda y documentacion")
        print()

        print(f"  {Fore.RED}0.{Style.RESET_ALL} Salir")
        print()

    def ejecutar_flujo_completo(self):
        """Ejecuta el flujo completo de las tres fases."""
        print(f"\n{Fore.GREEN}{Style.BRIGHT}FLUJO COMPLETO - FASES 1->2->3{Style.RESET_ALL}")
        print("="*60)
        print("Este proceso ejecutara las tres fases secuencialmente:")
        print(f"  1. {Fore.CYAN}Deteccion de duplicados{Style.RESET_ALL}")
        print(f"  2. {Fore.CYAN}Clasificacion por IA{Style.RESET_ALL}")
        print(f"  3. {Fore.CYAN}Organizacion y metadatos{Style.RESET_ALL}")
        print()

        continuar = input(f"{Fore.YELLOW}¿Desea continuar? (S/n): {Style.RESET_ALL}").lower()
        if continuar in ['n', 'no']:
            print(f"{Fore.YELLOW}Operacion cancelada{Style.RESET_ALL}")
            return

        # Ejecutar Fase 1
        print(f"\n{Fore.CYAN}[1/3] Ejecutando Fase 1: Deteccion de duplicados...{Style.RESET_ALL}")
        resultado_fase1 = self.ejecutar_fase1()

        if not resultado_fase1:
            print(f"\n{Fore.RED}[ERROR] Error en la Fase 1 - Flujo interrumpido{Style.RESET_ALL}")
            input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")
            return

        # Ejecutar Fase 2
        print(f"\n{Fore.CYAN}[2/3] Ejecutando Fase 2: Clasificacion por IA...{Style.RESET_ALL}")
        resultado_fase2 = self.ejecutar_fase2()

        # Ejecutar Fase 3
        if resultado_fase1 and resultado_fase2:
            print(f"\n{Fore.CYAN}[3/3] Ejecutando Fase 3: Organizacion fisica y metadatos...{Style.RESET_ALL}")
            resultado_fase3 = self.ejecutar_fase3()
        else:
            resultado_fase3 = False

        # Resumen final
        if resultado_fase1 and resultado_fase2 and resultado_fase3:
            self.session_data['operaciones_realizadas'].append({
                'timestamp': datetime.now().isoformat(),
                'operacion': 'flujo_completo',
                'fases_completadas': [1, 2, 3],
                'estado': 'exitoso'
            })
            print(f"\n{Fore.GREEN}{Style.BRIGHT}[OK] ¡FLUJO COMPLETO EJECUTADO EXITOSAMENTE!{Style.RESET_ALL}")
            print(f"{Fore.GREEN}✓ Fase 1: Duplicados detectados y gestionados{Style.RESET_ALL}")
            print(f"{Fore.GREEN}✓ Fase 2: Documentos clasificados por IA{Style.RESET_ALL}")
            print(f"{Fore.GREEN}✓ Fase 3: Biblioteca organizada y con metadatos{Style.RESET_ALL}")
            print(f"\n{Fore.CYAN}¡Su biblioteca PDF ha sido completamente transformada!{Style.RESET_ALL}")
        else:
            print(f"\n{Fore.YELLOW}[INFO] Flujo parcialmente completado{Style.RESET_ALL}")
            if resultado_fase1:
                print(f"{Fore.GREEN}✓ Fase 1: Completada{Style.RESET_ALL}")
            if resultado_fase2:
                print(f"{Fore.GREEN}✓ Fase 2: Completada{Style.RESET_ALL}")
            if resultado_fase3:
                print(f"{Fore.GREEN}✓ Fase 3: Completada{Style.RESET_ALL}")
            if not resultado_fase2:
                print(f"{Fore.RED}✗ Fase 2: No completada{Style.RESET_ALL}")
            if not resultado_fase3 and resultado_fase2:
                print(f"{Fore.RED}✗ Fase 3: No completada{Style.RESET_ALL}")

        input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

    def ejecutar_fase1(self):
        """Ejecuta la Fase 1: Deteccion de duplicados."""
        print(f"\n{Fore.BLUE}{Style.BRIGHT}FASE 1: DETECCION DE DUPLICADOS{Style.RESET_ALL}")
        print("="*60)

        try:
            # Importar y ejecutar la Fase 1
            from fase1_deteccion_duplicados import GestorFase1

            gestor = GestorFase1()
            resultado = gestor.ejecutar()

            if resultado:
                # Actualizar configuracion con el ultimo directorio usado
                if hasattr(gestor, 'directorio_entrada') and gestor.directorio_entrada:
                    self.config['ultimo_directorio'] = gestor.directorio_entrada

                    # Agregar al historial si no existe
                    historial = self.config.get('historial_directorios', [])
                    if gestor.directorio_entrada not in historial:
                        historial.append(gestor.directorio_entrada)
                        if len(historial) > 10:  # Mantener solo los ultimos 10
                            historial = historial[-10:]
                        self.config['historial_directorios'] = historial

                    self.guardar_configuracion()

                self.session_data['operaciones_realizadas'].append({
                    'timestamp': datetime.now().isoformat(),
                    'operacion': 'fase1_duplicados',
                    'directorio': getattr(gestor, 'directorio_entrada', 'desconocido'),
                    'estado': 'exitoso'
                })

            return resultado

        except ImportError as e:
            print(f"{Fore.RED}[ERROR] No se puede importar el modulo de la Fase 1{Style.RESET_ALL}")
            print(f"{Fore.RED}Detalles: {e}{Style.RESET_ALL}")
            input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")
            return False
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error inesperado en la Fase 1: {e}{Style.RESET_ALL}")
            input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")
            return False

    def ejecutar_fase2(self):
        """Ejecuta la Fase 2: Clasificacion por IA."""
        print(f"\n{Fore.BLUE}{Style.BRIGHT}FASE 2: CLASIFICACION POR IA{Style.RESET_ALL}")
        print("="*60)

        try:
            # Importar y ejecutar la Fase 2
            from fase2_clasificacion_ia import GestorFase2

            gestor = GestorFase2()
            resultado = gestor.ejecutar()

            if resultado:
                self.session_data['operaciones_realizadas'].append({
                    'timestamp': datetime.now().isoformat(),
                    'operacion': 'fase2_clasificacion_ia',
                    'estado': 'exitoso'
                })
                print(f"\n{Fore.GREEN}[OK] Fase 2 completada exitosamente{Style.RESET_ALL}")
            else:
                print(f"\n{Fore.YELLOW}[INFO] Fase 2 no se completo o fue cancelada{Style.RESET_ALL}")

            return resultado

        except ImportError as e:
            print(f"{Fore.RED}[ERROR] No se puede importar el modulo de la Fase 2{Style.RESET_ALL}")
            print(f"{Fore.RED}Detalles: {e}{Style.RESET_ALL}")
            print(f"\n{Fore.YELLOW}Para usar la Fase 2 instale las dependencias:{Style.RESET_ALL}")
            print(f"  pip install PyMuPDF google-generativeai python-dotenv")
            input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")
            return False
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error inesperado en la Fase 2: {e}{Style.RESET_ALL}")
            input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")
            return False

    def ejecutar_fase2_ollama(self):
        """Ejecuta la Fase 2: Clasificacion por IA con OLLAMA local."""
        print(f"\n{Fore.BLUE}{Style.BRIGHT}FASE 2: CLASIFICACION CON OLLAMA LOCAL{Style.RESET_ALL}")
        print("="*60)
        print(f"{Fore.CYAN}Ventajas de OLLAMA:{Style.RESET_ALL}")
        print(f"  • {Fore.GREEN}Sin límites de API ni cuotas{Style.RESET_ALL}")
        print(f"  • {Fore.GREEN}Procesamiento completamente local{Style.RESET_ALL}")
        print(f"  • {Fore.GREEN}Sin dependencias de Internet{Style.RESET_ALL}")
        print(f"  • {Fore.GREEN}Sin rotaciones ni delays{Style.RESET_ALL}")
        print()

        try:
            # Importar y ejecutar la Fase 2 con OLLAMA
            from fase2_clasificacion_ollama import GestorFase2OLLAMA

            gestor = GestorFase2OLLAMA()

            # Verificar que OLLAMA esté funcionando
            if not gestor.inicializar_motor_ollama():
                print(f"\n{Fore.RED}[ERROR] OLLAMA no está disponible o configurado{Style.RESET_ALL}")
                print(f"{Fore.YELLOW}[SOLUCIÓN] Verificar que OLLAMA esté instalado y funcionando:{Style.RESET_ALL}")
                print(f"  1. Instalar OLLAMA: https://ollama.com/")
                print(f"  2. Iniciar servicio: ollama serve")
                print(f"  3. Instalar modelo: ollama pull llama3.2")
                input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")
                return False

            # Ejecutar el menú interactivo de OLLAMA
            gestor.ejecutar()

            self.session_data['operaciones_realizadas'].append({
                'timestamp': datetime.now().isoformat(),
                'operacion': 'fase2_clasificacion_ollama',
                'estado': 'completado'
            })

            print(f"\n{Fore.GREEN}[OK] Sesión OLLAMA completada{Style.RESET_ALL}")
            return True

        except ImportError as e:
            print(f"\n{Fore.RED}[ERROR] No se pudo importar Fase 2 OLLAMA{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}[INFO] Verificar que motor_clasificacion_ollama.py y fase2_clasificacion_ollama.py estén disponibles{Style.RESET_ALL}")
            print(f"{Fore.RED}Detalles: {e}{Style.RESET_ALL}")
            input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")
            return False
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error inesperado en la Fase 2 OLLAMA: {e}{Style.RESET_ALL}")
            input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")
            return False

    def ejecutar_fase3(self):
        """Ejecuta la Fase 3: Organización física y metadatos."""
        print(f"\n{Fore.BLUE}{Style.BRIGHT}FASE 3: ORGANIZACION Y METADATOS{Style.RESET_ALL}")
        print("="*60)

        try:
            # Importar y ejecutar la Fase 3
            from fase3_organizacion_metadatos import GestorFase3

            gestor = GestorFase3()
            resultado = gestor.ejecutar()

            if resultado:
                self.session_data['operaciones_realizadas'].append({
                    'timestamp': datetime.now().isoformat(),
                    'operacion': 'fase3_organizacion_metadatos',
                    'estado': 'exitoso'
                })
                print(f"\n{Fore.GREEN}[OK] Fase 3 completada exitosamente{Style.RESET_ALL}")
            else:
                print(f"\n{Fore.YELLOW}[INFO] Fase 3 no se completo o fue cancelada{Style.RESET_ALL}")

            return resultado

        except ImportError as e:
            print(f"{Fore.RED}[ERROR] No se puede importar el modulo de la Fase 3{Style.RESET_ALL}")
            print(f"{Fore.RED}Detalles: {e}{Style.RESET_ALL}")
            print(f"\n{Fore.YELLOW}Para usar la Fase 3 instale las dependencias:{Style.RESET_ALL}")
            print(f"  pip install PyPDF2")
            input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")
            return False
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error inesperado en la Fase 3: {e}{Style.RESET_ALL}")
            input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")
            return False

    def mostrar_configuracion(self):
        """Muestra y permite modificar la configuracion del sistema."""
        while True:
            print(f"\n{Fore.MAGENTA}{Style.BRIGHT}CONFIGURACION DEL SISTEMA{Style.RESET_ALL}")
            print("="*60)

            print("CONFIGURACION ACTUAL:")
            print(f"  1. API Keys Gemini:        {self._estado_api_keys()}")
            print(f"  2. Directorio preferido:   {self.config.get('directorio_preferido_salida', 'No configurado')}")
            print(f"  3. Metodo de deteccion:    {self.config.get('metodo_deteccion_preferido', 'hybrid').title()}")
            print(f"  4. Usar colores:           {'Si' if self.config.get('usar_colores') else 'No'}")
            print()

            print("OPCIONES:")
            print(f"  {Fore.CYAN}1.{Style.RESET_ALL} Configurar API Keys de Google Gemini")
            print(f"  {Fore.CYAN}2.{Style.RESET_ALL} Establecer directorio preferido de salida")
            print(f"  {Fore.CYAN}3.{Style.RESET_ALL} Cambiar metodo de deteccion de duplicados")
            print(f"  {Fore.CYAN}4.{Style.RESET_ALL} Alternar uso de colores")
            print(f"  {Fore.CYAN}5.{Style.RESET_ALL} Limpiar historial y configuracion")
            print(f"  {Fore.RED}0.{Style.RESET_ALL} Volver al menu principal")
            print()

            opcion = input(f"{Fore.CYAN}Seleccione una opcion (0-5): {Style.RESET_ALL}").strip()

            if opcion == "0":
                break
            elif opcion == "1":
                self._configurar_api_keys()
            elif opcion == "2":
                self._configurar_directorio_salida()
            elif opcion == "3":
                self._configurar_metodo_deteccion()
            elif opcion == "4":
                self._alternar_colores()
            elif opcion == "5":
                self._limpiar_configuracion()
            else:
                print(f"{Fore.RED}[ERROR] Opcion invalida{Style.RESET_ALL}")
                input(f"{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

    def _estado_api_keys(self) -> str:
        """Retorna el estado de las API keys."""
        # Verificar si hay archivo .env con API keys
        env_file = Path(__file__).parent / ".env"
        if env_file.exists():
            try:
                with open(env_file, 'r') as f:
                    contenido = f.read()
                    if 'API_' in contenido or 'GOOGLE_API_KEY' in contenido:
                        return f"{Fore.GREEN}[OK] Configuradas{Style.RESET_ALL}"
            except:
                pass

        if self.config.get('api_keys_configuradas'):
            return f"{Fore.GREEN}[OK] Configuradas{Style.RESET_ALL}"
        else:
            return f"{Fore.YELLOW}[!] No configuradas{Style.RESET_ALL}"

    def _configurar_api_keys(self):
        """Configura las API keys de Google Gemini."""
        print(f"\n{Fore.CYAN}CONFIGURACION DE API KEYS - GOOGLE GEMINI{Style.RESET_ALL}")
        print("-"*50)
        print("Para usar la clasificacion por IA necesita API keys de Google Gemini")
        print("Obtengalas en: https://makersuite.google.com/app/apikey")
        print()

        api_key_principal = input("API Key principal: ").strip()
        if not api_key_principal:
            print(f"{Fore.YELLOW}No se configuro ninguna API key{Style.RESET_ALL}")
            input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")
            return

        # Crear archivo .env
        env_file = Path(__file__).parent / ".env"
        contenido = "# Configuracion de API Keys para Google Gemini\n"
        contenido += f"GOOGLE_API_KEY={api_key_principal}\n"

        try:
            with open(env_file, 'w', encoding='utf-8') as f:
                f.write(contenido)

            self.config['api_keys_configuradas'] = True
            self.guardar_configuracion()

            print(f"{Fore.GREEN}[OK] API Key configurada exitosamente{Style.RESET_ALL}")

        except Exception as e:
            print(f"{Fore.RED}[ERROR] Error creando archivo .env: {e}{Style.RESET_ALL}")

        input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

    def _configurar_directorio_salida(self):
        """Configura el directorio preferido de salida."""
        print(f"\n{Fore.CYAN}DIRECTORIO PREFERIDO DE SALIDA{Style.RESET_ALL}")
        print("-"*40)

        actual = self.config.get('directorio_preferido_salida', '')
        if actual:
            print(f"Actual: {Fore.CYAN}{actual}{Style.RESET_ALL}")

        nuevo = input("Nuevo directorio (Enter para no cambiar): ").strip()

        if nuevo:
            if Path(nuevo).exists():
                self.config['directorio_preferido_salida'] = nuevo
                self.guardar_configuracion()
                print(f"{Fore.GREEN}[OK] Directorio configurado{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}[ERROR] El directorio no existe{Style.RESET_ALL}")

        input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

    def _configurar_metodo_deteccion(self):
        """Configura el metodo de deteccion de duplicados."""
        metodos = {
            '1': ('hybrid', 'Hibrido (tamaño + hash) - Recomendado'),
            '2': ('hash', 'Hash MD5 completo'),
            '3': ('size', 'Solo por tamaño'),
            '4': ('name', 'Solo por nombre')
        }

        print(f"\n{Fore.CYAN}METODO DE DETECCION DE DUPLICADOS{Style.RESET_ALL}")
        print("-"*45)

        actual = self.config.get('metodo_deteccion_preferido', 'hybrid')
        print(f"Metodo actual: {Fore.CYAN}{actual.title()}{Style.RESET_ALL}")
        print()

        for key, (valor, desc) in metodos.items():
            marca = f"{Fore.GREEN}[*]{Style.RESET_ALL}" if valor == actual else "[ ]"
            print(f"  {marca} {key}. {desc}")

        opcion = input(f"\n{Fore.CYAN}Seleccione metodo (1-4): {Style.RESET_ALL}").strip()

        if opcion in metodos:
            nuevo_metodo = metodos[opcion][0]
            self.config['metodo_deteccion_preferido'] = nuevo_metodo
            self.guardar_configuracion()
            print(f"{Fore.GREEN}[OK] Metodo configurado: {nuevo_metodo.title()}{Style.RESET_ALL}")

        input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

    def _alternar_colores(self):
        """Alterna el uso de colores en la terminal."""
        actual = self.config.get('usar_colores', True)
        nuevo = not actual
        self.config['usar_colores'] = nuevo
        self.guardar_configuracion()

        estado = "habilitados" if nuevo else "deshabilitados"
        print(f"{Fore.GREEN}[OK] Colores {estado}{Style.RESET_ALL}")
        input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

    def _limpiar_configuracion(self):
        """Limpia la configuracion y el historial."""
        print(f"\n{Fore.RED}[!] LIMPIAR CONFIGURACION{Style.RESET_ALL}")
        print("-"*30)
        print("Esto eliminara:")
        print("  • Historial de directorios")
        print("  • Configuraciones personalizadas")
        print("  • NO eliminara las API keys")

        confirmar = input(f"\n{Fore.YELLOW}¿Esta seguro? (escriba 'CONFIRMAR'): {Style.RESET_ALL}")

        if confirmar == "CONFIRMAR":
            self.config = self.cargar_configuracion()  # Restaurar valores por defecto
            self.config['historial_directorios'] = []
            self.guardar_configuracion()
            print(f"{Fore.GREEN}[OK] Configuracion limpiada{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}Operacion cancelada{Style.RESET_ALL}")

        input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

    def mostrar_historial(self):
        """Muestra el historial de operaciones."""
        print(f"\n{Fore.MAGENTA}{Style.BRIGHT}HISTORIAL DE OPERACIONES{Style.RESET_ALL}")
        print("="*60)

        # Historial de la sesion actual
        if self.session_data['operaciones_realizadas']:
            print(f"SESION ACTUAL (iniciada: {self.session_data['inicio_sesion'][:19]}):")
            for i, op in enumerate(self.session_data['operaciones_realizadas'], 1):
                timestamp = op['timestamp'][:19]
                operacion = op['operacion']
                estado = op.get('estado', 'desconocido')
                estado_color = Fore.GREEN if estado == 'exitoso' else Fore.RED
                print(f"  {i}. {timestamp} - {operacion} ({estado_color}{estado}{Style.RESET_ALL})")
        else:
            print(f"{Fore.YELLOW}No hay operaciones en la sesion actual{Style.RESET_ALL}")

        print()

        # Historial de directorios
        historial = self.config.get('historial_directorios', [])
        if historial:
            print("DIRECTORIOS RECIENTES:")
            for i, directorio in enumerate(historial[-5:], 1):  # Mostrar ultimos 5
                print(f"  {i}. {Fore.CYAN}{directorio}{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}No hay directorios en el historial{Style.RESET_ALL}")

        input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

    def mostrar_ayuda(self):
        """Muestra la ayuda y documentacion."""
        print(f"\n{Fore.MAGENTA}{Style.BRIGHT}AYUDA Y DOCUMENTACION{Style.RESET_ALL}")
        print("="*60)

        print("DESCRIPCION DEL ECOSISTEMA:")
        print("Este sistema transforma bibliotecas PDF desorganizadas en colecciones")
        print("inteligentes y estructuradas mediante un proceso de 3 fases:")
        print()

        print(f"{Fore.CYAN}FASE 1 - DETECCION DE DUPLICADOS:{Style.RESET_ALL}")
        print("  • Escanea directorios buscando archivos PDF duplicados")
        print("  • Usa metodo hibrido (tamaño + hash) para maxima eficiencia")
        print("  • Permite gestionar duplicados: eliminar, mover a cuarentena")
        print("  • Genera lista de archivos unicos para la siguiente fase")
        print()

        print(f"{Fore.CYAN}FASE 2 - CLASIFICACION POR IA [DISPONIBLE]:{Style.RESET_ALL}")
        print("  • Analiza el contenido de PDFs con Google Gemini")
        print("  • Clasifica en jerarquias: Tema General -> Subtema -> Especifico")
        print("  • Genera reportes detallados de clasificacion")
        print("  • Rotacion automatica de API keys para alta disponibilidad")
        print()

        print(f"{Fore.CYAN}FASE 3 - ORGANIZACION Y METADATOS [DISPONIBLE]:{Style.RESET_ALL}")
        print("  • Organiza fisicamente los PDFs en estructura de carpetas")
        print("  • Escribe metadatos (keywords) directamente en los PDFs")
        print("  • Hace los archivos auto-descriptivos y portables")
        print("  • Integracion automatica con resultados de Fase 2")
        print()

        print("ARCHIVOS IMPORTANTES:")
        print("  • menu_ascii.py - Este programa principal")
        print("  • fase1_deteccion_duplicados.py - Modulo de Fase 1")
        print("  • .env - Configuracion de API keys")
        print("  • ecosystem_config.json - Configuracion del sistema")

        input(f"\n{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

    def ejecutar_menu(self):
        """Ejecuta el bucle principal del menu."""
        try:
            while True:
                # Limpiar pantalla (compatible con Windows y Unix)
                os.system('cls' if os.name == 'nt' else 'clear')

                self.mostrar_banner_principal()
                self.mostrar_estado_sistema()
                self.mostrar_menu_principal()

                opcion = input(f"{Fore.CYAN}{Style.BRIGHT}>> Seleccione una opcion (0-7, 3b): {Style.RESET_ALL}").strip()

                if opcion == "0":
                    self._salir_programa()
                    break
                elif opcion == "1":
                    self.ejecutar_flujo_completo()
                elif opcion == "2":
                    self.ejecutar_fase1()
                elif opcion == "3":
                    self.ejecutar_fase2()
                elif opcion == "3b":
                    self.ejecutar_fase2_ollama()
                elif opcion == "4":
                    self.ejecutar_fase3()
                elif opcion == "5":
                    self.mostrar_configuracion()
                elif opcion == "6":
                    self.mostrar_historial()
                elif opcion == "7":
                    self.mostrar_ayuda()
                else:
                    print(f"{Fore.RED}[ERROR] Opcion invalida. Seleccione: 0-7 o 3b.{Style.RESET_ALL}")
                    input(f"{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}[!] Interrupcion por teclado detectada{Style.RESET_ALL}")
            self._salir_programa()
        except Exception as e:
            print(f"\n{Fore.RED}[ERROR] Error inesperado: {e}{Style.RESET_ALL}")
            input(f"{Fore.CYAN}Presione Enter para continuar...{Style.RESET_ALL}")

    def _salir_programa(self):
        """Maneja la salida del programa."""
        print(f"\n{Fore.GREEN}{Style.BRIGHT}FINALIZANDO ECOSISTEMA PDF{Style.RESET_ALL}")
        print("="*50)

        # Mostrar resumen de la sesion
        operaciones = len(self.session_data['operaciones_realizadas'])
        if operaciones > 0:
            print(f"Operaciones realizadas en esta sesion: {Fore.CYAN}{operaciones}{Style.RESET_ALL}")

        # Guardar configuracion final
        self.guardar_configuracion()
        print(f"Configuracion guardada: {Fore.CYAN}{self.config_file}{Style.RESET_ALL}")

        print(f"\n¡Gracias por usar el Ecosistema de Gestion de Bibliotecas PDF!")
        print(f"Su biblioteca PDF esta un paso mas cerca de la perfeccion.")


def main():
    """Funcion principal del programa."""
    try:
        ecosistema = EcosistemaPDFMenu()
        ecosistema.ejecutar_menu()
    except Exception as e:
        print(f"Error critico: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()