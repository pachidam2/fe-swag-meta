#!/usr/bin/env python3
"""
Fenegro Swagger API Scraper - Main Entry Point

This script provides a command-line interface for extracting, analyzing,
and exporting data from the Fenegro Swagger API specification.
"""

import click
import os
import sys
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from scraper import SwaggerScraper
from analyzer import APIAnalyzer
from exporter import DataExporter
from schema_analyzer import SchemaAnalyzer
from utils import setup_logging, load_config


@click.group()
@click.option('--config', '-c', default='.env', help='Configuration file path')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
def cli(config, verbose):
    """Fenegro Swagger API Scraper - Extract and analyze API documentation."""
    setup_logging(verbose)
    load_config(config)


@cli.command()
@click.option('--input', '-i', default='data/entitydatacommand.json', 
              help='Input OpenAPI JSON file path')
@click.option('--output', '-o', default='output', 
              help='Output directory for extracted data')
def extract(input, output):
    """Extract all API data from the OpenAPI specification."""
    click.echo(f"Extracting API data from {input}...")
    
    try:
        scraper = SwaggerScraper(input)
        data = scraper.extract_all()
        
        # Ensure output directory exists
        os.makedirs(output, exist_ok=True)
        
        # Save raw extracted data
        output_file = Path(output) / "extracted_data.json"
        scraper.save_data(data, output_file)
        
        click.echo(f"✅ Extraction completed! Data saved to {output_file}")
        click.echo(f"📊 Extracted {len(data.get('endpoints', []))} endpoints")
        click.echo(f"📋 Extracted {len(data.get('schemas', []))} schemas")
        
    except Exception as e:
        click.echo(f"❌ Error during extraction: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--input', '-i', default='output/extracted_data.json', 
              help='Input extracted data file path')
@click.option('--type', '-t', type=click.Choice(['endpoints', 'schemas', 'summary', 'full']), 
              default='summary', help='Type of report to generate')
@click.option('--output', '-o', default='output', 
              help='Output directory for reports')
def report(input, type, output):
    """Generate various types of reports from extracted data."""
    click.echo(f"Generating {type} report from {input}...")
    
    try:
        analyzer = APIAnalyzer(input)
        
        # Ensure output directory exists
        os.makedirs(output, exist_ok=True)
        
        if type == 'endpoints':
            report_data = analyzer.generate_endpoints_report()
            output_file = Path(output) / "endpoints_report.md"
        elif type == 'schemas':
            report_data = analyzer.generate_schemas_report()
            output_file = Path(output) / "schemas_report.md"
        elif type == 'summary':
            report_data = analyzer.generate_summary_report()
            output_file = Path(output) / "summary_report.md"
        elif type == 'full':
            report_data = analyzer.generate_full_report()
            output_file = Path(output) / "full_report.md"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(report_data)
        
        click.echo(f"✅ Report generated successfully! Saved to {output_file}")
        
    except Exception as e:
        click.echo(f"❌ Error generating report: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--input', '-i', default='output/extracted_data.json', 
              help='Input extracted data file path')
@click.option('--format', '-f', type=click.Choice(['excel', 'csv', 'json']), 
              default='excel', help='Export format')
@click.option('--output', '-o', default='output', 
              help='Output directory for exports')
def export(input, format, output):
    """Export extracted data to various formats."""
    click.echo(f"Exporting data to {format.upper()} format...")
    
    try:
        exporter = DataExporter(input)
        
        # Ensure output directory exists
        os.makedirs(output, exist_ok=True)
        
        if format == 'excel':
            output_file = Path(output) / "fenegro_api_data.xlsx"
            exporter.export_to_excel(output_file)
        elif format == 'csv':
            output_file = Path(output) / "fenegro_api_data.csv"
            exporter.export_to_csv(output_file)
        elif format == 'json':
            output_file = Path(output) / "fenegro_api_data.json"
            exporter.export_to_json(output_file)
        
        click.echo(f"✅ Export completed! Data saved to {output_file}")
        
    except Exception as e:
        click.echo(f"❌ Error during export: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--input', '-i', default='output/extracted_data.json', 
              help='Input extracted data file path')
@click.option('--output', '-o', default='output', 
              help='Output directory for analysis')
def analyze(input, output):
    """Perform detailed analysis of the API structure."""
    click.echo(f"Analyzing API structure from {input}...")
    
    try:
        analyzer = APIAnalyzer(input)
        
        # Ensure output directory exists
        os.makedirs(output, exist_ok=True)
        
        # Generate comprehensive analysis
        analysis_results = analyzer.analyze_api_structure()
        
        # Save analysis results
        output_file = Path(output) / "api_analysis.json"
        analyzer.save_analysis(analysis_results, output_file)
        
        # Display summary
        click.echo("📊 API Analysis Summary:")
        click.echo(f"   • Total Endpoints: {analysis_results.get('total_endpoints', 0)}")
        click.echo(f"   • HTTP Methods: {', '.join(analysis_results.get('http_methods', []))}")
        click.echo(f"   • Total Schemas: {analysis_results.get('total_schemas', 0)}")
        click.echo(f"   • Authentication Required: {analysis_results.get('auth_required', False)}")
        click.echo(f"   • Base URL: {analysis_results.get('base_url', 'N/A')}")
        
        click.echo(f"✅ Analysis completed! Results saved to {output_file}")
        
    except Exception as e:
        click.echo(f"❌ Error during analysis: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option('--input', '-i', default='output/extracted_data.json', 
              help='Input extracted data file path')
@click.option('--output', '-o', default='output', 
              help='Output directory for schema analysis')
def schema(input, output):
    """Analyze and flatten schemas into tabular format."""
    click.echo(f"Analyzing schemas from {input}...")
    
    try:
        schema_analyzer = SchemaAnalyzer(input)
        
        # Ensure output directory exists
        os.makedirs(output, exist_ok=True)
        
        # Perform comprehensive schema analysis
        analysis_results = schema_analyzer.analyze_all_schemas()
        
        # Export to Excel
        excel_file = Path(output) / "schema_analysis.xlsx"
        schema_analyzer.export_to_excel(excel_file)
        
        # Export to CSV
        csv_file = Path(output) / "schema_analysis.csv"
        schema_analyzer.export_to_csv(csv_file)
        
        # Generate field catalog
        catalog_file = Path(output) / "field_catalog.md"
        catalog_content = schema_analyzer.generate_field_catalog()
        with open(catalog_file, 'w', encoding='utf-8') as f:
            f.write(catalog_content)
        
        # Display summary
        click.echo("📊 Schema Analysis Summary:")
        click.echo(f"   • Total Fields: {analysis_results['summary']['total_fields']}")
        click.echo(f"   • Total Schemas: {analysis_results['summary']['total_schemas']}")
        click.echo(f"   • Total Endpoints: {analysis_results['summary']['total_endpoints']}")
        click.echo(f"   • Fields with Enums: {analysis_results['summary']['fields_with_enums']}")
        click.echo(f"   • Fields with Examples: {analysis_results['summary']['fields_with_examples']}")
        
        click.echo(f"✅ Schema analysis completed! Results saved to {output}")
        click.echo(f"📁 Files generated:")
        click.echo(f"   • Excel: {excel_file}")
        click.echo(f"   • CSV: {csv_file}")
        click.echo(f"   • Markdown: {catalog_file}")
        
    except Exception as e:
        click.echo(f"❌ Error during schema analysis: {e}", err=True)
        sys.exit(1)


@cli.command()
def info():
    """Display information about the project and available data."""
    click.echo("🔍 Fenegro Swagger API Scraper")
    click.echo("=" * 40)
    
    # Check for input files
    command_file = Path('data/entitydatacommand.json')
    query_file = Path('data/entitydataquery.json')
    
    if command_file.exists():
        size_mb = command_file.stat().st_size / (1024 * 1024)
        click.echo(f"📁 Command API: {command_file} ({size_mb:.2f} MB)")
    else:
        click.echo("❌ Command API file not found: data/entitydatacommand.json")
    
    if query_file.exists():
        size_mb = query_file.stat().st_size / (1024 * 1024)
        click.echo(f"📁 Query API: {query_file} ({size_mb:.2f} MB)")
    else:
        click.echo("❌ Query API file not found: data/entitydataquery.json")
    
    # Check for extracted data
    extracted_file = Path('output/extracted_data.json')
    if extracted_file.exists():
        size_mb = extracted_file.stat().st_size / (1024 * 1024)
        click.echo(f"📊 Extracted data: {extracted_file} ({size_mb:.2f} MB)")
    else:
        click.echo("ℹ️  No extracted data found. Run 'extract' command first.")
    
    # Check output directory
    output_dir = Path('output')
    if output_dir.exists():
        files = list(output_dir.glob('*'))
        click.echo(f"📂 Output directory: {output_dir} ({len(files)} files)")
    else:
        click.echo("ℹ️  Output directory not found. Will be created when needed.")
    
    click.echo("\n🚀 Available commands:")
    click.echo("   extract  - Extract API data from OpenAPI specification")
    click.echo("   report   - Generate various reports")
    click.echo("   export   - Export data to different formats")
    click.echo("   analyze  - Perform detailed API analysis")
    click.echo("   schema   - Analyze and flatten schemas into tabular format")
    click.echo("   info     - Show this information")


if __name__ == '__main__':
    cli()
