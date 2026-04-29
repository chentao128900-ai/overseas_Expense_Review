import json
from types import SimpleNamespace

import pytest

from overseas_expense_review.nodes.input_nodes import merge_ocr_from_text


def test_graph_smoke_text_input():
    pytest.importorskip("langgraph")
    pytest.importorskip("langchain_openai")
    from overseas_expense_review.graph import build_graph

    app = build_graph()
    assert app is not None


def test_merge_ocr_from_text_layout_result():
    payload = {
        "result": {
            "layoutParsingResults": [
                {
                    "prunedResult": {
                        "parsing_res_list": [
                            {"block_label": "doc_title", "block_content": "标题", "block_bbox": []},
                            {"block_label": "text", "block_content": "正文", "block_bbox": []},
                        ]
                    }
                }
            ]
        }
    }

    result = merge_ocr_from_text({"ocr_content": payload})

    assert "标题" in result["ocr_text"]
    assert "正文" in result["ocr_text"]


def test_graph_invokes_with_fake_llm(monkeypatch):
    pytest.importorskip("langgraph")
    pytest.importorskip("langchain_openai")

    import overseas_expense_review.clients.llm as llm_client
    from overseas_expense_review.graph import build_graph

    payload = {
        "exchange_rat": [],
        "personnel_list": [
            {
                "name": "Test User",
                "gender": "",
                "age": 30,
                "unit": "Test Unit",
                "job_title": "Test Rank",
            }
        ],
        "travel_route_list": [
            {
                "sequence": 1,
                "country_region": "Country",
                "city": "City",
                "stay_days": 1,
            }
        ],
        "annual_budget_list": [],
        "expense_details_list": [],
        "budget_breakdown_table": {"expense_rows": [], "grand_total": {}},
    }

    class FakeModel:
        def invoke(self, messages):
            return SimpleNamespace(content=json.dumps(payload))

    monkeypatch.setattr(llm_client, "build_chat_model", lambda temperature=0: FakeModel())

    ocr_payload = {
        "result": {
            "layoutParsingResults": [
                {
                    "prunedResult": {
                        "parsing_res_list": [
                            {"block_label": "text", "block_content": "Test body", "block_bbox": []}
                        ]
                    }
                }
            ]
        }
    }

    result = build_graph().invoke({"ocr_content": ocr_payload})

    assert set(result["outputs"]) == {"text", "text_1", "text_2", "text_3"}
