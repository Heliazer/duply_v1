#!/usr/bin/env python3
"""
EJEMPLO DE USO DEL CLASIFICADOR PDF CON OLLAMA
=============================================
Demuestra cómo usar el módulo clasificador_pdf_ollama para:
1. Extraer texto de PDFs
2. Clasificar con Ollama
3. Obtener keywords
4. Aplicar keywords como tags al PDF

Autor: Generado por Claude Code
Fecha: 2025-09-24
"""

from pathlib import Path
import json
from clasificador_pdf_ollama import PDFOllamaClassifier, classify_single_pdf, process_pdf_directory


def ejemplo_basico():
    """Ejemplo básico de uso del clasificador."""
    print("=== EJEMPLO BÁSICO ===")

    # Crear instancia del clasificador
    classifier = PDFOllamaClassifier(
        model_name="gemma2",  # Cambia por tu modelo
        max_pages=5,
        max_chars=6000
    )

    # Archivo de prueba (ajusta la ruta)
    pdf_file = "test_document.pdf"

    if Path(pdf_file).exists():
        # 1. Solo extraer keywords
        print(f"\n1. Extrayendo keywords de {pdf_file}...")
        keywords = classifier.extract_keywords_from_pdf(pdf_file)

        if keywords:
            print(f"   Keywords encontradas: {', '.join(keywords)}")
        else:
            print("   ❌ No se pudieron extraer keywords")

        # 2. Proceso completo (con aplicación de tags)
        print(f"\n2. Procesamiento completo de {pdf_file}...")
        result = classifier.process_pdf_complete(pdf_file, apply_keywords=True)

        if result['exito']:
            classification = result['clasificacion']
            print(f"   ✅ Tema: {classification['tema_principal']}")
            print(f"   ✅ Categoría: {classification['categoria']}")
            print(f"   ✅ Keywords: {', '.join(classification['keywords'])}")
            print(f"   ✅ Confianza: {classification['confianza']}")

            if result['keywords_aplicadas']:
                print("   ✅ Keywords aplicadas como tags del PDF")
        else:
            print(f"   ❌ Error: {result['error']}")

    else:
        print(f"   ⚠️  Archivo {pdf_file} no encontrado para el ejemplo")


def ejemplo_con_funciones_conveniencia():
    """Ejemplo usando las funciones de conveniencia."""
    print("\n=== EJEMPLO CON FUNCIONES DE CONVENIENCIA ===")

    # Archivo individual
    pdf_file = "test_document.pdf"

    if Path(pdf_file).exists():
        print(f"\n📄 Clasificando archivo individual: {pdf_file}")

        # Usar función de conveniencia
        keywords = classify_single_pdf(
            pdf_file,
            model_name="gemma2",
            max_chars=5000
        )

        if keywords:
            print(f"   Keywords: {', '.join(keywords)}")
        else:
            print("   ❌ No se pudieron obtener keywords")


def ejemplo_directorio():
    """Ejemplo procesando un directorio completo."""
    print("\n=== EJEMPLO PROCESANDO DIRECTORIO ===")

    # Directorio de prueba (ajusta la ruta)
    pdf_directory = "pdfs_test/"

    if Path(pdf_directory).exists():
        print(f"\n📁 Procesando directorio: {pdf_directory}")

        # Usar función de conveniencia
        results = process_pdf_directory(
            pdf_directory,
            output_file="resultados_directorio.json",
            apply_keywords=True,  # Aplicar keywords a los PDFs
            model_name="gemma2"
        )

        # Mostrar resumen
        successful = sum(1 for r in results if r['exito'])
        print(f"\n📊 Resumen:")
        print(f"   Total de archivos: {len(results)}")
        print(f"   Procesados exitosamente: {successful}")
        print(f"   Resultados guardados en: resultados_directorio.json")

        # Mostrar algunos resultados
        print(f"\n📋 Primeros resultados:")
        for i, result in enumerate(results[:3]):
            print(f"   {i+1}. {result['archivo']}")
            if result['exito']:
                classification = result['clasificacion']
                keywords = classification.get('keywords', [])
                print(f"      📌 {classification['tema_principal']}")
                print(f"      🏷️  {', '.join(keywords[:3])}...")
            else:
                print(f"      ❌ {result['error']}")
    else:
        print(f"   ⚠️  Directorio {pdf_directory} no encontrado")


def ejemplo_procesamiento_personalizado():
    """Ejemplo con configuración personalizada."""
    print("\n=== EJEMPLO CON CONFIGURACIÓN PERSONALIZADA ===")

    # Configuración personalizada
    classifier = PDFOllamaClassifier(
        ollama_url="http://localhost:11434",
        model_name="gemma2",  # o "llama3.1", "mistral", etc.
        max_pages=8,           # Más páginas para mejor contexto
        max_chars=10000,       # Más caracteres
        enable_logging=True
    )

    pdf_file = "test_document.pdf"

    if Path(pdf_file).exists():
        print(f"\n🔧 Procesamiento personalizado de {pdf_file}")

        # 1. Extraer solo texto (sin clasificar)
        text_sample = classifier.extract_text_sample_from_pdf(pdf_file)
        if text_sample:
            print(f"   📄 Texto extraído: {len(text_sample)} caracteres")
            print(f"   Muestra: {text_sample[:200]}...")

        # 2. Leer metadatos actuales
        metadata = classifier.read_pdf_metadata(pdf_file)
        print(f"\n   📖 Metadatos actuales:")
        for key, value in metadata.items():
            if value:
                print(f"      {key}: {value}")

        # 3. Clasificar y obtener resultado completo
        classification = classifier.classify_with_ollama(text_sample, Path(pdf_file).name)
        if classification:
            print(f"\n   🤖 Clasificación Ollama:")
            print(f"      Tema: {classification['tema_principal']}")
            print(f"      Subtemas: {', '.join(classification.get('subtemas', []))}")
            print(f"      Keywords: {', '.join(classification['keywords'])}")
            print(f"      Descripción: {classification['descripcion']}")

            # 4. Aplicar solo las keywords (sin backup)
            success = classifier.apply_keywords_to_pdf(
                pdf_file,
                classification['keywords'],
                backup=False
            )
            print(f"   {'✅' if success else '❌'} Keywords {'aplicadas' if success else 'no aplicadas'}")


def ejemplo_verificar_resultados():
    """Ejemplo para verificar que los keywords se aplicaron correctamente."""
    print("\n=== VERIFICAR RESULTADOS ===")

    classifier = PDFOllamaClassifier()
    pdf_file = "test_document.pdf"

    if Path(pdf_file).exists():
        print(f"\n🔍 Verificando metadatos de {pdf_file}")

        # Leer metadatos después del procesamiento
        metadata = classifier.read_pdf_metadata(pdf_file)

        print(f"   📋 Metadatos finales:")
        for key, value in metadata.items():
            if value:
                print(f"      {key}: {value}")

        # Mostrar keywords específicamente
        keywords = metadata.get('keywords', '')
        if keywords:
            keywords_list = [k.strip() for k in keywords.split(',')]
            print(f"\n   🏷️  Keywords aplicadas ({len(keywords_list)}):")
            for i, keyword in enumerate(keywords_list, 1):
                print(f"      {i}. {keyword}")
        else:
            print("   ⚠️  No se encontraron keywords en los metadatos")


def main():
    """Función principal que ejecuta todos los ejemplos."""
    print("🚀 EJEMPLOS DE CLASIFICADOR PDF CON OLLAMA")
    print("=" * 50)

    # Verificar que Ollama esté disponible
    try:
        classifier = PDFOllamaClassifier()
        print("✅ Conexión con Ollama exitosa")
    except Exception as e:
        print(f"❌ Error conectando con Ollama: {e}")
        print("   Asegúrate de que Ollama esté corriendo:")
        print("   $ ollama serve")
        return

    # Ejecutar ejemplos
    try:
        ejemplo_basico()
        ejemplo_con_funciones_conveniencia()
        ejemplo_directorio()
        ejemplo_procesamiento_personalizado()
        ejemplo_verificar_resultados()

        print(f"\n🎯 EJEMPLOS COMPLETADOS")
        print("=" * 50)

    except Exception as e:
        print(f"❌ Error durante los ejemplos: {e}")


if __name__ == "__main__":
    main()