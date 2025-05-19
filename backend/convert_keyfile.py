#!/usr/bin/env python
"""
Utility script to convert key.json to environment variable format
"""
import os
import json
import sys
import argparse

def convert_keyfile(keyfile_path):
    """Convert key file to environment variable format"""
    try:
        # Check if file exists
        if not os.path.exists(keyfile_path):
            print(f"Error: File {keyfile_path} not found")
            return False
            
        # Read JSON file
        with open(keyfile_path, 'r') as f:
            key_data = json.load(f)
        
        # Convert to JSON string
        key_json = json.dumps(key_data)
        
        print("\n=== Copy the following line to your .env file ===\n")
        print(f"MITRA_GOOGLE_CREDENTIALS='{key_json}'")
        print("\n=================================================\n")
        
        return True
        
    except json.JSONDecodeError:
        print(f"Error: {keyfile_path} is not a valid JSON file")
        return False
    except Exception as e:
        print(f"Error: {str(e)}")
        return False

def main():
    """Main function"""
    parser = argparse.ArgumentParser(
        description="Convert key.json to environment variable format"
    )
    parser.add_argument(
        "keyfile", 
        nargs="?", 
        default="key.json",
        help="Path to key.json file (default: key.json)"
    )
    
    args = parser.parse_args()
    convert_keyfile(args.keyfile)

if __name__ == "__main__":
    main()
