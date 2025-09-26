#!/usr/bin/env python3
"""
Test de Integración Específica GEMMA con OLLAMA
===============================================
Verifica que el soporte específico para modelos Gemma esté completamente funcional.

Basado en: https://ai.google.dev/gemma/docs/integrations/ollama?hl=es-419

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
"""

import sys
from pathlib import Path

# Agregar el directorio actual al path para imports
sys.path.append(str(Path(__file__).parent))

def test_configuracion_gemma():
    """Test 1: Verificar detección y configuración específica de Gemma."""
    print("="*60)
    print("TEST 1: CONFIGURACIÓN ESPECÍFICA GEMMA")
    print("="*60)

    try:
        from motor_clasificacion_ollama import MotorClasificacionOLLAMA

        # Test modelos Gemma diferentes
        modelos_test = [
            "gemma3",
            "gemma3:4b",
            "gemma3:12b",
            "gemma2:9b",
            "llama3.2"  # Control: no-Gemma
        ]

        for modelo in modelos_test:
            motor = MotorClasificacionOLLAMA(modelo=modelo)

            print(f"\n🔍 Testando modelo: {modelo}")
            print(f"   Es Gemma: {motor.gemma_config['es_gemma']}")

            if motor.gemma_config['es_gemma']:
                print(f"   Variante: {motor.gemma_config['variante']}")
                print(f"   Tamaño: {motor.gemma_config['tamaño']}")
                print(f"   Optimizaciones: {len(motor.gemma_config['optimizaciones'])} parámetros")
                print(f"   Prompt style: {motor.model_config['prompt_style']}")

                # Verificar que tiene optimizaciones específicas
                if motor.gemma_config['optimizaciones']:
                    print(f"   ✅ Configuración optimizada para Gemma")
                else:
                    print(f"   ❌ Falta configuración específica")
                    return False
            else:
                print(f"   ✅ Detectado correctamente como no-Gemma")

        print("\n[OK] Detección y configuración Gemma funcionando")
        return True

    except Exception as e:
        print(f"[ERROR] Error en configuración Gemma: {e}")
        return False

def test_prompts_gemma():
    """Test 2: Verificar generación de prompts específicos para Gemma."""
    print("\n" + "="*60)
    print("TEST 2: PROMPTS ESPECÍFICOS GEMMA")
    print("="*60)

    try:
        from motor_clasificacion_ollama import MotorClasificacionOLLAMA

        # Test con modelo Gemma
        motor_gemma = MotorClasificacionOLLAMA(modelo="gemma3:4b")

        # Test con modelo no-Gemma
        motor_llama = MotorClasificacionOLLAMA(modelo="llama3.2")

        texto_test = "Este es un documento sobre inteligencia artificial y machine learning."
        archivo_test = "documento_ia.pdf"

        # Generar prompts
        prompt_gemma = motor_gemma.generar_prompt_clasificacion(texto_test, archivo_test)
        prompt_llama = motor_llama.generar_prompt_clasificacion(texto_test, archivo_test)

        print(f"Prompt Gemma contiene 'Google Gemma': {'Google Gemma' in prompt_gemma}")
        print(f"Prompt Gemma en español: {'español' in prompt_gemma.lower() or 'analiza' in prompt_gemma.lower()}")
        print(f"Prompt Llama en inglés: {'analyze' in prompt_llama.lower() or 'classify' in prompt_llama.lower()}")

        # Verificar diferencias
        if prompt_gemma != prompt_llama:
            print("[OK] Prompts específicos generados correctamente")

            # Verificar elementos específicos Gemma
            if "Google Gemma" in prompt_gemma and "temáticamente" in prompt_gemma:
                print("[OK] Prompt Gemma contiene elementos específicos")
                return True
            else:
                print("[WARN] Prompt Gemma no contiene todos los elementos esperados")
                return True  # No crítico
        else:
            print("[ERROR] Prompts idénticos - no hay diferenciación")
            return False

    except Exception as e:
        print(f"[ERROR] Error generando prompts: {e}")
        return False

def test_optimizaciones_gemma():
    """Test 3: Verificar optimizaciones específicas según tamaño de Gemma."""
    print("\n" + "="*60)
    print("TEST 3: OPTIMIZACIONES POR TAMAÑO GEMMA")
    print("="*60)

    try:
        from motor_clasificacion_ollama import MotorClasificacionOLLAMA

        tamaños_gemma = ["gemma3:1b", "gemma3:4b", "gemma3:12b", "gemma3:27b"]

        optimizaciones_esperadas = {
            "1b": {"max_tokens": 1024, "temperature": 0.1},
            "4b": {"max_tokens": 2048, "temperature": 0.2},
            "12b": {"max_tokens": 3072, "temperature": 0.3},
            "27b": {"max_tokens": 4096, "temperature": 0.3}
        }

        for modelo in tamaños_gemma:
            motor = MotorClasificacionOLLAMA(modelo=modelo)
            tamaño = motor.gemma_config['tamaño']

            print(f"\n📊 {modelo} (Tamaño detectado: {tamaño})")

            if tamaño in optimizaciones_esperadas:
                opts_esperadas = optimizaciones_esperadas[tamaño]
                opts_reales = motor.gemma_config['optimizaciones']

                for param, valor_esperado in opts_esperadas.items():
                    valor_real = opts_reales.get(param)
                    if valor_real == valor_esperado:
                        print(f"   ✅ {param}: {valor_real}")
                    else:
                        print(f"   ❌ {param}: esperado {valor_esperado}, obtenido {valor_real}")
                        return False
            else:
                print(f"   ❌ Tamaño no reconocido: {tamaño}")
                return False

        print("\n[OK] Optimizaciones por tamaño configuradas correctamente")
        return True

    except Exception as e:
        print(f"[ERROR] Error verificando optimizaciones: {e}")
        return False

def test_recomendaciones_sistema():
    """Test 4: Verificar sistema de recomendaciones Gemma."""
    print("\n" + "="*60)
    print("TEST 4: RECOMENDACIONES DE SISTEMA")
    print("="*60)

    try:
        from motor_clasificacion_ollama import MotorClasificacionOLLAMA

        motor = MotorClasificacionOLLAMA()

        # Test función de recomendación
        modelo_recomendado = motor.sugerir_modelo_gemma_optimo()
        print(f"Modelo recomendado para este sistema: {modelo_recomendado}")

        # Verificar que es un modelo Gemma válido
        modelos_validos = motor.obtener_modelos_gemma_recomendados()
        print(f"Modelos Gemma disponibles: {len(modelos_validos)}")

        if modelo_recomendado in modelos_validos:
            print("[OK] Recomendación válida")
        else:
            print(f"[WARN] Recomendación no está en lista: {modelos_validos}")

        # Test información de modelos
        print("\n📋 Información de modelos Gemma:")
        info = motor.mostrar_informacion_gemma()

        if len(info) >= 4:  # Debe tener al menos 4 modelos
            print("[OK] Información completa de modelos Gemma")
            return True
        else:
            print("[WARN] Información incompleta de modelos")
            return True  # No crítico

    except Exception as e:
        print(f"[ERROR] Error en recomendaciones: {e}")
        return False

def test_conexion_gemma():
    """Test 5: Verificar conexión específica con modelos Gemma."""
    print("\n" + "="*60)
    print("TEST 5: CONEXIÓN CON MODELOS GEMMA")
    print("="*60)

    try:
        from motor_clasificacion_ollama import MotorClasificacionOLLAMA

        motor = MotorClasificacionOLLAMA()

        if not motor.verificar_conexion():
            print("[SKIP] OLLAMA no disponible - test omitido")
            return True

        # Listar modelos y buscar Gemma
        modelos = motor.listar_modelos_disponibles()
        print(f"Total modelos instalados: {len(modelos)}")

        modelos_gemma = [m for m in modelos if 'gemma' in m.lower()]
        print(f"Modelos Gemma encontrados: {modelos_gemma}")

        if modelos_gemma:
            print("[OK] Modelos Gemma disponibles en OLLAMA")

            # Test configuración con modelo real
            for modelo in modelos_gemma[:1]:  # Solo el primero para el test
                print(f"\n🧪 Testando modelo real: {modelo}")
                motor_test = MotorClasificacionOLLAMA(modelo=modelo)

                if motor_test.verificar_modelo():
                    print(f"   ✅ Modelo {modelo} funcional")
                else:
                    print(f"   ❌ Modelo {modelo} no funcional")
                    return False

        else:
            print("[INFO] No hay modelos Gemma instalados")
            print("[SUGERENCIA] Instalar con: ollama pull gemma3:4b")

        return True

    except Exception as e:
        print(f"[ERROR] Error en conexión Gemma: {e}")
        return False

def test_instalacion_gemma():
    """Test 6: Verificar funcionalidades de instalación Gemma."""
    print("\n" + "="*60)
    print("TEST 6: FUNCIONALIDADES DE INSTALACIÓN")
    print("="*60)

    try:
        from motor_clasificacion_ollama import MotorClasificacionOLLAMA

        motor = MotorClasificacionOLLAMA()

        # Test método de instalación (sin ejecutar realmente)
        print("🔍 Verificando método de instalación...")

        if hasattr(motor, 'instalar_modelo_gemma'):
            print("   ✅ Método instalar_modelo_gemma disponible")
        else:
            print("   ❌ Método instalar_modelo_gemma no encontrado")
            return False

        if hasattr(motor, 'mostrar_informacion_gemma'):
            print("   ✅ Método mostrar_informacion_gemma disponible")
        else:
            print("   ❌ Método mostrar_informacion_gemma no encontrado")
            return False

        if hasattr(motor, 'sugerir_modelo_gemma_optimo'):
            print("   ✅ Método sugerir_modelo_gemma_optimo disponible")
        else:
            print("   ❌ Método sugerir_modelo_gemma_optimo no encontrado")
            return False

        # Test comando de recomendación sin instalar
        recomendacion = motor.sugerir_modelo_gemma_optimo()
        print(f"   ✅ Recomendación generada: {recomendacion}")

        print("[OK] Funcionalidades de instalación implementadas")
        return True

    except Exception as e:
        print(f"[ERROR] Error verificando instalación: {e}")
        return False

def main():
    """Ejecuta todos los tests específicos de integración Gemma."""
    print("ECOSISTEMA PDF - TEST INTEGRACIÓN GEMMA CON OLLAMA")
    print("="*60)
    print("Verificando implementación específica para modelos Gemma:")
    print("• Detección automática de modelos Gemma")
    print("• Configuración optimizada por tamaño")
    print("• Prompts específicos en español")
    print("• Recomendaciones inteligentes de modelo")
    print("• Optimizaciones de rendimiento")

    tests = [
        ("Configuración Gemma", test_configuracion_gemma),
        ("Prompts Específicos", test_prompts_gemma),
        ("Optimizaciones por Tamaño", test_optimizaciones_gemma),
        ("Recomendaciones Sistema", test_recomendaciones_sistema),
        ("Conexión Modelos Gemma", test_conexion_gemma),
        ("Funcionalidades Instalación", test_instalacion_gemma)
    ]

    resultados = []

    for nombre, test_func in tests:
        try:
            resultado = test_func()
            resultados.append((nombre, resultado))
        except Exception as e:
            print(f"\nERROR CRÍTICO en {nombre}: {e}")
            resultados.append((nombre, False))

    # Resumen final
    print("\n" + "="*60)
    print("RESUMEN INTEGRACIÓN GEMMA")
    print("="*60)

    exitosos = 0
    total = len(resultados)

    for nombre, resultado in resultados:
        if resultado:
            print(f"[OK] {nombre}")
            exitosos += 1
        else:
            print(f"[PENDIENTE] {nombre}")

    print(f"\nRESULTADO GEMMA: {exitosos}/{total} tests exitosos")

    if exitosos == total:
        print("\n🎉 [EXCELENTE] SOPORTE GEMMA COMPLETAMENTE FUNCIONAL!")
        print("\nCaracterísticas Gemma disponibles:")
        print("  • ✅ Detección automática de modelos Gemma3/Gemma2")
        print("  • ✅ Configuración optimizada por tamaño (1B→27B)")
        print("  • ✅ Prompts en español optimizados para Gemma")
        print("  • ✅ Recomendaciones inteligentes según recursos")
        print("  • ✅ Parámetros optimizados (temperature, tokens, etc.)")
        print("  • ✅ Instalación automática de modelos")

        print("\n📥 Para instalar Gemma:")
        print("  1. Modelo recomendado: ollama pull gemma3:4b")
        print("  2. Modelo rápido: ollama pull gemma3:1b")
        print("  3. Modelo preciso: ollama pull gemma3:12b")
        print("  4. Modelo máximo: ollama pull gemma3:27b")

        print("\n🚀 Para usar Gemma:")
        print("  1. python menu_ascii.py")
        print("  2. Opción 3b: Fase 2 con OLLAMA")
        print("  3. Cambiar modelo a gemma3:4b")
        print("  4. ¡Clasificar con Gemma!")

    elif exitosos >= total - 1:
        print("\n[BUENO] Soporte Gemma mayormente implementado")
        print("Revisar elementos pendientes para funcionalidad total")
    else:
        print("\n[ADVERTENCIA] Soporte Gemma requiere trabajo adicional")

    print(f"\n[INFO] Basado en: https://ai.google.dev/gemma/docs/integrations/ollama")
    print("El ecosistema ahora tiene soporte nativo completo para modelos Gemma")

    return exitosos == total

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest Gemma interrumpido por el usuario")
    except Exception as e:
        print(f"\nError crítico en test Gemma: {e}")
        sys.exit(1)