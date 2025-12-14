#!/usr/bin/env python3
"""
GeoJSON Standardization Script
Standardizes ward/zone naming across different city GeoJSON files
"""

import json
import os
from pathlib import Path
from typing import Dict, Any

# Define mapping rules for each city
CITY_MAPPINGS = {
    'bbmp': {
        'ward_name': 'KGISWardName',
        'ward_number': 'KGISWardNo',
        'ward_code': 'KGISWardCode',
        'lgd_code': 'LGD_WardCode',
        'city': 'Bangalore'
    },
    'chennai': {
        'ward_name': None,  # Need to construct from ward number
        'ward_number': 'ward',
        'zone': 'zone',
        'city': 'Chennai'
    },
    'delhi': {
        'ward_name': 'Ward_Name',
        'ward_number': 'Ward_No',
        'city': 'Delhi'
    },
    'hyderabad': {
        'ward_name': 'name',
        'ward_number': None,  # Extract from name if pattern exists
        'city': 'Hyderabad'
    },
    'kolkata': {
        'ward_name': None,  # Construct from ward number
        'ward_number': 'WARD',
        'city': 'Kolkata'
    },
    'mumbai': {
        'ward_name': 'name',
        'ward_number': 'gid',
        'city': 'Mumbai'
    }
}

def detect_city(properties: Dict[str, Any]) -> str:
    """Detect which city the GeoJSON belongs to based on property keys"""
    keys = set(properties.keys())
    
    if 'KGISWardName' in keys:
        return 'bbmp'
    elif 'zone' in keys and 'ward' in keys:
        return 'chennai'
    elif 'Ward_Name' in keys and 'Ward_No' in keys:
        return 'delhi'
    elif 'name' in keys and 'WARD' not in keys and 'gid' not in keys:
        # Check if it's Hyderabad by pattern in name
        name = properties.get('name', '')
        if 'Ward' in name or len(keys) == 1:
            return 'hyderabad'
    elif 'WARD' in keys:
        return 'kolkata'
    elif 'gid' in keys and 'name' in keys:
        return 'mumbai'
    
    return 'unknown'

def standardize_feature(feature: Dict[str, Any], city: str) -> Dict[str, Any]:
    """Standardize a single feature's properties"""
    props = feature.get('properties', {})
    mapping = CITY_MAPPINGS.get(city, {})
    
    standardized_props = {
        'city': mapping.get('city', 'Unknown'),
        'ward_name': None,
        'ward_number': None,
        'zone': None,
        'original_properties': props.copy()  # Keep original data
    }
    
    # Map ward_name
    if mapping.get('ward_name'):
        standardized_props['ward_name'] = props.get(mapping['ward_name'])
    elif city == 'chennai':
        ward_num = props.get('ward')
        standardized_props['ward_name'] = f"Ward {ward_num}" if ward_num else None
    elif city == 'kolkata':
        ward_num = props.get('WARD')
        standardized_props['ward_name'] = f"Ward {ward_num}" if ward_num else None
    
    # Map ward_number
    if mapping.get('ward_number'):
        ward_num = props.get(mapping['ward_number'])
        # Ensure it's stored as string for consistency
        standardized_props['ward_number'] = str(ward_num) if ward_num is not None else None
    
    # Map zone
    if mapping.get('zone'):
        standardized_props['zone'] = props.get(mapping['zone'])
    
    # Map additional useful fields
    if 'ward_code' in mapping:
        standardized_props['ward_code'] = props.get(mapping['ward_code'])
    if 'lgd_code' in mapping:
        standardized_props['lgd_code'] = props.get(mapping['lgd_code'])
    
    feature['properties'] = standardized_props
    return feature

def standardize_geojson(input_path: str, output_path: str = None) -> Dict[str, Any]:
    """
    Standardize a GeoJSON file
    
    Args:
        input_path: Path to input GeoJSON file
        output_path: Path to output file (if None, adds '_standardized' to input name)
    
    Returns:
        Standardized GeoJSON dictionary
    """
    # Read input file
    with open(input_path, 'r', encoding='utf-8') as f:
        geojson = json.load(f)
    
    # Detect city from first feature
    if geojson.get('features') and len(geojson['features']) > 0:
        first_props = geojson['features'][0].get('properties', {})
        city = detect_city(first_props)
        print(f"Detected city: {city}")
    else:
        print("No features found in GeoJSON")
        return geojson
    
    # Standardize all features
    for feature in geojson['features']:
        standardize_feature(feature, city)
    
    # Add metadata
    geojson['metadata'] = {
        'standardized': True,
        'city': CITY_MAPPINGS.get(city, {}).get('city', 'Unknown'),
        'total_features': len(geojson['features']),
        'schema': {
            'city': 'string',
            'ward_name': 'string',
            'ward_number': 'string',
            'zone': 'string (optional)',
            'original_properties': 'object (preserved original data)'
        }
    }
    
    # Determine output path
    if output_path is None:
        input_path_obj = Path(input_path)
        output_path = str(input_path_obj.parent / f"{input_path_obj.stem}_standardized{input_path_obj.suffix}")
    
    # Write output file
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(geojson, f, indent=2, ensure_ascii=False)
    
    print(f"Standardized GeoJSON written to: {output_path}")
    return geojson

def batch_standardize(input_dir: str, output_dir: str = None):
    """
    Standardize all GeoJSON files in a directory
    
    Args:
        input_dir: Directory containing GeoJSON files
        output_dir: Output directory (if None, uses input_dir/standardized)
    """
    input_path = Path(input_dir)
    
    if output_dir is None:
        output_path = input_path / 'standardized'
    else:
        output_path = Path(output_dir)
    
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Process all .geojson and .json files
    geojson_files = list(input_path.glob('*.geojson')) + list(input_path.glob('*.json'))
    
    print(f"Found {len(geojson_files)} GeoJSON files")
    
    for geojson_file in geojson_files:
        print(f"\nProcessing: {geojson_file.name}")
        output_file = output_path / f"{geojson_file.stem}_standardized{geojson_file.suffix}"
        try:
            standardize_geojson(str(geojson_file), str(output_file))
        except Exception as e:
            print(f"Error processing {geojson_file.name}: {str(e)}")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  Single file: python standardize_geojson.py <input_file> [output_file]")
        print("  Batch mode:  python standardize_geojson.py <input_directory> --batch [output_directory]")
        sys.exit(1)
    
    if '--batch' in sys.argv:
        input_dir = sys.argv[1]
        output_dir = sys.argv[3] if len(sys.argv) > 3 else None
        batch_standardize(input_dir, output_dir)
    else:
        input_file = sys.argv[1]
        output_file = sys.argv[2] if len(sys.argv) > 2 else None
        standardize_geojson(input_file, output_file)


