"""
API Analyzer Module

This module analyzes extracted OpenAPI data and generates various reports
including endpoint summaries, schema analysis, and API structure insights.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
from collections import defaultdict, Counter


class APIAnalyzer:
    """Analyzes extracted OpenAPI data and generates reports."""
    
    def __init__(self, input_file: str):
        """
        Initialize the analyzer with extracted data.
        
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
    
    def analyze_api_structure(self) -> Dict[str, Any]:
        """
        Perform comprehensive analysis of the API structure.
        
        Returns:
            Dictionary containing analysis results
        """
        self.logger.info("Starting API structure analysis...")
        
        endpoints = self.data.get('endpoints', [])
        schemas = self.data.get('schemas', [])
        
        # Analyze endpoints
        http_methods = set()
        path_patterns = []
        tag_usage = Counter()
        parameter_types = Counter()
        response_codes = Counter()
        
        for endpoint in endpoints:
            http_methods.add(endpoint['method'])
            path_patterns.append(endpoint['path'])
            tag_usage.update(endpoint['tags'])
            
            # Analyze parameters
            for param in endpoint.get('parameters', []):
                param_type = param.get('in', 'unknown')
                parameter_types[param_type] += 1
            
            # Analyze responses
            for status_code in endpoint.get('responses', {}).keys():
                response_codes[status_code] += 1
        
        # Analyze schemas
        schema_types = Counter()
        schema_properties = []
        required_fields = Counter()
        
        for schema in schemas:
            schema_types[schema.get('type', 'object')] += 1
            
            # Count properties
            properties = schema.get('properties', {})
            schema_properties.append(len(properties))
            
            # Count required fields
            required = schema.get('required', [])
            required_fields.update(required)
        
        analysis_results = {
            'total_endpoints': len(endpoints),
            'total_schemas': len(schemas),
            'http_methods': sorted(list(http_methods)),
            'unique_paths': len(set(path_patterns)),
            'tag_distribution': dict(tag_usage.most_common()),
            'parameter_distribution': dict(parameter_types),
            'response_code_distribution': dict(response_codes),
            'schema_type_distribution': dict(schema_types),
            'average_schema_properties': sum(schema_properties) / len(schema_properties) if schema_properties else 0,
            'most_required_fields': dict(required_fields.most_common(10)),
            'base_url': self.data.get('servers', [{}])[0].get('url', 'N/A') if self.data.get('servers') else 'N/A',
            'auth_required': bool(self.data.get('security')),
            'api_version': self.data.get('metadata', {}).get('version', 'Unknown'),
            'openapi_version': self.data.get('metadata', {}).get('openapi_version', 'Unknown')
        }
        
        self.logger.info("API structure analysis completed")
        return analysis_results
    
    def generate_summary_report(self) -> str:
        """Generate a summary report of the API."""
        analysis = self.analyze_api_structure()
        
        report = f"""# Fenegro API Summary Report

## API Overview
- **Title**: {self.data.get('metadata', {}).get('title', 'Unknown')}
- **Version**: {analysis['api_version']}
- **OpenAPI Version**: {analysis['openapi_version']}
- **Base URL**: {analysis['base_url']}

## Endpoints Summary
- **Total Endpoints**: {analysis['total_endpoints']}
- **Unique Paths**: {analysis['unique_paths']}
- **HTTP Methods**: {', '.join(analysis['http_methods'])}

## Data Models
- **Total Schemas**: {analysis['total_schemas']}
- **Average Properties per Schema**: {analysis['average_schema_properties']:.1f}

## Tag Distribution
"""
        
        for tag, count in analysis['tag_distribution'].items():
            report += f"- **{tag}**: {count} endpoints\n"
        
        report += f"""
## Parameter Types
"""
        
        for param_type, count in analysis['parameter_distribution'].items():
            report += f"- **{param_type}**: {count} parameters\n"
        
        report += f"""
## Response Codes
"""
        
        for status_code, count in analysis['response_code_distribution'].items():
            report += f"- **{status_code}**: {count} occurrences\n"
        
        report += f"""
## Authentication
- **Authentication Required**: {'Yes' if analysis['auth_required'] else 'No'}

---
*Report generated from OpenAPI specification*
"""
        
        return report
    
    def generate_endpoints_report(self) -> str:
        """Generate a detailed endpoints report."""
        endpoints = self.data.get('endpoints', [])
        
        report = f"""# Fenegro API Endpoints Report

## Endpoints Overview
Total Endpoints: {len(endpoints)}

"""
        
        # Group endpoints by tag
        endpoints_by_tag = defaultdict(list)
        for endpoint in endpoints:
            for tag in endpoint.get('tags', ['Uncategorized']):
                endpoints_by_tag[tag].append(endpoint)
        
        for tag, tag_endpoints in sorted(endpoints_by_tag.items()):
            report += f"## {tag} ({len(tag_endpoints)} endpoints)\n\n"
            
            for endpoint in sorted(tag_endpoints, key=lambda x: x['path']):
                report += f"### {endpoint['method']} {endpoint['path']}\n\n"
                
                if endpoint.get('summary'):
                    report += f"**Summary**: {endpoint['summary']}\n\n"
                
                if endpoint.get('description'):
                    report += f"**Description**: {endpoint['description']}\n\n"
                
                if endpoint.get('operation_id'):
                    report += f"**Operation ID**: {endpoint['operation_id']}\n\n"
                
                # Parameters
                parameters = endpoint.get('parameters', [])
                if parameters:
                    report += "**Parameters**:\n\n"
                    for param in parameters:
                        required = " (required)" if param.get('required') else ""
                        report += f"- `{param['name']}` ({param['in']}){required}: {param.get('description', 'No description')}\n"
                    report += "\n"
                
                # Request Body
                if endpoint.get('request_body'):
                    report += "**Request Body**:\n\n"
                    report += f"- Required: {endpoint['request_body'].get('required', False)}\n"
                    if endpoint['request_body'].get('description'):
                        report += f"- Description: {endpoint['request_body']['description']}\n"
                    report += "\n"
                
                # Responses
                responses = endpoint.get('responses', {})
                if responses:
                    report += "**Responses**:\n\n"
                    for status_code, response in responses.items():
                        report += f"- **{status_code}**: {response.get('description', 'No description')}\n"
                    report += "\n"
                
                if endpoint.get('deprecated'):
                    report += "⚠️ **DEPRECATED**\n\n"
                
                report += "---\n\n"
        
        return report
    
    def generate_schemas_report(self) -> str:
        """Generate a detailed schemas report."""
        schemas = self.data.get('schemas', [])
        
        report = f"""# Fenegro API Schemas Report

## Schemas Overview
Total Schemas: {len(schemas)}

"""
        
        for schema in sorted(schemas, key=lambda x: x['name']):
            report += f"## {schema['name']}\n\n"
            
            if schema.get('type'):
                report += f"**Type**: {schema['type']}\n\n"
            
            if schema.get('description'):
                report += f"**Description**: {schema['description']}\n\n"
            
            # Properties
            properties = schema.get('properties', {})
            if properties:
                report += "**Properties**:\n\n"
                for prop_name, prop_schema in properties.items():
                    prop_type = prop_schema.get('type', 'unknown')
                    report += f"- `{prop_name}` ({prop_type}): {prop_schema.get('description', 'No description')}\n"
                report += "\n"
            
            # Required fields
            required = schema.get('required', [])
            if required:
                report += f"**Required Fields**: {', '.join(required)}\n\n"
            
            if schema.get('deprecated'):
                report += "⚠️ **DEPRECATED**\n\n"
            
            report += "---\n\n"
        
        return report
    
    def generate_full_report(self) -> str:
        """Generate a comprehensive full report."""
        report = self.generate_summary_report()
        report += "\n\n" + "="*80 + "\n\n"
        report += self.generate_endpoints_report()
        report += "\n\n" + "="*80 + "\n\n"
        report += self.generate_schemas_report()
        
        return report
    
    def save_analysis(self, analysis: Dict[str, Any], output_file: Path) -> None:
        """
        Save analysis results to a JSON file.
        
        Args:
            analysis: Analysis results to save
            output_file: Output file path
        """
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(analysis, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Analysis results saved to {output_file}")
            
        except Exception as e:
            self.logger.error(f"Error saving analysis: {e}")
            raise
    
    def get_endpoints_by_method(self, method: str) -> List[Dict[str, Any]]:
        """Get all endpoints for a specific HTTP method."""
        endpoints = self.data.get('endpoints', [])
        return [ep for ep in endpoints if ep['method'].upper() == method.upper()]
    
    def get_endpoints_by_status_code(self, status_code: str) -> List[Dict[str, Any]]:
        """Get all endpoints that return a specific status code."""
        endpoints = self.data.get('endpoints', [])
        matching_endpoints = []
        
        for endpoint in endpoints:
            responses = endpoint.get('responses', {})
            if status_code in responses:
                matching_endpoints.append(endpoint)
        
        return matching_endpoints
    
    def get_schemas_by_type(self, schema_type: str) -> List[Dict[str, Any]]:
        """Get all schemas of a specific type."""
        schemas = self.data.get('schemas', [])
        return [s for s in schemas if s.get('type') == schema_type]
    
    def find_schema_references(self, schema_name: str) -> List[Dict[str, Any]]:
        """Find all endpoints and schemas that reference a specific schema."""
        endpoints = self.data.get('endpoints', [])
        schemas = self.data.get('schemas', [])
        references = []
        
        # Check endpoints
        for endpoint in endpoints:
            # Check parameters
            for param in endpoint.get('parameters', []):
                param_schema = param.get('schema', {})
                if (param_schema.get('type') == 'reference' and 
                    param_schema.get('schema_name') == schema_name):
                    references.append({
                        'type': 'parameter',
                        'endpoint': endpoint['path'],
                        'method': endpoint['method'],
                        'parameter': param['name']
                    })
            
            # Check request body
            request_body = endpoint.get('request_body')
            if request_body:
                content = request_body.get('content', {})
                for content_type, content_item in content.items():
                    schema = content_item.get('schema', {})
                    if (schema.get('type') == 'reference' and 
                        schema.get('schema_name') == schema_name):
                        references.append({
                            'type': 'request_body',
                            'endpoint': endpoint['path'],
                            'method': endpoint['method'],
                            'content_type': content_type
                        })
            
            # Check responses
            responses = endpoint.get('responses', {})
            for status_code, response in responses.items():
                content = response.get('content', {})
                for content_type, content_item in content.items():
                    schema = content_item.get('schema', {})
                    if (schema.get('type') == 'reference' and 
                        schema.get('schema_name') == schema_name):
                        references.append({
                            'type': 'response',
                            'endpoint': endpoint['path'],
                            'method': endpoint['method'],
                            'status_code': status_code,
                            'content_type': content_type
                        })
        
        # Check schemas
        for schema in schemas:
            properties = schema.get('properties', {})
            for prop_name, prop_schema in properties.items():
                if (prop_schema.get('type') == 'reference' and 
                    prop_schema.get('schema_name') == schema_name):
                    references.append({
                        'type': 'schema_property',
                        'schema': schema['name'],
                        'property': prop_name
                    })
        
        return references
