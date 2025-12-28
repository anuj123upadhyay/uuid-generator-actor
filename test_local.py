#!/usr/bin/env python3
"""
Local testing script for UUID Generator Actor.

This script allows you to test the Actor locally without deploying to Apify.
Run with: python test_local.py
"""

import asyncio
import json
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from main import generate_uuids


async def test_uuid_generation():
    """Test UUID generation with different configurations."""
    
    print("=" * 60)
    print("UUID Generator Actor - Local Testing")
    print("=" * 60)
    
    test_cases = [
        {
            'name': 'UUID v4 - Basic Random Generation',
            'params': {
                'version': 'v4',
                'quantity': 5,
                'include_hyphens': True,
                'include_uppercase': False,
            }
        },
        {
            'name': 'UUID v4 - Uppercase without Hyphens',
            'params': {
                'version': 'v4',
                'quantity': 5,
                'include_hyphens': False,
                'include_uppercase': True,
            }
        },
        {
            'name': 'UUID v1 - Timestamp-based with Metadata',
            'params': {
                'version': 'v1',
                'quantity': 3,
                'include_hyphens': True,
                'include_uppercase': False,
                'add_timestamp': True,
                'add_index': True,
            }
        },
        {
            'name': 'UUID v5 - Namespace-based (DNS)',
            'params': {
                'version': 'v5',
                'quantity': 3,
                'namespace': 'dns',
                'name': 'example.com',
                'include_hyphens': True,
                'include_uppercase': False,
            }
        },
        {
            'name': 'UUID v5 - Namespace-based (URL)',
            'params': {
                'version': 'v5',
                'quantity': 3,
                'namespace': 'url',
                'name': 'https://api.example.com',
                'include_hyphens': True,
                'include_uppercase': False,
            }
        },
    ]
    
    for test_case in test_cases:
        print(f"\n\n{'=' * 60}")
        print(f"Test: {test_case['name']}")
        print(f"{'=' * 60}")
        print(f"Parameters: {json.dumps(test_case['params'], indent=2)}")
        print(f"\nResults:")
        print("-" * 60)
        
        try:
            results = generate_uuids(**test_case['params'])
            
            for i, result in enumerate(results, 1):
                print(f"{i}. {json.dumps(result, indent=2)}")
            
            print(f"\n✓ Successfully generated {len(results)} UUIDs")
            
        except Exception as e:
            print(f"\n✗ Error: {e}")
    
    print(f"\n\n{'=' * 60}")
    print("Testing Complete!")
    print(f"{'=' * 60}\n")


async def test_bulk_generation():
    """Test bulk generation performance."""
    
    print("\n" + "=" * 60)
    print("Bulk Generation Performance Test")
    print("=" * 60)
    
    quantities = [100, 1000, 10000]
    
    for quantity in quantities:
        print(f"\nGenerating {quantity:,} UUIDs...")
        
        import time
        start_time = time.time()
        
        results = generate_uuids(
            version='v4',
            quantity=quantity,
            include_hyphens=True,
            include_uppercase=False,
        )
        
        elapsed_time = time.time() - start_time
        rate = quantity / elapsed_time
        
        print(f"  ✓ Generated {len(results):,} UUIDs in {elapsed_time:.3f} seconds")
        print(f"    Rate: {rate:,.0f} UUIDs/second")
        print(f"    Sample: {results[0]['uuid']}")


if __name__ == '__main__':
    print("\nStarting UUID Generator Actor tests...\n")
    
    # Run basic tests
    asyncio.run(test_uuid_generation())
    
    # Run performance tests
    asyncio.run(test_bulk_generation())
    
    print("\nAll tests completed! ✓\n")
