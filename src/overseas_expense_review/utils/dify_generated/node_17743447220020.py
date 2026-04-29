"""Generated from Dify code node 17743447220020: ocr拼接."""

import json
import re

def main(body) -> dict:
    """
    Dify Code Node Entry Point
    """
    # 1. 循环解析：处理多次转义的 JSON 字符串（例如 "\"{\\\"a\\\": 1}\""）
    data = body
    for _ in range(3):  # 最多尝试解析 3 次，防止异常死循环
        if isinstance(data, str):
            try:
                data = json.loads(data)
            except Exception:
                break
        else:
            break
            
    # 如果解析到底依然不是字典，说明数据不符合预期，安全返回
    if not isinstance(data, dict):
        return {"result": ""}

    # 2. 兼容 API 结果嵌套在 'body' 字段内的情况
    core_data = data
    if 'body' in data:
        body_content = data['body']
        # 同样尝试多层解析嵌套的 body
        for _ in range(3):
            if isinstance(body_content, str):
                try:
                    body_content = json.loads(body_content)
                except Exception:
                    break
            else:
                break
        
        # 只有在内部 body_content 也是字典时，才提取它
        if isinstance(body_content, dict):
            core_data = body_content

    # 最终的安全兜底：确保我们要操作的 core_data 绝对是字典
    if not isinstance(core_data, dict):
        return {"result": ""}

    # 3. 提取版面分析结果
    layout_results = core_data.get('result', {}).get('layoutParsingResults', [])
    if not layout_results:
        return {"result": ""}

    md_list = []

    # 4. 遍历并格式化每个块
    for page in layout_results:
        res_list = page.get('prunedResult', {}).get('parsing_res_list', [])

        for block in res_list:
            label = block.get('block_label')
            content = block.get('block_content', '')
            bbox = block.get('block_bbox', [])

            if not content.strip() and label not in ['seal', 'header_image', 'footer_image', 'figure']:
                continue

            if label == 'doc_title':
                md_list.append(f"# {content}")
            elif label == 'paragraph_title':
                md_list.append(f"## {content}")
            elif label == 'table':
                t = content.replace("<table>", "<table border=1 style='margin: auto; word-wrap: break-word;'>")
                t = t.replace("<td>", "<td style='text-align: center; word-wrap: break-word;'>")
                md_list.append(t)
            elif label in ['seal', 'header_image', 'footer_image', 'figure'] and bbox:
                try:
                    x0, y0, x1, y1 = map(int, bbox)
                    img = f"imgs/img_in_{label}_box_{x0}_{y0}_{x1}_{y1}.jpg"
                    w = "17%" if label == 'seal' else "16%" if label == 'header_image' else "20%"
                    md_list.append(f'<div style="text-align: center;"><img src="{img}" alt="Image" width="{w}" /></div>')
                except Exception:
                    pass
            else:
                md_list.append(content)

    # 5. 拼接输出（修复换行问题）
    out = "\n\n".join(md_list)
    out = re.sub(r'\n{3,}', '\n\n', out)

    return {
        "result": out.strip()
    }
