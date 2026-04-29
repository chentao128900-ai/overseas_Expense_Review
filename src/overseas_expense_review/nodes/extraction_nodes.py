from overseas_expense_review.clients.llm import invoke_messages
from overseas_expense_review.prompts.extraction import (
    BUDGET_BREAKDOWN_EXTRACTION_MESSAGES,
    BUDGET_BREAKDOWN_EXTRACTION_TEMPERATURE,
    EXPENSE_EXTRACTION_MESSAGES,
    EXPENSE_EXTRACTION_TEMPERATURE,
    INFO_EXTRACTION_MESSAGES,
    INFO_EXTRACTION_TEMPERATURE,
)
from overseas_expense_review.prompts.voucher import (
    VOUCHER_EXTRACTION_MESSAGES,
    VOUCHER_EXTRACTION_TEMPERATURE,
)
from overseas_expense_review.state import ReviewState


def extract_info(state: ReviewState) -> ReviewState:
    return {"extracted_info_text": invoke_messages(INFO_EXTRACTION_MESSAGES, state, temperature=INFO_EXTRACTION_TEMPERATURE)}


def extract_vouchers(state: ReviewState) -> ReviewState:
    return {"voucher_text": invoke_messages(VOUCHER_EXTRACTION_MESSAGES, state, temperature=VOUCHER_EXTRACTION_TEMPERATURE)}


def extract_expenses(state: ReviewState) -> ReviewState:
    return {"expense_text": invoke_messages(EXPENSE_EXTRACTION_MESSAGES, state, temperature=EXPENSE_EXTRACTION_TEMPERATURE)}


def extract_budget_breakdown(state: ReviewState) -> ReviewState:
    return {
        "budget_breakdown_text": invoke_messages(
            BUDGET_BREAKDOWN_EXTRACTION_MESSAGES,
            state,
            temperature=BUDGET_BREAKDOWN_EXTRACTION_TEMPERATURE,
        )
    }
