# -*- coding: utf-8 -*-
"""OCR scanner for images, scanned documents, and PDFs.

Credentials are intentionally loaded from environment variables. Do not hard-code
API tokens in this script.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
from pathlib import Path
from typing import Any

import requests


SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tiff", ".tif", ".webp", ".pdf"}


def get_file_type(path: Path) -> int:
    """Return the API fileType parameter: 0 for PDF, 1 for image."""
    return 0 if path.suffix.lower() == ".pdf" else 1


def require_config(api_url: str | None) -> tuple[str, str]:
    resolved_api_url = api_url or os.environ.get("DOC_SCAN_OCR_API_URL")
    token = os.environ.get("DOC_SCAN_OCR_TOKEN")

    if not resolved_api_url:
        raise RuntimeError("Missing OCR API URL. Set DOC_SCAN_OCR_API_URL or pass --api-url.")

    if not token:
        raise RuntimeError("Missing OCR token. Set DOC_SCAN_OCR_TOKEN.")

    return resolved_api_url, token


def request_ocr(
    file_path: Path,
    api_url: str,
    token: str,
    use_doc_orientation: bool,
    use_doc_unwarping: bool,
    use_chart_recognition: bool,
    timeout: int,
) -> dict[str, Any]:
    file_data = base64.b64encode(file_path.read_bytes()).decode("ascii")
    payload = {
        "file": file_data,
        "fileType": get_file_type(file_path),
        "useDocOrientationClassify": use_doc_orientation,
        "useDocUnwarping": use_doc_unwarping,
        "useChartRecognition": use_chart_recognition,
    }
    headers = {
        "Authorization": f"token {token}",
        "Content-Type": "application/json",
    }

    response = requests.post(api_url, json=payload, headers=headers, timeout=timeout)
    if response.status_code != 200:
        raise RuntimeError(f"OCR API request failed: HTTP {response.status_code} - {response.text[:500]}")

    data = response.json()
    if "result" not in data or "layoutParsingResults" not in data["result"]:
        raise RuntimeError("OCR API response does not contain result.layoutParsingResults.")

    return data["result"]


def download_asset(url: str, destination: Path, timeout: int) -> bool:
    response = requests.get(url, timeout=timeout)
    if response.status_code != 200:
        return False

    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(response.content)
    return True


def scan_document(
    file_path: str,
    output_dir: str = "output",
    api_url: str | None = None,
    use_doc_orientation: bool = False,
    use_doc_unwarping: bool = False,
    use_chart_recognition: bool = False,
    timeout: int = 120,
) -> dict[str, Any]:
    input_path = Path(file_path).expanduser().resolve()
    if not input_path.exists():
        raise FileNotFoundError(f"File does not exist: {input_path}")

    if input_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError(f"Unsupported file type: {input_path.suffix}")

    resolved_api_url, token = require_config(api_url)
    output_path = Path(output_dir).expanduser().resolve()
    output_path.mkdir(parents=True, exist_ok=True)

    print(f"Scanning: {input_path}", file=sys.stderr)
    result = request_ocr(
        input_path,
        resolved_api_url,
        token,
        use_doc_orientation,
        use_doc_unwarping,
        use_chart_recognition,
        timeout,
    )

    base_name = input_path.stem
    markdown_files: list[str] = []
    all_markdown: list[str] = []
    downloaded_assets: list[str] = []

    for page_index, page_result in enumerate(result["layoutParsingResults"], start=1):
        markdown = page_result.get("markdown", {})
        markdown_text = markdown.get("text", "")

        markdown_path = output_path / f"{base_name}_page{page_index}.md"
        markdown_path.write_text(markdown_text, encoding="utf-8")
        markdown_files.append(str(markdown_path))
        all_markdown.append(markdown_text)

        for relative_path, image_url in markdown.get("images", {}).items():
            asset_path = output_path / relative_path
            if download_asset(image_url, asset_path, min(timeout, 30)):
                downloaded_assets.append(str(asset_path))

        for image_name, image_url in page_result.get("outputImages", {}).items():
            asset_path = output_path / f"{base_name}_page{page_index}_{image_name}.jpg"
            if download_asset(image_url, asset_path, min(timeout, 30)):
                downloaded_assets.append(str(asset_path))

    return {
        "input_file": str(input_path),
        "output_dir": str(output_path),
        "pages": len(result["layoutParsingResults"]),
        "markdown_files": markdown_files,
        "downloaded_assets": downloaded_assets,
        "combined_text": "\n\n---\n\n".join(all_markdown),
    }


def iter_supported_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path] if path.suffix.lower() in SUPPORTED_EXTENSIONS else []

    files: list[Path] = []
    for child in path.rglob("*"):
        if child.is_file() and child.suffix.lower() in SUPPORTED_EXTENSIONS:
            files.append(child)
    return sorted(files)


def main() -> None:
    parser = argparse.ArgumentParser(description="Recognize images, scanned documents, and PDFs with an OCR API.")
    parser.add_argument("file", help="Input file or directory.")
    parser.add_argument("-o", "--output", default="output", help="Output directory.")
    parser.add_argument("-a", "--all", action="store_true", help="Scan all supported files under a directory.")
    parser.add_argument("--api-url", default=None, help="OCR API URL. Defaults to DOC_SCAN_OCR_API_URL.")
    parser.add_argument("--no-orientation", action="store_true", help="Disable automatic orientation classification.")
    parser.add_argument("--no-unwarp", action="store_true", help="Disable document unwarping.")
    parser.add_argument("--chart", action="store_true", help="Enable chart recognition when supported by the API.")
    parser.add_argument("--timeout", type=int, default=120, help="Request timeout in seconds.")
    args = parser.parse_args()

    input_path = Path(args.file).expanduser().resolve()
    if args.all:
        files = iter_supported_files(input_path)
    else:
        files = [input_path]

    if not files:
        raise SystemExit("No supported input files found.")

    results = []
    for file_path in files:
        try:
            results.append(
                scan_document(
                    str(file_path),
                    args.output,
                    args.api_url,
                    not args.no_orientation,
                    not args.no_unwarp,
                    args.chart,
                    args.timeout,
                )
            )
            print(f"Scanned: {file_path}", file=sys.stderr)
        except Exception as exc:
            print(f"Failed: {file_path} - {exc}", file=sys.stderr)
            if not args.all:
                raise

    print(json.dumps({"count": len(results), "results": results}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
