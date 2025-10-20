#!/usr/bin/env python3
"""
Convert store_items.json to CSV format
"""

import json
import csv
import sys
import os


def json_to_csv(json_file='store_items.json', csv_file='store_items.csv'):
    """
    Convert JSON file to CSV
    """
    if not os.path.exists(json_file):
        print(f"Error: {json_file} not found!")
        print(f"Please run one of the scrapers first or create the JSON file manually.")
        return False

    try:
        # Load JSON data
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        items = data.get('items', [])

        if not items:
            print("No items found in the JSON file")
            return False

        # Write to CSV
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            # Get all unique keys from all items
            fieldnames = set()
            for item in items:
                fieldnames.update(item.keys())

            fieldnames = sorted(list(fieldnames))

            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(items)

        print(f"Successfully converted {len(items)} items")
        print(f"Output saved to: {csv_file}")
        return True

    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
        return False
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    json_file = sys.argv[1] if len(sys.argv) > 1 else 'store_items.json'
    csv_file = sys.argv[2] if len(sys.argv) > 2 else 'store_items.csv'

    print("=" * 60)
    print("JSON to CSV Converter")
    print("=" * 60)
    print(f"Input:  {json_file}")
    print(f"Output: {csv_file}")
    print()

    success = json_to_csv(json_file, csv_file)

    if success:
        print("\nConversion complete!")
    else:
        print("\nConversion failed!")
        sys.exit(1)
