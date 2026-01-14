#!/usr/bin/env python3
"""
Hybrid PDF to JSON Extraction Pipeline
=======================================

Combines PDF text extraction (for reliable serial numbers) with OCR (for clean Bengali text).

This approach:
1. Extracts serials from PDF text (reliable, fast)
2. Uses OCR for Bengali text fields (clean, accurate)
3. Merges results by matching serial numbers

Usage:
    python hybrid_voter_ocr.py <input_root_folder> [options]
"""

import os
import sys
import json
import logging
import argparse
import re
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from datetime import datetime

try:
    import cv2
    import numpy as np
    import pytesseract
    from pdf2image import convert_from_path
    import PyPDF2
except ImportError as e:
    print(f"Error: Missing required package - {e}")
    print("\nPlease install required packages:")
    print("  pip install opencv-python numpy pytesseract pdf2image pillow PyPDF2")
    sys.exit(1)


def bangla_to_english_digits(bangla_num: str) -> str:
    """Convert Bengali numerals to English numerals"""
    mapping = {
        '০': '0', '১': '1', '২': '2', '৩': '3', '৪': '4',
        '৫': '5', '৬': '6', '৭': '7', '৮': '8', '৯': '9'
    }
    return ''.join(mapping.get(c, c) for c in bangla_num)


def english_to_bangla_digits(english_num: str) -> str:
    """Convert English numerals to Bengali numerals"""
    mapping = {
        '0': '০', '1': '১', '2': '২', '3': '৩', '4': '৪',
        '5': '৫', '6': '৬', '7': '৭', '8': '৮', '9': '৯'
    }
    return ''.join(mapping.get(c, c) for c in str(english_num))


class HybridVoterOCRPipeline:
    """Hybrid pipeline combining PDF text extraction with OCR"""
    
    def __init__(self, tesseract_path: Optional[str] = None, dpi: int = 300, 
                 lang: str = 'ben', output_root: str = 'Final_Product'):
        if tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
        
        self.dpi = dpi
        self.lang = lang
        self.output_root = output_root
        self.setup_logging()
        
    def setup_logging(self):
        """Configure logging"""
        log_format = '%(asctime)s - %(levelname)s - %(message)s'
        logging.basicConfig(
            level=logging.INFO,
            format=log_format,
            handlers=[
                logging.FileHandler('hybrid_pipeline_execution.log', encoding='utf-8'),
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def extract_serials_from_pdf(self, pdf_path: str) -> List[str]:
        """
        Extract serial numbers from PDF text (fast and reliable)
        Handles variable-length serials: 2-6 digits (e.g., '01.', '001.', '0001.')
        Preserves original format without normalization
        
        Returns:
            List of serial numbers as-is (e.g., ['01', '02', ...] or ['001', '002', ...])
        """
        try:
            self.logger.info(f"Extracting serials from PDF text: {pdf_path}")
            
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                full_text = ""
                for page in pdf_reader.pages:
                    full_text += page.extract_text() + "\n"
            
            # Updated pattern to handle 2-6 digit serials
            # Matches: 01., 001., 0001., 00001., 000001.
            record_pattern = r'(\d{2,6})\.\s*(.+?)(?=\d{2,6}\.\|\Z)'
            records = re.findall(record_pattern, full_text, re.DOTALL)
            
            serials = []
            for serial, record_text in records:
                # Skip migrated records
                if 'মাইগ্রেট' not in record_text and 'মাইেåট' not in record_text:
                    # Keep original format without normalization
                    serials.append(serial)
            
            self.logger.info(f"Extracted {len(serials)} serials from PDF text")
            if serials:
                self.logger.debug(f"Serial range: {serials[0]} to {serials[-1]}")
            
            return serials
            
        except Exception as e:
            self.logger.error(f"Error extracting serials from PDF: {e}")
            return []
    
    def pdf_to_images(self, pdf_path: str) -> List[np.ndarray]:
        """Convert PDF to images"""
        try:
            self.logger.info(f"Converting PDF to images: {pdf_path}")
            
            pil_images = convert_from_path(pdf_path, dpi=self.dpi, fmt='png')
            
            cv_images = []
            for pil_img in pil_images:
                img_array = np.array(pil_img)
                if len(img_array.shape) == 3 and img_array.shape[2] == 3:
                    img_array = cv2.cvtColor(img_array, cv2.COLOR_RGB2BGR)
                cv_images.append(img_array)
            
            self.logger.info(f"Converted {len(cv_images)} pages from PDF")
            return cv_images
            
        except Exception as e:
            self.logger.error(f"Error converting PDF: {e}")
            return []
    
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """Preprocess image for OCR"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        denoised = cv2.fastNlMeansDenoising(gray, None, h=10, templateWindowSize=7, searchWindowSize=21)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(denoised)
        kernel = np.ones((1, 1), np.uint8)
        morph = cv2.morphologyEx(enhanced, cv2.MORPH_CLOSE, kernel)
        return morph
    
    def detect_grid_boxes(self, image: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """Detect voter card boxes"""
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
        """Extract text from box using OCR"""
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
            self.logger.warning(f"OCR error: {e}")
            return ""
    
    def parse_voter_data(self, text: str, box_index: int, expected_serial: Optional[str] = None, fallback_serial: Optional[str] = None) -> Dict:
        """
        Parse voter data with optional serial injection
        
        Args:
            text: OCR text
            box_index: Box number
            expected_serial: Serial from PDF text (English digits, original format preserved)
            fallback_serial: Sequential fallback serial if PDF extraction failed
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
            # If we have expected serial, use it even if OCR failed
            if expected_serial:
                voter_data['serial'] = english_to_bangla_digits(expected_serial)
            return voter_data
        
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        # Try to extract serial from OCR (2-6 digits, preserve original length)
        serial_pattern_bengali = r'[০-৯]{2,6}'
        serial_pattern_english = r'\d{2,6}'
        
        ocr_serial = None
        for i, line in enumerate(lines[:5]):
            # Try Bengali digits first (keep as-is)
            match = re.search(serial_pattern_bengali, line)
            if match:
                ocr_serial = match.group()  # Keep original Bengali format
                break
            # Fallback to English digits (convert but don't pad)
            match = re.search(serial_pattern_english, line)
            if match:
                ocr_serial = english_to_bangla_digits(match.group())  # Convert without padding
                break
        
        # Priority: expected_serial > fallback_serial > ocr_serial
        if expected_serial:
            voter_data['serial'] = english_to_bangla_digits(expected_serial)  # Convert without padding
            # Log if OCR serial doesn't match
            if ocr_serial:
                expected_bengali = english_to_bangla_digits(expected_serial)
                if ocr_serial != expected_bengali:
                    self.logger.debug(f"Box {box_index}: OCR serial '{ocr_serial}' corrected to '{voter_data['serial']}'")
        elif fallback_serial:
            voter_data['serial'] = english_to_bangla_digits(fallback_serial)
            if ocr_serial:
                self.logger.debug(f"Box {box_index}: Using fallback serial '{voter_data['serial']}' (OCR: '{ocr_serial}')")
            else:
                self.logger.debug(f"Box {box_index}: Using fallback serial '{voter_data['serial']}'")
        elif ocr_serial:
            voter_data['serial'] = ocr_serial
        
        # Extract other fields (same as before)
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
                    occupation_text = parts[1].strip()
                    # Remove "জন্ম তারিখ:" and everything after it
                    if 'জন্ম তারিখ' in occupation_text or 'জন্মতারিখ' in occupation_text:
                        # Split by comma first, then check for date text
                        parts = occupation_text.split(',')
                        occupation_text = parts[0].strip()
                    voter_data['occupation'] = occupation_text
                break
        
        # Extract date of birth - check both occupation line and dedicated line
        dob_pattern = r'[০-৯]{2}/[০-৯]{2}/[০-৯]{4}'
        for line in lines:
            if 'জন্ম তারিখ' in line or 'জন্মতারিখ' in line or 'পেশা:' in line:
                match = re.search(dob_pattern, line)
                if match:
                    voter_data['date_of_birth'] = match.group()
                    break
        
        # Extract address - IMPROVED: Handle multi-line addresses (up to 3 continuation lines)
        for i, line in enumerate(lines):
            if 'ঠিকানা:' in line:
                address_parts = [line.split('ঠিকানা:')[-1].strip()]
                
                # Check up to 3 following lines for address continuation
                field_keywords = ['নাম:', 'পিতা:', 'মাতা:', 'পেশা:', 'জন্ম', 'ভোটার', 'ভোটিং', 'ঠিকানা:']
                for j in range(1, 4):  # Check next 3 lines
                    if i + j < len(lines):
                        next_line = lines[i + j].strip()
                        # Stop if we hit another field or empty line
                        if next_line and not any(keyword in next_line for keyword in field_keywords):
                            address_parts.append(next_line)
                        else:
                            break
                
                # Join all address parts, removing extra spaces
                voter_data['address'] = ' '.join(address_parts).strip()
                # Clean up multiple spaces
                voter_data['address'] = re.sub(r'\s+', ' ', voter_data['address'])
                break
        
        return voter_data
    
    def process_pdf(self, pdf_path: str, output_path: str) -> bool:
        """Process PDF with hybrid approach"""
        try:
            self.logger.info(f"Processing PDF (hybrid mode): {pdf_path}")
            
            # Phase 1: Extract serials from PDF text
            pdf_serials = self.extract_serials_from_pdf(pdf_path)
            
            # Phase 2: Convert to images and run OCR
            images = self.pdf_to_images(pdf_path)
            if not images:
                self.logger.error(f"Failed to convert PDF to images")
                return False
            
            all_voters = []
            serial_index = 0  # Track which serial we're on
            
            # Calculate expected boxes per page for fallback serial generation
            total_boxes_detected = 0
            for image in images:
                boxes = self.detect_grid_boxes(image)
                total_boxes_detected += len(boxes)
            
            # If PDF serials not available, generate sequential serials (preserve format)
            if not pdf_serials:
                self.logger.warning("No serials extracted from PDF text. Using sequential fallback.")
                # Determine digit length based on total count
                digit_length = len(str(total_boxes_detected))
                pdf_serials = [str(i+1).zfill(digit_length) for i in range(total_boxes_detected)]
            
            # Reset for actual processing
            serial_index = 0
            
            for page_num, image in enumerate(images, 1):
                self.logger.info(f"Processing page {page_num}/{len(images)}")
                boxes = self.detect_grid_boxes(image)
                
                if not boxes:
                    self.logger.warning(f"No boxes detected on page {page_num}")
                    continue
                
                self.logger.info(f"Detected {len(boxes)} voter card boxes")
                
                for i, box in enumerate(boxes, 1):
                    text = self.extract_text_from_box(image, box)
                    
                    # Get expected serial if available
                    expected_serial = None
                    fallback_serial = None
                    
                    if serial_index < len(pdf_serials):
                        expected_serial = pdf_serials[serial_index]
                    else:
                        # Generate sequential fallback if we run out of PDF serials
                        # Match the digit length of existing serials
                        if pdf_serials:
                            digit_length = len(pdf_serials[0])
                        else:
                            digit_length = len(str(serial_index + 1))
                        fallback_serial = str(serial_index + 1).zfill(digit_length)
                        self.logger.debug(f"Using fallback serial {fallback_serial} (index {serial_index})")
                    
                    voter_data = self.parse_voter_data(text, i, expected_serial, fallback_serial)
                    
                    if voter_data['serial']:
                        all_voters.append(voter_data)
                        serial_index += 1
                
                self.logger.info(f"Extracted {len(boxes)} voters from page {page_num}")
            
            # Save results
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(all_voters, f, ensure_ascii=False, indent=2)
            
            self.logger.info(f"Successfully saved {len(all_voters)} voters to {output_path}")
            
            # Calculate match statistics
            if pdf_serials:
                match_rate = 100 * len(all_voters) / max(len(pdf_serials), 1)
                self.logger.info(f"Serial coverage: {len(all_voters)}/{len(pdf_serials)} ({match_rate:.1f}%)")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error processing PDF: {e}", exc_info=True)
            return False
    
    def find_all_pdfs(self, root_dir: str) -> List[Tuple[str, str]]:
        """Find all PDFs recursively"""
        pdf_files = []
        root_path = Path(root_dir)
        
        if not root_path.exists():
            self.logger.error(f"Directory not found: {root_dir}")
            return pdf_files
        
        for pdf_file in root_path.rglob('*.pdf'):
            relative_path = pdf_file.relative_to(root_path)
            pdf_files.append((str(pdf_file), str(relative_path)))
        
        self.logger.info(f"Found {len(pdf_files)} PDF files")
        return pdf_files
    
    def get_output_path(self, input_root: str, relative_path: str) -> str:
        """Generate output path"""
        output_path = Path(self.output_root) / input_root / relative_path
        output_path = output_path.with_suffix('.json')
        output_path.parent.mkdir(parents=True, exist_ok=True)
        return str(output_path)
    
    def run_pipeline(self, input_root: str) -> Dict[str, int]:
        """Run hybrid pipeline"""
        start_time = datetime.now()
        self.logger.info(f"Starting hybrid pipeline on: {input_root}")
        
        pdf_files = self.find_all_pdfs(input_root)
        
        if not pdf_files:
            self.logger.warning("No PDF files found!")
            return {'total': 0, 'success': 0, 'failed': 0}
        
        stats = {'total': len(pdf_files), 'success': 0, 'failed': 0, 'failed_files': []}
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
        
        duration = datetime.now() - start_time
        
        self.logger.info(f"\n{'='*80}")
        self.logger.info("HYBRID PIPELINE EXECUTION COMPLETE")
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
    parser = argparse.ArgumentParser(
        description='Hybrid PDF to JSON Pipeline (PDF text + OCR)',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument('input_root', help='Root directory containing PDFs')
    parser.add_argument('--output-root', default='Final_Product', help='Output directory')
    parser.add_argument('--tesseract-path', default=r'C:\Program Files\Tesseract-OCR\tesseract.exe',
                       help='Path to Tesseract executable')
    parser.add_argument('--dpi', type=int, default=300, help='DPI for PDF conversion')
    parser.add_argument('--lang', default='ben', help='OCR language')
    
    args = parser.parse_args()
    
    if not os.path.exists(args.input_root):
        print(f"Error: Input directory not found: {args.input_root}")
        sys.exit(1)
    
    pipeline = HybridVoterOCRPipeline(
        tesseract_path=args.tesseract_path,
        dpi=args.dpi,
        lang=args.lang,
        output_root=args.output_root
    )
    
    stats = pipeline.run_pipeline(args.input_root)
    
    sys.exit(0 if stats['failed'] == 0 else 1)


if __name__ == '__main__':
    main()
