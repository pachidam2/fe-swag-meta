"""
Swagger API Scraper Module

This module handles the extraction of data from OpenAPI/Swagger specifications.
It parses the JSON structure and extracts endpoints, schemas, and metadata.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
from urllib.parse import urljoin


class SwaggerScraper:
    """Main class for scraping OpenAPI/Swagger specifications."""
    
    def __init__(self, input_file: str):
        """
        Initialize the scraper with an input file.
        
        Args:
            input_file: Path to the OpenAPI JSON file
        """
        self.input_file = Path(input_file)
        self.logger = logging.getLogger(__name__)
        
        if not self.input_file.exists():
            raise FileNotFoundError(f"Input file not found: {input_file}")
        
        self.data = self._load_data()
        self.logger.info(f"Loaded OpenAPI specification from {input_file}")
    
    def _load_data(self) -> Dict[str, Any]:
        """Load and parse the OpenAPI JSON file."""
        try:
            with open(self.input_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Validate basic OpenAPI structure
            if 'openapi' not in data:
                raise ValueError("Invalid OpenAPI specification: missing 'openapi' field")
            
            return data
            
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in OpenAPI file: {e}")
        except Exception as e:
            raise RuntimeError(f"Error loading OpenAPI file: {e}")
    
    def extract_all(self) -> Dict[str, Any]:
        """
        Extract all available data from the OpenAPI specification.
        
        Returns:
            Dictionary containing all extracted data
        """
        self.logger.info("Starting comprehensive data extraction...")
        
        extracted_data = {
            'metadata': self._extract_metadata(),
            'servers': self._extract_servers(),
            'endpoints': self._extract_endpoints(),
            'schemas': self._extract_schemas(),
            'security': self._extract_security(),
            'tags': self._extract_tags(),
            'external_docs': self._extract_external_docs()
        }
        
        self.logger.info(f"Extraction completed: {len(extracted_data['endpoints'])} endpoints, "
                        f"{len(extracted_data['schemas'])} schemas")
        
        return extracted_data
    
    def _extract_metadata(self) -> Dict[str, Any]:
        """Extract basic metadata from the OpenAPI specification."""
        info = self.data.get('info', {})
        
        metadata = {
            'title': info.get('title', 'Unknown'),
            'description': info.get('description', ''),
            'version': info.get('version', 'Unknown'),
            'openapi_version': self.data.get('openapi', 'Unknown'),
            'contact': info.get('contact', {}),
            'license': info.get('license', {}),
            'terms_of_service': info.get('termsOfService', '')
        }
        
        self.logger.debug(f"Extracted metadata: {metadata['title']} v{metadata['version']}")
        return metadata
    
    def _extract_servers(self) -> List[Dict[str, Any]]:
        """Extract server information."""
        servers = self.data.get('servers', [])
        
        extracted_servers = []
        for server in servers:
            extracted_servers.append({
                'url': server.get('url', ''),
                'description': server.get('description', ''),
                'variables': server.get('variables', {})
            })
        
        self.logger.debug(f"Extracted {len(extracted_servers)} servers")
        return extracted_servers
    
    def _extract_endpoints(self) -> List[Dict[str, Any]]:
        """Extract all API endpoints with their details."""
        paths = self.data.get('paths', {})
        endpoints = []
        
        for path, path_item in paths.items():
            # Handle different HTTP methods
            for method, operation in path_item.items():
                if method.lower() in ['get', 'post', 'put', 'delete', 'patch', 'head', 'options', 'trace']:
                    endpoint_data = self._extract_endpoint_details(path, method, operation)
                    endpoints.append(endpoint_data)
        
        # Sort endpoints by path and method
        endpoints.sort(key=lambda x: (x['path'], x['method']))
        
        self.logger.debug(f"Extracted {len(endpoints)} endpoints")
        return endpoints
    
    def _extract_endpoint_details(self, path: str, method: str, operation: Dict[str, Any]) -> Dict[str, Any]:
        """Extract detailed information for a single endpoint."""
        endpoint_data = {
            'path': path,
            'method': method.upper(),
            'summary': operation.get('summary', ''),
            'description': operation.get('description', ''),
            'operation_id': operation.get('operationId', ''),
            'tags': operation.get('tags', []),
            'parameters': self._extract_parameters(operation.get('parameters', [])),
            'request_body': self._extract_request_body(operation.get('requestBody')),
            'responses': self._extract_responses(operation.get('responses', {})),
            'security': operation.get('security', []),
            'deprecated': operation.get('deprecated', False),
            'external_docs': operation.get('externalDocs', {})
        }
        
        return endpoint_data
    
    def _extract_parameters(self, parameters: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Extract parameter information."""
        extracted_params = []
        
        for param in parameters:
            param_data = {
                'name': param.get('name', ''),
                'in': param.get('in', ''),
                'description': param.get('description', ''),
                'required': param.get('required', False),
                'deprecated': param.get('deprecated', False),
                'schema': self._extract_schema_reference(param.get('schema', {})),
                'example': param.get('example', ''),
                'examples': param.get('examples', {})
            }
            extracted_params.append(param_data)
        
        return extracted_params
    
    def _extract_request_body(self, request_body: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Extract request body information."""
        if not request_body:
            return None
        
        return {
            'description': request_body.get('description', ''),
            'required': request_body.get('required', False),
            'content': self._extract_content(request_body.get('content', {}))
        }
    
    def _extract_content(self, content: Dict[str, Any]) -> Dict[str, Any]:
        """Extract content information from request/response bodies."""
        extracted_content = {}
        
        for content_type, content_item in content.items():
            extracted_content[content_type] = {
                'schema': self._extract_schema_reference(content_item.get('schema', {})),
                'example': content_item.get('example', ''),
                'examples': content_item.get('examples', {}),
                'encoding': content_item.get('encoding', {})
            }
        
        return extracted_content
    
    def _extract_responses(self, responses: Dict[str, Any]) -> Dict[str, Any]:
        """Extract response information."""
        extracted_responses = {}
        
        for status_code, response in responses.items():
            extracted_responses[status_code] = {
                'description': response.get('description', ''),
                'headers': response.get('headers', {}),
                'content': self._extract_content(response.get('content', {})),
                'links': response.get('links', {})
            }
        
        return extracted_responses
    
    def _extract_schema_reference(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Extract schema information, handling references."""
        if not schema:
            return {}
        
        # Handle $ref references
        if '$ref' in schema:
            ref_path = schema['$ref']
            if ref_path.startswith('#/components/schemas/'):
                schema_name = ref_path.split('/')[-1]
                return {
                    'type': 'reference',
                    'reference': ref_path,
                    'schema_name': schema_name
                }
            else:
                return {
                    'type': 'external_reference',
                    'reference': ref_path
                }
        
        # Handle inline schemas
        extracted_schema = {
            'type': schema.get('type', ''),
            'format': schema.get('format', ''),
            'description': schema.get('description', ''),
            'example': schema.get('example', ''),
            'deprecated': schema.get('deprecated', False)
        }
        
        # Handle additional schema properties
        if 'properties' in schema:
            extracted_schema['properties'] = self._extract_schema_properties(schema['properties'])
        
        if 'items' in schema:
            extracted_schema['items'] = self._extract_schema_reference(schema['items'])
        
        if 'allOf' in schema:
            extracted_schema['allOf'] = [
                self._extract_schema_reference(item) for item in schema['allOf']
            ]
        
        if 'oneOf' in schema:
            extracted_schema['oneOf'] = [
                self._extract_schema_reference(item) for item in schema['oneOf']
            ]
        
        if 'anyOf' in schema:
            extracted_schema['anyOf'] = [
                self._extract_schema_reference(item) for item in schema['anyOf']
            ]
        
        return extracted_schema
    
    def _extract_schema_properties(self, properties: Dict[str, Any]) -> Dict[str, Any]:
        """Extract properties from schema objects."""
        extracted_properties = {}
        
        for prop_name, prop_schema in properties.items():
            extracted_properties[prop_name] = self._extract_schema_reference(prop_schema)
        
        return extracted_properties
    
    def _extract_schemas(self) -> List[Dict[str, Any]]:
        """Extract all schema definitions."""
        components = self.data.get('components', {})
        schemas = components.get('schemas', {})
        
        extracted_schemas = []
        for schema_name, schema_data in schemas.items():
            schema_info = {
                'name': schema_name,
                'type': schema_data.get('type', ''),
                'description': schema_data.get('description', ''),
                'properties': self._extract_schema_properties(schema_data.get('properties', {})),
                'required': schema_data.get('required', []),
                'deprecated': schema_data.get('deprecated', False),
                'example': schema_data.get('example', ''),
                'enum': schema_data.get('enum', []),
                'allOf': [
                    self._extract_schema_reference(item) for item in schema_data.get('allOf', [])
                ],
                'oneOf': [
                    self._extract_schema_reference(item) for item in schema_data.get('oneOf', [])
                ],
                'anyOf': [
                    self._extract_schema_reference(item) for item in schema_data.get('anyOf', [])
                ]
            }
            extracted_schemas.append(schema_info)
        
        self.logger.debug(f"Extracted {len(extracted_schemas)} schemas")
        return extracted_schemas
    
    def _extract_security(self) -> List[Dict[str, Any]]:
        """Extract security definitions."""
        security = self.data.get('security', [])
        security_schemes = self.data.get('components', {}).get('securitySchemes', {})
        
        extracted_security = {
            'global_security': security,
            'security_schemes': security_schemes
        }
        
        return extracted_security
    
    def _extract_tags(self) -> List[Dict[str, Any]]:
        """Extract tag definitions."""
        tags = self.data.get('tags', [])
        
        extracted_tags = []
        for tag in tags:
            tag_info = {
                'name': tag.get('name', ''),
                'description': tag.get('description', ''),
                'external_docs': tag.get('externalDocs', {})
            }
            extracted_tags.append(tag_info)
        
        return extracted_tags
    
    def _extract_external_docs(self) -> Dict[str, Any]:
        """Extract external documentation links."""
        return self.data.get('externalDocs', {})
    
    def save_data(self, data: Dict[str, Any], output_file: Path) -> None:
        """
        Save extracted data to a JSON file.
        
        Args:
            data: Extracted data to save
            output_file: Output file path
        """
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Data saved to {output_file}")
            
        except Exception as e:
            self.logger.error(f"Error saving data: {e}")
            raise
    
    def get_endpoint_by_path(self, path: str) -> List[Dict[str, Any]]:
        """
        Get endpoints by specific path.
        
        Args:
            path: API path to search for
            
        Returns:
            List of endpoints matching the path
        """
        endpoints = self.extract_all()['endpoints']
        return [ep for ep in endpoints if ep['path'] == path]
    
    def get_endpoints_by_tag(self, tag: str) -> List[Dict[str, Any]]:
        """
        Get endpoints by specific tag.
        
        Args:
            tag: Tag to filter by
            
        Returns:
            List of endpoints with the specified tag
        """
        endpoints = self.extract_all()['endpoints']
        return [ep for ep in endpoints if tag in ep['tags']]
    
    def get_schema_by_name(self, schema_name: str) -> Optional[Dict[str, Any]]:
        """
        Get schema by name.
        
        Args:
            schema_name: Name of the schema to retrieve
            
        Returns:
            Schema data if found, None otherwise
        """
        schemas = self.extract_all()['schemas']
        for schema in schemas:
            if schema['name'] == schema_name:
                return schema
        return None
