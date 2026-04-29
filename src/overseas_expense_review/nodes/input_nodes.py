from overseas_expense_review.clients.ocr import build_file_url, parse_pdf_file
from overseas_expense_review.state import ReviewState
from overseas_expense_review.utils.dify_code import (
    clean_ocr_text,
    concat_file_ocr_result,
    concat_ocr_content,
)


def has_no_file(state: ReviewState) -> str:
    return "text_input" if not state.get("file") else "file_input"


def prepare_file_url(state: ReviewState) -> ReviewState:
    return {"file_url": build_file_url(state.get("file"))}


def run_pdf_ocr(state: ReviewState) -> ReviewState:
    return {"ocr_raw_result": parse_pdf_file(state.get("file_url") or "")}


def merge_ocr_from_file(state: ReviewState) -> ReviewState:
    concatenated = concat_file_ocr_result(state.get("ocr_raw_result"))
    cleaned = clean_ocr_text(concatenated.get("result", ""))
    return {"ocr_text": cleaned.get("result", "")}


def merge_ocr_from_text(state: ReviewState) -> ReviewState:
    concatenated = concat_ocr_content(state.get("ocr_content") or "")
    cleaned = clean_ocr_text(concatenated.get("result", ""))
    return {"ocr_text": cleaned.get("result", "")}
