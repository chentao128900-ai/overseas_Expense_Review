from overseas_expense_review.clients.llm import invoke_messages
from overseas_expense_review.prompts.audit import (
    AUDIT_SUMMARY_MESSAGES,
    AUDIT_SUMMARY_TEMPERATURE,
    CALCULATION_COMPARISON_MESSAGES,
    CALCULATION_COMPARISON_TEMPERATURE,
    ERROR_SUMMARY_MESSAGES,
    ERROR_SUMMARY_TEMPERATURE,
)
from overseas_expense_review.prompts.voucher import (
    VOUCHER_COMPARISON_MESSAGES,
    VOUCHER_COMPARISON_TEMPERATURE,
)
from overseas_expense_review.state import ReviewState


def compare_vouchers(state: ReviewState) -> ReviewState:
    return {
        "voucher_analysis": invoke_messages(
            VOUCHER_COMPARISON_MESSAGES,
            state,
            temperature=VOUCHER_COMPARISON_TEMPERATURE,
        )
    }


def compare_calculations(state: ReviewState) -> ReviewState:
    return {
        "calculation_analysis": invoke_messages(
            CALCULATION_COMPARISON_MESSAGES,
            state,
            temperature=CALCULATION_COMPARISON_TEMPERATURE,
        )
    }


def summarize_audit(state: ReviewState) -> ReviewState:
    return {
        "audit_summary": invoke_messages(
            AUDIT_SUMMARY_MESSAGES,
            state,
            temperature=AUDIT_SUMMARY_TEMPERATURE,
        )
    }


def summarize_errors(state: ReviewState) -> ReviewState:
    return {
        "error_summary": invoke_messages(
            ERROR_SUMMARY_MESSAGES,
            state,
            temperature=ERROR_SUMMARY_TEMPERATURE,
        )
    }
