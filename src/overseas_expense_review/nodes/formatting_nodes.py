from overseas_expense_review.state import ReviewState
from overseas_expense_review.utils.dify_code import (
    clean_voucher_text,
    extract_budget_sections,
    format_extraction_parts,
)


def format_extracted_info(state: ReviewState) -> ReviewState:
    result = format_extraction_parts(
        state.get("extracted_info_text", ""),
        state.get("expense_text", ""),
        state.get("budget_breakdown_text", ""),
    )
    return {
        "core_info": result.get("var_1", {}),
        "raw_core_info_json": result.get("var_3", ""),
        "core_info_markdown": result.get("var_2", ""),
    }


def extract_budget_tables(state: ReviewState) -> ReviewState:
    result = extract_budget_sections(state.get("core_info", {}))
    return {
        "annual_budget_json": result.get("annual_budget_json", ""),
        "budget_breakdown_json": result.get("budget_breakdown_json", ""),
        "exchange_rate_json": result.get("exchange_rate_json", ""),
        "expense_details_json": result.get("expense_details_json", ""),
        "personnel_list_json": result.get("personnel_list_json", ""),
        "travel_route_json": result.get("travel_route_json", ""),
    }


def clean_vouchers(state: ReviewState) -> ReviewState:
    result = clean_voucher_text(state.get("voucher_text", ""))
    return {"cleaned_vouchers": result.get("result", "")}
