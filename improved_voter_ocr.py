#!/usr/bin/env python3
"""
Automated PDF to JSON Extraction Pipeline
==========================================

This script recursively processes all PDFs in a directory tree:
1. Converts PDFs to images (page-wise)
2. Runs OCR on images
3. Extracts structured voter data
4. Generates JSON output with preserved folder structure

Usage:
    python improved_voter_ocr.py <input_root_folder> [options]

Example:
    python improved_voter_ocr.py LOHAGARA --output-root Final_Product --tesseract-path "C:\\Program Files\\Tesseract-OCR\\tesseract.exe"
"""

import os
import sys
import json
import logging
import argparse
import tempfile
import shutil
from pathlib import Path
from typing import List, Dict, Tuple, Optional
import re
from datetime import datetime

try:
    import cv2
    import numpy as np
    import pytesseract
    from pdf2image import convert_from_path
except ImportError as e:
    print(f"Error: Missing required package - {e}")
    print("\nPlease install required packages:")
    print("  pip install opencv-python numpy pytesseract pdf2image pillow")
    sys.exit(1)


class VoterOCRPipeline:
    """Complete pipeline for PDF to JSON voter data extraction"""
    
    def __init__(self, tesseract_path: Optional[str] = None, dpi: int = 300, 
                 lang: str = 'ben', output_root: str = 'Final_Product'):
        """
        Initialize the OCR pipeline
        
        Args:
            tesseract_path: Path to tesseract executable
            dpi: DPI for PDF to image conversion
            lang: Tesseract language (default: 'ben' for Bengali)
            output_root: Root directory for output files
        """
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
        self.dpi = dpi
        self.lang = lang
        self.output_root = output_root
        
        self.setup_logging()
        
    def setup_logging(self):
        """Configure logging for the pipeline"""
        log_format = '%(asctime)s - %(levelname)s - %(message)s'
        logging.basicConfig(
            level=logging.INFO,
            format=log_format,
            handlers=[
                logging.FileHandler('pipeline_execution.log', encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def find_all_pdfs(self, root_dir: str) -> List[Tuple[str, str]]:
        """
        Recursively find all PDF files in directory tree
        
        Args:
            root_dir: Root directory to search
            
        Returns:
            List of tuples (pdf_path, relative_path)
        """
        pdf_files = []
        root_path = Path(root_dir)
        
        if not root_path.exists():
            self.logger.error(f"Directory not found: {root_dir}")
            return pdf_files
        
        for pdf_file in root_path.rglob('*.pdf'):
            relative_path = pdf_file.relative_to(root_path)
            pdf_files.append((str(pdf_file), str(relative_path)))
        
        self.logger.info(f"Found {len(pdf_files)} PDF files in {root_dir}")
        return pdf_files
    
    def get_output_path(self, input_root: str, relative_path: str) -> str:
        """
        Generate output JSON path preserving folder structure
        
        Args:
            input_root: Original input root directory name
            relative_path: Relative path from input root
            
        Returns:
            Full output path for JSON file
        """
        output_path = Path(self.output_root) / input_root / relative_path
        output_path = output_path.with_suffix('.json')
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        return str(output_path)
    
    def pdf_to_images(self, pdf_path: str) -> List[np.ndarray]:
        """
        Convert PDF to list of images (one per page)
        
        Args:
            pdf_path: Path to PDF file
            
        Returns:
            List of numpy arrays (images)
        """
        try:
            self.logger.info(f"Converting PDF to images: {pdf_path}")
            
            pil_images = convert_from_path(
                pdf_path,
                dpi=self.dpi,
                fmt='png'
            )
            
            cv_images = []
            for pil_img in pil_images:
                img_array = np.array(pil_img)
                if len(img_array.shape) == 3 and img_array.shape[2] == 3:
                    img_array = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
                cv_images.append(img_array)
            
            self.logger.info(f"Converted {len(cv_images)} pages from PDF")
            return cv_images
            
        except Exception as e:
            self.logger.error(f"Error converting PDF {pdf_path}: {e}")
            return []
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image for better OCR results
        
        Args:
            image: Input image
            
        Returns:
            Preprocessed image
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        denoised = cv2.fastNlMeansDenoising(gray, None, h=10, templateWindowSize=7, searchWindowSize=21)
        
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(denoised)
        
        kernel = np.ones((1, 1), np.uint8)
        morph = cv2.morphologyEx(enhanced, cv2.MORPH_CLOSE, kernel)
        
        return morph
    
    def detect_grid_boxes(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Detect voter card boxes in grid layout
        
        Args:
            image: Input image
            
        Returns:
            List of bounding boxes (x, y, w, h)
        """
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        _, binary = cv2.threshold(gray, 180, 255, cv2.THRESH_BINARY_INV)
        
        kernel = np.ones((5, 5), np.uint8)
        dilated = cv2.dilate(binary, kernel, iterations=2)
        
        contours, _ = cv2.findContours(dilated, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        img_height, img_width = image.shape[:2]
        min_width = img_width * 0.20
        max_width = img_width * 0.40
        min_height = img_height * 0.10
        max_height = img_height * 0.25
        
        boxes = []
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            
            if (min_width < w < max_width) and (min_height < h < max_height):
                boxes.append((x, y, w, h))
        
        boxes.sort(key=lambda b: (b[1] // 100, b[0]))
        
        return boxes
    
    def extract_text_from_box(self, image: np.ndarray, box: Tuple[int, int, int, int]) -> str:
        """
        Extract text from a specific box region using OCR
        
        Args:
            image: Full image
            box: Bounding box (x, y, w, h)
            
        Returns:
            Extracted text
        """
        x, y, w, h = box
        
        padding = 5
        x = max(0, x - padding)
        y = max(0, y - padding)
        w = min(image.shape[1] - x, w + 2 * padding)
        h = min(image.shape[0] - y, h + 2 * padding)
        
        roi = image[y:y+h, x:x+w]
        
        preprocessed = self.preprocess_image(roi)
        
        try:
            text = pytesseract.image_to_string(
                preprocessed,
                config=r'--oem 3 --psm 6 -l ben',
                lang='ben'
            )
            return text.strip()
        except Exception as e:
            self.logger.warning(f"OCR error on box: {e}")
            return ""
    
    def parse_voter_data(self, text: str, box_index: int) -> Dict:
        """
        Parse voter data from OCR text
        
        Args:
            text: Raw OCR text
            box_index: Index of the box being processed
            
        Returns:
            Dictionary with structured voter data
        """
        voter_data = {
            'serial': '',
            'name': '',
            'voter_id': '',
            'father': '',
            'mother': '',
            'occupation': '',
            'date_of_birth': '',
            'address': ''
        }
        
        if not text or len(text.strip()) < 10:
            return voter_data
        
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        serial_pattern = r'[০-৯]{4}'
        for i, line in enumerate(lines[:5]):
            match = re.search(serial_pattern, line)
            if match:
                voter_data['serial'] = match.group()
                self.logger.debug(f"Box {box_index}: Found serial {match.group()}")
                break
        
        voter_id_pattern = r'[০-৯]{10,14}'
        for line in lines:
            if 'ভোটার নং:' in line or 'ভোটার নং :' in line or 'ভোটার নং' in line:
                match = re.search(voter_id_pattern, line)
                if match:
                    voter_data['voter_id'] = match.group()
                    break
        
        if not voter_data['voter_id']:
            for line in lines:
                match = re.search(voter_id_pattern, line)
                if match:
                    voter_data['voter_id'] = match.group()
                    break
        
        for i, line in enumerate(lines):
            if 'নাম:' in line:
                parts = line.split('নাম:')
                if len(parts) > 1 and parts[1].strip():
                    voter_data['name'] = parts[1].strip()
                elif i + 1 < len(lines):
                    voter_data['name'] = lines[i + 1].strip()
                break
        
        for line in lines:
            if 'পিতা:' in line:
                parts = line.split('পিতা:', 1)
                if len(parts) > 1:
                    voter_data['father'] = parts[1].strip()
                break
        
        for line in lines:
            if 'মাতা:' in line:
                parts = line.split('মাতা:', 1)
                if len(parts) > 1:
                    voter_data['mother'] = parts[1].strip()
                break
        
        for line in lines:
            if 'পেশা:' in line:
                parts = line.split('পেশা:')
                if len(parts) > 1:
                    voter_data['occupation'] = parts[1].strip()
                break
        
        dob_pattern = r'[০-৯]{2}/[০-৯]{2}/[০-৯]{4}'
        for line in lines:
            if 'জন্ম' in line or 'তারিখ' in line:
                match = re.search(dob_pattern, line)
                if match:
                    voter_data['date_of_birth'] = match.group()
                    break
        
        address_lines = []
        found_address = False
        for i, line in enumerate(lines):
            if 'ঠিকানা:' in line:
                found_address = True
                parts = line.split('ঠিকানা:')
                if len(parts) > 1 and parts[1].strip():
                    address_lines.append(parts[1].strip())
                
                for j in range(i + 1, min(i + 3, len(lines))):
                    next_line = lines[j]
                    if not any(kw in next_line for kw in ['নাম:', 'পিতা:', 'মাতা:', 'পেশা:', 'জন্ম', 'ভোটার']):
                        address_lines.append(next_line)
                    else:
                        break
                break
        
        if address_lines:
            voter_data['address'] = ', '.join(address_lines)
        
        return voter_data
    
    def process_image(self, image: np.ndarray) -> List[Dict]:
        """
        Process a single image and extract all voter records
        
        Args:
            image: Input image
            
        Returns:
            List of voter data dictionaries
        """
        boxes = self.detect_grid_boxes(image)
        
        if not boxes:
            self.logger.warning("No voter card boxes detected in image")
            return []
        
        self.logger.info(f"Detected {len(boxes)} voter card boxes in grid layout")
        
        voters = []
        for i, box in enumerate(boxes, 1):
            text = self.extract_text_from_box(image, box)
            voter_data = self.parse_voter_data(text, i)
            
            if voter_data['serial']:
                voters.append(voter_data)
        
        return voters
    
    def process_pdf(self, pdf_path: str, output_path: str) -> bool:
        """
        Process a single PDF file: convert to images, run OCR, save JSON
        
        Args:
            pdf_path: Path to input PDF
            output_path: Path to output JSON
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.logger.info(f"Processing PDF: {pdf_path}")
            
            images = self.pdf_to_images(pdf_path)
            if not images:
                self.logger.error(f"Failed to convert PDF to images: {pdf_path}")
                return False
            
            all_voters = []
            for page_num, image in enumerate(images, 1):
                self.logger.info(f"Processing page {page_num}/{len(images)}")
                voters = self.process_image(image)
                all_voters.extend(voters)
                self.logger.info(f"Extracted {len(voters)} voters from page {page_num}")
            
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(all_voters, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"Successfully saved {len(all_voters)} voters to {output_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error processing PDF {pdf_path}: {e}", exc_info=True)
            return False
    
    def run_pipeline(self, input_root: str) -> Dict[str, int]:
        """
        Run the complete pipeline on all PDFs in input directory
        
        Args:
            input_root: Root directory containing PDFs
            
        Returns:
            Statistics dictionary
        """
        start_time = datetime.now()
        self.logger.info(f"Starting pipeline execution on: {input_root}")
        
        pdf_files = self.find_all_pdfs(input_root)
        
        if not pdf_files:
            self.logger.warning("No PDF files found!")
            return {'total': 0, 'success': 0, 'failed': 0}
        
        stats = {
            'total': len(pdf_files),
            'success': 0,
            'failed': 0,
            'failed_files': []
        }
        
        input_root_name = Path(input_root).name
        
        for i, (pdf_path, relative_path) in enumerate(pdf_files, 1):
            self.logger.info(f"\n{'='*80}")
            self.logger.info(f"Processing file {i}/{stats['total']}: {relative_path}")
            self.logger.info(f"{'='*80}")
            
            output_path = self.get_output_path(input_root_name, relative_path)
            
            success = self.process_pdf(pdf_path, output_path)
            
            if success:
                stats['success'] += 1
            else:
                stats['failed'] += 1
                stats['failed_files'].append(relative_path)
        
        end_time = datetime.now()
        duration = end_time - start_time
        
        self.logger.info(f"\n{'='*80}")
        self.logger.info("PIPELINE EXECUTION COMPLETE")
        self.logger.info(f"{'='*80}")
        self.logger.info(f"Total PDFs: {stats['total']}")
        self.logger.info(f"Successful: {stats['success']}")
        self.logger.info(f"Failed: {stats['failed']}")
        self.logger.info(f"Duration: {duration}")
        
        if stats['failed_files']:
            self.logger.warning(f"\nFailed files:")
            for failed_file in stats['failed_files']:
                self.logger.warning(f"  - {failed_file}")
        
        return stats


def main():
    """Main entry point for the pipeline"""
    parser = argparse.ArgumentParser(
        description='Automated PDF to JSON Voter Data Extraction Pipeline',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python improved_voter_ocr.py LOHAGARA
  python improved_voter_ocr.py LOHAGARA --output-root Final_Product
  python improved_voter_ocr.py LOHAGARA --tesseract-path "C:\\Program Files\\Tesseract-OCR\\tesseract.exe"
  python improved_voter_ocr.py LOHAGARA --dpi 300 --lang ben
        """
    )
    
    parser.add_argument(
        'input_root',
        help='Root directory containing PDF files (e.g., LOHAGARA)'
    )
    
    parser.add_argument(
        '--output-root',
        default='Final_Product',
        help='Root directory for output JSON files (default: Final_Product)'
    )
    
    parser.add_argument(
        '--tesseract-path',
        help='Path to Tesseract executable (e.g., "C:\\Program Files\\Tesseract-OCR\\tesseract.exe")'
    )
    
    parser.add_argument(
        '--dpi',
        type=int,
        default=300,
        help='DPI for PDF to image conversion (default: 300)'
    )
    
    parser.add_argument(
        '--lang',
        default='ben',
        help='Tesseract language code (default: ben for Bengali)'
    )
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input_root):
        print(f"Error: Input directory not found: {args.input_root}")
        sys.exit(1)
    
    pipeline = VoterOCRPipeline(
        tesseract_path=args.tesseract_path,
        dpi=args.dpi,
        lang=args.lang,
        output_root=args.output_root
    )
    
    stats = pipeline.run_pipeline(args.input_root)
    
    if stats['failed'] > 0:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == '__main__':
    main()
