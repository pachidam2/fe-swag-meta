"""
Basic tests for the Fenegro Swagger API Scraper project.
"""

import unittest
import json
import tempfile
from pathlib import Path
import sys

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from scraper import SwaggerScraper
from analyzer import APIAnalyzer
from exporter import DataExporter
from utils import sanitize_filename, format_file_size, validate_json_file


class TestUtils(unittest.TestCase):
    """Test utility functions."""
    
    def test_sanitize_filename(self):
        """Test filename sanitization."""
        # Test invalid characters
        self.assertEqual(sanitize_filename('file<>:"/\\|?*.txt'), 'file_______.txt')
        
        # Test leading/trailing spaces and dots
        self.assertEqual(sanitize_filename('  file.txt.  '), 'file.txt')
        
        # Test length limit
        long_name = 'a' * 300
        sanitized = sanitize_filename(long_name)
        self.assertLessEqual(len(sanitized), 200)
    
    def test_format_file_size(self):
        """Test file size formatting."""
        self.assertEqual(format_file_size(0), "0 B")
        self.assertEqual(format_file_size(1024), "1.00 KB")
        self.assertEqual(format_file_size(1024 * 1024), "1.00 MB")
        self.assertEqual(format_file_size(1024 * 1024 * 1024), "1.00 GB")
    
    def test_validate_json_file(self):
        """Test JSON file validation."""
        # Test valid JSON
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write('{"test": "data"}')
            temp_file = Path(f.name)
        
        try:
            self.assertTrue(validate_json_file(temp_file))
        finally:
            temp_file.unlink()
        
        # Test invalid JSON
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            f.write('{"test": "data"')  # Missing closing brace
            temp_file = Path(f.name)
        
        try:
            self.assertFalse(validate_json_file(temp_file))
        finally:
            temp_file.unlink()


class TestScraper(unittest.TestCase):
    """Test scraper functionality."""
    
    def setUp(self):
        """Set up test data."""
        # Create a minimal valid OpenAPI spec for testing
        self.test_spec = {
            "openapi": "3.0.1",
            "info": {
                "title": "Test API",
                "version": "1.0.0"
            },
            "paths": {
                "/test": {
                    "get": {
                        "summary": "Test endpoint",
                        "responses": {
                            "200": {
                                "description": "OK"
                            }
                        }
                    }
                }
            },
            "components": {
                "schemas": {
                    "TestSchema": {
                        "type": "object",
                        "properties": {
                            "name": {
                                "type": "string"
                            }
                        }
                    }
                }
            }
        }
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_spec, f)
            self.temp_file = Path(f.name)
    
    def tearDown(self):
        """Clean up test files."""
        if self.temp_file.exists():
            self.temp_file.unlink()
    
    def test_scraper_initialization(self):
        """Test scraper initialization."""
        scraper = SwaggerScraper(str(self.temp_file))
        self.assertEqual(scraper.data['openapi'], '3.0.1')
        self.assertEqual(scraper.data['info']['title'], 'Test API')
    
    def test_extract_all(self):
        """Test data extraction."""
        scraper = SwaggerScraper(str(self.temp_file))
        data = scraper.extract_all()
        
        self.assertIn('endpoints', data)
        self.assertIn('schemas', data)
        self.assertIn('metadata', data)
        
        self.assertEqual(len(data['endpoints']), 1)
        self.assertEqual(len(data['schemas']), 1)
        self.assertEqual(data['metadata']['title'], 'Test API')


class TestAnalyzer(unittest.TestCase):
    """Test analyzer functionality."""
    
    def setUp(self):
        """Set up test data."""
        # Create test extracted data
        self.test_data = {
            'endpoints': [
                {
                    'path': '/test',
                    'method': 'GET',
                    'summary': 'Test endpoint',
                    'tags': ['test'],
                    'parameters': [],
                    'responses': {'200': {'description': 'OK'}}
                }
            ],
            'schemas': [
                {
                    'name': 'TestSchema',
                    'type': 'object',
                    'properties': {'name': {'type': 'string'}},
                    'required': []
                }
            ],
            'metadata': {
                'title': 'Test API',
                'version': '1.0.0'
            },
            'servers': [{'url': '/api'}]
        }
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_data, f)
            self.temp_file = Path(f.name)
    
    def tearDown(self):
        """Clean up test files."""
        if self.temp_file.exists():
            self.temp_file.unlink()
    
    def test_analyzer_initialization(self):
        """Test analyzer initialization."""
        analyzer = APIAnalyzer(str(self.temp_file))
        self.assertEqual(analyzer.data['metadata']['title'], 'Test API')
    
    def test_analyze_api_structure(self):
        """Test API structure analysis."""
        analyzer = APIAnalyzer(str(self.temp_file))
        analysis = analyzer.analyze_api_structure()
        
        self.assertEqual(analysis['total_endpoints'], 1)
        self.assertEqual(analysis['total_schemas'], 1)
        self.assertIn('GET', analysis['http_methods'])
        self.assertEqual(analysis['unique_paths'], 1)


class TestExporter(unittest.TestCase):
    """Test exporter functionality."""
    
    def setUp(self):
        """Set up test data."""
        # Create test extracted data
        self.test_data = {
            'endpoints': [
                {
                    'path': '/test',
                    'method': 'GET',
                    'summary': 'Test endpoint',
                    'tags': ['test'],
                    'parameters': [],
                    'responses': {'200': {'description': 'OK'}}
                }
            ],
            'schemas': [
                {
                    'name': 'TestSchema',
                    'type': 'object',
                    'properties': {'name': {'type': 'string'}},
                    'required': []
                }
            ],
            'metadata': {
                'title': 'Test API',
                'version': '1.0.0'
            },
            'servers': [{'url': '/api'}],
            'tags': [{'name': 'test', 'description': 'Test tag'}]
        }
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            json.dump(self.test_data, f)
            self.temp_file = Path(f.name)
    
    def tearDown(self):
        """Clean up test files."""
        if self.temp_file.exists():
            self.temp_file.unlink()
    
    def test_exporter_initialization(self):
        """Test exporter initialization."""
        exporter = DataExporter(str(self.temp_file))
        self.assertEqual(exporter.data['metadata']['title'], 'Test API')
    
    def test_export_to_json(self):
        """Test JSON export."""
        exporter = DataExporter(str(self.temp_file))
        
        with tempfile.NamedTemporaryFile(suffix='.json', delete=False) as f:
            temp_output = Path(f.name)
        
        try:
            exporter.export_to_json(temp_output)
            self.assertTrue(temp_output.exists())
            
            # Verify exported content
            with open(temp_output, 'r') as f:
                exported_data = json.load(f)
            
            self.assertIn('export_info', exported_data)
            self.assertIn('endpoints', exported_data)
            self.assertIn('schemas', exported_data)
            
        finally:
            if temp_output.exists():
                temp_output.unlink()


if __name__ == '__main__':
    unittest.main()
