"""Generated from Dify code node 1769827233342: 文件识别结果拼接."""

import json
import re


def main(body: str) -> dict:
    if isinstance(body, dict):
        data = body
    else:
        try:
            data = json.loads(body)
        except:
            return {"result": ""}

    if 'body' in data and isinstance(data['body'], str):
        try:
            core_data = json.loads(data['body'])
        except:
            core_data = data
    else:
        core_data = data

    layout_results = core_data.get('result', {}).get('layoutParsingResults', [])
    if not layout_results:
        return {"result": ""}

    md_list = []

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
                x0, y0, x1, y1 = map(int, bbox)
                img = f"imgs/img_in_{label}_box_{x0}_{y0}_{x1}_{y1}.jpg"
                w = "17%" if label == 'seal' else "16%" if label == 'header_image' else "20%"
                md_list.append(f'<div style="text-align: center;"><img src="{img}" alt="Image" width="{w}" /></div>')
            else:
                md_list.append(content)

    out = "\n".join(md_list)
    out = re.sub(r'\n{3,}', '\n\n', out)

    return {
        "result": out.strip()
    }
