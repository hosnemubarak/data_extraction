#!/usr/bin/env python3
"""
Setup Validation Script
=======================

Validates that all prerequisites are installed and configured correctly
before running the main pipeline.

Usage:
    python validate_setup.py
"""

import sys
import os
import subprocess
from pathlib import Path


def check_python_version():
    """Check Python version"""
    print("Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 7:
        print(f"  ✓ Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print(f"  ✗ Python {version.major}.{version.minor}.{version.micro} (requires 3.7+)")
        return False


def check_package(package_name, import_name=None):
    """Check if a Python package is installed"""
    if import_name is None:
        import_name = package_name
    
    try:
        __import__(import_name)
        print(f"  ✓ {package_name}")
        return True
    except ImportError:
        print(f"  ✗ {package_name} (not installed)")
        return False


def check_python_packages():
    """Check all required Python packages"""
    print("\nChecking Python packages...")
    
    packages = [
        ('opencv-python', 'cv2'),
        ('numpy', 'numpy'),
        ('pytesseract', 'pytesseract'),
        ('pdf2image', 'pdf2image'),
        ('Pillow', 'PIL')
    ]
    
    all_installed = True
    for package, import_name in packages:
        if not check_package(package, import_name):
            all_installed = False
    
    if not all_installed:
        print("\n  Install missing packages with:")
        print("  pip install -r requirements.txt")
    
    return all_installed


def check_tesseract():
    """Check if Tesseract is installed and accessible"""
    print("\nChecking Tesseract OCR...")
    
    try:
        result = subprocess.run(
            ['tesseract', '--version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0:
            version_line = result.stdout.split('\n')[0]
            print(f"  ✓ {version_line}")
            return True
        else:
            print("  ✗ Tesseract found but error running it")
            return False
            
    except FileNotFoundError:
        print("  ✗ Tesseract not found in PATH")
        print("     Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki")
        print("     Linux: sudo apt-get install tesseract-ocr")
        print("     macOS: brew install tesseract")
        return False
    except Exception as e:
        print(f"  ✗ Error checking Tesseract: {e}")
        return False


def check_tesseract_bengali():
    """Check if Bengali language data is available"""
    print("\nChecking Bengali language data...")
    
    try:
        result = subprocess.run(
            ['tesseract', '--list-langs'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if 'ben' in result.stdout:
            print("  ✓ Bengali (ben) language data installed")
            return True
        else:
            print("  ✗ Bengali language data not found")
            print("     Download ben.traineddata from:")
            print("     https://github.com/tesseract-ocr/tessdata/raw/main/ben.traineddata")
            print("     Place in Tesseract's tessdata folder")
            return False
            
    except Exception as e:
        print(f"  ⚠ Could not check languages: {e}")
        return False


def check_poppler():
    """Check if Poppler is installed (for PDF to image conversion)"""
    print("\nChecking Poppler (PDF utilities)...")
    
    try:
        result = subprocess.run(
            ['pdftoppm', '-v'],
            capture_output=True,
            text=True,
            timeout=5
        )
        
        if result.returncode == 0 or 'pdftoppm' in result.stderr.lower():
            print("  ✓ Poppler installed")
            return True
        else:
            print("  ✗ Poppler not found")
            return False
            
    except FileNotFoundError:
        print("  ✗ Poppler not found in PATH")
        print("     Windows: Download from https://github.com/oschwartz10612/poppler-windows/releases")
        print("     Linux: sudo apt-get install poppler-utils")
        print("     macOS: brew install poppler")
        return False
    except Exception as e:
        print(f"  ⚠ Could not check Poppler: {e}")
        return False


def check_disk_space():
    """Check available disk space"""
    print("\nChecking disk space...")
    
    try:
        import shutil
        total, used, free = shutil.disk_usage(".")
        free_gb = free // (2**30)
        
        if free_gb >= 5:
            print(f"  ✓ {free_gb} GB available")
            return True
        else:
            print(f"  ⚠ Only {free_gb} GB available (recommend 5+ GB)")
            return True
            
    except Exception as e:
        print(f"  ⚠ Could not check disk space: {e}")
        return True


def main():
    """Run all validation checks"""
    print("="*60)
    print("PDF to JSON Pipeline - Setup Validation")
    print("="*60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Python Packages", check_python_packages),
        ("Tesseract OCR", check_tesseract),
        ("Bengali Language", check_tesseract_bengali),
        ("Poppler Utils", check_poppler),
        ("Disk Space", check_disk_space)
    ]
    
    results = {}
    for name, check_func in checks:
        results[name] = check_func()
    
    print("\n" + "="*60)
    print("VALIDATION SUMMARY")
    print("="*60)
    
    all_passed = True
    for name, passed in results.items():
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"{status:8} {name}")
        if not passed:
            all_passed = False
    
    print("="*60)
    
    if all_passed:
        print("\n✓ All checks passed! You're ready to run the pipeline.")
        print("\nNext step:")
        print("  python improved_voter_ocr.py <input_folder>")
        return 0
    else:
        print("\n✗ Some checks failed. Please install missing components.")
        print("\nSee README.md for detailed installation instructions.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
