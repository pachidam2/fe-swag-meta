"""
Comprehensive Schema Analyzer

This module analyzes OpenAPI schemas and flattens them into tabular format,
expanding nested objects (especially "Data" objects) to show all functional columns
with complete metadata including types, descriptions, examples, and possible values.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional, Set
from collections import defaultdict
import pandas as pd


class SchemaAnalyzer:
    """Analyzes OpenAPI schemas and flattens them into tabular format."""
    
    def __init__(self, input_file: str):
        """
        Initialize the schema analyzer.
        
        Args:
            input_file: Path to the extracted data JSON file
        """
        self.input_file = Path(input_file)
        self.logger = logging.getLogger(__name__)
        
        if not self.input_file.exists():
            raise FileNotFoundError(f"Input file not found: {input_file}")
        
        self.data = self._load_data()
        self.logger.info(f"Loaded extracted data from {input_file}")
        
        # Cache for resolved schemas to avoid infinite recursion
        self.schema_cache = {}
        # Track processed schemas to avoid duplicates
        self.processed_schemas = set()
    
    def _load_data(self) -> Dict[str, Any]:
        """Load the extracted data JSON file."""
        try:
            with open(self.input_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in extracted data file: {e}")
        except Exception as e:
            raise RuntimeError(f"Error loading extracted data: {e}")
    
    def analyze_all_schemas(self) -> Dict[str, Any]:
        """
        Analyze all schemas and flatten them into tabular format.
        
        Returns:
            Dictionary containing flattened schema analysis
        """
        self.logger.info("Starting comprehensive schema analysis...")
        
        schemas = self.data.get('schemas', [])
        endpoints = self.data.get('endpoints', [])
        
        # Analyze individual schemas
        schema_analysis = self._analyze_schemas(schemas)
        
        # Analyze API responses (200 responses)
        response_analysis = self._analyze_api_responses(endpoints)
        
        # Combine and flatten everything
        flattened_data = self._flatten_all_data(schema_analysis, response_analysis)
        
        self.logger.info("Schema analysis completed")
        
        return {
            'schema_analysis': schema_analysis,
            'response_analysis': response_analysis,
            'flattened_data': flattened_data,
            'summary': {
                'total_schemas': len(schemas),
                'total_endpoints': len(endpoints),
                'total_fields': len(flattened_data),
                'unique_field_types': len(set(field['data_type'] for field in flattened_data)),
                'fields_with_enums': len([f for f in flattened_data if f.get('enum_values')]),
                'fields_with_examples': len([f for f in flattened_data if f.get('example')])
            }
        }
    
    def _analyze_schemas(self, schemas: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze individual schema definitions."""
        schema_analysis = {}
        
        for schema in schemas:
            schema_name = schema.get('name', 'Unknown')
            self.logger.debug(f"Analyzing schema: {schema_name}")
            
            # Flatten the schema into fields
            fields = self._flatten_schema(schema, schema_name)
            
            schema_analysis[schema_name] = {
                'schema_info': {
                    'name': schema_name,
                    'type': schema.get('type', ''),
                    'description': schema.get('description', ''),
                    'required_fields': schema.get('required', []),
                    'deprecated': schema.get('deprecated', False)
                },
                'fields': fields,
                'field_count': len(fields)
            }
        
        return schema_analysis
    
    def _analyze_api_responses(self, endpoints: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze API responses, focusing on 200 responses and Data objects."""
        response_analysis = {}
        
        for endpoint in endpoints:
            endpoint_key = f"{endpoint['method']}_{endpoint['path']}"
            self.logger.debug(f"Analyzing endpoint: {endpoint_key}")
            
            responses = endpoint.get('responses', {})
            response_analysis[endpoint_key] = {
                'endpoint_info': {
                    'method': endpoint['method'],
                    'path': endpoint['path'],
                    'summary': endpoint.get('summary', ''),
                    'tags': endpoint.get('tags', [])
                },
                'responses': {}
            }
            
            # Focus on 200 responses and expand Data objects
            for status_code, response in responses.items():
                if status_code == '200':
                    content = response.get('content', {})
                    
                    for content_type, content_item in content.items():
                        if content_type == 'application/json':
                            schema = content_item.get('schema', {})
                            
                            # Resolve and expand the schema
                            expanded_fields = self._expand_response_schema(schema, endpoint_key)
                            
                            response_analysis[endpoint_key]['responses'][status_code] = {
                                'content_type': content_type,
                                'schema': schema,
                                'expanded_fields': expanded_fields,
                                'field_count': len(expanded_fields)
                            }
        
        return response_analysis
    
    def _expand_response_schema(self, schema: Dict[str, Any], context: str) -> List[Dict[str, Any]]:
        """Expand a response schema to show all nested fields, especially Data objects."""
        if not schema:
            return []
        
        # Resolve schema reference if needed
        if schema.get('type') == 'reference':
            schema_name = schema.get('schema_name', '')
            if schema_name in self.schema_cache:
                return self._flatten_schema(self.schema_cache[schema_name], context)
            else:
                # Find the schema in our data
                schemas = self.data.get('schemas', [])
                for s in schemas:
                    if s.get('name') == schema_name:
                        self.schema_cache[schema_name] = s
                        return self._flatten_schema(s, context)
        
        # Handle inline schemas
        return self._flatten_schema(schema, context)
    
    def _flatten_schema(self, schema: Dict[str, Any], context: str, parent_path: str = "") -> List[Dict[str, Any]]:
        """
        Flatten a schema into a list of fields with complete metadata.
        
        Args:
            schema: Schema to flatten
            context: Context for the schema (endpoint or schema name)
            parent_path: Path to this field from root
            
        Returns:
            List of flattened field dictionaries
        """
        if not schema:
            return []
        
        fields = []
        
        # Handle different schema types
        schema_type = schema.get('type', '')
        
        if schema_type == 'object':
            properties = schema.get('properties', {})
            required_fields = schema.get('required', [])
            
            for prop_name, prop_schema in properties.items():
                field_path = f"{parent_path}.{prop_name}" if parent_path else prop_name
                
                # Check if this is a "Data" object that should be expanded
                if prop_name.lower() == 'data' and prop_schema.get('type') == 'object':
                    # Expand Data object completely
                    nested_fields = self._flatten_schema(prop_schema, context, field_path)
                    fields.extend(nested_fields)
                else:
                    # Regular field
                    field_info = self._extract_field_info(prop_name, prop_schema, context, field_path)
                    field_info['required'] = prop_name in required_fields
                    fields.append(field_info)
        
        elif schema_type == 'array':
            items = schema.get('items', {})
            if items:
                # For arrays, analyze the item type
                nested_fields = self._flatten_schema(items, context, f"{parent_path}[]")
                fields.extend(nested_fields)
        
        elif schema_type == 'reference':
            # Resolve reference and flatten
            schema_name = schema.get('schema_name', '')
            if schema_name not in self.processed_schemas:
                self.processed_schemas.add(schema_name)
                
                # Find referenced schema
                schemas = self.data.get('schemas', [])
                for s in schemas:
                    if s.get('name') == schema_name:
                        nested_fields = self._flatten_schema(s, context, parent_path)
                        fields.extend(nested_fields)
                        break
        
        elif schema_type in ['string', 'integer', 'number', 'boolean']:
            # Primitive type
            field_info = self._extract_field_info(parent_path.split('.')[-1] if parent_path else 'value', 
                                               schema, context, parent_path)
            fields.append(field_info)
        
        return fields
    
    def _extract_field_info(self, field_name: str, field_schema: Dict[str, Any], 
                           context: str, field_path: str) -> Dict[str, Any]:
        """
        Extract complete field information from a field schema.
        
        Args:
            field_name: Name of the field
            field_schema: Schema definition for the field
            context: Context (endpoint or schema name)
            field_path: Full path to the field
            
        Returns:
            Dictionary with complete field metadata
        """
        field_info = {
            'field_name': field_name,
            'field_path': field_path,
            'context': context,
            'data_type': field_schema.get('type', ''),
            'format': field_schema.get('format', ''),
            'description': field_schema.get('description', ''),
            'example': field_schema.get('example', ''),
            'nullable': field_schema.get('nullable', False),
            'deprecated': field_schema.get('deprecated', False),
            'required': False,  # Will be set by parent
            'enum_values': [],
            'default_value': field_schema.get('default', ''),
            'min_value': field_schema.get('minimum', ''),
            'max_value': field_schema.get('maximum', ''),
            'pattern': field_schema.get('pattern', ''),
            'min_length': field_schema.get('minLength', ''),
            'max_length': field_schema.get('maxLength', ''),
            'is_array': field_schema.get('type') == 'array',
            'array_item_type': '',
            'nested_object': False,
            'nested_fields_count': 0
        }
        
        # Handle enum values
        if 'enum' in field_schema:
            field_info['enum_values'] = field_schema['enum']
            field_info['data_type'] = f"enum({len(field_schema['enum'])} values)"
        
        # Handle enum values in referenced schemas
        if '$ref' in field_schema:
            ref_path = field_schema['$ref']
            if ref_path.startswith('#/components/schemas/'):
                ref_name = ref_path.split('/')[-1]
                # Look up the referenced schema to get enum values
                schemas = self.data.get('schemas', [])
                for schema in schemas:
                    if schema.get('name') == ref_name and 'enum' in schema:
                        field_info['enum_values'] = schema['enum']
                        field_info['data_type'] = f"enum({len(schema['enum'])} values)"
                        break
        
        # Handle array types
        if field_schema.get('type') == 'array':
            items = field_schema.get('items', {})
            if items:
                field_info['array_item_type'] = items.get('type', '')
                if items.get('$ref'):
                    ref_name = items['$ref'].split('/')[-1]
                    field_info['array_item_type'] = f"ref:{ref_name}"
        
        # Handle nested objects
        if field_schema.get('type') == 'object':
            field_info['nested_object'] = True
            properties = field_schema.get('properties', {})
            field_info['nested_fields_count'] = len(properties)
        
        # Handle references
        if '$ref' in field_schema:
            ref_path = field_schema['$ref']
            if ref_path.startswith('#/components/schemas/'):
                ref_name = ref_path.split('/')[-1]
                field_info['data_type'] = f"ref:{ref_name}"
                field_info['referenced_schema'] = ref_name
        
        return field_info
    
    def _flatten_all_data(self, schema_analysis: Dict[str, Any], 
                          response_analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Flatten all analyzed data into a single tabular format.
        
        Args:
            schema_analysis: Analysis of individual schemas
            response_analysis: Analysis of API responses
            
        Returns:
            List of all fields in tabular format
        """
        all_fields = []
        
        # Add schema fields
        for schema_name, schema_data in schema_analysis.items():
            for field in schema_data['fields']:
                field['source_type'] = 'schema'
                field['source_name'] = schema_name
                all_fields.append(field)
        
        # Add response fields
        for endpoint_key, endpoint_data in response_analysis.items():
            for status_code, response_data in endpoint_data['responses'].items():
                for field in response_data.get('expanded_fields', []):
                    field['source_type'] = 'api_response'
                    field['source_name'] = endpoint_key
                    field['response_code'] = status_code
                    all_fields.append(field)
        
        return all_fields
    
    def export_to_excel(self, output_file: Path) -> None:
        """
        Export the flattened schema analysis to Excel with multiple sheets.
        
        Args:
            output_file: Output Excel file path
        """
        self.logger.info(f"Exporting schema analysis to Excel: {output_file}")
        
        try:
            analysis = self.analyze_all_schemas()
            flattened_data = analysis['flattened_data']
            
            with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
                # Main flattened data sheet
                if flattened_data:
                    df = pd.DataFrame(flattened_data)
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
                
                # Summary statistics
                summary_data = []
                for key, value in analysis['summary'].items():
                    summary_data.append([key, value])
                
                df = pd.DataFrame(summary_data, columns=['Metric', 'Value'])
                df.to_excel(writer, sheet_name='Summary', index=False)
                
                # Field types breakdown
                if flattened_data:
                    type_counts = {}
                    for field in flattened_data:
                        data_type = field.get('data_type', 'Unknown')
                        type_counts[data_type] = type_counts.get(data_type, 0) + 1
                    
                    type_data = [[data_type, count] for data_type, count in type_counts.items()]
                    df = pd.DataFrame(type_data, columns=['Data Type', 'Count'])
                    df.to_excel(writer, sheet_name='Field_Types', index=False)
                
                # Fields with enums
                enum_fields = [f for f in flattened_data if f.get('enum_values')]
                if enum_fields:
                    enum_data = []
                    for field in enum_fields:
                        enum_data.append([
                            field.get('field_name', ''),
                            field.get('field_path', ''),
                            field.get('context', ''),
                            field.get('data_type', ''),
                            ', '.join(map(str, field.get('enum_values', []))),
                            field.get('example', '')
                        ])
                    
                    df = pd.DataFrame(enum_data, columns=[
                        'Field Name', 'Field Path', 'Context', 'Data Type', 
                        'Enum Values', 'Example'
                    ])
                    df.to_excel(writer, sheet_name='Enum_Fields', index=False)
                
                # Required fields
                required_fields = [f for f in flattened_data if f.get('required', False)]
                if required_fields:
                    required_data = []
                    for field in required_fields:
                        required_data.append([
                            field.get('field_name', ''),
                            field.get('field_path', ''),
                            field.get('context', ''),
                            field.get('data_type', ''),
                            field.get('description', '')
                        ])
                    
                    df = pd.DataFrame(required_data, columns=[
                        'Field Name', 'Field Path', 'Context', 'Data Type', 'Description'
                    ])
                    df.to_excel(writer, sheet_name='Required_Fields', index=False)
            
            self.logger.info(f"✅ Excel export completed: {output_file}")
            
        except Exception as e:
            self.logger.error(f"❌ Error exporting to Excel: {e}")
            raise
    
    def export_to_csv(self, output_file: Path) -> None:
        """
        Export the flattened schema analysis to CSV.
        
        Args:
            output_file: Output CSV file path
        """
        self.logger.info(f"Exporting schema analysis to CSV: {output_file}")
        
        try:
            analysis = self.analyze_all_schemas()
            flattened_data = analysis['flattened_data']
            
            if flattened_data:
                df = pd.DataFrame(flattened_data)
                df.to_csv(output_file, index=False, encoding='utf-8')
                
                self.logger.info(f"✅ CSV export completed: {output_file}")
            else:
                self.logger.warning("No data to export")
                
        except Exception as e:
            self.logger.error(f"❌ Error exporting to CSV: {e}")
            raise
    
    def get_field_by_name(self, field_name: str) -> List[Dict[str, Any]]:
        """
        Get all fields with a specific name.
        
        Args:
            field_name: Name of the field to search for
            
        Returns:
            List of matching fields
        """
        analysis = self.analyze_all_schemas()
        flattened_data = analysis['flattened_data']
        
        return [f for f in flattened_data if f.get('field_name') == field_name]
    
    def get_fields_by_type(self, data_type: str) -> List[Dict[str, Any]]:
        """
        Get all fields with a specific data type.
        
        Args:
            data_type: Data type to search for
            
        Returns:
            List of matching fields
        """
        analysis = self.analyze_all_schemas()
        flattened_data = analysis['flattened_data']
        
        return [f for f in flattened_data if data_type in f.get('data_type', '')]
    
    def get_enum_fields(self) -> List[Dict[str, Any]]:
        """
        Get all fields that have enum values.
        
        Returns:
            List of enum fields
        """
        analysis = self.analyze_all_schemas()
        flattened_data = analysis['flattened_data']
        
        return [f for f in flattened_data if f.get('enum_values')]
    
    def get_required_fields(self) -> List[Dict[str, Any]]:
        """
        Get all required fields.
        
        Returns:
            List of required fields
        """
        analysis = self.analyze_all_schemas()
        flattened_data = analysis['flattened_data']
        
        return [f for f in flattened_data if f.get('required', False)]
    
    def generate_field_catalog(self) -> str:
        """
        Generate a markdown catalog of all fields.
        
        Returns:
            Markdown formatted field catalog
        """
        analysis = self.analyze_all_schemas()
        flattened_data = analysis['flattened_data']
        
        catalog = f"""# Fenegro API Field Catalog

## Overview
- **Total Fields**: {analysis['summary']['total_fields']}
- **Total Schemas**: {analysis['summary']['total_schemas']}
- **Total Endpoints**: {analysis['summary']['total_endpoints']}
- **Fields with Enums**: {analysis['summary']['fields_with_enums']}
- **Fields with Examples**: {analysis['summary']['fields_with_examples']}

## Field Details

"""
        
        # Group fields by context
        fields_by_context = defaultdict(list)
        for field in flattened_data:
            context = field.get('context', 'Unknown')
            fields_by_context[context].append(field)
        
        for context, fields in sorted(fields_by_context.items()):
            catalog += f"### {context}\n\n"
            
            for field in sorted(fields, key=lambda x: x.get('field_path', '')):
                catalog += f"#### {field.get('field_name', 'Unknown')}\n\n"
                catalog += f"- **Path**: `{field.get('field_path', '')}`\n"
                catalog += f"- **Type**: {field.get('data_type', '')}\n"
                catalog += f"- **Required**: {field.get('required', False)}\n"
                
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
