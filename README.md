# Doc Scan OCR Skill

`doc-scan-ocr` is a Codex skill for recognizing images, scanned documents, and PDFs through an OCR API. It saves OCR output as Markdown and can convert simple exam-style OCR Markdown into JSON for a static quiz webpage.

This public version is sanitized for GitHub:

- No API token is committed.
- No private OCR endpoint is committed.
- No personal scans or private exam files are included.
- Samples under `examples/` are synthetic.

## Features

- OCR images and PDFs through a configurable API.
- Save one Markdown file per page.
- Download OCR-referenced image assets when returned by the API.
- Convert OCR Markdown into simple quiz JSON.
- Provide a static frontend quiz demo under `examples/quiz-web/`.

## Install

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Configure

Copy `.env.example` values into your local environment. Do not commit real credentials.

```powershell
$env:DOC_SCAN_OCR_API_URL = "https://your-ocr-service.example.com/layout-parsing"
$env:DOC_SCAN_OCR_TOKEN = "your-token-here"
```

## Scan A File

```powershell
python .\scripts\scan.py "C:\path\to\scan.pdf" -o ".\output"
```

Batch scan:

```powershell
python .\scripts\scan.py "C:\path\to\scan-folder" -a -o ".\output"
```

## Convert OCR Markdown To Quiz JSON

```powershell
python .\scripts\markdown_to_questions.py ".\examples\ocr-output" -o ".\examples\questions.sample.json"
```

To feed the static quiz demo directly:

```powershell
python .\scripts\markdown_to_questions.py ".\examples\ocr-output" -o ".\examples\quiz-web\questions.sample.json"
```

## JSON Shape

```json
{
  "version": "1.0",
  "source": {
    "input": "path",
    "generatedAt": "2026-07-07T00:00:00+00:00",
    "generator": "scripts/markdown_to_questions.py"
  },
  "questions": [
    {
      "id": "q0001",
      "type": "single",
      "stem": "Question text",
      "options": [
        { "id": "A", "text": "Option A" }
      ],
      "answer": ["A"],
      "explanation": "Explanation text",
      "source": {
        "file": "sample_scan_page1.md",
        "line": 3,
        "section": "Example",
        "originalNumber": "1"
      }
    }
  ]
}
```

## Static Quiz Demo

Open `examples/quiz-web/index.html` in a browser. The page can load the sample JSON and run fully offline.

## Security

Before publishing:

```powershell
git status --short
git diff --check
Select-String -Path .\**\* -Pattern "token|secret|password|api_key|Authorization" -CaseSensitive:$false
```

See `SECURITY.md` for responsible disclosure and credential handling.

## License

MIT. See `LICENSE`.
