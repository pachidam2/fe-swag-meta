#!/usr/bin/env python3
"""
Fenegro Dual API Analyzer

This script analyzes both OpenAPI specification files:
1. entitydatacommand.json - Entity Data Command API
2. entitydataquery.json - Entity Data Query API

It generates comprehensive reports comparing both APIs and their capabilities.
"""

import json
import logging
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime
import pandas as pd

# Add src directory to Python path
import sys
sys.path.insert(0, str(Path(__file__).parent / "src"))

from scraper import SwaggerScraper
from analyzer import APIAnalyzer
from exporter import DataExporter
from utils import setup_logging, ensure_directory


def setup_logging_for_script():
    """Set up logging for the script."""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def analyze_single_api(file_path: str, api_name: str) -> Dict[str, Any]:
    """
    Analyze a single OpenAPI specification file.
    
    Args:
        file_path: Path to the OpenAPI JSON file
        api_name: Name of the API for identification
        
    Returns:
        Dictionary containing analysis results
    """
    logging.info(f"Analyzing {api_name} from {file_path}")
    
    try:
        # Extract data
        scraper = SwaggerScraper(file_path)
        extracted_data = scraper.extract_all()
        
        # Analyze data
        analyzer = APIAnalyzer(file_path)
        analysis_results = analyzer.analyze_api_structure()
        
        # Add metadata
        analysis_results['api_name'] = api_name
        analysis_results['source_file'] = file_path
        analysis_results['extracted_data'] = extracted_data
        
        logging.info(f"✅ {api_name} analysis completed: {analysis_results['total_endpoints']} endpoints, {analysis_results['total_schemas']} schemas")
        
        return analysis_results
        
    except Exception as e:
        logging.error(f"❌ Error analyzing {api_name}: {e}")
        return {
            'api_name': api_name,
            'error': str(e),
            'total_endpoints': 0,
            'total_schemas': 0
        }


def compare_apis(api1_results: Dict[str, Any], api2_results: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compare two API analysis results.
    
    Args:
        api1_results: Results from first API
        api2_results: Results from second API
        
    Returns:
        Dictionary containing comparison results
    """
    logging.info("Generating API comparison...")
    
    comparison = {
        'comparison_date': datetime.now().isoformat(),
        'api1_name': api1_results.get('api_name', 'Unknown'),
        'api2_name': api2_results.get('api_name', 'Unknown'),
        'overall_summary': {},
        'endpoints_comparison': {},
        'schemas_comparison': {},
        'tags_comparison': {},
        'http_methods_comparison': {},
        'differences': []
    }
    
    # Overall summary comparison
    comparison['overall_summary'] = {
        'api1_endpoints': api1_results.get('total_endpoints', 0),
        'api2_endpoints': api2_results.get('total_endpoints', 0),
        'api1_schemas': api1_results.get('total_schemas', 0),
        'api2_schemas': api2_results.get('total_schemas', 0),
        'total_endpoints': (api1_results.get('total_endpoints', 0) + api2_results.get('total_endpoints', 0)),
        'total_schemas': (api1_results.get('total_schemas', 0) + api2_results.get('total_schemas', 0))
    }
    
    # Endpoints comparison
    comparison['endpoints_comparison'] = {
        'api1_unique': api1_results.get('unique_paths', 0),
        'api2_unique': api2_results.get('unique_paths', 0),
        'combined_unique': len(set(
            [ep['path'] for ep in api1_results.get('extracted_data', {}).get('endpoints', [])] +
            [ep['path'] for ep in api2_results.get('extracted_data', {}).get('endpoints', [])]
        ))
    }
    
    # Schemas comparison
    comparison['schemas_comparison'] = {
        'api1_types': api1_results.get('schema_type_distribution', {}),
        'api2_types': api2_results.get('schema_type_distribution', {}),
        'api1_avg_props': api1_results.get('average_schema_properties', 0),
        'api2_avg_props': api2_results.get('average_schema_properties', 0)
    }
    
    # Tags comparison
    api1_tags = set(api1_results.get('tag_distribution', {}).keys())
    api2_tags = set(api2_results.get('tag_distribution', {}).keys())
    
    comparison['tags_comparison'] = {
        'api1_only': list(api1_tags - api2_tags),
        'api2_only': list(api2_tags - api1_tags),
        'common': list(api1_tags & api2_tags),
        'total_unique': len(api1_tags | api2_tags)
    }
    
    # HTTP methods comparison
    api1_methods = set(api1_results.get('http_methods', []))
    api2_methods = set(api2_results.get('http_methods', []))
    
    comparison['http_methods_comparison'] = {
        'api1_only': list(api1_methods - api2_methods),
        'api2_only': list(api2_methods - api1_methods),
        'common': list(api1_methods & api2_methods),
        'total_unique': len(api1_methods | api2_methods)
    }
    
    # Identify differences
    differences = []
    
    if api1_results.get('total_endpoints', 0) != api2_results.get('total_endpoints', 0):
        differences.append(f"Endpoint count differs: {api1_results.get('total_endpoints', 0)} vs {api2_results.get('total_endpoints', 0)}")
    
    if api1_results.get('total_schemas', 0) != api2_results.get('total_schemas', 0):
        differences.append(f"Schema count differs: {api1_results.get('total_schemas', 0)} vs {api2_results.get('total_schemas', 0)}")
    
    if len(api1_tags - api2_tags) > 0:
        differences.append(f"Tags unique to {api1_results.get('api_name', 'API1')}: {list(api1_tags - api2_tags)}")
    
    if len(api2_tags - api1_tags) > 0:
        differences.append(f"Tags unique to {api2_results.get('api_name', 'API2')}: {list(api2_tags - api1_tags)}")
    
    comparison['differences'] = differences
    
    logging.info("✅ API comparison completed")
    return comparison


def generate_comparison_report(comparison: Dict[str, Any]) -> str:
    """
    Generate a markdown report comparing the two APIs.
    
    Args:
        comparison: Comparison results dictionary
        
    Returns:
        Markdown formatted comparison report
    """
    report = f"""# Fenegro API Comparison Report

## Overview
**Generated**: {comparison['comparison_date']}
**API 1**: {comparison['api1_name']}
**API 2**: {comparison['api2_name']}

## Executive Summary

### Endpoints
- **{comparison['api1_name']}**: {comparison['overall_summary']['api1_endpoints']} endpoints
- **{comparison['api2_name']}**: {comparison['overall_summary']['api2_endpoints']} endpoints
- **Combined Total**: {comparison['overall_summary']['total_endpoints']} endpoints
- **Unique Paths**: {comparison['endpoints_comparison']['combined_unique']} unique paths

### Data Models
- **{comparison['api1_name']}**: {comparison['overall_summary']['api1_schemas']} schemas
- **{comparison['api2_name']}**: {comparison['overall_summary']['api2_schemas']} schemas
- **Combined Total**: {comparison['overall_summary']['total_schemas']} schemas

## Detailed Comparison

### Tags Analysis
- **Common Tags**: {', '.join(comparison['tags_comparison']['common']) if comparison['tags_comparison']['common'] else 'None'}
- **{comparison['api1_name']} Only**: {', '.join(comparison['tags_comparison']['api1_only']) if comparison['tags_comparison']['api1_only'] else 'None'}
- **{comparison['api2_name']} Only**: {', '.join(comparison['tags_comparison']['api2_only']) if comparison['tags_comparison']['api2_only'] else 'None'}
- **Total Unique Tags**: {comparison['tags_comparison']['total_unique']}

### HTTP Methods
- **Common Methods**: {', '.join(comparison['http_methods_comparison']['common']) if comparison['http_methods_comparison']['common'] else 'None'}
- **{comparison['api1_name']} Only**: {', '.join(comparison['http_methods_comparison']['api1_only']) if comparison['http_methods_comparison']['api1_only'] else 'None'}
- **{comparison['api2_name']} Only**: {', '.join(comparison['http_methods_comparison']['api2_only']) if comparison['http_methods_comparison']['api2_only'] else 'None'}

### Schema Analysis
- **{comparison['api1_name']} Average Properties**: {comparison['schemas_comparison']['api1_avg_props']:.1f}
- **{comparison['api2_name']} Average Properties**: {comparison['schemas_comparison']['api2_avg_props']:.1f}

## Key Differences

"""
    
    if comparison['differences']:
        for diff in comparison['differences']:
            report += f"- {diff}\n"
    else:
        report += "- No significant differences found\n"
    
    report += f"""
## Recommendations

1. **Integration Opportunities**: Consider how the {comparison['api1_name']} and {comparison['api2_name']} can work together
2. **Common Patterns**: Leverage shared tags and HTTP methods for consistent API design
3. **Documentation**: Create unified documentation covering both APIs
4. **Testing**: Develop comprehensive tests covering all {comparison['overall_summary']['total_endpoints']} endpoints

---
*Report generated automatically from OpenAPI specifications*
"""
    
    return report


def export_comparison_to_excel(comparison: Dict[str, Any], output_file: Path) -> None:
    """
    Export comparison results to Excel format.
    
    Args:
        comparison: Comparison results dictionary
        output_file: Output Excel file path
    """
    logging.info(f"Exporting comparison to Excel: {output_file}")
    
    try:
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            # Overall summary
            summary_data = [
                ['Metric', 'Value'],
                ['API 1 Name', comparison['api1_name']],
                ['API 2 Name', comparison['api2_name']],
                ['API 1 Endpoints', comparison['overall_summary']['api1_endpoints']],
                ['API 2 Endpoints', comparison['overall_summary']['api2_endpoints']],
                ['Combined Endpoints', comparison['overall_summary']['total_endpoints']],
                ['API 1 Schemas', comparison['overall_summary']['api1_schemas']],
                ['API 2 Schemas', comparison['overall_summary']['api2_schemas']],
                ['Combined Schemas', comparison['overall_summary']['total_schemas']],
                ['Unique Paths', comparison['endpoints_comparison']['combined_unique']],
                ['Total Unique Tags', comparison['tags_comparison']['total_unique']],
                ['Total HTTP Methods', comparison['http_methods_comparison']['total_unique']]
            ]
            
            df = pd.DataFrame(summary_data[1:], columns=summary_data[0])
            df.to_excel(writer, sheet_name='Summary', index=False)
            
            # Tags comparison
            tags_data = []
            for tag in comparison['tags_comparison']['common']:
                tags_data.append([tag, 'Common', 'Both APIs'])
            
            for tag in comparison['tags_comparison']['api1_only']:
                tags_data.append([tag, comparison['api1_name'], 'Only'])
            
            for tag in comparison['tags_comparison']['api2_only']:
                tags_data.append([tag, comparison['api2_name'], 'Only'])
            
            if tags_data:
                df = pd.DataFrame(tags_data, columns=['Tag', 'API', 'Status'])
                df.to_excel(writer, sheet_name='Tags Comparison', index=False)
            
            # HTTP methods comparison
            methods_data = []
            for method in comparison['http_methods_comparison']['common']:
                methods_data.append([method, 'Common', 'Both APIs'])
            
            for method in comparison['http_methods_comparison']['api1_only']:
                methods_data.append([method, comparison['api1_name'], 'Only'])
            
            for method in comparison['http_methods_comparison']['api2_only']:
                methods_data.append([method, comparison['api2_name'], 'Only'])
            
            if methods_data:
                df = pd.DataFrame(methods_data, columns=['HTTP Method', 'API', 'Status'])
                df.to_excel(writer, sheet_name='HTTP Methods', index=False)
            
            # Differences
            if comparison['differences']:
                diff_data = [[diff] for diff in comparison['differences']]
                df = pd.DataFrame(diff_data, columns=['Difference'])
                df.to_excel(writer, sheet_name='Differences', index=False)
        
        logging.info(f"✅ Excel export completed: {output_file}")
        
    except Exception as e:
        logging.error(f"❌ Error exporting to Excel: {e}")
        raise


def main():
    """Main function to analyze both APIs."""
    setup_logging_for_script()
    
    logging.info("🚀 Starting Fenegro Dual API Analysis")
    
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
        # Analyze both APIs
        logging.info("📊 Analyzing Entity Data Command API...")
        command_results = analyze_single_api(command_api_file, "Entity Data Command API")
        
        logging.info("📊 Analyzing Entity Data Query API...")
        query_results = analyze_single_api(query_api_file, "Entity Data Query API")
        
        # Generate comparison
        logging.info("🔍 Generating API comparison...")
        comparison = compare_apis(command_results, query_results)
        
        # Generate reports
        logging.info("📝 Generating comparison report...")
        comparison_report = generate_comparison_report(comparison)
        
        # Save comparison report
        report_file = output_dir / "api_comparison_report.md"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(comparison_report)
        
        logging.info(f"✅ Comparison report saved: {report_file}")
        
        # Export to Excel
        excel_file = output_dir / "fenegro_api_comparison.xlsx"
        export_comparison_to_excel(comparison, excel_file)
        
        # Save comparison data as JSON
        json_file = output_dir / "api_comparison_data.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(comparison, f, indent=2, ensure_ascii=False)
        
        logging.info(f"✅ Comparison data saved: {json_file}")
        
        # Print summary
        print("\n" + "="*60)
        print("🎉 FENEGRO DUAL API ANALYSIS COMPLETED!")
        print("="*60)
        print(f"📊 Command API: {command_results.get('total_endpoints', 0)} endpoints, {command_results.get('total_schemas', 0)} schemas")
        print(f"📊 Query API: {query_results.get('total_endpoints', 0)} endpoints, {query_results.get('total_schemas', 0)} schemas")
        print(f"🔗 Combined: {comparison['overall_summary']['total_endpoints']} endpoints, {comparison['overall_summary']['total_schemas']} schemas")
        print(f"🏷️  Unique Tags: {comparison['tags_comparison']['total_unique']}")
        print(f"🌐 HTTP Methods: {comparison['http_methods_comparison']['total_unique']}")
        print(f"📁 Output Directory: {output_dir}")
        print("="*60)
        
    except Exception as e:
        logging.error(f"❌ Fatal error during analysis: {e}")
        raise


if __name__ == "__main__":
    main()
