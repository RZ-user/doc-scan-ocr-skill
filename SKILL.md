---
name: doc-scan-ocr
description: |
  OCR skill for recognizing text and table-like layout from images, scanned documents, and PDFs.
  Use when a user asks to recognize images, OCR scans, extract scanned text, or convert OCR output
  into editable Markdown or a simple quiz JSON file.
---

# Doc Scan OCR

Recognize text from images, scanned documents, and PDFs, then save the result as Markdown. The optional converter can turn OCR Markdown for exam papers into a JSON question bank for a static quiz page.

## Requirements

- Python 3.9+
- `requests`
- OCR API credentials supplied through environment variables

## Configure Credentials

Do not hard-code API credentials in this skill.

```powershell
$env:DOC_SCAN_OCR_API_URL = "https://your-ocr-service.example.com/layout-parsing"
$env:DOC_SCAN_OCR_TOKEN = "your-token-here"
```

You can also pass the API URL with `--api-url`. The token must come from `DOC_SCAN_OCR_TOKEN`.

## OCR Usage

```powershell
python "{baseDir}/scripts/scan.py" "C:\path\to\image-or-scan.pdf" -o "C:\path\to\output"
```

Batch mode:

```powershell
python "{baseDir}/scripts/scan.py" "C:\path\to\folder" -a -o "C:\path\to\output"
```

## Convert OCR Markdown To Quiz JSON

After scanning, convert one Markdown file or a folder of Markdown files into a static quiz JSON file:

```powershell
python "{baseDir}/scripts/markdown_to_questions.py" "C:\path\to\ocr-output" -o "C:\path\to\questions.json"
```

Expected question pattern:

```text
1. Which option is correct?
A. Option A
B. Option B
C. Option C
D. Option D
答案：A
解析：Because ...
```

The converter supports common Chinese punctuation variants such as `1、`, `A：`, `答案：A、C`, and `解析：...`.

## Output

OCR output:

- Per-page Markdown files
- Downloaded image assets referenced by OCR Markdown, when the API returns image URLs
- A JSON summary printed to stdout

Quiz JSON output:

- `version`
- `source`
- `questions`
- question fields: `id`, `type`, `stem`, `options`, `answer`, `explanation`, `source`

## Safety Notes

- Never commit `.env` files, API tokens, private scans, personal documents, or real exam material without permission.
- Use sanitized samples in `examples/`.
- Run a secret scan before publishing.
