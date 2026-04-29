from langgraph.graph import END, START, StateGraph

from overseas_expense_review.nodes.audit_nodes import (
    compare_calculations,
    compare_vouchers,
    summarize_audit,
    summarize_errors,
)
from overseas_expense_review.nodes.calculation_nodes import (
    calculate_expenses,
    calculate_training_limit,
    refine_calculation_data,
)
from overseas_expense_review.nodes.extraction_nodes import (
    extract_budget_breakdown,
    extract_expenses,
    extract_info,
    extract_vouchers,
)
from overseas_expense_review.nodes.formatting_nodes import (
    clean_vouchers,
    extract_budget_tables,
    format_extracted_info,
)
from overseas_expense_review.nodes.input_nodes import (
    has_no_file,
    merge_ocr_from_file,
    merge_ocr_from_text,
    prepare_file_url,
    run_pdf_ocr,
)
from overseas_expense_review.nodes.output_nodes import (
    build_outputs,
    generate_core_info_table,
    generate_petition,
)
from overseas_expense_review.nodes.retrieval_nodes import (
    aggregate_retrieval_results,
    build_policy_queries,
    retrieve_allowance_policies,
    retrieve_rank_policies,
    retrieve_transport_policies,
)
from overseas_expense_review.state import ReviewState


def build_graph():
    graph = StateGraph(ReviewState)

    graph.add_node("prepare_file_url", prepare_file_url)
    graph.add_node("run_pdf_ocr", run_pdf_ocr)
    graph.add_node("merge_ocr_from_file", merge_ocr_from_file)
    graph.add_node("merge_ocr_from_text", merge_ocr_from_text)

    graph.add_node("extract_info", extract_info)
    graph.add_node("extract_vouchers", extract_vouchers)
    graph.add_node("extract_expenses", extract_expenses)
    graph.add_node("extract_budget_breakdown", extract_budget_breakdown)
    graph.add_node("format_extracted_info", format_extracted_info)
    graph.add_node("clean_vouchers", clean_vouchers)
    graph.add_node("extract_budget_tables", extract_budget_tables)

    graph.add_node("build_policy_queries", build_policy_queries)
    graph.add_node("retrieve_rank_policies", retrieve_rank_policies)
    graph.add_node("retrieve_allowance_policies", retrieve_allowance_policies)
    graph.add_node("retrieve_transport_policies", retrieve_transport_policies)
    graph.add_node("calculate_training_limit", calculate_training_limit)
    graph.add_node("aggregate_retrieval_results", aggregate_retrieval_results)

    graph.add_node("calculate_expenses", calculate_expenses)
    graph.add_node("refine_calculation_data", refine_calculation_data)
    graph.add_node("compare_vouchers", compare_vouchers)
    graph.add_node("compare_calculations", compare_calculations)
    graph.add_node("generate_core_info_table", generate_core_info_table)
    graph.add_node("summarize_audit", summarize_audit)
    graph.add_node("generate_petition", generate_petition)
    graph.add_node("summarize_errors", summarize_errors)
    graph.add_node("build_outputs", build_outputs)

    graph.add_conditional_edges(
        START,
        has_no_file,
        {
            "text_input": "merge_ocr_from_text",
            "file_input": "prepare_file_url",
        },
    )
    graph.add_edge("prepare_file_url", "run_pdf_ocr")
    graph.add_edge("run_pdf_ocr", "merge_ocr_from_file")

    for source in ("merge_ocr_from_text", "merge_ocr_from_file"):
        graph.add_edge(source, "extract_info")
        graph.add_edge(source, "extract_vouchers")
        graph.add_edge(source, "extract_expenses")
        graph.add_edge(source, "extract_budget_breakdown")

    graph.add_edge(["extract_info", "extract_expenses", "extract_budget_breakdown"], "format_extracted_info")
    graph.add_edge("extract_vouchers", "clean_vouchers")
    graph.add_edge("format_extracted_info", "extract_budget_tables")
    graph.add_edge("extract_budget_tables", "build_policy_queries")

    graph.add_edge("build_policy_queries", "retrieve_rank_policies")
    graph.add_edge("build_policy_queries", "retrieve_allowance_policies")
    graph.add_edge("build_policy_queries", "retrieve_transport_policies")
    graph.add_edge("build_policy_queries", "calculate_training_limit")

    graph.add_edge(
        ["retrieve_rank_policies", "retrieve_allowance_policies", "retrieve_transport_policies"],
        "aggregate_retrieval_results",
    )

    graph.add_edge("aggregate_retrieval_results", "calculate_expenses")
    graph.add_edge("calculate_expenses", "refine_calculation_data")
    graph.add_edge("calculate_expenses", "generate_core_info_table")
    graph.add_edge("refine_calculation_data", "compare_calculations")
    graph.add_edge(["calculate_training_limit", "calculate_expenses", "clean_vouchers"], "compare_vouchers")

    graph.add_edge(["compare_vouchers", "compare_calculations", "generate_core_info_table"], "summarize_audit")

    graph.add_edge("summarize_audit", "generate_petition")
    graph.add_edge("summarize_audit", "summarize_errors")
    graph.add_edge(["generate_petition", "summarize_errors"], "build_outputs")
    graph.add_edge("build_outputs", END)

    return graph.compile()
