from typing import Any

import httpx

from overseas_expense_review.config import get_settings


def build_file_url(file: dict[str, Any] | None) -> str:
    settings = get_settings()
    if not file:
        return ""
    url = str(file.get("url") or "")
    if not url:
        return ""
    if url.startswith(("http://", "https://")):
        return url
    return f"{settings.file_base_url}{url}"


def parse_pdf_file(file_url: str) -> Any:
    settings = get_settings()
    if not file_url:
        return None

    with httpx.Client(timeout=settings.ocr_timeout_seconds) as client:
        response = client.post(
            settings.ocr_api_url,
            json={
                "file": file_url,
                "fileType": 0,
                "visualize": False,
                "temperature": 0.6,
            },
        )
        response.raise_for_status()
        return response.json()
