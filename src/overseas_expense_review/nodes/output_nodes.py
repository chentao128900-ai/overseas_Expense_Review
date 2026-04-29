from overseas_expense_review.clients.llm import invoke_messages
from overseas_expense_review.prompts.report import (
    CORE_INFO_TABLE_MESSAGES,
    CORE_INFO_TABLE_TEMPERATURE,
    PETITION_MESSAGES,
    PETITION_TEMPERATURE,
)
from overseas_expense_review.state import ReviewState


def generate_core_info_table(state: ReviewState) -> ReviewState:
    return {
        "core_info_markdown": invoke_messages(
            CORE_INFO_TABLE_MESSAGES,
            state,
            temperature=CORE_INFO_TABLE_TEMPERATURE,
        )
    }


def generate_petition(state: ReviewState) -> ReviewState:
    return {
        "petition": invoke_messages(
            PETITION_MESSAGES,
            state,
            temperature=PETITION_TEMPERATURE,
        )
    }


def build_outputs(state: ReviewState) -> ReviewState:
    return {
        "outputs": {
            "text": state.get("core_info_markdown", ""),
            "text_1": state.get("audit_summary", ""),
            "text_2": state.get("petition", ""),
            "text_3": state.get("error_summary", ""),
        }
    }
