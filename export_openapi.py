#!/usr/bin/env python3
"""
Export OpenAPI specification from FastAPI app
"""
import json
import yaml
import argparse
from pathlib import Path

def export_openapi(output_file: str = "openapi.json", format: str = "json"):
    """Export OpenAPI schema from the FastAPI application"""
    # Import the app
    from app.main import app
    
    # Get the OpenAPI schema
    openapi_schema = app.openapi()
    
    # Write to file
    with open(output_file, "w") as f:
        if format == "yaml":
            yaml.dump(openapi_schema, f, sort_keys=False, default_flow_style=False)
        else:
            json.dump(openapi_schema, f, indent=2)
    
    print(f"OpenAPI schema exported to {output_file}")
    return output_file

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export FastAPI OpenAPI schema")
    parser.add_argument(
        "--output", "-o",
        default="openapi.json",
        help="Output file path (default: openapi.json)"
    )
    parser.add_argument(
        "--format", "-f",
        choices=["json", "yaml"],
        default="json",
        help="Output format (default: json)"
    )
    
    args = parser.parse_args()
    
    # Ensure PyYAML is available if yaml format is requested
    if args.format == "yaml":
        try:
            import yaml
        except ImportError:
            print("Error: PyYAML is required for YAML output. Install with: pip install pyyaml")
            exit(1)
    
    export_openapi(args.output, args.format)