# GitHub Release Checklist

Use this checklist before creating a public GitHub repository.

## 1. Safety

- Confirm no real OCR API URL is committed.
- Confirm no API token is committed.
- Confirm no private scan, PDF, image, or personal document is committed.
- Confirm `.env` files are ignored and only `.env.example` is tracked.
- Rotate any token that was ever pasted into a public place.

Recommended local checks:

```powershell
python -m compileall .\scripts
python .\scripts\markdown_to_questions.py .\examples\ocr-output -o .\examples\quiz-web\questions.sample.json
python .\scripts\secret_check.py .
```

## 2. Repository Standard Files

Required:

- `README.md`
- `LICENSE`
- `.gitignore`
- `SECURITY.md`
- `CONTRIBUTING.md`
- `CHANGELOG.md`
- `.github/workflows/ci.yml`
- `.github/ISSUE_TEMPLATE/`

Optional after first public release:

- GitHub topics: `codex-skill`, `ocr`, `scan`, `markdown`, `quiz`, `python`
- Release tag: `v0.1.0`
- GitHub Pages or static demo deployment for `examples/quiz-web/`

## 3. Suggested GitHub Commands

Run these only after reviewing the generated package.

```powershell
Set-Location "I:\study-system\_local_artifacts\doc-scan-ocr-open-source"
git init
git branch -M main
git add .
git commit -m "Initial public doc scan OCR skill"
gh repo create doc-scan-ocr-skill --public --source . --remote origin --push
git tag v0.1.0
git push origin v0.1.0
```

If `gh` is not installed or not logged in, create an empty public repository on GitHub first, then run:

```powershell
git remote add origin "https://github.com/<your-name>/doc-scan-ocr-skill.git"
git push -u origin main
git push origin v0.1.0
```

## 4. Release Notes Draft

Title: `v0.1.0 - Sanitized public release`

Highlights:

- Adds a Codex OCR skill with environment-based API credentials.
- Adds OCR Markdown to quiz JSON conversion.
- Adds a static pure frontend quiz demo.
- Adds security guidance and CI validation.

Security note:

- This release intentionally contains no API token, private OCR endpoint, private scan, or personal document.
