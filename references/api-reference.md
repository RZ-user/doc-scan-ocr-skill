# OCR API Reference

This repository does not ship any private OCR endpoint or token.

Configure your own OCR service:

```powershell
$env:DOC_SCAN_OCR_API_URL = "https://your-ocr-service.example.com/layout-parsing"
$env:DOC_SCAN_OCR_TOKEN = "your-token-here"
```

The scanner expects a JSON API compatible with this request:

```json
{
  "file": "<base64-encoded-file>",
  "fileType": 0,
  "useDocOrientationClassify": false,
  "useDocUnwarping": false,
  "useChartRecognition": false
}
```

`fileType`:

- `0`: PDF
- `1`: image

The scanner expects a response like this:

```json
{
  "result": {
    "layoutParsingResults": [
      {
        "markdown": {
          "text": "recognized text",
          "images": {}
        },
        "outputImages": {}
      }
    ]
  }
}
```
