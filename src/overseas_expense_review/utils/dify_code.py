"""Python code-node logic migrated from the Dify DSL."""

import json
import re
from typing import Any

from overseas_expense_review.utils.dify_generated import (
    node_1769682208641,
    node_1769682237267,
    node_1772534300252,
    node_1774314904211,
    node_1774428892786,
    node_1774949399622,
    node_1775801742124,
    node_1776683721017,
)


def format_extraction_parts(text_part1: str, text_part2: str, text_part3: str) -> dict[str, Any]:
    return node_1769682208641.main(
        text_part1=text_part1,
        text_part2=text_part2,
        text_part3=text_part3,
    )


def build_policy_query_lists(core_info: Any) -> dict[str, Any]:
    return node_1769682237267.main(core_info)


def aggregate_policy_results(
    rank_data: list[dict[str, Any]],
    allowance_data: list[dict[str, Any]],
    transport_data: list[dict[str, Any]],
) -> dict[str, Any]:
    return node_1772534300252.main(rank_data, allowance_data, transport_data)


def calculate_audit_values(
    args: dict[str, Any],
    str_allowance: str = "",
    str_transport: str = "",
    str_rank: str = "",
) -> dict[str, Any]:
    return node_1774314904211.main(args, str_allowance, str_transport, str_rank)


def refine_audit_values(base_info: dict[str, Any], calc_results: dict[str, Any]) -> dict[str, Any]:
    return node_1774428892786.main(base_info, calc_results)


def extract_budget_sections(input_data: Any) -> dict[str, Any]:
    return node_1774949399622.main(input_data)


def calculate_training(args: Any) -> dict[str, Any]:
    return node_1775801742124.main(args)


def clean_voucher_text(text: str) -> dict[str, Any]:
    return node_1776683721017.main(text)


def concat_file_ocr_result(body: Any) -> dict[str, str]:
    if isinstance(body, dict):
        data = body
    else:
        try:
            data = json.loads(body)
        except Exception:
            return {"result": ""}

    if "body" in data and isinstance(data["body"], str):
        try:
            core_data = json.loads(data["body"])
        except Exception:
            core_data = data
    else:
        core_data = data

    layout_results = core_data.get("result", {}).get("layoutParsingResults", [])
    if not layout_results:
        return {"result": ""}

    md_list = []

    for page in layout_results:
        res_list = page.get("prunedResult", {}).get("parsing_res_list", [])

        for block in res_list:
            label = block.get("block_label")
            content = block.get("block_content", "")
            bbox = block.get("block_bbox", [])

            if not content.strip() and label not in ["seal", "header_image", "footer_image", "figure"]:
                continue

            if label == "doc_title":
                md_list.append(f"# {content}")
            elif label == "paragraph_title":
                md_list.append(f"## {content}")
            elif label == "table":
                table = content.replace("<table>", "<table border=1 style='margin: auto; word-wrap: break-word;'>")
                table = table.replace("<td>", "<td style='text-align: center; word-wrap: break-word;'>")
                md_list.append(table)
            elif label in ["seal", "header_image", "footer_image", "figure"] and bbox:
                x0, y0, x1, y1 = map(int, bbox)
                img = f"imgs/img_in_{label}_box_{x0}_{y0}_{x1}_{y1}.jpg"
                width = "17%" if label == "seal" else "16%" if label == "header_image" else "20%"
                md_list.append(f'<div style="text-align: center;"><img src="{img}" alt="Image" width="{width}" /></div>')
            else:
                md_list.append(content)

    out = "\n".join(md_list)
    out = re.sub(r"\n{3,}", "\n\n", out)

    return {"result": out.strip()}


def concat_ocr_content(body: Any) -> dict[str, str]:
    data = body
    for _ in range(3):
        if isinstance(data, str):
            try:
                data = json.loads(data)
            except Exception:
                break
        else:
            break

    if not isinstance(data, dict):
        return {"result": ""}

    core_data = data
    if "body" in data:
        body_content = data["body"]
        for _ in range(3):
            if isinstance(body_content, str):
                try:
                    body_content = json.loads(body_content)
                except Exception:
                    break
            else:
                break

        if isinstance(body_content, dict):
            core_data = body_content

    if not isinstance(core_data, dict):
        return {"result": ""}

    layout_results = core_data.get("result", {}).get("layoutParsingResults", [])
    if not layout_results:
        return {"result": ""}

    md_list = []

    for page in layout_results:
        res_list = page.get("prunedResult", {}).get("parsing_res_list", [])

        for block in res_list:
            label = block.get("block_label")
            content = block.get("block_content", "")
            bbox = block.get("block_bbox", [])

            if not content.strip() and label not in ["seal", "header_image", "footer_image", "figure"]:
                continue

            if label == "doc_title":
                md_list.append(f"# {content}")
            elif label == "paragraph_title":
                md_list.append(f"## {content}")
            elif label == "table":
                table = content.replace("<table>", "<table border=1 style='margin: auto; word-wrap: break-word;'>")
                table = table.replace("<td>", "<td style='text-align: center; word-wrap: break-word;'>")
                md_list.append(table)
            elif label in ["seal", "header_image", "footer_image", "figure"] and bbox:
                try:
                    x0, y0, x1, y1 = map(int, bbox)
                    img = f"imgs/img_in_{label}_box_{x0}_{y0}_{x1}_{y1}.jpg"
                    width = "17%" if label == "seal" else "16%" if label == "header_image" else "20%"
                    md_list.append(
                        f'<div style="text-align: center;"><img src="{img}" alt="Image" width="{width}" /></div>'
                    )
                except Exception:
                    pass
            else:
                md_list.append(content)

    out = "\n\n".join(md_list)
    out = re.sub(r"\n{3,}", "\n\n", out)

    return {"result": out.strip()}


def clean_ocr_text(args: Any) -> dict[str, str]:
    text = ""
    if isinstance(args, dict):
        text = args.get("input_text", "")
        if not text:
            for val in args.values():
                if isinstance(val, str) and val.strip():
                    text = val
                    break
    else:
        text = str(args) if args else ""

    if not text.strip():
        return {"result": "未获取到有效文本，请检查节点输入配置。"}

    text = re.sub(r"\\s*", "", text)
    text = re.sub(r"(\[\d+\]\s*){2,}", "", text)
    text = re.sub(r"\s+style=['\"][^'\"]*['\"]", "", text)
    text = re.sub(r"\s+width=['\"][^'\"]*['\"]", "", text)
    text = re.sub(r"<td>\s+</td>", "<td></td>", text)
    text = re.sub(r"<tr>(?:<td></td>)+</tr>", "", text)
    text = re.sub(r"\n{2,}", "\n", text)

    return {"result": text}
