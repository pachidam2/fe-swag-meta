"""
Data Exporter Module

This module handles exporting extracted OpenAPI data to various formats
including Excel, CSV, and JSON with proper formatting and organization.
"""

import json
import csv
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
import pandas as pd


class DataExporter:
    """Exports extracted OpenAPI data to various formats."""
    
    def __init__(self, input_file: str):
        """
        Initialize the exporter with extracted data.
        
        Args:
            input_file: Path to the extracted data JSON file
        """
        self.input_file = Path(input_file)
        self.logger = logging.getLogger(__name__)
        
        if not self.input_file.exists():
            raise FileNotFoundError(f"Input file not found: {input_file}")
        
        self.data = self._load_data()
        self.logger.info(f"Loaded extracted data from {input_file}")
    
    def _load_data(self) -> Dict[str, Any]:
        """Load the extracted data JSON file."""
        try:
            with open(self.input_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in extracted data file: {e}")
        except Exception as e:
            raise RuntimeError(f"Error loading extracted data: {e}")
    
    def export_to_excel(self, output_file: Path) -> None:
        """
        Export data to Excel format with multiple sheets.
        
        Args:
            output_file: Output Excel file path
        """
        self.logger.info(f"Exporting data to Excel: {output_file}")
        
        try:
            with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
                # Export endpoints
                self._export_endpoints_to_excel(writer)
                
                # Export schemas
                self._export_schemas_to_excel(writer)
                
                # Export metadata
                self._export_metadata_to_excel(writer)
                
                # Export summary statistics
                self._export_summary_to_excel(writer)
            
            self.logger.info(f"Excel export completed: {output_file}")
            
        except Exception as e:
            self.logger.error(f"Error exporting to Excel: {e}")
            raise
    
    def _export_endpoints_to_excel(self, writer: pd.ExcelWriter) -> None:
        """Export endpoints data to Excel sheet."""
        endpoints = self.data.get('endpoints', [])
        
        if not endpoints:
            return
        
        # Prepare endpoints data for DataFrame
        endpoints_data = []
        for endpoint in endpoints:
            endpoint_row = {
                'Path': endpoint['path'],
                'Method': endpoint['method'],
                'Summary': endpoint.get('summary', ''),
                'Description': endpoint.get('description', ''),
                'Operation ID': endpoint.get('operation_id', ''),
                'Tags': ', '.join(endpoint.get('tags', [])),
                'Deprecated': endpoint.get('deprecated', False),
                'Parameters Count': len(endpoint.get('parameters', [])),
                'Response Codes': ', '.join(endpoint.get('responses', {}).keys()),
                'Has Request Body': bool(endpoint.get('request_body')),
                'Security': bool(endpoint.get('security', []))
            }
            endpoints_data.append(endpoint_row)
        
        # Create DataFrame and export
        df = pd.DataFrame(endpoints_data)
        df.to_excel(writer, sheet_name='Endpoints', index=False)
        
        # Auto-adjust column widths
        worksheet = writer.sheets['Endpoints']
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
    
    def _export_schemas_to_excel(self, writer: pd.ExcelWriter) -> None:
        """Export schemas data to Excel sheet."""
        schemas = self.data.get('schemas', [])
        
        if not schemas:
            return
        
        # Prepare schemas data for DataFrame
        schemas_data = []
        for schema in schemas:
            properties = schema.get('properties', {})
            schema_row = {
                'Name': schema['name'],
                'Type': schema.get('type', ''),
                'Description': schema.get('description', ''),
                'Properties Count': len(properties),
                'Required Fields': ', '.join(schema.get('required', [])),
                'Deprecated': schema.get('deprecated', False),
                'Has Example': bool(schema.get('example')),
                'Has AllOf': bool(schema.get('allOf')),
                'Has OneOf': bool(schema.get('oneOf')),
                'Has AnyOf': bool(schema.get('anyOf'))
            }
            schemas_data.append(schema_row)
        
        # Create DataFrame and export
        df = pd.DataFrame(schemas_data)
        df.to_excel(writer, sheet_name='Schemas', index=False)
        
        # Auto-adjust column widths
        worksheet = writer.sheets['Schemas']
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
    
    def _export_metadata_to_excel(self, writer: pd.ExcelWriter) -> None:
        """Export metadata to Excel sheet."""
        metadata = self.data.get('metadata', {})
        servers = self.data.get('servers', [])
        tags = self.data.get('tags', [])
        
        # Metadata sheet
        metadata_data = [
            ['Title', metadata.get('title', '')],
            ['Description', metadata.get('description', '')],
            ['Version', metadata.get('version', '')],
            ['OpenAPI Version', metadata.get('openapi_version', '')],
            ['Terms of Service', metadata.get('terms_of_service', '')],
            ['', ''],
            ['Contact Information', ''],
            ['Name', metadata.get('contact', {}).get('name', '')],
            ['Email', metadata.get('contact', {}).get('email', '')],
            ['URL', metadata.get('contact', {}).get('url', '')],
            ['', ''],
            ['License Information', ''],
            ['Name', metadata.get('license', {}).get('name', '')],
            ['URL', metadata.get('license', {}).get('url', '')]
        ]
        
        df = pd.DataFrame(metadata_data, columns=['Field', 'Value'])
        df.to_excel(writer, sheet_name='Metadata', index=False)
        
        # Servers sheet
        if servers:
            servers_data = []
            for server in servers:
                server_row = {
                    'URL': server.get('url', ''),
                    'Description': server.get('description', ''),
                    'Variables': json.dumps(server.get('variables', {}))
                }
                servers_data.append(server_row)
            
            df = pd.DataFrame(servers_data)
            df.to_excel(writer, sheet_name='Servers', index=False)
        
        # Tags sheet
        if tags:
            tags_data = []
            for tag in tags:
                tag_row = {
                    'Name': tag.get('name', ''),
                    'Description': tag.get('description', ''),
                    'External Docs': json.dumps(tag.get('external_docs', {}))
                }
                tags_data.append(tag_row)
            
            df = pd.DataFrame(tags_data)
            df.to_excel(writer, sheet_name='Tags', index=False)
    
    def _export_summary_to_excel(self, writer: pd.ExcelWriter) -> None:
        """Export summary statistics to Excel sheet."""
        endpoints = self.data.get('endpoints', [])
        schemas = self.data.get('schemas', [])
        
        # Calculate statistics
        http_methods = {}
        tag_counts = {}
        parameter_types = {}
        response_codes = {}
        
        for endpoint in endpoints:
            # HTTP methods
            method = endpoint['method']
            http_methods[method] = http_methods.get(method, 0) + 1
            
            # Tags
            for tag in endpoint.get('tags', []):
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
            
            # Parameters
            for param in endpoint.get('parameters', []):
                param_type = param.get('in', 'unknown')
                parameter_types[param_type] = parameter_types.get(param_type, 0) + 1
            
            # Response codes
            for status_code in endpoint.get('responses', {}).keys():
                response_codes[status_code] = response_codes.get(status_code, 0) + 1
        
        # HTTP Methods summary
        methods_data = [[method, count] for method, count in http_methods.items()]
        df = pd.DataFrame(methods_data, columns=['HTTP Method', 'Count'])
        df.to_excel(writer, sheet_name='HTTP Methods', index=False)
        
        # Tags summary
        tags_data = [[tag, count] for tag, count in tag_counts.items()]
        df = pd.DataFrame(tags_data, columns=['Tag', 'Count'])
        df.to_excel(writer, sheet_name='Tags Summary', index=False)
        
        # Parameters summary
        params_data = [[param_type, count] for param_type, count in parameter_types.items()]
        df = pd.DataFrame(params_data, columns=['Parameter Type', 'Count'])
        df.to_excel(writer, sheet_name='Parameters Summary', index=False)
        
        # Response codes summary
        responses_data = [[code, count] for code, count in response_codes.items()]
        df = pd.DataFrame(responses_data, columns=['Response Code', 'Count'])
        df.to_excel(writer, sheet_name='Response Codes', index=False)
        
        # Overall summary
        summary_data = [
            ['Total Endpoints', len(endpoints)],
            ['Total Schemas', len(schemas)],
            ['Total Tags', len(tag_counts)],
            ['Total HTTP Methods', len(http_methods)],
            ['Total Parameter Types', len(parameter_types)],
            ['Total Response Codes', len(response_codes)]
        ]
        
        df = pd.DataFrame(summary_data, columns=['Metric', 'Count'])
        df.to_excel(writer, sheet_name='Summary', index=False)
    
    def export_to_csv(self, output_file: Path) -> None:
        """
        Export data to CSV format.
        
        Args:
            output_file: Output CSV file path
        """
        self.logger.info(f"Exporting data to CSV: {output_file}")
        
        try:
            endpoints = self.data.get('endpoints', [])
            
            if not endpoints:
                self.logger.warning("No endpoints data to export")
                return
            
            # Prepare endpoints data for CSV
            fieldnames = [
                'Path', 'Method', 'Summary', 'Description', 'Operation ID',
                'Tags', 'Deprecated', 'Parameters Count', 'Response Codes',
                'Has Request Body', 'Security'
            ]
            
            with open(output_file, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for endpoint in endpoints:
                    row = {
                        'Path': endpoint['path'],
                        'Method': endpoint['method'],
                        'Summary': endpoint.get('summary', ''),
                        'Description': endpoint.get('description', ''),
                        'Operation ID': endpoint.get('operation_id', ''),
                        'Tags': ', '.join(endpoint.get('tags', [])),
                        'Deprecated': endpoint.get('deprecated', False),
                        'Parameters Count': len(endpoint.get('parameters', [])),
                        'Response Codes': ', '.join(endpoint.get('responses', {}).keys()),
                        'Has Request Body': bool(endpoint.get('request_body')),
                        'Security': bool(endpoint.get('security', []))
                    }
                    writer.writerow(row)
            
            self.logger.info(f"CSV export completed: {output_file}")
            
        except Exception as e:
            self.logger.error(f"Error exporting to CSV: {e}")
            raise
    
    def export_to_json(self, output_file: Path) -> None:
        """
        Export data to JSON format with additional formatting.
        
        Args:
            output_file: Output JSON file path
        """
        self.logger.info(f"Exporting data to JSON: {output_file}")
        
        try:
            # Create a formatted export structure
            export_data = {
                'export_info': {
                    'exported_at': pd.Timestamp.now().isoformat(),
                    'source_file': str(self.input_file),
                    'total_endpoints': len(self.data.get('endpoints', [])),
                    'total_schemas': len(self.data.get('schemas', [])),
                    'export_format': 'formatted_json'
                },
                'metadata': self.data.get('metadata', {}),
                'servers': self.data.get('servers', []),
                'endpoints': self.data.get('endpoints', []),
                'schemas': self.data.get('schemas', []),
                'tags': self.data.get('tags', []),
                'security': self.data.get('security', {})
            }
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"JSON export completed: {output_file}")
            
        except Exception as e:
            self.logger.error(f"Error exporting to JSON: {e}")
            raise
    
    def export_endpoints_by_tag(self, output_dir: Path) -> None:
        """
        Export endpoints grouped by tag to separate files.
        
        Args:
            output_dir: Output directory for tag-specific files
        """
        self.logger.info(f"Exporting endpoints by tag to: {output_dir}")
        
        try:
            endpoints = self.data.get('endpoints', [])
            
            if not endpoints:
                return
            
            # Group endpoints by tag
            endpoints_by_tag = {}
            for endpoint in endpoints:
                for tag in endpoint.get('tags', ['Uncategorized']):
                    if tag not in endpoints_by_tag:
                        endpoints_by_tag[tag] = []
                    endpoints_by_tag[tag].append(endpoint)
            
            # Export each tag group
            for tag, tag_endpoints in endpoints_by_tag.items():
                # Sanitize tag name for filename
                safe_tag = "".join(c for c in tag if c.isalnum() or c in (' ', '-', '_')).rstrip()
                safe_tag = safe_tag.replace(' ', '_')
                
                tag_file = output_dir / f"endpoints_{safe_tag}.json"
                
                tag_data = {
                    'tag': tag,
                    'endpoint_count': len(tag_endpoints),
                    'endpoints': tag_endpoints
                }
                
                with open(tag_file, 'w', encoding='utf-8') as f:
                    json.dump(tag_data, f, indent=2, ensure_ascii=False)
                
                self.logger.debug(f"Exported {len(tag_endpoints)} endpoints for tag '{tag}' to {tag_file}")
            
            self.logger.info(f"Tag-based export completed: {len(endpoints_by_tag)} tag files created")
            
        except Exception as e:
            self.logger.error(f"Error exporting by tag: {e}")
            raise
    
    def export_schema_details(self, output_file: Path) -> None:
        """
        Export detailed schema information to Excel.
        
        Args:
            output_file: Output Excel file path
        """
        self.logger.info(f"Exporting detailed schema information to: {output_file}")
        
        try:
            schemas = self.data.get('schemas', [])
            
            if not schemas:
                self.logger.warning("No schemas data to export")
                return
            
            with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
                # Export each schema to a separate sheet
                for schema in schemas:
                    schema_name = schema['name']
                    safe_name = "".join(c for c in schema_name if c.isalnum() or c in (' ', '-', '_')).rstrip()
                    safe_name = safe_name.replace(' ', '_')
                    
                    # Limit sheet name length
                    if len(safe_name) > 31:
                        safe_name = safe_name[:31]
                    
                    # Prepare properties data
                    properties = schema.get('properties', {})
                    properties_data = []
                    
                    for prop_name, prop_schema in properties.items():
                        prop_row = {
                            'Property Name': prop_name,
                            'Type': prop_schema.get('type', ''),
                            'Format': prop_schema.get('format', ''),
                            'Description': prop_schema.get('description', ''),
                            'Required': prop_name in schema.get('required', []),
                            'Deprecated': prop_schema.get('deprecated', False),
                            'Example': str(prop_schema.get('example', '')),
                            'Reference': prop_schema.get('reference', ''),
                            'Schema Name': prop_schema.get('schema_name', '')
                        }
                        properties_data.append(prop_row)
                    
                    if properties_data:
                        df = pd.DataFrame(properties_data)
                        df.to_excel(writer, sheet_name=safe_name, index=False)
                        
                        # Auto-adjust column widths
                        worksheet = writer.sheets[safe_name]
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
            
            self.logger.info(f"Schema details export completed: {output_file}")
            
        except Exception as e:
            self.logger.error(f"Error exporting schema details: {e}")
            raise
