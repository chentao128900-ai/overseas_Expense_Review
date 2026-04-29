import re
from typing import Any

from langchain_openai import ChatOpenAI

from overseas_expense_review.config import get_settings
from overseas_expense_review.state import ReviewState


SELECTOR_TO_STATE_KEY = {
    "1769682208641.var_3": "raw_core_info_json",
    "1769682262498.text": "voucher_analysis",
    "1769682266808.text": "calculation_analysis",
    "1769682309378.text": "audit_summary",
    "1772534300252.str_rank": "str_rank",
    "1774253970319.output": "ocr_text",
    "1774428892786.cleaned_audit_str": "cleaned_audit_str",
    "1774949399622.budget_breakdown_json": "budget_breakdown_json",
    "1774949399622.exchange_rate_json": "exchange_rate_json",
    "1774949399622.personnel_list_json": "personnel_list_json",
    "1775801742124.training_audit_details": "training_audit_details",
    "1776683721017.result": "cleaned_vouchers",
}


def build_chat_model(temperature: float = 0) -> ChatOpenAI:
    settings = get_settings()
    kwargs = {
        "model": settings.openai_model,
        "temperature": temperature,
    }
    if settings.openai_api_key:
        kwargs["api_key"] = settings.openai_api_key
    if settings.openai_base_url:
        kwargs["base_url"] = settings.openai_base_url
    return ChatOpenAI(**kwargs)


def resolve_dify_selector(selector: str, state: ReviewState) -> Any:
    state_key = SELECTOR_TO_STATE_KEY.get(selector)
    if state_key:
        return state.get(state_key, "")
    return ""


def render_dify_template(template: str, state: ReviewState) -> str:
    def replace(match: re.Match[str]) -> str:
        selector = match.group(1).strip()
        value = resolve_dify_selector(selector, state)
        return "" if value is None else str(value)

    return re.sub(r"\{\{#([^#]+)#\}\}", replace, template)


def invoke_messages(
    messages: list[dict[str, str]],
    state: ReviewState,
    *,
    temperature: float = 0,
) -> str:
    rendered_messages = [
        (message.get("role", "user"), render_dify_template(message.get("text", ""), state))
        for message in messages
    ]
    response = build_chat_model(temperature=temperature).invoke(rendered_messages)
    return str(response.content)
