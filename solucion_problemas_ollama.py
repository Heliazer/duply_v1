#!/usr/bin/env python3
"""
Solucionador de Problemas OLLAMA + Gemma
========================================
Script de diagnóstico y solución automática para problemas comunes
con OLLAMA y modelos Gemma en el ecosistema PDF.

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
"""

import sys
import requests
import time
from pathlib import Path

try:
    from colorama import Fore, Style, init
    init(autoreset=True)
except ImportError:
    class Fore:
        RED = YELLOW = GREEN = BLUE = CYAN = MAGENTA = WHITE = ""
    class Style:
        BRIGHT = DIM = RESET_ALL = ""

def test_conexion_ollama():
    """Test 1: Verificar conexión básica a OLLAMA."""
    print(f"\n{Fore.CYAN}=== TEST 1: CONEXIÓN OLLAMA ==={Style.RESET_ALL}")

    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code == 200:
            print(f"{Fore.GREEN}✅ OLLAMA conectado correctamente{Style.RESET_ALL}")
            return True
        else:
            print(f"{Fore.RED}❌ OLLAMA respondió con error {response.status_code}{Style.RESET_ALL}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"{Fore.RED}❌ No se puede conectar a OLLAMA en localhost:11434{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}🔧 SOLUCIÓN:{Style.RESET_ALL}")
        print("   1. Abrir nueva terminal")
        print("   2. Ejecutar: ollama serve")
        print("   3. Dejar la terminal abierta")
        print("   4. Ejecutar este script nuevamente")
        return False
    except Exception as e:
        print(f"{Fore.RED}❌ Error inesperado: {e}{Style.RESET_ALL}")
        return False

def test_modelos_disponibles():
    """Test 2: Verificar modelos instalados."""
    print(f"\n{Fore.CYAN}=== TEST 2: MODELOS DISPONIBLES ==={Style.RESET_ALL}")

    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        if response.status_code != 200:
            print(f"{Fore.RED}❌ Error obteniendo modelos{Style.RESET_ALL}")
            return False

        data = response.json()
        models = data.get('models', [])

        if not models:
            print(f"{Fore.RED}❌ No hay modelos instalados{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}🔧 SOLUCIÓN:{Style.RESET_ALL}")
            print("   ollama pull gemma3:4b")
            return False

        print(f"{Fore.GREEN}✅ Encontrados {len(models)} modelos:{Style.RESET_ALL}")
        gemma_models = []
        for model in models:
            name = model.get('name', 'unknown')
            print(f"   • {name}")
            if 'gemma' in name.lower():
                gemma_models.append(name)

        if gemma_models:
            print(f"{Fore.GREEN}✅ Modelos Gemma disponibles: {len(gemma_models)}{Style.RESET_ALL}")
            return gemma_models
        else:
            print(f"{Fore.YELLOW}⚠️ No hay modelos Gemma instalados{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}🔧 RECOMENDACIÓN:{Style.RESET_ALL}")
            print("   ollama pull gemma3:4b  # Modelo recomendado")
            print("   ollama pull gemma3:1b  # Modelo rápido")
            return []

    except Exception as e:
        print(f"{Fore.RED}❌ Error verificando modelos: {e}{Style.RESET_ALL}")
        return False

def test_clasificacion_simple(modelo="gemma3"):
    """Test 3: Verificar clasificación básica."""
    print(f"\n{Fore.CYAN}=== TEST 3: CLASIFICACIÓN SIMPLE ==={Style.RESET_ALL}")
    print(f"Modelo: {modelo}")

    try:
        payload = {
            "model": modelo,
            "prompt": "Clasifica este texto como JSON: Manual de Python para principiantes. Responde: {\"tema_general\": \"...\", \"subtema\": \"...\"}",
            "stream": False,
            "format": "json",
            "options": {
                "temperature": 0.2,
                "top_p": 0.95,
                "num_predict": 200
            }
        }

        print(f"{Fore.YELLOW}⏳ Enviando solicitud a OLLAMA...{Style.RESET_ALL}")
        start_time = time.time()

        response = requests.post(
            "http://localhost:11434/api/generate",
            json=payload,
            timeout=120  # 2 minutos
        )

        elapsed = time.time() - start_time

        if response.status_code == 200:
            result = response.json()
            respuesta = result.get('response', '')

            print(f"{Fore.GREEN}✅ Clasificación exitosa en {elapsed:.1f}s{Style.RESET_ALL}")
            print(f"Respuesta: {respuesta[:100]}...")

            if elapsed > 60:
                print(f"{Fore.YELLOW}⚠️ Tiempo de respuesta alto ({elapsed:.1f}s){Style.RESET_ALL}")
                print(f"{Fore.YELLOW}💡 SUGERENCIA: Considerar modelo más pequeño (gemma3:1b){Style.RESET_ALL}")

            return True
        else:
            print(f"{Fore.RED}❌ Error en clasificación: {response.status_code}{Style.RESET_ALL}")
            return False

    except requests.exceptions.Timeout:
        print(f"{Fore.RED}❌ Timeout - el modelo tardó más de 2 minutos{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}🔧 SOLUCIONES:{Style.RESET_ALL}")
        print("   1. Usar modelo más pequeño: ollama pull gemma3:1b")
        print("   2. Aumentar RAM disponible")
        print("   3. Cerrar otras aplicaciones")
        return False
    except Exception as e:
        print(f"{Fore.RED}❌ Error en clasificación: {e}{Style.RESET_ALL}")
        return False

def test_integracion_ecosistema():
    """Test 4: Verificar integración con el ecosistema PDF."""
    print(f"\n{Fore.CYAN}=== TEST 4: INTEGRACIÓN ECOSISTEMA ==={Style.RESET_ALL}")

    try:
        # Verificar archivos del ecosistema
        archivos_requeridos = [
            "motor_clasificacion_ollama.py",
            "fase2_clasificacion_ollama.py",
            "menu_ascii.py"
        ]

        for archivo in archivos_requeridos:
            if Path(archivo).exists():
                print(f"{Fore.GREEN}✅ {archivo}{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}❌ {archivo} no encontrado{Style.RESET_ALL}")
                return False

        # Test import del motor
        try:
            from motor_clasificacion_ollama import MotorClasificacionOLLAMA
            motor = MotorClasificacionOLLAMA()
            print(f"{Fore.GREEN}✅ Motor OLLAMA importado correctamente{Style.RESET_ALL}")
            print(f"   Modelo por defecto: {motor.modelo}")
            print(f"   Es Gemma: {motor.gemma_config['es_gemma']}")
        except ImportError as e:
            print(f"{Fore.RED}❌ Error importando motor: {e}{Style.RESET_ALL}")
            return False

        return True

    except Exception as e:
        print(f"{Fore.RED}❌ Error en integración: {e}{Style.RESET_ALL}")
        return False

def mostrar_recomendaciones():
    """Muestra recomendaciones finales."""
    print(f"\n{Fore.CYAN}=== RECOMENDACIONES FINALES ==={Style.RESET_ALL}")

    print(f"{Fore.YELLOW}📋 CONFIGURACIÓN ÓPTIMA:{Style.RESET_ALL}")
    print("   1. Modelo recomendado: gemma3:4b")
    print("   2. RAM mínima: 8 GB libres")
    print("   3. Timeout: 180 segundos (ya configurado)")
    print("   4. Mantener OLLAMA ejecutándose: ollama serve")

    print(f"\n{Fore.YELLOW}🚀 PARA USAR EL ECOSISTEMA:{Style.RESET_ALL}")
    print("   1. python menu_ascii.py")
    print("   2. Opción 3b: Fase 2 con OLLAMA")
    print("   3. Clasificar documentos PDF sin límites")

    print(f"\n{Fore.YELLOW}⚡ OPTIMIZACIONES:{Style.RESET_ALL}")
    print("   • Sistema lento → ollama pull gemma3:1b")
    print("   • Sistema potente → ollama pull gemma3:12b")
    print("   • Máxima precisión → ollama pull gemma3:27b")

    print(f"\n{Fore.YELLOW}🔧 SOLUCIÓN PROBLEMAS COMUNES:{Style.RESET_ALL}")
    print("   • Timeout → Modelo más pequeño o más RAM")
    print("   • Sin modelos → ollama pull gemma3:4b")
    print("   • Conexión → ollama serve en terminal")
    print("   • Lento → Cerrar otras aplicaciones")

def main():
    """Ejecuta diagnóstico completo y proporciona soluciones."""
    print(f"{Fore.CYAN}{Style.BRIGHT}SOLUCIONADOR PROBLEMAS OLLAMA + GEMMA{Style.RESET_ALL}")
    print("="*60)
    print("Diagnosticando configuración OLLAMA para el ecosistema PDF...")

    resultados = {
        'conexion': False,
        'modelos': False,
        'clasificacion': False,
        'integracion': False
    }

    # Test 1: Conexión
    resultados['conexion'] = test_conexion_ollama()

    # Test 2: Modelos (solo si hay conexión)
    if resultados['conexion']:
        modelos_gemma = test_modelos_disponibles()
        resultados['modelos'] = bool(modelos_gemma)

        # Test 3: Clasificación (solo si hay modelos)
        if modelos_gemma:
            # Usar el primer modelo Gemma disponible
            modelo_test = modelos_gemma[0].split(':')[0]
            resultados['clasificacion'] = test_clasificacion_simple(modelo_test)

    # Test 4: Integración (siempre)
    resultados['integracion'] = test_integracion_ecosistema()

    # Resumen final
    print(f"\n{Fore.CYAN}=== RESUMEN DIAGNÓSTICO ==={Style.RESET_ALL}")
    tests_exitosos = sum(resultados.values())
    total_tests = len(resultados)

    for test, resultado in resultados.items():
        status = f"{Fore.GREEN}✅" if resultado else f"{Fore.RED}❌"
        print(f"{status} {test.title()}: {'OK' if resultado else 'FALLO'}{Style.RESET_ALL}")

    print(f"\nResultado: {tests_exitosos}/{total_tests} tests exitosos")

    if tests_exitosos == total_tests:
        print(f"\n{Fore.GREEN}🎉 ¡CONFIGURACIÓN PERFECTA!{Style.RESET_ALL}")
        print("El ecosistema PDF con OLLAMA + Gemma está listo para usar.")
    elif tests_exitosos >= 3:
        print(f"\n{Fore.YELLOW}⚠️ CONFIGURACIÓN FUNCIONAL{Style.RESET_ALL}")
        print("La mayoría de componentes funcionan. Revisar elementos pendientes.")
    else:
        print(f"\n{Fore.RED}❌ CONFIGURACIÓN PROBLEMÁTICA{Style.RESET_ALL}")
        print("Varios componentes necesitan atención. Seguir las soluciones sugeridas.")

    mostrar_recomendaciones()

    return tests_exitosos == total_tests

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}⚠️ Diagnóstico interrumpido por el usuario{Style.RESET_ALL}")
    except Exception as e:
        print(f"\n{Fore.RED}❌ Error crítico en diagnóstico: {e}{Style.RESET_ALL}")
        sys.exit(1)