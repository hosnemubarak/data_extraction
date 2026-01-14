# Automated PDF to JSON Voter Data Extraction Pipeline

A production-ready, fully automated pipeline that recursively processes PDF files containing Bengali voter data, converts them to images, performs OCR, and generates structured JSON output while preserving the original folder structure.

## Features

✅ **Fully Automated**: Just provide the root folder - the script does everything else  
✅ **Recursive Processing**: Automatically finds all PDFs in nested subfolders  
✅ **Structure Preservation**: Output mirrors input folder structure exactly  
✅ **Multi-page Support**: Handles PDFs with multiple pages  
✅ **Robust Error Handling**: Gracefully handles corrupted files and OCR errors  
✅ **Bengali OCR**: Optimized for Bengali text extraction using Tesseract  
✅ **Progress Logging**: Detailed logs for monitoring and debugging  
✅ **Grid Detection**: Automatically detects voter card boxes in images  
✅ **Structured Output**: Clean JSON with consistent field names  

## Prerequisites

### 1. Python Packages

Install required Python packages:

```bash
pip install opencv-python numpy pytesseract pdf2image pillow
```

### 2. Tesseract OCR

**Windows:**
1. Download Tesseract installer from: https://github.com/UB-Mannheim/tesseract/wiki
2. Install to default location: `C:\Program Files\Tesseract-OCR\`
3. Download Bengali language data (`ben.traineddata`) if not included
4. Place in: `C:\Program Files\Tesseract-OCR\tessdata\`

**Linux:**
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-ben
```

**macOS:**
```bash
brew install tesseract tesseract-lang
```

### 3. Poppler (for PDF to Image conversion)

**Windows:**
1. Download from: https://github.com/oschwartz10612/poppler-windows/releases
2. Extract and add `bin` folder to system PATH

**Linux:**
```bash
sudo apt-get install poppler-utils
```

**macOS:**
```bash
brew install poppler
```

## Installation

1. Clone or download the `Final_Product` folder
2. Install dependencies (see Prerequisites)
3. Verify Tesseract installation:

```bash
tesseract --version
```

## Usage

### Basic Usage

Process all PDFs in a folder:

```bash
python improved_voter_ocr.py LOHAGARA
```

### With Custom Output Directory

```bash
python improved_voter_ocr.py LOHAGARA --output-root MyOutput
```

### With Custom Tesseract Path (Windows)

```bash
python improved_voter_ocr.py LOHAGARA --tesseract-path "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

### With Custom DPI

```bash
python improved_voter_ocr.py LOHAGARA --dpi 400
```

### Full Example

```bash
python improved_voter_ocr.py LOHAGARA --output-root Final_Product --tesseract-path "C:\Program Files\Tesseract-OCR\tesseract.exe" --dpi 300 --lang ben
```

## Command Line Arguments

| Argument | Required | Default | Description |
|----------|----------|---------|-------------|
| `input_root` | Yes | - | Root directory containing PDF files |
| `--output-root` | No | `Final_Product` | Root directory for output JSON files |
| `--tesseract-path` | No | System PATH | Path to Tesseract executable |
| `--dpi` | No | `300` | DPI for PDF to image conversion |
| `--lang` | No | `ben` | Tesseract language code |

## Input/Output Structure

### Input Structure
```
LOHAGARA/
├── KALAUZAN/
│   └── 152568/
│       ├── voter_list_1.pdf
│       └── voter_list_2.pdf
└── ANOTHER_AREA/
    └── 152569/
        └── voters.pdf
```

### Output Structure
```
Final_Product/
└── LOHAGARA/
    ├── KALAUZAN/
    │   └── 152568/
    │       ├── voter_list_1.json
    │       └── voter_list_2.json
    └── ANOTHER_AREA/
        └── 152569/
            └── voters.json
```

## JSON Output Format

Each JSON file contains an array of voter records:

```json
[
  {
    "serial": "০০০১",
    "name": "আবদুল গফ্ফার",
    "voter_id": "১৫২৫৯১০৭১৪০৭",
    "father": "মোঃ আবদুল জব্বার",
    "mother": "শামসুন্নাহার",
    "occupation": "দিনমজুর",
    "date_of_birth": "২৫/০১/২০০২",
    "address": "৩৯৬, সাইরা পাড়া, সুখছড়ি, লোহাগাড়া, চট্টগ্রাম"
  },
  {
    "serial": "০০০২",
    "name": "...",
    ...
  }
]
```

## Logging

The pipeline generates detailed logs:

- **Console Output**: Real-time progress updates
- **Log File**: `pipeline_execution.log` - Complete execution log with timestamps

Log levels:
- `INFO`: Progress updates, file processing status
- `WARNING`: Non-critical issues (e.g., no boxes detected)
- `ERROR`: Critical errors (e.g., file not found, OCR failure)

## Error Handling

The pipeline handles various error scenarios:

- **Missing files**: Skips and logs error
- **Corrupted PDFs**: Logs error and continues with next file
- **OCR failures**: Returns empty fields, logs warning
- **No boxes detected**: Logs warning, creates empty JSON
- **Permission errors**: Logs error and continues

Failed files are listed in the final summary.

## Performance

Processing time depends on:
- Number of PDFs
- Pages per PDF
- Image DPI (higher = slower but better quality)
- System resources

**Typical performance:**
- ~0.5-1 second per voter card box
- ~10-20 seconds per page (18 boxes)
- ~5-10 minutes per 100-page PDF

## Troubleshooting

### Tesseract Not Found
```
Error: Tesseract not found
```
**Solution**: Install Tesseract or specify path with `--tesseract-path`

### Bengali Language Data Missing
```
Error: Failed loading language 'ben'
```
**Solution**: Download `ben.traineddata` and place in Tesseract's `tessdata` folder

### Poppler Not Found
```
Error: Unable to get page count. Is poppler installed?
```
**Solution**: Install Poppler (see Prerequisites)

### Poor OCR Quality
**Solutions:**
- Increase DPI: `--dpi 400`
- Ensure good quality input PDFs
- Check Bengali language data is installed

### Out of Memory
**Solutions:**
- Process smaller batches
- Reduce DPI: `--dpi 200`
- Close other applications

## Advanced Configuration

### Processing Specific Subfolder

```bash
python improved_voter_ocr.py LOHAGARA/KALAUZAN/152568
```

### Custom Language (if needed)

```bash
python improved_voter_ocr.py LOHAGARA --lang eng+ben
```

## Architecture

The pipeline consists of modular components:

1. **PDF Discovery**: Recursively finds all PDF files
2. **PDF to Image**: Converts each page to high-resolution image
3. **Image Preprocessing**: Enhances image quality for OCR
4. **Grid Detection**: Identifies voter card boxes
5. **OCR Extraction**: Extracts text from each box
6. **Data Parsing**: Structures text into JSON fields
7. **JSON Generation**: Saves output with preserved folder structure

## Data Fields Extracted

| Field | Description | Pattern |
|-------|-------------|---------|
| `serial` | Voter serial number | 4 Bengali digits |
| `name` | Voter name | Text after "নাম:" |
| `voter_id` | Voter ID number | 10-14 Bengali digits |
| `father` | Father's name | Text after "পিতা:" |
| `mother` | Mother's name | Text after "মাতা:" |
| `occupation` | Occupation | Text after "পেশা:" |
| `date_of_birth` | Date of birth | DD/MM/YYYY in Bengali |
| `address` | Address | Text after "ঠিকানা:" |

## Support

For issues or questions:
1. Check the log file: `pipeline_execution.log`
2. Verify all prerequisites are installed
3. Test with a single PDF first
4. Review error messages in console output

## License

This tool is provided as-is for voter data extraction purposes.

## Version

Version: 1.0.0  
Last Updated: January 2026
