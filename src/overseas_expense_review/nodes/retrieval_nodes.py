from overseas_expense_review.clients.retriever import retrieve
from overseas_expense_review.state import ReviewState
from overseas_expense_review.utils.dify_code import (
    aggregate_policy_results,
    build_policy_query_lists,
)


def build_policy_queries(state: ReviewState) -> ReviewState:
    result = build_policy_query_lists(state.get("core_info", {}))
    return {
        "rank_queries": result.get("rank_queries", []),
        "allowance_queries": result.get("allowance_queries", []),
        "transport_queries": result.get("transport_queries", []),
    }


def retrieve_rank_policies(state: ReviewState) -> ReviewState:
    results = []
    for query in state.get("rank_queries", []):
        results.extend(retrieve("rank", query))
    return {"rank_retrieval_results": results}


def retrieve_allowance_policies(state: ReviewState) -> ReviewState:
    results = []
    for query in state.get("allowance_queries", []):
        results.extend(retrieve("allowance", query))
    return {"allowance_retrieval_results": results}


def retrieve_transport_policies(state: ReviewState) -> ReviewState:
    results = []
    for query in state.get("transport_queries", []):
        results.extend(retrieve("transport", query))
    return {"transport_retrieval_results": results}


def aggregate_retrieval_results(state: ReviewState) -> ReviewState:
    result = aggregate_policy_results(
        state.get("rank_retrieval_results", []),
        state.get("allowance_retrieval_results", []),
        state.get("transport_retrieval_results", []),
    )
    return {
        "str_rank": result.get("str_rank", ""),
        "str_allowance": result.get("str_allowance", ""),
        "str_transport": result.get("str_transport", ""),
    }
