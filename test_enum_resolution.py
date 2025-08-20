#!/usr/bin/env python3
"""Test script to debug enum resolution."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from scraper import SwaggerScraper

def test_enum_resolution():
    """Test the enum resolution step by step."""
    
    print("🔍 Testing enum resolution step by step...")
    
    # Load the data
    scraper = SwaggerScraper('data/entitydataquery.json')
    data = scraper.extract_all()
    
    # Get the EntityDto schema
    schemas = data.get('schemas', [])
    entity_dto = next((s for s in schemas if s.get('name') == 'EntityDto'), None)
    
    if not entity_dto:
        print("❌ EntityDto not found")
        return
    
    print("✅ Found EntityDto")
    
    # Get the lifecycleStatus property
    properties = entity_dto.get('properties', {})
    lifecycle_prop = properties.get('lifecycleStatus', {})
    
    print(f"lifecycleStatus property: {lifecycle_prop}")
    
    # Check if it has allOf
    if 'allOf' in lifecycle_prop:
        print("✅ Found allOf array")
        all_of_items = lifecycle_prop['allOf']
        
        for i, item in enumerate(all_of_items):
            print(f"  allOf[{i}]: {item}")
            
            # Check if this item has a reference
            if 'reference' in item:
                ref_path = item['reference']
                print(f"    Reference path: {ref_path}")
                
                if ref_path.startswith('#/components/schemas/'):
                    schema_name = ref_path.split('/')[-1]
                    print(f"    Schema name: {schema_name}")
                    
                    # Try to find the referenced schema
                    referenced_schema = None
                    for schema in schemas:
                        if schema.get('name') == schema_name:
                            referenced_schema = schema
                            break
                    
                    if referenced_schema:
                        print(f"    ✅ Found referenced schema: {schema_name}")
                        print(f"    Schema content: {referenced_schema}")
                        
                        # Check if it has enum values
                        if 'enum' in referenced_schema:
                            enum_values = referenced_schema['enum']
                            print(f"    🎯 ENUM VALUES FOUND: {enum_values}")
                        else:
                            print("    ❌ No enum values in referenced schema")
                    else:
                        print(f"    ❌ Referenced schema {schema_name} not found")
                else:
                    print(f"    ❌ Reference path doesn't start with #/components/schemas/")
            else:
                print(f"    ❌ No reference in allOf item")
    else:
        print("❌ No allOf array found")

if __name__ == "__main__":
    test_enum_resolution()
