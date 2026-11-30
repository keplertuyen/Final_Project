#!/usr/bin/env python3
"""
scripts/json_to_csv.py — Utility to convert any JSON file to a clean, Excel-compatible CSV file.
Usage:
    python scripts/json_to_csv.py <path_to_file.json> [output_file.csv]
"""
import sys
import json
import os
import pandas as pd

def convert_json_to_csv(json_path, csv_path=None):
    if not os.path.exists(json_path):
        print(f'Error: File {json_path} does not exist!')
        sys.exit(1)

    if not csv_path:
        base, _ = os.path.splitext(json_path)
        csv_path = f'{base}.csv'

    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    if isinstance(data, list):
        df = pd.DataFrame(data)
    elif isinstance(data, dict):
        # If it's a dict of records or single record
        if all(isinstance(v, (dict, list)) for v in data.values()):
            df = pd.DataFrame.from_dict(data, orient='index')
        else:
            df = pd.DataFrame([data])
    else:
        print('Error: Unsupported JSON root structure.')
        sys.exit(1)

    df.to_csv(csv_path, index=False, encoding='utf-8-sig')
    print(f'Successfully converted {json_path} -> {csv_path} ({len(df)} rows, {len(df.columns)} columns)')

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: python scripts/json_to_csv.py <input.json> [output.csv]')
        sys.exit(1)
    in_file = sys.argv[1]
    out_file = sys.argv[2] if len(sys.argv) > 2 else None
    convert_json_to_csv(in_file, out_file)
