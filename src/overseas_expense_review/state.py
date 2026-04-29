from typing import Any, TypedDict


class ReviewState(TypedDict, total=False):
    file: dict[str, Any] | None
    ocr_content: str | None

    file_url: str | None
    ocr_raw_result: Any
    ocr_text: str

    extracted_info_text: str
    voucher_text: str
    expense_text: str
    budget_breakdown_text: str

    core_info: dict[str, Any]
    core_info_markdown: str
    raw_core_info_json: str

    annual_budget_json: str
    budget_breakdown_json: str
    exchange_rate_json: str
    expense_details_json: str
    personnel_list_json: str
    travel_route_json: str

    rank_queries: list[str]
    allowance_queries: list[str]
    transport_queries: list[str]

    rank_retrieval_results: list[dict[str, Any]]
    allowance_retrieval_results: list[dict[str, Any]]
    transport_retrieval_results: list[dict[str, Any]]

    str_rank: str
    str_allowance: str
    str_transport: str

    training_audit_details: str
    calculation_details: str
    calculation_summary: dict[str, Any]
    cleaned_audit_data: list[dict[str, Any]]
    cleaned_audit_str: str
    cleaned_vouchers: str

    voucher_analysis: str
    calculation_analysis: str
    audit_summary: str
    petition: str
    error_summary: str

    outputs: dict[str, Any]

