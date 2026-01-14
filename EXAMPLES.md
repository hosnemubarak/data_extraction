# Usage Examples

This document provides practical examples for different use cases.

## Example 1: Basic Usage

Process all PDFs in LOHAGARA folder:

```bash
python improved_voter_ocr.py LOHAGARA
```

**What happens:**
- Finds all PDFs in `LOHAGARA/` and subfolders
- Converts each to images
- Runs OCR
- Saves JSON to `Final_Product/LOHAGARA/...`

## Example 2: Custom Output Directory

Save results to a different location:

```bash
python improved_voter_ocr.py LOHAGARA --output-root MyResults
```

**Output structure:**
```
MyResults/
└── LOHAGARA/
    └── KALAUZAN/
        └── 152568/
            └── voters.json
```

## Example 3: Windows with Tesseract Path

If Tesseract is not in PATH:

```bash
python improved_voter_ocr.py LOHAGARA --tesseract-path "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

## Example 4: High Quality OCR

Use higher DPI for better quality (slower):

```bash
python improved_voter_ocr.py LOHAGARA --dpi 400
```

**Trade-offs:**
- DPI 200: Fast, lower quality
- DPI 300: Balanced (default)
- DPI 400: Slower, better quality

## Example 5: Process Specific Subfolder

Process only a specific subfolder:

```bash
python improved_voter_ocr.py LOHAGARA/KALAUZAN/152568
```

**Output:**
```
Final_Product/
└── 152568/
    └── voters.json
```

## Example 6: Test Single PDF First

Before processing all files, test with one PDF:

```bash
python test_single_pdf.py LOHAGARA/KALAUZAN/152568/sample.pdf
```

**Output:**
- `test_output.json` - Extracted data
- Console shows sample record
- Useful for debugging

## Example 7: Validate Setup

Check if all prerequisites are installed:

```bash
python validate_setup.py
```

**Output:**
```
✓ PASS Python Version
✓ PASS Python Packages
✓ PASS Tesseract OCR
✓ PASS Bengali Language
✓ PASS Poppler Utils
✓ PASS Disk Space
```

## Example 8: Full Production Run

Complete workflow with all options:

```bash
# Step 1: Validate setup
python validate_setup.py

# Step 2: Test with single PDF
python test_single_pdf.py LOHAGARA/KALAUZAN/152568/sample.pdf --tesseract-path "C:\Program Files\Tesseract-OCR\tesseract.exe"

# Step 3: Run full pipeline
python improved_voter_ocr.py LOHAGARA --output-root Final_Product --tesseract-path "C:\Program Files\Tesseract-OCR\tesseract.exe" --dpi 300
```

## Example 9: Batch Processing Multiple Folders

Process multiple root folders:

```bash
# Process first folder
python improved_voter_ocr.py LOHAGARA --output-root Results

# Process second folder
python improved_voter_ocr.py CHITTAGONG --output-root Results

# Process third folder
python improved_voter_ocr.py DHAKA --output-root Results
```

**Output structure:**
```
Results/
├── LOHAGARA/
│   └── ...
├── CHITTAGONG/
│   └── ...
└── DHAKA/
    └── ...
```

## Example 10: Monitor Progress

Run with output redirection to save logs:

```bash
python improved_voter_ocr.py LOHAGARA 2>&1 | tee execution.log
```

This shows output in console AND saves to `execution.log`.

## Example 11: Resume After Failure

If processing fails partway through:

1. Check `pipeline_execution.log` for failed files
2. Move processed PDFs to a backup folder
3. Re-run the pipeline on remaining files

Or manually process failed files:

```bash
python test_single_pdf.py path/to/failed.pdf --output path/to/output.json
```

## Common Scenarios

### Scenario A: First Time Setup

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Validate setup
python validate_setup.py

# 3. Test with one file
python test_single_pdf.py sample.pdf

# 4. Run on full dataset
python improved_voter_ocr.py LOHAGARA --tesseract-path "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

### Scenario B: Regular Production Use

```bash
# Daily batch processing
python improved_voter_ocr.py NEW_DATA_FOLDER --output-root Production_Output
```

### Scenario C: Quality Check

```bash
# Process with high quality
python improved_voter_ocr.py LOHAGARA --dpi 400

# Compare with normal quality
python improved_voter_ocr.py LOHAGARA --dpi 300 --output-root Comparison
```

## Tips

1. **Start small**: Test with a single PDF before processing thousands
2. **Monitor logs**: Check `pipeline_execution.log` for errors
3. **Disk space**: Ensure adequate space (5+ GB recommended)
4. **Performance**: Lower DPI if processing is too slow
5. **Quality**: Increase DPI if OCR accuracy is poor

## Troubleshooting Examples

### Issue: Tesseract not found

```bash
# Solution: Specify path explicitly
python improved_voter_ocr.py LOHAGARA --tesseract-path "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

### Issue: Out of memory

```bash
# Solution: Process smaller batches
python improved_voter_ocr.py LOHAGARA/KALAUZAN/152568
python improved_voter_ocr.py LOHAGARA/KALAUZAN/152569
# etc.
```

### Issue: Poor OCR quality

```bash
# Solution: Increase DPI
python improved_voter_ocr.py LOHAGARA --dpi 400
```

## Next Steps

After successful extraction:
1. Review JSON output files
2. Check `pipeline_execution.log` for any warnings
3. Validate data completeness
4. Use extracted data in your application
