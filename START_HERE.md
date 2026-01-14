# 🚀 START HERE - Complete Guide

Welcome to the **Automated PDF to JSON Voter Data Extraction Pipeline**!

This guide will get you up and running in minutes.

---

## 📋 What This Does

**Input:** A folder with PDFs containing Bengali voter data  
**Output:** Structured JSON files with the same folder structure

```
LOHAGARA/KALAUZAN/152568/voters.pdf  →  Final_Product/LOHAGARA/KALAUZAN/152568/voters.json
```

**The pipeline automatically:**
1. Finds all PDFs in your folder (recursively)
2. Converts each PDF to images
3. Detects voter card boxes
4. Runs OCR to extract Bengali text
5. Structures data into clean JSON
6. Preserves your folder structure

---

## ⚡ Quick Start (3 Steps)

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Validate Setup

```bash
python validate_setup.py
```

You should see all ✓ PASS. If not, see [Installation Guide](#installation).

### Step 3: Run Pipeline

**Basic (if Tesseract is in PATH):**
```bash
python improved_voter_ocr.py LOHAGARA
```

**Windows (with Tesseract path):**
```bash
python improved_voter_ocr.py LOHAGARA --tesseract-path "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

**Done!** Check `Final_Product/LOHAGARA/` for your JSON files.

---

## 📁 Files in This Package

| File | Purpose |
|------|---------|
| `improved_voter_ocr.py` | **Main script** - Run this to process PDFs |
| `validate_setup.py` | Check if everything is installed correctly |
| `test_single_pdf.py` | Test on one PDF before batch processing |
| `requirements.txt` | Python packages to install |
| `README.md` | Complete documentation |
| `QUICK_START.md` | Quick start guide |
| `INSTALLATION.md` | Detailed installation steps |
| `EXAMPLES.md` | 11+ usage examples |
| `PROJECT_SUMMARY.md` | Technical overview |
| `DIRECTORY_STRUCTURE.txt` | Visual file layout |
| `START_HERE.md` | This file |

---

## 🔧 Installation

### Prerequisites

You need these installed:

1. **Python 3.7+** - [Download](https://www.python.org/downloads/)
2. **Tesseract OCR** with Bengali - [Windows](https://github.com/UB-Mannheim/tesseract/wiki) | [Linux](https://tesseract-ocr.github.io/)
3. **Poppler** (PDF tools) - [Windows](https://github.com/oschwartz10612/poppler-windows/releases)

### Install Python Packages

```bash
cd Final_Product
pip install -r requirements.txt
```

### Verify Installation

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

**If any checks fail**, see `INSTALLATION.md` for detailed setup instructions.

---

## 💡 Usage Examples

### Example 1: Basic Usage
```bash
python improved_voter_ocr.py LOHAGARA
```

### Example 2: Custom Output Location
```bash
python improved_voter_ocr.py LOHAGARA --output-root MyResults
```

### Example 3: High Quality (Slower)
```bash
python improved_voter_ocr.py LOHAGARA --dpi 400
```

### Example 4: Test Single PDF First
```bash
python test_single_pdf.py LOHAGARA/KALAUZAN/152568/sample.pdf
```

**More examples:** See `EXAMPLES.md`

---

## 📊 What You'll See

### Console Output
```
Starting pipeline execution on: LOHAGARA
Found 50 PDF files in LOHAGARA

Processing file 1/50: KALAUZAN/152568/voter_list_1.pdf
Converting PDF to images...
Converted 5 pages from PDF
Processing page 1/5
Detected 18 voter card boxes in grid layout
Extracted 18 voters from page 1
...
Successfully saved 90 voters to Final_Product/LOHAGARA/KALAUZAN/152568/voter_list_1.json

PIPELINE EXECUTION COMPLETE
Total PDFs: 50
Successful: 50
Failed: 0
Duration: 1:23:45
```

### JSON Output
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
  }
]
```

---

## 🎯 Command-Line Options

```bash
python improved_voter_ocr.py <input_folder> [options]
```

| Option | Default | Description |
|--------|---------|-------------|
| `input_folder` | *required* | Folder containing PDFs |
| `--output-root` | `Final_Product` | Where to save JSON files |
| `--tesseract-path` | System PATH | Path to tesseract.exe |
| `--dpi` | `300` | Image quality (200-400) |
| `--lang` | `ben` | OCR language |

---

## 🐛 Troubleshooting

### ❌ "Tesseract not found"
**Solution:** Specify the path:
```bash
python improved_voter_ocr.py LOHAGARA --tesseract-path "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

### ❌ "Failed loading language 'ben'"
**Solution:** Download Bengali language data:
1. Get `ben.traineddata` from [here](https://github.com/tesseract-ocr/tessdata/raw/main/ben.traineddata)
2. Place in `C:\Program Files\Tesseract-OCR\tessdata\`

### ❌ "Unable to get page count"
**Solution:** Install Poppler (see `INSTALLATION.md`)

### ❌ Poor OCR quality
**Solution:** Increase DPI:
```bash
python improved_voter_ocr.py LOHAGARA --dpi 400
```

### ❌ Out of memory
**Solution:** Process smaller batches:
```bash
python improved_voter_ocr.py LOHAGARA/KALAUZAN/152568
python improved_voter_ocr.py LOHAGARA/KALAUZAN/152569
```

**More help:** Check `README.md` or `pipeline_execution.log`

---

## 📖 Documentation Guide

**New users:** Start here → `QUICK_START.md`  
**Installation help:** → `INSTALLATION.md`  
**Usage examples:** → `EXAMPLES.md`  
**Technical details:** → `PROJECT_SUMMARY.md`  
**Complete reference:** → `README.md`

---

## ✅ Recommended Workflow

### First Time Setup
1. ✓ Install dependencies: `pip install -r requirements.txt`
2. ✓ Validate setup: `python validate_setup.py`
3. ✓ Test single PDF: `python test_single_pdf.py sample.pdf`
4. ✓ Run on small folder first
5. ✓ Review output and logs
6. ✓ Run on full dataset

### Regular Use
```bash
python improved_voter_ocr.py <folder_name> --tesseract-path "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

---

## 🎓 Key Features

✅ **Fully Automated** - No manual intervention needed  
✅ **Recursive** - Processes all nested folders  
✅ **Structure Preserving** - Output mirrors input  
✅ **Multi-page** - Handles any PDF size  
✅ **Error Handling** - Continues on failures  
✅ **Bengali OCR** - Optimized for Bengali text  
✅ **Detailed Logs** - Track progress and errors  
✅ **Production Ready** - Tested and documented  

---

## 📞 Getting Help

1. **Check logs:** `pipeline_execution.log`
2. **Run validation:** `python validate_setup.py`
3. **Test single file:** `python test_single_pdf.py sample.pdf`
4. **Read docs:** `README.md`, `INSTALLATION.md`, `EXAMPLES.md`

---

## 🚀 Ready to Go!

**Simplest command to start:**
```bash
python improved_voter_ocr.py LOHAGARA --tesseract-path "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

**That's it!** The pipeline will:
- Find all PDFs
- Convert to images
- Run OCR
- Extract data
- Save JSON files
- Show progress
- Report results

**Good luck! 🎉**

---

*Version 1.0.0 | January 2026 | Production Ready*
