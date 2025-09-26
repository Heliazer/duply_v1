# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **PDF Library Management Ecosystem** - a Python desktop application that transforms disorganized PDF collections into intelligent, efficient, and portable knowledge libraries. The system addresses the complete digital cataloging lifecycle through three integrated phases:

1. **Cleanup**: Identify and manage duplicate files to ensure a unique collection
2. **Classification**: Use AI to understand document content and assign precise thematic categories
3. **Organization**: Structure the library physically and embed intelligence as permanent PDF metadata

## Architecture

The codebase consists of two main layers:

### Integration Layer (Main Programs)

- **`menu_ascii.py`** - Primary entry point with interactive menu (ASCII-compatible for Windows)
- **`main.py`** - Full-featured menu with Unicode/emoji support
- **`fase1_deteccion_duplicados.py`** - Standalone Phase 1 execution
- **`fase2_clasificacion_ia.py`** - Standalone Phase 2 execution with Gemini AI
- **`fase3_organizacion_metadatos.py`** - Standalone Phase 3 execution

### Core Modules (Reusable Libraries)

- **`1_duplicados_mod/`** - Duplicate detection engine
  - `duplicate_detector.py` - Multi-algorithm duplicate detection (hash, size, hybrid)
  - `ejemplo_duplicate_detector.py` - Usage examples

- **`2_clasificacion_mod/`** - AI-powered PDF classification
  - `pdf_classification_engine.py` - Google Gemini AI classification engine
  - `ejemplo_pdf_classification_engine.py` - Usage examples

- **`3_keywords_mod/`** - PDF metadata manipulation
  - `pdf_metadata_tools.py` - Safe PDF metadata read/write operations
  - `test_pdf_metadata_tools.py` - Comprehensive test suite

### Additional Files

 **`fase2_clasificacion_ollama.py`** - Alternative implementation (legacy)
 **`motor_clasificacion_ollama.py`** - Alternative engine implementation (legacy)
 ** Various `test_`**  files for testing specific functionalities

## Development Commands

### Primary Application Entry Points

```bash
# Recommended: ASCII-compatible menu (Windows safe)
python menu_ascii.py

# Full-featured menu (requires UTF-8 terminal support)
python main.py

# Direct phase execution
python fase1_deteccion_duplicados.py
python fase2_clasificacion_ia.py  # Requires OLLAMA local server
python fase3_organizacion_metadatos.py
```

### Testing & Validation

```bash

# Core functionality tests
python test_fase1_simple.py          # Phase 1 duplicate detection
python test_fase2_simple.py          # Phase 2 AI classification
python test_integracion_completa.py  # End-to-end integration
python test_menu.py                  # Menu system validation

# Module-specific tests
python 1_duplicados_mod/ejemplo_duplicate_detector.py
python 2_clasificacion_mod/ejemplo_pdf_classification_engine.py
python 3_keywords_mod/test_pdf_metadata_tools.py

# Experimental features
python test_integracion_ollama.py    # Local AI testing
python test_gemma_integration.py     # Gemma model testing
```

### Installation & Setup
```bash
# Install required dependencies
pip install PyMuPDF requests PyPDF2 colorama rich

# Install and start OLLAMA local server
# Download from: https://ollama.ai
ollama pull llama3.2  # or another model
```

### Configuration Setup
```bash
# Start OLLAMA server (required for Phase 2)
ollama serve

# Pull a compatible model
ollama pull gemma2
# or
ollama pull llama3.2

# System config is auto-generated in ecosystem_config.json
```

## Key Technical Architecture

### Workflow Integration

The system orchestrates three phases that can run independently or sequentially:

1. **Duplicate Detection** → Produces `archivos_unicos_TIMESTAMP.json`
2. **AI Classification** → Consumes unique files, produces classification metadata
3. **Metadata Embedding** → Applies classification to PDF metadata and organizes files

### State Management

- **`ecosystem_config.json`** - Persistent user preferences and directory history
- **`logs/`** - Comprehensive logging for all operations
- **Output files** - JSON/CSV exports with complete operation metadata

### Local AI Management

- OLLAMA local server integration
- Multiple model support (Llama, Gemma, Mistral, etc.)
- No API keys or quotas required

### Error Recovery & Logging

- **`ecosystem_logger.py`** - Centralized logging system
- Graceful handling of corrupted PDFs and permission errors
- Session-based operation tracking with rollback capabilities

## Module Import Patterns

```python
# Integration layer imports
from fase1_deteccion_duplicados import main as run_phase1
from fase2_clasificacion_ia import main as run_phase2

# Core module imports
from duplicate_detector import DuplicateDetector
from pdf_classification_engine import PDFClassificationEngine
from pdf_metadata_tools import PDFMetadataManager

# Usage examples
detector = DuplicateDetector()
duplicates = detector.find_duplicates('/path/to/pdfs')

engine = PDFClassificationEngine(modelo="gemma2")
result = engine.classify_single_pdf("document.pdf")
```

## Platform Compatibility


### Windows-Specific Considerations

- Use `menu_ascii.py` for maximum compatibility
- UTF-8 encoding issues resolved in ASCII version
- Path handling uses `pathlib` for cross-platform support

### Terminal Requirements

- **`menu_ascii.py`** - Works in any Windows terminal
- **`main.py`** - Requires UTF-8 capable terminal for emoji display
- Colorama provides cross-platform color support

## Configuration Files

### `ecosystem_config.json` (Auto-generated)

```json
{
  "ultimo_directorio": "/recent/path",
  "metodo_deteccion_preferido": "hybrid",
  "usar_colores": true,
  "api_keys_configuradas": false,
  "historial_directorios": ["/path1", "/path2"]
}
```

OLLAMA Requirements
- OLLAMA server running on localhost:11434
- At least one language model installed (gemma2, llama3.2, mistral, etc.)
- Adequate system resources (4GB+ RAM recommended)