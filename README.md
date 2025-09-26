# Ecosistema de Gestión de Bibliotecas PDF

Un sistema completo para transformar bibliotecas PDF desorganizadas en colecciones inteligentes y estructuradas.

## 🚀 Características Principales

- **🔍 Detección de Duplicados**: Encuentra y gestiona archivos PDF duplicados con algoritmos híbridos optimizados
- **🤖 Clasificación por IA**: Clasifica documentos automáticamente usando OLLAMA local
- **📚 Organización Automática**: Estructura física de carpetas y metadatos embebidos (próximamente)
- **🎯 Menú Interactivo**: Interfaz unificada para todas las funcionalidades
- **⚙️ Configuración Persistente**: Sistema de configuración que recuerda tus preferencias

## 📋 Requisitos

### Software
- Python 3.7 o superior
- Windows, macOS o Linux

### Dependencias Python
```bash
pip install PyMuPDF requests colorama PyPDF2 rich
```

### Requisitos para IA
- OLLAMA instalado y ejecutándose (descargar de: https://ollama.ai)
- Al menos un modelo instalado: `ollama pull gemma2` o `ollama pull llama3.2`

## 🚀 Instalación y Uso

### 1. Preparación
```bash
# Clonar o descargar el proyecto
cd ecosistema-pdf

# Instalar dependencias
pip install PyMuPDF requests colorama PyPDF2 rich

# Instalar y configurar OLLAMA
# Descargar de: https://ollama.ai
ollama pull gemma2
```

### 2. Ejecución

#### Opción A: Menú Principal (Recomendado)
```bash
python menu_ascii.py
```

#### Opción B: Fase 1 Directa
```bash
python fase1_deteccion_duplicados.py
```

### 3. Configuración de OLLAMA
Para usar la clasificación por IA, asegúrate de que OLLAMA esté funcionando:

1. Instala OLLAMA desde: https://ollama.ai
2. Ejecuta el servidor: `ollama serve`
3. Instala un modelo: `ollama pull gemma2`
4. Verifica en el menú: "Configuración del sistema" → "Configurar y probar OLLAMA local"

## 📖 Guía de Uso

### Menú Principal

El sistema se ejecuta a través de un menú interactivo que ofrece las siguientes opciones:

#### 🚀 Flujo Completo
- **Opción 1**: Ejecuta todas las fases secuencialmente (actualmente solo Fase 1)

#### 🔧 Fases Individuales
- **Opción 2**: **Fase 1 - Detección de Duplicados** (✅ Disponible)
  - Escanea directorios recursivamente
  - Detecta duplicados usando método híbrido (tamaño + hash)
  - Opciones de gestión: automática, manual, cuarentena
  - Genera lista de archivos únicos

- **Opción 3**: **Fase 2 - Clasificación por IA** (✅ Disponible)
  - Análisis de contenido con OLLAMA local
  - Clasificación jerárquica automática
  - Sin límites ni restricciones de uso

- **Opción 4**: **Fase 3 - Organización y Metadatos** (🔄 Próximamente)
  - Organización física en carpetas
  - Escritura de metadatos en PDFs
  - Estructura inteligente de biblioteca

#### ⚙️ Utilidades
- **Opción 5**: Configuración del sistema
- **Opción 6**: Historial de operaciones
- **Opción 7**: Ayuda y documentación

### Fase 1: Detección de Duplicados

#### Proceso Paso a Paso

1. **Selección de Directorio**
   - El sistema solicita el directorio a analizar
   - Valida que exista y contenga archivos PDF
   - Muestra estadísticas básicas

2. **Configuración de Cuarentena**
   - Opción de crear directorio de cuarentena
   - Nombres con timestamp para evitar conflictos

3. **Detección de Duplicados**
   - Escaneo recursivo del directorio
   - Método híbrido optimizado:
     - Primero agrupa por tamaño (rápido)
     - Luego calcula hash solo para candidatos (preciso)
   - Progreso en tiempo real

4. **Presentación de Resultados**
   - Lista organizada por grupos de duplicados
   - Información detallada: nombre, ruta, tamaño, fecha

5. **Gestión de Duplicados**
   - **Automática**: Mantiene el archivo más reciente
   - **Manual**: Revisión grupo por grupo
   - **Cuarentena**: Mueve todos los duplicados
   - **Saltar**: Mantiene todos los archivos

6. **Finalización**
   - Genera lista de archivos únicos en JSON
   - Log completo de operaciones realizadas
   - Resumen de espacio liberado

#### Opciones de Gestión Detalladas

**Gestión Automática**:
- Mantiene el archivo más reciente de cada grupo
- Mueve el resto a cuarentena
- Rápida para grandes volúmenes

**Gestión Manual**:
- Permite revisar cada grupo individualmente
- Opciones por grupo:
  - `a`: Mantener el más reciente automáticamente
  - `m`: Mover todos menos uno a cuarentena
  - `s`: Saltar este grupo
  - `1-N`: Mantener archivo específico por número

**Cuarentena Total**:
- Mueve todos los duplicados excepto el primero de cada grupo
- Útil para revisión posterior

## 📁 Estructura de Archivos

```
ecosistema-pdf/
├── menu_ascii.py                    # Programa principal (menú interactivo)
├── fase1_deteccion_duplicados.py    # Fase 1: Detección de duplicados
├── main.py                          # Versión completa del menú (con emojis)
├── main_simple.py                   # Versión simplificada del menú
├── README.md                        # Esta documentación
├── CLAUDE.md                        # Guía para Claude Code
├── PDR.md                           # Documento de requisitos del producto
├── funcionalidad_integral.md        # Pitch del proyecto
├── 1_duplicados_mod/
│   ├── duplicate_detector.py        # Motor de detección de duplicados
│   └── ejemplo_duplicate_detector.py # Ejemplos de uso
├── 2_clasificacion_mod/
│   ├── pdf_classification_engine.py # Motor de clasificación IA
│   ├── ejemplo_pdf_classification_engine.py
│   └── PDF_CLASSIFICATION_ENGINE_README.md
├── 3_keywords_mod/
│   ├── pdf_metadata_tools.py        # Herramientas de metadatos
│   ├── ejemplo_uso_modulo.py
│   └── test_pdf_metadata_tools.py
├── .env                             # Configuración de API keys (crear manualmente)
└── ecosystem_config.json            # Configuración del sistema (auto-generado)
```

## 🧪 Pruebas

### Verificar Instalación
```bash
python test_fase1_simple.py    # Pruebas de la Fase 1
python test_menu.py             # Pruebas del menú (solo importaciones)
```

### Crear PDFs de Prueba
El sistema incluye generadores de archivos de prueba para verificar la funcionalidad.

## ⚙️ Configuración

### Archivo ecosystem_config.json
El sistema mantiene automáticamente un archivo de configuración con:

```json
{
  "ultimo_directorio": "/ruta/ultimo/directorio",
  "directorio_preferido_salida": "/ruta/salida/preferida",
  "metodo_deteccion_preferido": "hybrid",
  "usar_colores": true,
  "api_keys_configuradas": false,
  "historial_directorios": [
    "/ruta/directorio1",
    "/ruta/directorio2"
  ]
}
```

### OLLAMA (Requerido para Fase 2)
Para la clasificación por IA:

```bash
# Instalar OLLAMA
curl -fsSL https://ollama.ai/install.sh | sh

# Ejecutar servidor
ollama serve

# Instalar modelos
ollama pull gemma2
ollama pull llama3.2
```

## 📊 Salidas del Sistema

### Archivo de Archivos Únicos
```json
{
  "timestamp": "2025-09-21T16:30:00.123456",
  "directorio_origen": "/ruta/del/directorio",
  "total_archivos_unicos": 150,
  "archivos_unicos": [
    "/ruta/archivo1.pdf",
    "/ruta/archivo2.pdf"
  ],
  "session_log": [
    {
      "timestamp": "2025-09-21T16:30:00.123456",
      "action": "deteccion_completada",
      "stats": {
        "total_duplicate_groups": 5,
        "total_duplicate_files": 12,
        "wasted_files": 7,
        "wasted_size_mb": 145.6
      }
    }
  ]
}
```

### Directorio de Cuarentena
```
DUPLICADOS_CUARENTENA_20250921_163000/
├── documento_duplicado_1.pdf
├── copia_de_informe_2.pdf
└── backup_presentacion_3.pdf
```

## 🔧 Solución de Problemas

### Problemas Comunes

**Error de importación de módulos**:
```bash
# Verificar que estás en el directorio correcto
python test_fase1_simple.py
```

**Problemas de codificación en Windows**:
- Usar `menu_ascii.py` en lugar de `main.py`
- Verificar que la consola soporte UTF-8

**Sin permisos para archivos**:
- Ejecutar como administrador en Windows
- Verificar permisos de lectura/escritura en el directorio

**Archivos PDF corruptos**:
- El sistema continúa procesando aunque algunos archivos fallen
- Revisar los logs para identificar archivos problemáticos

### Logs y Diagnósticos

El sistema genera logs detallados que incluyen:
- Archivos procesados exitosamente
- Errores encontrados y archivos problemáticos
- Estadísticas de rendimiento
- Operaciones realizadas

## 🔮 Próximas Funcionalidades

### Fase 2: Clasificación por IA
- ✅ Módulo base implementado con OLLAMA
- ✅ Integración con el menú principal
- ✅ Procesamiento en lotes sin límites
- ✅ Clasificación jerárquica de 3 niveles

### Fase 3: Organización y Metadatos
- ✅ Módulo base implementado
- 🔄 Integración con el menú principal
- 🔄 Organización física automática
- 🔄 Escritura de metadatos embebidos

### Mejoras Futuras
- 🔄 Interfaz gráfica (GUI)
- 🔄 Soporte para más formatos de archivo
- 🔄 Integración con bases de datos
- 🔄 API REST para automatización
- 🔄 Plugins y extensiones

## 📄 Licencia

Este proyecto está disponible bajo los términos especificados por el autor.

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature
3. Commit tus cambios
4. Push a la rama
5. Abre un Pull Request

## 📞 Soporte

Para soporte, preguntas o reportar bugs:

1. Revisa esta documentación
2. Ejecuta las pruebas incluidas
3. Revisa los logs generados
4. Abre un issue en el repositorio del proyecto

---

**¡Transforma tu biblioteca PDF caótica en una colección inteligente y organizada!** 📚✨