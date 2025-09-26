#!/usr/bin/env python3
"""
Test de Debugging para Clasificación OLLAMA
===========================================
Identifica exactamente dónde está fallando la clasificación
en el ecosistema PDF con OLLAMA + Gemma.

Autor: Federico AGC
Fecha: 21 de Septiembre de 2025
"""

import sys
import traceback
from pathlib import Path

def test_dependencias():
    """Test 1: Verificar todas las dependencias."""
    print("=== TEST 1: DEPENDENCIAS ===")

    dependencias = {
        'requests': 'Comunicación con OLLAMA',
        'fitz': 'Extracción de texto PDF (PyMuPDF)',
        'pathlib': 'Manejo de rutas',
        'json': 'Procesamiento JSON',
        'time': 'Medición de tiempo'
    }

    for modulo, descripcion in dependencias.items():
        try:
            if modulo == 'fitz':
                import fitz
                print(f"✅ {modulo} (PyMuPDF): OK - {descripcion}")
            else:
                __import__(modulo)
                print(f"✅ {modulo}: OK - {descripcion}")
        except ImportError as e:
            print(f"❌ {modulo}: FALLO - {e}")
            return False

    return True

def test_motor_ollama():
    """Test 2: Verificar motor OLLAMA básico."""
    print("\n=== TEST 2: MOTOR OLLAMA ===")

    try:
        from motor_clasificacion_ollama import MotorClasificacionOLLAMA
        print("✅ Importación motor: OK")

        motor = MotorClasificacionOLLAMA()
        print(f"✅ Instanciación: OK (modelo: {motor.modelo})")
        print(f"✅ Configuración Gemma: {motor.gemma_config['es_gemma']}")

        return motor
    except Exception as e:
        print(f"❌ Error motor: {e}")
        traceback.print_exc()
        return None

def test_conexion_ollama(motor):
    """Test 3: Verificar conexión a OLLAMA."""
    print("\n=== TEST 3: CONEXIÓN OLLAMA ===")

    try:
        if motor.verificar_conexion():
            print("✅ Conexión OLLAMA: OK")

            modelos = motor.listar_modelos_disponibles()
            print(f"✅ Modelos disponibles: {modelos}")

            if motor.verificar_modelo():
                print(f"✅ Modelo {motor.modelo}: Disponible")
                return True
            else:
                print(f"❌ Modelo {motor.modelo}: No disponible")
                print(f"💡 Modelos encontrados: {modelos}")
                return False
        else:
            print("❌ Conexión OLLAMA: FALLO")
            return False
    except Exception as e:
        print(f"❌ Error conexión: {e}")
        traceback.print_exc()
        return False

def test_clasificacion_simple(motor):
    """Test 4: Test de clasificación simple con texto."""
    print("\n=== TEST 4: CLASIFICACIÓN SIMPLE ===")

    try:
        # Texto de prueba similar al del log
        texto_test = """
Manual de Creación de Imágenes Forenses con Exterro FTK Imager

Este documento describe el proceso completo para crear imágenes forenses de discos duros
utilizando la herramienta FTK Imager de Exterro. Se incluyen procedimientos paso a paso
para garantizar la integridad de la evidencia digital y mantener la cadena de custodia.

Temas incluidos:
1. Preparación del entorno forense
2. Configuración de FTK Imager
3. Proceso de creación de imagen
4. Verificación de integridad
5. Documentación y custodia
        """

        archivo_nombre = "001. Creación de Imágenes Forenses con Exterro FTK Imager.pdf"

        print(f"📄 Simulando archivo: {archivo_nombre}")
        print(f"📝 Texto de prueba: {len(texto_test)} caracteres")

        # Test generación de prompt
        print("🔄 Generando prompt...")
        prompt = motor.generar_prompt_clasificacion(texto_test, archivo_nombre)
        print(f"✅ Prompt generado: {len(prompt)} caracteres")
        print(f"🔍 Usa configuración Gemma: {motor.gemma_config['es_gemma']}")

        # Test clasificación
        print("🔄 Iniciando clasificación con OLLAMA...")
        import time
        start_time = time.time()

        resultado = motor.clasificar_con_ollama(prompt)

        elapsed = time.time() - start_time
        print(f"⏱️ Tiempo transcurrido: {elapsed:.2f}s")

        if resultado:
            print("✅ CLASIFICACIÓN EXITOSA:")
            for key, value in resultado.items():
                print(f"   {key}: {value}")
            return True
        else:
            print("❌ CLASIFICACIÓN FALLIDA: Sin resultado")
            return False

    except Exception as e:
        print(f"❌ Error en clasificación: {e}")
        traceback.print_exc()
        return False

def test_fase2_integration():
    """Test 5: Verificar integración con Fase 2."""
    print("\n=== TEST 5: INTEGRACIÓN FASE 2 ===")

    try:
        from fase2_clasificacion_ollama import GestorFase2OLLAMA
        print("✅ Importación Fase 2: OK")

        gestor = GestorFase2OLLAMA()
        print("✅ Instanciación Fase 2: OK")

        # Test inicialización del motor dentro de Fase 2
        if gestor.inicializar_motor_ollama():
            print("✅ Inicialización motor en Fase 2: OK")
            print(f"✅ Motor configurado: {gestor.motor_ollama.modelo}")
            return True
        else:
            print("❌ Inicialización motor en Fase 2: FALLO")
            return False

    except Exception as e:
        print(f"❌ Error integración Fase 2: {e}")
        traceback.print_exc()
        return False

def test_archivo_real():
    """Test 6: Buscar y probar con archivo PDF real si existe."""
    print("\n=== TEST 6: ARCHIVO PDF REAL ===")

    try:
        # Buscar PDFs en el directorio
        current_dir = Path('.')
        pdfs = list(current_dir.rglob("*.pdf"))

        if not pdfs:
            print("ℹ️ No se encontraron archivos PDF para test")
            return True

        pdf_test = pdfs[0]
        print(f"📄 PDF encontrado: {pdf_test.name}")

        from motor_clasificacion_ollama import MotorClasificacionOLLAMA
        motor = MotorClasificacionOLLAMA()

        print("🔄 Probando clasificación con archivo real...")
        resultado = motor.classify_single_pdf(str(pdf_test))

        if resultado:
            print("✅ CLASIFICACIÓN REAL EXITOSA:")
            for key, value in resultado.items():
                if key != 'texto_extraido':  # Evitar texto muy largo
                    print(f"   {key}: {value}")
            return True
        else:
            print("❌ CLASIFICACIÓN REAL FALLIDA")
            return False

    except Exception as e:
        print(f"❌ Error con archivo real: {e}")
        traceback.print_exc()
        return False

def main():
    """Ejecuta todos los tests de debugging."""
    print("🔍 DEBUGGING CLASIFICACIÓN OLLAMA + GEMMA")
    print("="*50)
    print("Identificando el problema específico en la clasificación...\n")

    tests = [
        ("Dependencias", test_dependencias),
        ("Motor OLLAMA", test_motor_ollama),
    ]

    resultados = {}
    motor = None

    # Tests básicos
    for nombre, test_func in tests:
        resultado = test_func()
        resultados[nombre] = resultado

        if nombre == "Motor OLLAMA" and resultado:
            motor = resultado

        if not resultado:
            print(f"\n❌ FALLA EN {nombre.upper()}: No se puede continuar")
            break

    # Tests avanzados (solo si motor está OK)
    if motor:
        tests_avanzados = [
            ("Conexión OLLAMA", lambda: test_conexion_ollama(motor)),
            ("Clasificación Simple", lambda: test_clasificacion_simple(motor)),
            ("Integración Fase 2", test_fase2_integration),
            ("Archivo PDF Real", test_archivo_real)
        ]

        for nombre, test_func in tests_avanzados:
            resultado = test_func()
            resultados[nombre] = resultado

    # Resumen final
    print("\n" + "="*50)
    print("📊 RESUMEN DE DEBUGGING")
    print("="*50)

    tests_exitosos = sum(1 for r in resultados.values() if r is True)
    total_tests = len(resultados)

    for test, resultado in resultados.items():
        if resultado is True:
            print(f"✅ {test}: EXITOSO")
        elif resultado is False:
            print(f"❌ {test}: FALLIDO")
        else:
            print(f"🔄 {test}: PARCIAL")

    print(f"\n📈 Resultado: {tests_exitosos}/{total_tests} tests exitosos")

    # Diagnóstico específico
    if tests_exitosos == total_tests:
        print("\n🎉 ¡CONFIGURACIÓN PERFECTA!")
        print("El problema no está en la configuración básica.")
        print("El error puede ser en archivos específicos o dependencias menores.")
    elif tests_exitosos >= total_tests - 1:
        print("\n⚠️ CONFIGURACIÓN MAYORMENTE FUNCIONAL")
        print("Revisar el último test fallido para identificar el problema.")
    else:
        print("\n🚨 PROBLEMAS SIGNIFICATIVOS DETECTADOS")
        print("Revisar los tests fallidos para corregir la configuración.")

    return tests_exitosos == total_tests

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ Test interrumpido por el usuario")
    except Exception as e:
        print(f"\n💥 Error crítico en debugging: {e}")
        traceback.print_exc()
        sys.exit(1)