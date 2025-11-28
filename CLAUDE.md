# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python-based user story estimation tool that analyzes user stories from Excel files and uses Google's Gemini AI to break them down into development tasks with time estimates. The tool can optionally analyze existing websites using Selenium to provide better context for migration/modification tasks.

## Key Commands

### Running the Estimator
```bash
# Basic execution (processes hucolaypola.xlsx)
python estimador.py

# With URL analysis for better context
python estimador.py --url https://example.com

# Activate virtual environment first
source venv/bin/activate
```

### Dependencies
The project uses a Python virtual environment. Install dependencies:
```bash
source venv/bin/activate
pip install pandas openpyxl google-generativeai selenium webdriver-manager
```

## Architecture

### Core Components

- **estimador.py**: Main script containing all functionality
- **Input**: Excel file (hucolaypola.xlsx) with user stories containing Title, Description, Acceptance Criteria, and optional URL/Link columns
- **Template**: plantilla-hu.xlsx serves as the output template
- **Output**: plantilla_estimada_colaypola.xlsx with estimated tasks

### Key Functions

- `configurar_api()`: Sets up Google Gemini API connection
- `analizar_url_con_selenium()`: Web scraping with screenshot capture for context
- `cargar_historias_con_links()`: Excel parsing with hyperlink extraction
- `analizar_historia_con_ia()`: AI-powered task breakdown and estimation
- `procesar_estimaciones()`: Main orchestration function

### AI Integration

The tool uses Google Gemini 2.5-pro model with a specific prompt structure that:
- Formats acceptance criteria for better readability
- Breaks down stories into 4-7 high-level tasks
- Assigns Backend/Frontend roles based on keywords
- Estimates time using Fibonacci-like scale: 1, 2, 3, 5, 8, 13, 20 hours

### Configuration

- **CONTEXTO_TECNICO_PROYECTO**: Project-specific context (currently set for Strapi to Drupal 10 migration)
- **File paths**: ARCHIVO_ENTRADA, ARCHIVO_PLANTILLA, ARCHIVO_SALIDA
- **Keywords**: BACKEND_KEYWORDS and FRONTEND_KEYWORDS for role assignment

### Security Note

The code contains a hardcoded API key (line 37) which should be moved to environment variables for production use.