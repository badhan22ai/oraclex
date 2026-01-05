#!/usr/bin/env python3
"""
Simple viewer for Quantum/AI Profile Search Results
Usage: python3 view_results.py [option]

Options:
  --summary     : Show project summary
  --priority    : Show priority target profiles
  --searches    : Show all search URLs (152 combinations)
  --profiles    : Show example profile targets
  --all         : Show everything
"""

import csv
import json
import sys
import os

def print_header(text):
    print("\n" + "="*70)
    print(text.center(70))
    print("="*70 + "\n")

def show_summary():
    print_header("PROJECT SUMMARY")
    with open('NETWORKING_REPORT.txt', 'r') as f:
        print(f.read())

def show_priority_targets():
    print_header("PRIORITY TARGETS - Best Fits for Your Quantum Trading Portal")

    with open('PRIORITY_TARGETS.csv', 'r') as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, 1):
            print(f"\n{i}. {row['title']}")
            print(f"   Profile Type: {row['profile_type']}")
            print(f"   Fit: {row['fit_for_project']}")
            print(f"   Platform: {row['platform']}")
            print(f"   Search For: {row['name']}")
            if row['likely_companies']:
                print(f"   Companies: {row['likely_companies']}")
            print(f"   Keywords: {row['keywords']}")

def show_search_urls(limit=20):
    print_header(f"SEARCH URLs (showing first {limit} of 152)")
    print("Copy these URLs directly into your browser:\n")

    with open('search_guide.csv', 'r') as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, 1):
            if i > limit:
                print(f"\n... and {152-limit} more in search_guide.csv")
                break
            print(f"{i}. {row['platform']} - {row['keyword']}")
            print(f"   {row['search_url']}")
            print()

def show_all_searches():
    print_header("ALL 152 SEARCH COMBINATIONS")

    with open('search_guide.csv', 'r') as f:
        reader = csv.DictReader(f)
        by_platform = {}
        for row in reader:
            platform = row['platform']
            if platform not in by_platform:
                by_platform[platform] = []
            by_platform[platform].append(row)

    for platform, searches in by_platform.items():
        print(f"\n{platform} ({len(searches)} searches):")
        for search in searches[:5]:  # Show first 5 per platform
            print(f"  - {search['keyword']}: {search['search_url']}")
        if len(searches) > 5:
            print(f"  ... and {len(searches)-5} more")

def show_profile_targets():
    print_header("EXAMPLE PROFILE TARGETS")

    with open('profile_targets.csv', 'r') as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, 1):
            print(f"\n{i}. {row['title']}")
            print(f"   Type: {row['profile_type']}")
            print(f"   Platform: {row['platform']}")
            print(f"   Search: {row['name']}")
            if i >= 10:  # Show first 10
                break

def main():
    if len(sys.argv) < 2:
        print(__doc__)
        print("\nQuick start: python3 view_results.py --summary")
        return

    option = sys.argv[1]

    if option == '--summary':
        show_summary()
    elif option == '--priority':
        show_priority_targets()
    elif option == '--searches':
        show_all_searches()
    elif option == '--profiles':
        show_profile_targets()
    elif option == '--all':
        show_summary()
        show_priority_targets()
        show_search_urls(10)
        show_profile_targets()
    else:
        print("Unknown option. Use --help for usage.")

if __name__ == '__main__':
    main()
