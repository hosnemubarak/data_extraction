# Installation Guide

Complete installation instructions for the PDF to JSON extraction pipeline.

## System Requirements

- **Operating System**: Windows, Linux, or macOS
- **Python**: 3.7 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Disk Space**: 5GB+ for processing large datasets
- **Internet**: Required for initial package downloads

## Step-by-Step Installation

### 1. Install Python

**Windows:**
- Download from https://www.python.org/downloads/
- During installation, check "Add Python to PATH"
- Verify: `python --version`

**Linux:**
```bash
sudo apt-get update
sudo apt-get install python3 python3-pip
```

**macOS:**
```bash
brew install python3
```

### 2. Install Tesseract OCR

**Windows:**

1. Download installer from:
   https://github.com/UB-Mannheim/tesseract/wiki

2. Run installer (recommended path: `C:\Program Files\Tesseract-OCR\`)

3. During installation, ensure "Bengali" language is selected

4. Verify installation:
   ```cmd
   tesseract --version
   ```

5. If not in PATH, you'll need to specify path when running scripts

**Linux (Ubuntu/Debian):**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr tesseract-ocr-ben
```

**Linux (Fedora/RHEL):**
```bash
sudo dnf install tesseract tesseract-langpack-ben
```

**macOS:**
```bash
brew install tesseract tesseract-lang
```

### 3. Install Poppler (PDF utilities)

**Windows:**

1. Download from:
   https://github.com/oschwartz10612/poppler-windows/releases

2. Extract to a folder (e.g., `C:\Program Files\poppler\`)

3. Add `bin` folder to system PATH:
   - Right-click "This PC" → Properties
   - Advanced system settings → Environment Variables
   - Edit "Path" → Add `C:\Program Files\poppler\bin`

4. Verify:
   ```cmd
   pdftoppm -v
   ```

**Linux:**
```bash
sudo apt-get install poppler-utils
```

**macOS:**
```bash
brew install poppler
```

### 4. Install Python Packages

Navigate to the `Final_Product` folder:

```bash
cd Final_Product
```

Install required packages:

```bash
pip install -r requirements.txt
```

Or install individually:

```bash
pip install opencv-python numpy pytesseract pdf2image pillow
```

### 5. Verify Installation

Run the validation script:

```bash
python validate_setup.py
```

Expected output:
```
✓ PASS Python Version
✓ PASS Python Packages
✓ PASS Tesseract OCR
✓ PASS Bengali Language
✓ PASS Poppler Utils
✓ PASS Disk Space
```

## Troubleshooting Installation

### Issue: pip not found

**Solution:**
```bash
python -m pip install -r requirements.txt
```

### Issue: Permission denied (Linux/macOS)

**Solution:**
```bash
pip install --user -r requirements.txt
```

Or use virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

### Issue: Tesseract not in PATH (Windows)

**Solution:** Use `--tesseract-path` argument:
```bash
python improved_voter_ocr.py LOHAGARA --tesseract-path "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

### Issue: Bengali language data missing

**Manual installation:**

1. Download `ben.traineddata` from:
   https://github.com/tesseract-ocr/tessdata/raw/main/ben.traineddata

2. Find Tesseract's tessdata folder:
   ```bash
   tesseract --version
   # Look for "tessdata" path in output
   ```

3. Copy `ben.traineddata` to tessdata folder:
   - Windows: `C:\Program Files\Tesseract-OCR\tessdata\`
   - Linux: `/usr/share/tesseract-ocr/4.00/tessdata/`
   - macOS: `/usr/local/share/tessdata/`

### Issue: OpenCV import error

**Solution:**
```bash
pip uninstall opencv-python
pip install opencv-python-headless
```

### Issue: pdf2image error on Windows

**Solution:** Ensure Poppler is installed and in PATH (see Step 3)

## Verify Everything Works

Test with a single PDF:

```bash
python test_single_pdf.py path/to/sample.pdf
```

If successful, you'll see:
```
✓ SUCCESS
Extracted X voter records
```

## Optional: Virtual Environment

For isolated installation:

**Create virtual environment:**
```bash
python -m venv voter_env
```

**Activate:**
```bash
# Windows
voter_env\Scripts\activate

# Linux/macOS
source voter_env/bin/activate
```

**Install packages:**
```bash
pip install -r requirements.txt
```

**Deactivate when done:**
```bash
deactivate
```

## Next Steps

After successful installation:

1. Read `QUICK_START.md` for basic usage
2. Review `EXAMPLES.md` for common scenarios
3. Run `validate_setup.py` to confirm everything works
4. Test with a single PDF using `test_single_pdf.py`
5. Run the full pipeline on your data

## Getting Help

If installation fails:

1. Check `validate_setup.py` output for specific issues
2. Review error messages carefully
3. Ensure all prerequisites are installed
4. Try running in a virtual environment
5. Check system PATH includes Tesseract and Poppler

## Version Information

Tested with:
- Python 3.7+
- Tesseract 4.0+
- OpenCV 4.5+
- pdf2image 1.16+
