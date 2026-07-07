# Security Policy

## Supported Versions

Only the latest `main` branch is supported.

## Reporting A Vulnerability

Open a private security advisory on GitHub if available, or contact the maintainer privately. Do not disclose live credentials, private OCR output, or personal documents in public issues.

## Credential Handling

- Do not commit API tokens.
- Do not commit `.env` files.
- Do not commit private scans, private exam PDFs, or personal documents.
- Use `DOC_SCAN_OCR_API_URL` and `DOC_SCAN_OCR_TOKEN` at runtime.
- Rotate any token that was ever committed to a public repository.
