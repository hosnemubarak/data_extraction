# Quick Start Guide

Get started with the PDF to JSON extraction pipeline in 3 simple steps.

## Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 2: Verify Tesseract Installation

**Check if Tesseract is installed:**
```bash
tesseract --version
```

**If not installed:**
- Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
- Linux: `sudo apt-get install tesseract-ocr tesseract-ocr-ben`
- macOS: `brew install tesseract tesseract-lang`

## Step 3: Run the Pipeline

**Basic command (if Tesseract is in PATH):**
```bash
python improved_voter_ocr.py LOHAGARA
```

**With Tesseract path (Windows):**
```bash
python improved_voter_ocr.py LOHAGARA --tesseract-path "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

## What Happens?

1. ✅ Script finds all PDFs in `LOHAGARA` folder and subfolders
2. ✅ Converts each PDF to images
3. ✅ Runs OCR on images
4. ✅ Extracts voter data
5. ✅ Saves JSON files in `Final_Product/LOHAGARA/...`

## Example

**Input:**
```
LOHAGARA/KALAUZAN/152568/voters.pdf
```

**Output:**
```
Final_Product/LOHAGARA/KALAUZAN/152568/voters.json
```

## Monitor Progress

Watch the console output for real-time progress:
```
Processing file 1/10: KALAUZAN/152568/voters.pdf
Converting PDF to images: ...
Converted 5 pages from PDF
Processing page 1/5
Detected 18 voter card boxes in grid layout
Extracted 18 voters from page 1
...
Successfully saved 90 voters to Final_Product/LOHAGARA/KALAUZAN/152568/voters.json
```

## Check Results

Open the generated JSON file to see extracted data:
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

## Troubleshooting

**Error: Tesseract not found**
→ Install Tesseract or use `--tesseract-path` argument

**Error: Failed loading language 'ben'**
→ Download Bengali language data for Tesseract

**Error: Unable to get page count**
→ Install Poppler for PDF processing

See full README.md for detailed troubleshooting.

## Need Help?

Check `pipeline_execution.log` for detailed error messages.
