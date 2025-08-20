#!/usr/bin/env python3
"""Debug script to examine enum extraction."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from scraper import SwaggerScraper

def debug_enum_extraction():
    """Debug enum extraction from schemas."""
    
    # Check productquery.json for lifecycleStatus
    print("🔍 Debugging enum extraction from productquery.json...")
    scraper = SwaggerScraper('data/productquery.json')
    data = scraper.extract_all()
    
    schemas = data.get('schemas', [])
    print(f"Found {len(schemas)} schemas")
    
    # Look for ProductDto
    product_dto = None
    for schema in schemas:
        if schema.get('name') == 'ProductDto':
            product_dto = schema
            break
    
    if product_dto:
        print("✅ Found ProductDto schema")
        properties = product_dto.get('properties', {})
        lifecycle_prop = properties.get('lifecycleStatus', {})
        print(f"lifecycleStatus property: {lifecycle_prop}")
        
        # Check if it has enum values
        if 'enum' in lifecycle_prop:
            print(f"✅ Direct enum values: {lifecycle_prop['enum']}")
        else:
            print("❌ No direct enum values")
            
        # Check if it references another schema
        if 'reference' in lifecycle_prop:
            ref_name = lifecycle_prop['reference'].split('/')[-1]
            print(f"🔗 References schema: {ref_name}")
            
            # Find the referenced schema
            for schema in schemas:
                if schema.get('name') == ref_name:
                    print(f"✅ Found referenced schema: {ref_name}")
                    if 'enum' in schema:
                        print(f"✅ Referenced schema has enum: {schema['enum']}")
                    else:
                        print("❌ Referenced schema has no enum")
                    break
    else:
        print("❌ ProductDto schema not found")
    
    print("\n" + "="*50)
    
    # Check entitydataquery.json for lifecycleStatus
    print("🔍 Debugging enum extraction from entitydataquery.json...")
    scraper2 = SwaggerScraper('data/entitydataquery.json')
    data2 = scraper2.extract_all()
    
    schemas2 = data2.get('schemas', [])
    print(f"Found {len(schemas2)} schemas")
    
    # Look for EntityDto
    entity_dto = None
    for schema in schemas2:
        if schema.get('name') == 'EntityDto':
            entity_dto = schema
            break
    
    if entity_dto:
        print("✅ Found EntityDto schema")
        properties = entity_dto.get('properties', {})
        lifecycle_prop = properties.get('lifecycleStatus', {})
        print(f"lifecycleStatus property: {lifecycle_prop}")
        
        # Check if it has enum values
        if 'enum' in lifecycle_prop:
            print(f"✅ Direct enum values: {lifecycle_prop['enum']}")
        else:
            print("❌ No direct enum values")
            
        # Check if it references another schema
        if 'reference' in lifecycle_prop:
            ref_name = lifecycle_prop['reference'].split('/')[-1]
            print(f"🔗 References schema: {ref_name}")
            
            # Find the referenced schema
            for schema in schemas2:
                if schema.get('name') == ref_name:
                    print(f"✅ Found referenced schema: {ref_name}")
                    if 'enum' in schema:
                        print(f"✅ Referenced schema has enum: {schema['enum']}")
                    else:
                        print("❌ Referenced schema has no enum")
                    break
    else:
        print("❌ EntityDto schema not found")

if __name__ == "__main__":
    debug_enum_extraction()
