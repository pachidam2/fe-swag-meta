#!/usr/bin/env python3
"""
Fenegro Field Metadata Extractor

This script extracts detailed field metadata from both Fenegro APIs:
1. Entity Data Command API
2. Entity Data Query API

It flattens all schemas into tabular format, expanding nested objects (especially "Data" objects)
to show all functional columns with complete metadata.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Any
import sys

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from scraper import SwaggerScraper
from schema_analyzer import SchemaAnalyzer
from utils import setup_logging, ensure_directory


def setup_logging_for_script():
    """Set up logging for the script."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def extract_api_field_metadata(api_file: str, api_name: str) -> Dict[str, Any]:
    """
    Extract field metadata from a single API file.
    
    Args:
        api_file: Path to the OpenAPI JSON file
        api_name: Name of the API for identification
        
    Returns:
        Dictionary containing extracted field metadata
    """
    logging.info(f"📊 Extracting field metadata from {api_name}...")
    
    try:
        # First extract the API data
        scraper = SwaggerScraper(api_file)
        extracted_data = scraper.extract_all()
        
        # Save extracted data for schema analyzer
        temp_extracted_file = Path(f"temp_{api_name.lower().replace(' ', '_')}_extracted.json")
        scraper.save_data(extracted_data, temp_extracted_file)
        
        # Now analyze the schemas
        schema_analyzer = SchemaAnalyzer(str(temp_extracted_file))
        analysis = schema_analyzer.analyze_all_schemas()
        
        # Clean up temp file
        temp_extracted_file.unlink()
        
        # Add API identification
        analysis['api_name'] = api_name
        analysis['source_file'] = api_file
        
        logging.info(f"✅ {api_name} field extraction completed: {analysis['summary']['total_fields']} fields")
        
        return analysis
        
    except Exception as e:
        logging.error(f"❌ Error extracting from {api_name}: {e}")
        return {
            'api_name': api_name,
            'error': str(e),
            'summary': {
                'total_fields': 0,
                'total_schemas': 0,
                'total_endpoints': 0
            }
        }


def combine_field_metadata(command_analysis: Dict[str, Any], query_analysis: Dict[str, Any]) -> Dict[str, Any]:
    """
    Combine field metadata from both APIs into a unified structure.
    
    Args:
        command_analysis: Analysis from Command API
        query_analysis: Analysis from Query API
        
    Returns:
        Combined field metadata
    """
    logging.info("🔗 Combining field metadata from both APIs...")
    
    combined = {
        'combined_summary': {
            'command_api_fields': command_analysis.get('summary', {}).get('total_fields', 0),
            'query_api_fields': query_analysis.get('summary', {}).get('total_fields', 0),
            'total_combined_fields': 0,
            'unique_field_names': 0,
            'fields_with_enums': 0,
            'fields_with_examples': 0
        },
        'command_api': command_analysis,
        'query_api': query_analysis,
        'unified_fields': []
    }
    
    # Collect all fields from both APIs
    all_fields = []
    
    # Add Command API fields
    if 'flattened_data' in command_analysis:
        for field in command_analysis['flattened_data']:
            field['source_api'] = 'Command API'
            all_fields.append(field)
    
    # Add Query API fields
    if 'flattened_data' in query_analysis:
        for field in query_analysis['flattened_data']:
            field['source_api'] = 'Query API'
            all_fields.append(field)
    
    combined['combined_summary']['total_combined_fields'] = len(all_fields)
    
    # Find unique field names
    unique_field_names = set(field.get('field_name', '') for field in all_fields)
    combined['combined_summary']['unique_field_names'] = len(unique_field_names)
    
    # Count fields with enums and examples
    enum_fields = [f for f in all_fields if f.get('enum_values')]
    example_fields = [f for f in all_fields if f.get('example')]
    
    combined['combined_summary']['fields_with_enums'] = len(enum_fields)
    combined['combined_summary']['fields_with_examples'] = len(example_fields)
    
    # Create unified fields list
    combined['unified_fields'] = all_fields
    
    logging.info("✅ Field metadata combination completed")
    return combined


def export_combined_metadata(combined_analysis: Dict[str, Any], output_dir: Path) -> None:
    """
    Export the combined field metadata to various formats.
    
    Args:
        combined_analysis: Combined field metadata
        output_dir: Output directory
    """
    logging.info(f"📤 Exporting combined field metadata to {output_dir}")
    
    try:
        # Export to Excel
        excel_file = output_dir / "fenegro_complete_field_metadata.xlsx"
        
        import pandas as pd
        with pd.ExcelWriter(excel_file, engine='openpyxl') as writer:
            # All fields sheet
            if combined_analysis['unified_fields']:
                df = pd.DataFrame(combined_analysis['unified_fields'])
                df.to_excel(writer, sheet_name='All_Fields', index=False)
                
                # Auto-adjust column widths
                worksheet = writer.sheets['All_Fields']
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width
            
            # Summary sheet
            summary_data = []
            for key, value in combined_analysis['combined_summary'].items():
                summary_data.append([key, value])
            
            df = pd.DataFrame(summary_data, columns=['Metric', 'Value'])
            df.to_excel(writer, sheet_name='Summary', index=False)
            
            # Field types breakdown
            if combined_analysis['unified_fields']:
                type_counts = {}
                for field in combined_analysis['unified_fields']:
                    data_type = field.get('data_type', 'Unknown')
                    type_counts[data_type] = type_counts.get(data_type, 0) + 1
                
                type_data = [[data_type, count] for data_type, count in type_counts.items()]
                df = pd.DataFrame(type_data, columns=['Data Type', 'Count'])
                df.to_excel(writer, sheet_name='Field_Types', index=False)
            
            # Fields with enums
            enum_fields = [f for f in combined_analysis['unified_fields'] if f.get('enum_values')]
            if enum_fields:
                enum_data = []
                for field in enum_fields:
                    enum_data.append([
                        field.get('field_name', ''),
                        field.get('field_path', ''),
                        field.get('source_api', ''),
                        field.get('context', ''),
                        field.get('data_type', ''),
                        ', '.join(map(str, field.get('enum_values', []))),
                        field.get('example', '')
                    ])
                
                df = pd.DataFrame(enum_data, columns=[
                    'Field Name', 'Field Path', 'Source API', 'Context', 'Data Type', 
                    'Enum Values', 'Example'
                ])
                df.to_excel(writer, sheet_name='Enum_Fields', index=False)
            
            # Required fields
            required_fields = [f for f in combined_analysis['unified_fields'] if f.get('required', False)]
            if required_fields:
                required_data = []
                for field in required_fields:
                    required_data.append([
                        field.get('field_name', ''),
                        field.get('field_path', ''),
                        field.get('source_api', ''),
                        field.get('context', ''),
                        field.get('data_type', ''),
                        field.get('description', '')
                    ])
                
                df = pd.DataFrame(required_data, columns=[
                    'Field Name', 'Field Path', 'Source API', 'Context', 'Data Type', 'Description'
                ])
                df.to_excel(writer, sheet_name='Required_Fields', index=False)
            
            # API comparison
            api_comparison = [
                ['Metric', 'Command API', 'Query API', 'Combined'],
                ['Total Fields', combined_analysis['combined_summary']['command_api_fields'], 
                 combined_analysis['combined_summary']['query_api_fields'],
                 combined_analysis['combined_summary']['total_combined_fields']],
                ['Total Schemas', combined_analysis['command_api'].get('summary', {}).get('total_schemas', 0),
                 combined_analysis['query_api'].get('summary', {}).get('total_schemas', 0), ''],
                ['Total Endpoints', combined_analysis['command_api'].get('summary', {}).get('total_endpoints', 0),
                 combined_analysis['query_api'].get('summary', {}).get('total_endpoints', 0), '']
            ]
            
            df = pd.DataFrame(api_comparison[1:], columns=api_comparison[0])
            df.to_excel(writer, sheet_name='API_Comparison', index=False)
        
        logging.info(f"✅ Excel export completed: {excel_file}")
        
        # Export to CSV
        csv_file = output_dir / "fenegro_complete_field_metadata.csv"
        if combined_analysis['unified_fields']:
            df = pd.DataFrame(combined_analysis['unified_fields'])
            df.to_csv(csv_file, index=False, encoding='utf-8')
            logging.info(f"✅ CSV export completed: {csv_file}")
        
        # Export to JSON
        json_file = output_dir / "fenegro_complete_field_metadata.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(combined_analysis, f, indent=2, ensure_ascii=False)
        logging.info(f"✅ JSON export completed: {json_file}")
        
        # Generate markdown catalog
        catalog_file = output_dir / "fenegro_field_catalog.md"
        catalog_content = generate_field_catalog(combined_analysis)
        with open(catalog_file, 'w', encoding='utf-8') as f:
            f.write(catalog_content)
        logging.info(f"✅ Markdown catalog completed: {catalog_file}")
        
    except Exception as e:
        logging.error(f"❌ Error during export: {e}")
        raise


def generate_field_catalog(combined_analysis: Dict[str, Any]) -> str:
    """
    Generate a comprehensive markdown catalog of all fields.
    
    Args:
        combined_analysis: Combined field metadata
        
    Returns:
        Markdown formatted field catalog
    """
    catalog = f"""# Fenegro Complete Field Metadata Catalog

## Overview
- **Command API Fields**: {combined_analysis['combined_summary']['command_api_fields']}
- **Query API Fields**: {combined_analysis['combined_summary']['query_api_fields']}
- **Total Combined Fields**: {combined_analysis['combined_summary']['total_combined_fields']}
- **Unique Field Names**: {combined_analysis['combined_summary']['unique_field_names']}
- **Fields with Enums**: {combined_analysis['combined_summary']['fields_with_enums']}
- **Fields with Examples**: {combined_analysis['combined_summary']['fields_with_examples']}

## API Comparison

### Command API
- **Total Fields**: {combined_analysis['combined_summary']['command_api_fields']}
- **Total Schemas**: {combined_analysis['command_api'].get('summary', {}).get('total_schemas', 0)}
- **Total Endpoints**: {combined_analysis['command_api'].get('summary', {}).get('total_endpoints', 0)}

### Query API
- **Total Fields**: {combined_analysis['combined_summary']['query_api_fields']}
- **Total Schemas**: {combined_analysis['query_api'].get('summary', {}).get('total_schemas', 0)}
- **Total Endpoints**: {combined_analysis['query_api'].get('summary', {}).get('total_endpoints', 0)}

## Field Details

"""
    
    # Group fields by source API
    fields_by_api = {}
    for field in combined_analysis['unified_fields']:
        api = field.get('source_api', 'Unknown')
        if api not in fields_by_api:
            fields_by_api[api] = []
        fields_by_api[api].append(field)
    
    for api_name, fields in fields_by_api.items():
        catalog += f"### {api_name}\n\n"
        
        # Group fields by context
        fields_by_context = {}
        for field in fields:
            context = field.get('context', 'Unknown')
            if context not in fields_by_context:
                fields_by_context[context] = []
            fields_by_context[context].append(field)
        
        for context, context_fields in sorted(fields_by_context.items()):
            catalog += f"#### {context}\n\n"
            
            for field in sorted(context_fields, key=lambda x: x.get('field_path', '')):
                catalog += f"##### {field.get('field_name', 'Unknown')}\n\n"
                catalog += f"- **Path**: `{field.get('field_path', '')}`\n"
                catalog += f"- **Type**: {field.get('data_type', '')}\n"
                catalog += f"- **Required**: {field.get('required', False)}\n"
                catalog += f"- **Source API**: {field.get('source_api', '')}\n"
                
                if field.get('description'):
                    catalog += f"- **Description**: {field.get('description')}\n"
                
                if field.get('example'):
                    catalog += f"- **Example**: {field.get('example')}\n"
                
                if field.get('enum_values'):
                    catalog += f"- **Possible Values**: {', '.join(map(str, field.get('enum_values', [])))}\n"
                
                if field.get('format'):
                    catalog += f"- **Format**: {field.get('format')}\n"
                
                if field.get('nullable'):
                    catalog += f"- **Nullable**: Yes\n"
                
                if field.get('deprecated'):
                    catalog += f"- **Deprecated**: Yes\n"
                
                catalog += "\n"
    
    return catalog


def main():
    """Main function to extract field metadata from both APIs."""
    setup_logging_for_script()
    
    logging.info("🚀 Starting Fenegro Field Metadata Extraction")
    
    # File paths
    command_api_file = "data/entitydatacommand.json"
    query_api_file = "data/entitydataquery.json"
    
    # Check if files exist
    if not Path(command_api_file).exists():
        logging.error(f"❌ Command API file not found: {command_api_file}")
        return
    
    if not Path(query_api_file).exists():
        logging.error(f"❌ Query API file not found: {query_api_file}")
        return
    
    # Ensure output directory exists
    output_dir = ensure_directory("output")
    
    try:
        # Extract field metadata from both APIs
        logging.info("📊 Extracting field metadata from Entity Data Command API...")
        command_analysis = extract_api_field_metadata(command_api_file, "Entity Data Command API")
        
        logging.info("📊 Extracting field metadata from Entity Data Query API...")
        query_analysis = extract_api_field_metadata(query_api_file, "Entity Data Query API")
        
        # Combine the metadata
        logging.info("🔗 Combining field metadata from both APIs...")
        combined_analysis = combine_field_metadata(command_analysis, query_analysis)
        
        # Export the combined metadata
        logging.info("📤 Exporting combined field metadata...")
        export_combined_metadata(combined_analysis, output_dir)
        
        # Print summary
        print("\n" + "="*80)
        print("🎉 FENEGRO FIELD METADATA EXTRACTION COMPLETED!")
        print("="*80)
        print(f"📊 Command API: {combined_analysis['combined_summary']['command_api_fields']} fields")
        print(f"📊 Query API: {combined_analysis['combined_summary']['query_api_fields']} fields")
        print(f"🔗 Combined: {combined_analysis['combined_summary']['total_combined_fields']} total fields")
        print(f"🏷️  Unique Field Names: {combined_analysis['combined_summary']['unique_field_names']}")
        print(f"📋 Fields with Enums: {combined_analysis['combined_summary']['fields_with_enums']}")
        print(f"💡 Fields with Examples: {combined_analysis['combined_summary']['fields_with_examples']}")
        print(f"📁 Output Directory: {output_dir}")
        print("="*80)
        print("📁 Generated Files:")
        print(f"   • Excel: fenegro_complete_field_metadata.xlsx")
        print(f"   • CSV: fenegro_complete_field_metadata.csv")
        print(f"   • JSON: fenegro_complete_field_metadata.json")
        print(f"   • Markdown: fenegro_field_catalog.md")
        print("="*80)
        
    except Exception as e:
        logging.error(f"❌ Fatal error during extraction: {e}")
        raise


if __name__ == "__main__":
    main()
