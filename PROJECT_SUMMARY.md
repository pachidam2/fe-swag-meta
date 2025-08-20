# Fenegro Swagger API Scraper - Project Summary

## 🎯 What We Built

We've created a comprehensive Python project that extracts, analyzes, and flattens OpenAPI/Swagger specifications from the Fenegro APIs into tabular format. This project is specifically designed to build a complete data model/metadata catalog of all columns/fields in the Fenegro system.

## 🏗️ Project Architecture

### Core Modules

1. **`src/scraper.py`** - Main OpenAPI data extraction engine
2. **`src/analyzer.py`** - API structure analysis and reporting
3. **`src/exporter.py`** - Data export to Excel, CSV, and JSON
4. **`src/schema_analyzer.py`** - **NEW**: Comprehensive schema flattening and field metadata extraction
5. **`src/utils.py`** - Utility functions and helpers

### Main Scripts

1. **`main.py`** - Command-line interface with multiple commands
2. **`extract_field_metadata.py`** - **NEW**: Specialized script for extracting complete field metadata
3. **`analyze_both_apis.py`** - Comprehensive analysis of both APIs
4. **`demo.py`** - Demonstration of project capabilities

## 🚀 Key Features

### 1. **Complete Field Metadata Extraction**
- Extracts ALL fields from ALL schemas and API responses
- Flattens nested objects (especially "Data" objects) into tabular format
- Captures field names, data types, descriptions, examples, and possible values
- Handles enums, required fields, nullable fields, and deprecated fields

### 2. **Data Object Expansion**
- Automatically expands "Data" objects in API responses
- Shows all functional columns that are nested within response structures
- Creates a flat, searchable table of all available fields

### 3. **Multiple Export Formats**
- **Excel**: Multiple sheets with comprehensive field breakdowns
- **CSV**: Flat table format for easy analysis
- **JSON**: Structured data for programmatic use
- **Markdown**: Human-readable documentation

### 4. **Comprehensive Analysis**
- Analyzes both Entity Data Command API and Entity Data Query API
- Combines metadata from both sources
- Provides field type breakdowns and statistics
- Identifies common patterns and differences

## 📊 What You Get

### Field Metadata for Each Column
- **Column Name**: The actual field name (e.g., `lifecycleStatus`)
- **Data Type**: String, integer, enum, reference, etc.
- **Description**: Field description from the API spec
- **Example Values**: Sample data provided in the spec
- **Possible Values**: Enum values (e.g., `OnboardingInProgress`, `Compliant`, etc.)
- **Required/Optional**: Whether the field is mandatory
- **Format**: Date-time, UUID, etc.
- **Nullable**: Whether the field can be null
- **Deprecated**: Whether the field is deprecated

### Expanded Data Objects
- All fields within "Data" objects are flattened and shown
- Nested object structures are resolved
- Array types are analyzed
- Schema references are resolved

## 🛠️ How to Use

### Quick Start
```bash
# Install dependencies
pip install -r requirements.txt

# Extract field metadata from both APIs
python extract_field_metadata.py

# Or use the main CLI
python main.py schema
```

### Command Line Options
```bash
# Extract API data
python main.py extract

# Generate reports
python main.py report --type summary

# Export data
python main.py export --format excel

# Analyze API structure
python main.py analyze

# NEW: Analyze and flatten schemas
python main.py schema

# Show project info
python main.py info
```

### Specialized Field Extraction
```bash
# Extract complete field metadata (recommended)
python extract_field_metadata.py
```

## 📁 Output Files

### Excel Export (`fenegro_complete_field_metadata.xlsx`)
- **All_Fields**: Complete flattened table of all fields
- **Summary**: Overall statistics and metrics
- **Field_Types**: Breakdown by data type
- **Enum_Fields**: Fields with possible values
- **Required_Fields**: Mandatory fields only
- **API_Comparison**: Side-by-side comparison

### CSV Export (`fenegro_complete_field_metadata.csv`)
- Single flat table with all field metadata
- Easy to import into databases or analysis tools

### JSON Export (`fenegro_complete_field_metadata.json`)
- Structured data for programmatic use
- Complete metadata preservation

### Markdown Catalog (`fenegro_field_catalog.md`)
- Human-readable documentation
- Organized by API and context
- Easy to share and review

## 🔍 Example Output

For a field like `lifecycleStatus`, you'll get:

| Field Name | Data Type | Description | Example | Possible Values | Required |
|------------|-----------|-------------|---------|-----------------|----------|
| lifecycleStatus | enum(7 values) | Lifecycle status | OnboardingInProgress | Unknown, OnboardingInProgress, MaintenanceInProgress, Compliant, ReviewInProgress, PendingOffboarding, ClientOffboarded | No |

## 🎯 Use Cases

### 1. **Data Modeling**
- Understand the complete data structure of Fenegro
- Identify all available fields and their properties
- Plan database schemas and data migrations

### 2. **API Integration**
- Know exactly what data is available from each endpoint
- Understand field requirements and constraints
- Plan data transformations and mappings

### 3. **Documentation**
- Generate comprehensive field catalogs
- Create data dictionaries
- Document API capabilities

### 4. **Analysis**
- Identify field usage patterns
- Find deprecated or unused fields
- Analyze data type distributions

## 🚀 Next Steps

1. **Run the extraction**: `python extract_field_metadata.py`
2. **Review the Excel output**: Check the `All_Fields` sheet
3. **Analyze specific fields**: Use the search and filter capabilities
4. **Customize the output**: Modify the export formats as needed
5. **Integrate with your tools**: Import CSV/Excel into your analysis tools

## 💡 Tips

- The **Excel export** is the most comprehensive - start there
- Use the **Enum_Fields** sheet to see all fields with possible values
- The **Required_Fields** sheet shows mandatory fields
- The **API_Comparison** sheet shows differences between Command and Query APIs
- All nested "Data" objects are automatically expanded for complete visibility

This project gives you a complete, searchable, tabular view of every field in the Fenegro system - exactly what you need for building comprehensive data models and understanding the complete data landscape!
