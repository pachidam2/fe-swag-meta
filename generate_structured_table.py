#!/usr/bin/env python3
"""
Fenegro Structured Table Generator

This script generates a comprehensive table in the exact format requested:
- API Name (endpoint path)
- Wrapper Name (response wrapper)
- DTO Name (actual data object)
- Column Name (field name)
- Description
- Data Type (with format details)
- Example Value
- Enumerated Values / Notes
- JSON File Name (source file)

It processes all JSON files in the data directory and properly extracts enum values.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
import pandas as pd
import sys

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from scraper import SwaggerScraper
from utils import setup_logging, ensure_directory


def setup_logging_for_script():
    """Set up logging for the script."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


class StructuredTableGenerator:
    """Generates structured table in the exact format requested."""
    
    def __init__(self):
        self.data_dir = Path("data")
        self.output_dir = Path("output")
        self.all_fields = []
        self.schema_cache = {}  # Cache for resolved schemas
        
    def get_all_json_files(self) -> List[Path]:
        """Get all JSON files from the data directory."""
        json_files = list(self.data_dir.glob("*.json"))
        logging.info(f"Found {len(json_files)} JSON files: {[f.name for f in json_files]}")
        return json_files
    
    def process_single_file(self, json_file: Path) -> List[Dict[str, Any]]:
        """Process a single JSON file and extract all field information."""
        logging.info(f"Processing {json_file.name}...")
        
        try:
            # Extract data using the scraper
            scraper = SwaggerScraper(str(json_file))
            extracted_data = scraper.extract_all()
            
            fields = []
            endpoints = extracted_data.get('endpoints', [])
            schemas = extracted_data.get('schemas', [])
            
            # Process each endpoint's 200 responses
            for endpoint in endpoints:
                # Process all HTTP methods, not just GET
                responses = endpoint.get('responses', {})
                
                for status_code, response in responses.items():
                    if status_code == '200':
                        content = response.get('content', {})
                        
                        for content_type, content_item in content.items():
                            if content_type == 'application/json':
                                schema = content_item.get('schema', {})
                                
                                # Extract fields from this response
                                endpoint_fields = self._extract_fields_from_response(
                                    schema, endpoint, json_file.name, extracted_data
                                )
                                fields.extend(endpoint_fields)
            
            # Also process standalone schemas
            for schema in schemas:
                schema_fields = self._extract_fields_from_schema(
                    schema, json_file.name, extracted_data
                )
                fields.extend(schema_fields)
            
            logging.info(f"✅ {json_file.name}: Extracted {len(fields)} fields")
            return fields
            
        except Exception as e:
            logging.error(f"❌ Error processing {json_file.name}: {e}")
            return []
    
    def _extract_fields_from_response(self, schema: Dict[str, Any], endpoint: Dict[str, Any], 
                                    json_file: str, extracted_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract fields from an API response schema."""
        fields = []
        
        if not schema:
            return fields
        
        # Resolve schema reference if needed
        resolved_schema = self._resolve_schema_reference(schema, extracted_data)
        if not resolved_schema:
            return fields
        
        # Get wrapper and DTO names
        wrapper_name = self._get_wrapper_name(schema, extracted_data)
        dto_name = self._get_dto_name(resolved_schema, extracted_data)
        
        # Get the API name from the endpoint
        api_name = self._extract_api_name(endpoint)
        
        # Extract fields from the resolved schema, passing the API name
        schema_fields = self._extract_fields_from_schema_object(
            resolved_schema, endpoint, json_file, wrapper_name, dto_name, extracted_data, api_name
        )
        fields.extend(schema_fields)
        
        return fields
    
    def _extract_fields_from_schema(self, schema: Dict[str, Any], json_file: str, 
                                  extracted_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract fields from a standalone schema."""
        fields = []
        
        if not schema:
            return fields
        
        schema_name = schema.get('name', 'Unknown')
        
        # Extract fields from the schema object
        schema_fields = self._extract_fields_from_schema_object(
            schema, None, json_file, 'N/A', schema_name, extracted_data, 'N/A'
        )
        fields.extend(schema_fields)
        
        return fields
    
    def _extract_fields_from_schema_object(self, schema: Dict[str, Any], endpoint: Optional[Dict[str, Any]], 
                                         json_file: str, wrapper_name: str, dto_name: str,
                                         extracted_data: Dict[str, Any], api_name: str = 'N/A') -> List[Dict[str, Any]]:
        """Extract fields from a schema object."""
        fields = []
        
        if not schema:
            return fields
        
        # Use the provided API name if available, otherwise extract from endpoint
        if api_name == 'N/A' and endpoint:
            api_name = self._extract_api_name(endpoint)
        
        # Extract properties
        properties = schema.get('properties', {})
        required_fields = schema.get('required', [])
        
        for prop_name, prop_schema in properties.items():
            # Resolve property schema reference if needed
            resolved_prop = self._resolve_schema_reference(prop_schema, extracted_data)
            
            # If no direct reference, try complex schema resolution (allOf, oneOf, anyOf)
            if not resolved_prop:
                resolved_prop = self._resolve_complex_schema(prop_schema, extracted_data)
            
            # Extract field information
            field_info = self._extract_field_info(
                prop_name, resolved_prop or prop_schema, required_fields, extracted_data
            )
            
            # Create the structured field record
            field_record = {
                'API Folder Name': self._get_api_folder_name(json_file),
                'API Name': api_name,
                'Wrapper Name': wrapper_name,
                'DTO Name': dto_name,
                'Column Name': prop_name,
                'Description': field_info.get('description', ''),
                'Data Type': field_info.get('data_type', ''),
                'Example Value': field_info.get('example', ''),
                'Enumerated Values / Notes': field_info.get('notes', ''),
                'JSON File Name': json_file
            }
            
            fields.append(field_record)
        
        return fields
    
    def _resolve_schema_reference(self, schema: Dict[str, Any], extracted_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Resolve a schema reference to get the actual schema."""
        if not schema:
            return None
        
        # Handle different reference formats
        ref_path = None
        if '$ref' in schema:
            ref_path = schema['$ref']
        elif 'reference' in schema:
            ref_path = schema['reference']
        
        if not ref_path or not ref_path.startswith('#/components/schemas/'):
            return None
        
        schema_name = ref_path.split('/')[-1]
        
        # Check cache first
        if schema_name in self.schema_cache:
            return self.schema_cache[schema_name]
        
        # Find schema in extracted data
        schemas = extracted_data.get('schemas', [])
        for schema_obj in schemas:
            if schema_obj.get('name') == schema_name:
                self.schema_cache[schema_name] = schema_obj
                return schema_obj
        
        return None
    
    def _get_wrapper_name(self, schema: Dict[str, Any], extracted_data: Dict[str, Any]) -> str:
        """Get the wrapper name from a schema."""
        # Handle different reference formats
        ref_path = None
        if '$ref' in schema:
            ref_path = schema['$ref']
        elif 'reference' in schema:
            ref_path = schema['reference']
        
        if ref_path and ref_path.startswith('#/components/schemas/'):
            return ref_path.split('/')[-1]
        return 'N/A'
    
    def _get_dto_name(self, schema: Dict[str, Any], extracted_data: Dict[str, Any]) -> str:
        """Get the DTO name from a schema."""
        if schema and 'name' in schema:
            return schema['name']
        return 'N/A'
    
    def _get_api_folder_name(self, json_file: str) -> str:
        """Get the API folder name from JSON filename."""
        # Remove .json extension and convert to title case
        base_name = json_file.replace('.json', '')
        
        # Convert camelCase to Title Case with spaces
        import re
        # Split by camelCase boundaries - improved pattern
        words = re.findall(r'[A-Z][a-z]*|[a-z]+', base_name)
        if words:
            # Capitalize first letter of each word
            title_case = ' '.join(word.capitalize() for word in words)
            return title_case
        else:
            # Fallback: just capitalize first letter
            return base_name.capitalize()
    
    def _resolve_complex_schema(self, schema: Dict[str, Any], extracted_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Resolve complex schemas including allOf, oneOf, anyOf structures."""
        if not schema:
            return None
        
        # Handle allOf array (common in OpenAPI for extending schemas)
        if 'allOf' in schema and schema['allOf']:
            for all_of_item in schema['allOf']:
                if 'reference' in all_of_item or '$ref' in all_of_item:
                    resolved = self._resolve_schema_reference(all_of_item, extracted_data)
                    if resolved:
                        return resolved
        
        # Handle oneOf array
        if 'oneOf' in schema and schema['oneOf']:
            for one_of_item in schema['oneOf']:
                if 'reference' in one_of_item or '$ref' in one_of_item:
                    resolved = self._resolve_schema_reference(one_of_item, extracted_data)
                    if resolved:
                        return resolved
        
        # Handle anyOf array
        if 'anyOf' in schema and schema['anyOf']:
            for any_of_item in schema['anyOf']:
                if 'reference' in any_of_item or '$ref' in any_of_item:
                    resolved = self._resolve_schema_reference(any_of_item, extracted_data)
                    if resolved:
                        return resolved
        
        return None
    
    def _extract_api_name(self, endpoint: Dict[str, Any]) -> str:
        """Extract proper API name from endpoint."""
        if not endpoint:
            return 'N/A'
        
        # Get the path and method
        path = endpoint.get('path', '')
        method = endpoint.get('method', '')
        
        if path:
            # Add method if available
            if method:
                return f"{method.upper()} {path}"
            else:
                return path
        
        return 'N/A'
    
    def _extract_field_info(self, field_name: str, field_schema: Dict[str, Any], 
                           required_fields: List[str], extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract detailed field information including enum values."""
        field_info = {
            'description': field_schema.get('description', ''),
            'data_type': '',
            'example': field_schema.get('example', ''),
            'notes': []
        }
        
        # Determine data type
        schema_type = field_schema.get('type', '')
        format_info = field_schema.get('format', '')
        
        if schema_type == 'string':
            if format_info:
                field_info['data_type'] = f"string ({format_info})"
            else:
                field_info['data_type'] = 'string'
        elif schema_type == 'integer':
            if format_info:
                field_info['data_type'] = f"integer ({format_info})"
            else:
                field_info['data_type'] = 'integer'
        elif schema_type == 'number':
            if format_info:
                field_info['data_type'] = f"number ({format_info})"
            else:
                field_info['data_type'] = 'number'
        elif schema_type == 'boolean':
            field_info['data_type'] = 'boolean'
        elif schema_type == 'array':
            items = field_schema.get('items', {})
            if '$ref' in items:
                ref_name = items['$ref'].split('/')[-1]
                field_info['data_type'] = f"array of {ref_name}"
            else:
                item_type = items.get('type', 'unknown')
                field_info['data_type'] = f"array of {item_type}"
        elif schema_type == 'object':
            field_info['data_type'] = 'object'
        else:
            field_info['data_type'] = schema_type or 'unknown'
        
        # Handle enum values
        if 'enum' in field_schema:
            enum_values = field_schema['enum']
            field_info['data_type'] = f"string (enum)"
            field_info['notes'].append(f"**Enum:** {', '.join(map(str, enum_values))}")
        
        # Handle referenced schemas that might have enums
        ref_path = None
        if '$ref' in field_schema:
            ref_path = field_schema['$ref']
        elif 'reference' in field_schema:
            ref_path = field_schema['reference']
        
        if ref_path and ref_path.startswith('#/components/schemas/'):
            ref_name = ref_path.split('/')[-1]
            # Look up the referenced schema to get enum values
            schemas = extracted_data.get('schemas', [])
            for schema in schemas:
                if schema.get('name') == ref_name:
                    if 'enum' in schema:
                        enum_values = schema['enum']
                        field_info['data_type'] = f"string (enum)"
                        field_info['notes'].append(f"**Enum:** {', '.join(map(str, enum_values))}")
                    break
        
        # Also check if the field schema itself has enum values (direct enum)
        if 'enum' in field_schema:
            enum_values = field_schema['enum']
            field_info['data_type'] = f"string (enum)"
            field_info['notes'].append(f"**Enum:** {', '.join(map(str, enum_values))}")
        
        # Handle required status
        if field_name in required_fields:
            field_info['notes'].append("**Required**")
        
        # Handle nullable
        if field_schema.get('nullable', False):
            field_info['notes'].append("**nullable**")
        
        # Handle deprecated
        if field_schema.get('deprecated', False):
            field_info['notes'].append("**Deprecated**")
        
        # Handle additional constraints
        if field_schema.get('minimum') is not None:
            field_info['notes'].append(f"**Min:** {field_schema['minimum']}")
        if field_schema.get('maximum') is not None:
            field_info['notes'].append(f"**Max:** {field_schema['maximum']}")
        if field_schema.get('pattern'):
            field_info['notes'].append(f"**Pattern:** {field_schema['pattern']}")
        
        # Join notes
        field_info['notes'] = '; '.join(field_info['notes'])
        
        return field_info
    
    def generate_structured_table(self) -> pd.DataFrame:
        """Generate the complete structured table from all JSON files."""
        logging.info("🚀 Starting structured table generation...")
        
        # Get all JSON files
        json_files = self.get_all_json_files()
        
        # Process each file
        for json_file in json_files:
            file_fields = self.process_single_file(json_file)
            self.all_fields.extend(file_fields)
        
        # Create DataFrame
        if self.all_fields:
            df = pd.DataFrame(self.all_fields)
            logging.info(f"✅ Generated structured table with {len(df)} fields")
            return df
        else:
            logging.warning("No fields extracted")
            return pd.DataFrame()
    
    def export_to_excel(self, df: pd.DataFrame, output_file: Path) -> None:
        """Export the structured table to Excel."""
        logging.info(f"📤 Exporting to Excel: {output_file}")
        
        try:
            with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
                # Main table
                df.to_excel(writer, sheet_name='Structured_Table', index=False)
                
                # Auto-adjust column widths
                worksheet = writer.sheets['Structured_Table']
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
                
                # Summary statistics
                summary_data = [
                    ['Metric', 'Value'],
                    ['Total Fields', len(df)],
                    ['Unique API Folders', df['API Folder Name'].nunique()],
                    ['Unique APIs', df['API Name'].nunique()],
                    ['Unique DTOs', df['DTO Name'].nunique()],
                    ['JSON Files', df['JSON File Name'].nunique()],
                    ['Fields with Enums', len(df[df['Enumerated Values / Notes'].str.contains('Enum:', na=False)])],
                    ['Required Fields', len(df[df['Enumerated Values / Notes'].str.contains('Required', na=False)])],
                    ['Deprecated Fields', len(df[df['Enumerated Values / Notes'].str.contains('Deprecated', na=False)])]
                ]
                
                summary_df = pd.DataFrame(summary_data[1:], columns=summary_data[0])
                summary_df.to_excel(writer, sheet_name='Summary', index=False)
                
                # API Summary tab - API Folders, API Names, and Descriptions
                api_summary_data = []
                api_summary_data.append(['API Folder Name', 'API Name', 'Description', 'Method', 'JSON File Name'])
                
                # Get unique combinations of API Folder, API Name, and Description
                api_summary_df = df[['API Folder Name', 'API Name', 'Description', 'JSON File Name']].drop_duplicates()
                
                # Extract method from API Name (e.g., "GET /api/..." -> "GET")
                def extract_method(api_name):
                    if pd.isna(api_name) or api_name == 'N/A':
                        return 'N/A'
                    parts = str(api_name).split(' ', 1)
                    return parts[0] if len(parts) > 1 else 'N/A'
                
                api_summary_df['Method'] = api_summary_df['API Name'].apply(extract_method)
                
                # Reorder columns
                api_summary_df = api_summary_df[['API Folder Name', 'API Name', 'Description', 'Method', 'JSON File Name']]
                
                # Remove rows where API Name is N/A (these are standalone schemas)
                api_summary_df = api_summary_df[api_summary_df['API Name'] != 'N/A']
                
                # Sort by API Folder Name, then by API Name
                api_summary_df = api_summary_df.sort_values(['API Folder Name', 'API Name'])
                
                api_summary_df.to_excel(writer, sheet_name='API_Summary', index=False)
                
                # Auto-adjust column widths for API Summary sheet
                worksheet = writer.sheets['API_Summary']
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
            
            logging.info(f"✅ Excel export completed: {output_file}")
            
        except Exception as e:
            logging.error(f"❌ Error exporting to Excel: {e}")
            raise
    
    def export_to_csv(self, df: pd.DataFrame, output_file: Path) -> None:
        """Export the structured table to CSV."""
        logging.info(f"📤 Exporting to CSV: {output_file}")
        
        try:
            df.to_csv(output_file, index=False, encoding='utf-8')
            logging.info(f"✅ CSV export completed: {output_file}")
            
        except Exception as e:
            logging.error(f"❌ Error exporting to CSV: {e}")
            raise


def main():
    """Main function to generate the structured table."""
    setup_logging_for_script()
    
    logging.info("🚀 Starting Fenegro Structured Table Generation")
    
    # Ensure output directory exists
    ensure_directory("output")
    
    try:
        # Create generator
        generator = StructuredTableGenerator()
        
        # Generate structured table
        df = generator.generate_structured_table()
        
        if df.empty:
            logging.error("❌ No data generated")
            return
        
        # Export to Excel
        excel_file = Path("output") / "fenegro_structured_table.xlsx"
        generator.export_to_excel(df, excel_file)
        
        # Export to CSV
        csv_file = Path("output") / "fenegro_structured_table.csv"
        generator.export_to_csv(df, csv_file)
        
        # Print summary
        print("\n" + "="*80)
        print("🎉 FENEGRO STRUCTURED TABLE GENERATION COMPLETED!")
        print("="*80)
        print(f"📊 Total Fields: {len(df)}")
        print(f"📁 Unique API Folders: {df['API Folder Name'].nunique()}")
        print(f"🌐 Unique APIs: {df['API Name'].nunique()}")
        print(f"📋 Unique DTOs: {df['DTO Name'].nunique()}")
        print(f"📁 JSON Files: {df['JSON File Name'].nunique()}")
        print(f"🏷️  Fields with Enums: {len(df[df['Enumerated Values / Notes'].str.contains('Enum:', na=False)])}")
        print(f"📁 Output Directory: output")
        print("="*80)
        print("📁 Generated Files:")
        print(f"   • Excel: fenegro_structured_table.xlsx")
        print(f"   • CSV: fenegro_structured_table.csv")
        print("="*80)
        print("📊 Excel Tabs:")
        print(f"   • Structured_Table: Complete field-level data ({len(df)} fields)")
        print(f"   • API_Summary: API overview with endpoints and descriptions")
        print(f"   • Summary: Statistics and metrics")
        print("="*80)
        
        # Show sample of the table
        print("\n📋 Sample of Generated Table:")
        print("="*80)
        print(df.head(10).to_string(index=False))
        
    except Exception as e:
        logging.error(f"❌ Fatal error during generation: {e}")
        raise


if __name__ == "__main__":
    main()
