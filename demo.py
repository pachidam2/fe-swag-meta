#!/usr/bin/env python3
"""
Fenegro Swagger API Scraper Demo

This script demonstrates how to use the project to analyze the Fenegro APIs.
"""

import sys
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from scraper import SwaggerScraper
from analyzer import APIAnalyzer
from exporter import DataExporter
from utils import setup_logging, print_dependency_status


def demo_single_api_analysis():
    """Demonstrate single API analysis."""
    print("\n" + "="*60)
    print("🔍 SINGLE API ANALYSIS DEMO")
    print("="*60)
    
    # Analyze the Command API
    command_file = "data/entitydatacommand.json"
    
    if not Path(command_file).exists():
        print(f"❌ Command API file not found: {command_file}")
        return
    
    try:
        print(f"📊 Analyzing {command_file}...")
        
        # Extract data
        scraper = SwaggerScraper(command_file)
        data = scraper.extract_all()
        
        print(f"✅ Extraction completed!")
        print(f"   • Endpoints: {len(data['endpoints'])}")
        print(f"   • Schemas: {len(data['schemas'])}")
        print(f"   • Tags: {len(data['tags'])}")
        print(f"   • Servers: {len(data['servers'])}")
        
        # Analyze data
        analyzer = APIAnalyzer(command_file)
        analysis = analyzer.analyze_api_structure()
        
        print(f"\n📈 Analysis Results:")
        print(f"   • Total Endpoints: {analysis['total_endpoints']}")
        print(f"   • Unique Paths: {analysis['unique_paths']}")
        print(f"   • HTTP Methods: {', '.join(analysis['http_methods'])}")
        print(f"   • Total Schemas: {analysis['total_schemas']}")
        print(f"   • Average Schema Properties: {analysis['average_schema_properties']:.1f}")
        
        # Show tag distribution
        print(f"\n🏷️  Top Tags:")
        for tag, count in list(analysis['tag_distribution'].items())[:5]:
            print(f"   • {tag}: {count} endpoints")
        
        # Export to Excel
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        
        excel_file = output_dir / "demo_command_api.xlsx"
        exporter = DataExporter(command_file)
        exporter.export_to_excel(excel_file)
        
        print(f"\n📁 Excel export completed: {excel_file}")
        
    except Exception as e:
        print(f"❌ Error during analysis: {e}")


def demo_comparison():
    """Demonstrate API comparison."""
    print("\n" + "="*60)
    print("🔍 API COMPARISON DEMO")
    print("="*60)
    
    command_file = "data/entitydatacommand.json"
    query_file = "data/entitydataquery.json"
    
    if not Path(command_file).exists() or not Path(query_file).exists():
        print("❌ One or both API files not found")
        return
    
    try:
        print("📊 Analyzing both APIs for comparison...")
        
        # Analyze Command API
        command_scraper = SwaggerScraper(command_file)
        command_data = command_scraper.extract_all()
        
        # Analyze Query API
        query_scraper = SwaggerScraper(query_file)
        query_data = query_scraper.extract_all()
        
        print(f"✅ Analysis completed!")
        print(f"   • Command API: {len(command_data['endpoints'])} endpoints, {len(command_data['schemas'])} schemas")
        print(f"   • Query API: {len(query_data['endpoints'])} endpoints, {len(query_data['schemas'])} schemas")
        
        # Compare tags
        command_tags = set(tag['name'] for tag in command_data['tags'])
        query_tags = set(tag['name'] for tag in query_data['tags'])
        
        common_tags = command_tags & query_tags
        command_only = command_tags - query_tags
        query_only = query_tags - command_tags
        
        print(f"\n🏷️  Tag Comparison:")
        print(f"   • Common Tags: {len(common_tags)}")
        print(f"   • Command API Only: {len(command_only)}")
        print(f"   • Query API Only: {len(query_only)}")
        
        if common_tags:
            print(f"   • Shared Tags: {', '.join(list(common_tags)[:5])}")
        
        # Compare HTTP methods
        command_methods = set()
        query_methods = set()
        
        for endpoint in command_data['endpoints']:
            command_methods.add(endpoint['method'])
        
        for endpoint in query_data['endpoints']:
            query_methods.add(endpoint['method'])
        
        common_methods = command_methods & query_methods
        
        print(f"\n🌐 HTTP Methods:")
        print(f"   • Common Methods: {', '.join(common_methods)}")
        print(f"   • Command API Methods: {', '.join(command_methods)}")
        print(f"   • Query API Methods: {', '.join(query_methods)}")
        
    except Exception as e:
        print(f"❌ Error during comparison: {e}")


def demo_export_formats():
    """Demonstrate different export formats."""
    print("\n" + "="*60)
    print("📤 EXPORT FORMATS DEMO")
    print("="*60)
    
    command_file = "data/entitydatacommand.json"
    
    if not Path(command_file).exists():
        print(f"❌ Command API file not found: {command_file}")
        return
    
    try:
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        
        exporter = DataExporter(command_file)
        
        # Export to different formats
        print("📊 Exporting to different formats...")
        
        # Excel export
        excel_file = output_dir / "demo_excel_export.xlsx"
        exporter.export_to_excel(excel_file)
        print(f"✅ Excel: {excel_file}")
        
        # CSV export
        csv_file = output_dir / "demo_csv_export.csv"
        exporter.export_to_csv(csv_file)
        print(f"✅ CSV: {csv_file}")
        
        # JSON export
        json_file = output_dir / "demo_json_export.json"
        exporter.export_to_json(json_file)
        print(f"✅ JSON: {json_file}")
        
        # Tag-based export
        tag_dir = output_dir / "demo_tag_exports"
        exporter.export_endpoints_by_tag(tag_dir)
        print(f"✅ Tag-based exports: {tag_dir}")
        
        # Schema details export
        schema_file = output_dir / "demo_schema_details.xlsx"
        exporter.export_schema_details(schema_file)
        print(f"✅ Schema details: {schema_file}")
        
        print(f"\n📁 All exports completed in: {output_dir}")
        
    except Exception as e:
        print(f"❌ Error during export: {e}")


def main():
    """Main demo function."""
    print("🚀 FENEGRO SWAGGER API SCRAPER DEMO")
    print("="*60)
    
    # Check dependencies
    print("🔍 Checking dependencies...")
    print_dependency_status()
    
    # Check if data files exist
    data_dir = Path("data")
    if not data_dir.exists():
        print(f"\n❌ Data directory not found: {data_dir}")
        print("Please ensure the data directory contains the OpenAPI JSON files.")
        return
    
    command_file = data_dir / "entitydatacommand.json"
    query_file = data_dir / "entitydataquery.json"
    
    if not command_file.exists():
        print(f"\n❌ Command API file not found: {command_file}")
        print("Please ensure entitydatacommand.json is in the data directory.")
        return
    
    if not query_file.exists():
        print(f"\n❌ Query API file not found: {query_file}")
        print("Please ensure entitydataquery.json is in the data directory.")
        return
    
    print(f"\n✅ Found both API files:")
    print(f"   • Command API: {command_file} ({command_file.stat().st_size / 1024:.1f} KB)")
    print(f"   • Query API: {query_file} ({query_file.stat().st_size / 1024:.1f} KB)")
    
    # Run demos
    demo_single_api_analysis()
    demo_comparison()
    demo_export_formats()
    
    print("\n" + "="*60)
    print("🎉 DEMO COMPLETED!")
    print("="*60)
    print("📁 Check the 'output' directory for generated files")
    print("📚 Run 'python main.py --help' for more options")
    print("🔍 Run 'python analyze_both_apis.py' for comprehensive analysis")
    print("="*60)


if __name__ == "__main__":
    main()
