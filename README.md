# 🚀 Fenegro API Schema Analyzer

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Active-brightgreen.svg)](https://github.com/pachidam2/fe-swag-meta)

A comprehensive Python tool for extracting, analyzing, and documenting OpenAPI/Swagger specifications from Fenegro APIs. This tool generates detailed metadata catalogs, field-level documentation, and structured reports for all your API specifications.

## Overview

This project provides tools to:
- Parse OpenAPI/Swagger specifications
- Extract API endpoints, parameters, and response schemas
- Generate comprehensive reports of the API structure
- Export data to various formats (JSON, Excel, CSV)

## ✨ Features

- 🔍 **Multi-API Processing**: Analyze multiple OpenAPI JSON files simultaneously
- 📊 **Comprehensive Field Extraction**: Extract all field metadata including types, descriptions, examples, and enum values
- 🏷️ **Enum Value Detection**: Automatically detect and document enumerated values from schemas
- 📋 **Structured Output**: Generate Excel files with multiple tabs for different views of your data
- 🎯 **API Summary**: High-level overview of all endpoints and their descriptions
- 🔧 **Flexible Export**: Support for Excel, CSV, and JSON output formats
- 📁 **Source Tracking**: Track which JSON file each field comes from
- 🚀 **Command Line Interface**: Easy-to-use CLI for different operations
- 📈 **Detailed Analytics**: Comprehensive analysis of API structure and field relationships

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd Fenegro
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables (optional):
```bash
cp .env.example .env
# Edit .env with your configuration
```

## 🚀 Quick Start

```bash
# Generate comprehensive structured table from all JSON files
python generate_structured_table.py

# This will create:
# - fenegro_structured_table.xlsx (with 3 tabs)
# - fenegro_structured_table.csv
```

## 📖 Usage

### Main Scripts

```bash
# Generate structured table (recommended)
python generate_structured_table.py

# Use the main CLI interface
python main.py schema

# Analyze specific APIs
python analyze_both_apis.py

# Extract field metadata
python extract_field_metadata.py
```

### Command Line Options

- `extract`: Extract all API data from the OpenAPI specification
- `report`: Generate various types of reports
- `export`: Export data to different formats
- `analyze`: Perform detailed analysis of the API structure

## 📁 Project Structure

```
Fenegro/
├── src/                    # Core modules
│   ├── __init__.py
│   ├── scraper.py          # OpenAPI JSON parsing and extraction
│   ├── analyzer.py         # Data analysis and reporting
│   ├── exporter.py         # Export to various formats
│   ├── utils.py            # Utility functions
│   └── schema_analyzer.py  # Schema flattening and field extraction
├── data/                   # OpenAPI JSON specifications
│   ├── entitydatacommand.json
│   ├── entitydataquery.json
│   ├── productcommand.json
│   ├── productquery.json
│   ├── journeycommand.json
│   ├── journeyquery.json
│   └── journeylogic.json
├── output/                 # Generated reports and exports
├── tests/                  # Test files
├── main.py                 # Main CLI interface
├── generate_structured_table.py  # Main script for structured output
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Configuration

The project uses environment variables for configuration:

- `API_BASE_URL`: Base URL for the Fenegro API
- `OUTPUT_DIR`: Directory for generated outputs
- `LOG_LEVEL`: Logging level (DEBUG, INFO, WARNING, ERROR)

## 📊 Output Format

The tool generates comprehensive Excel files with three tabs:

### 1. **Structured_Table** - Complete Field-Level Data
- **API Folder Name**: Source API category (e.g., "Entity Data Query")
- **API Name**: Full endpoint path (e.g., "GET /api/entity/{id}")
- **Wrapper Name**: Response wrapper DTO
- **DTO Name**: Actual data object
- **Column Name**: Field name
- **Description**: Field description
- **Data Type**: Data type with format details
- **Example Value**: Example values from schemas
- **Enumerated Values / Notes**: Enum values, required status, deprecated info
- **JSON File Name**: Source JSON file

### 2. **API_Summary** - High-Level API Overview
- **API Folder Name**: API category
- **API Name**: Endpoint path
- **Description**: Endpoint description
- **Method**: HTTP method (GET, POST, PUT, DELETE)
- **JSON File Name**: Source file

### 3. **Summary** - Statistics and Metrics
- Total fields, unique APIs, DTOs, enum fields, etc.

## 📁 Supported Input Formats

- **OpenAPI 3.0+ JSON specifications**
- **Swagger 2.0 JSON specifications**
- **Multiple JSON files** (processed simultaneously)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For questions or issues, please open an issue on the repository.
