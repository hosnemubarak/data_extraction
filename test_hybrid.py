#!/usr/bin/env python3
"""
Test Hybrid Pipeline on Single PDF
===================================

Tests the hybrid approach (PDF text + OCR) on a single PDF file.

Usage:
    python test_hybrid.py <pdf_file> [--tesseract-path PATH]
"""

import sys
import argparse
from pathlib import Path
import json

try:
    from hybrid_voter_ocr import HybridVoterOCRPipeline
except ImportError:
    print("Error: Could not import hybrid_voter_ocr.py")
    print("Make sure you're running this from the Final_Product directory")
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description='Test hybrid pipeline on a single PDF file'
    )
    
    parser.add_argument(
        'pdf_file',
        help='Path to PDF file to test'
    )
    
    parser.add_argument(
        '--tesseract-path',
        default=r'C:\Program Files\Tesseract-OCR\tesseract.exe',
        help='Path to Tesseract executable'
    )
    
    parser.add_argument(
        '--dpi',
        type=int,
        default=300,
        help='DPI for conversion (default: 300)'
    )
    
    parser.add_argument(
        '--output',
        help='Output JSON file path (default: test_hybrid_output.json)'
    )
    
    args = parser.parse_args()
    
    if not Path(args.pdf_file).exists():
        print(f"Error: PDF file not found: {args.pdf_file}")
        sys.exit(1)
    
    output_file = args.output or 'test_hybrid_output.json'
    
    print("="*60)
    print("Hybrid Pipeline Test (PDF Text + OCR)")
    print("="*60)
    print(f"Input PDF: {args.pdf_file}")
    print(f"Output JSON: {output_file}")
    print(f"DPI: {args.dpi}")
    print("="*60)
    
    pipeline = HybridVoterOCRPipeline(
        tesseract_path=args.tesseract_path,
        dpi=args.dpi,
        lang='ben',
        output_root='.'
    )
    
    success = pipeline.process_pdf(args.pdf_file, output_file)
    
    if success:
        print("\n" + "="*60)
        print("✓ SUCCESS")
        print("="*60)
        
        try:
            with open(output_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            print(f"\nExtracted {len(data)} voter records")
            
            if data:
                print("\nSample record (first voter):")
                print(json.dumps(data[0], ensure_ascii=False, indent=2))
                
                # Check completeness
                complete_serials = sum(1 for v in data if v.get('serial'))
                complete_voter_ids = sum(1 for v in data if v.get('voter_id'))
                complete_names = sum(1 for v in data if v.get('name'))
                
                print(f"\nField Completeness:")
                print(f"  Serials: {complete_serials}/{len(data)} ({100*complete_serials/len(data):.1f}%)")
                print(f"  Voter IDs: {complete_voter_ids}/{len(data)} ({100*complete_voter_ids/len(data):.1f}%)")
                print(f"  Names: {complete_names}/{len(data)} ({100*complete_names/len(data):.1f}%)")
        
        except Exception as e:
            print(f"Error reading output: {e}")
        
        return 0
    else:
        print("\n" + "="*60)
        print("✗ FAILED")
        print("="*60)
        print("Check the log file for details: hybrid_pipeline_execution.log")
        return 1


if __name__ == '__main__':
    sys.exit(main())
