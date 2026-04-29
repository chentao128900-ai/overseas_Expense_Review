from overseas_expense_review.state import ReviewState
from overseas_expense_review.utils.dify_code import (
    calculate_audit_values,
    calculate_training,
    refine_audit_values,
)


def calculate_training_limit(state: ReviewState) -> ReviewState:
    result = calculate_training(state.get("core_info", {}))
    return {"training_audit_details": result.get("training_audit_details", "")}


def calculate_expenses(state: ReviewState) -> ReviewState:
    result = calculate_audit_values(
        state.get("core_info", {}),
        state.get("str_allowance", ""),
        state.get("str_transport", ""),
        state.get("str_rank", ""),
    )
    return {
        "calculation_details": result.get("detail_results", ""),
        "calculation_summary": result.get("summary_text", {}),
    }


def refine_calculation_data(state: ReviewState) -> ReviewState:
    result = refine_audit_values(
        state.get("core_info", {}),
        state.get("calculation_summary", {}),
    )
    return {
        "cleaned_audit_data": result.get("cleaned_audit_data", []),
        "cleaned_audit_str": result.get("cleaned_audit_str", ""),
    }
