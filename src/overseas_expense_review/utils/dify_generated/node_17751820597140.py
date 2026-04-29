"""Generated from Dify code node 17751820597140: ocr清洗 (1)."""

def main(args):
    import re
    
    # === 1. 安全获取输入文本 ===
    text = ""
    if isinstance(args, dict):
        # 兼容不同的输入变量名配置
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

    # === 2. 文本级内容清洗 (绝不碰 HTML 标签) ===
    # 2.1 清除 RAG 或其他环节引入的 溯源标记
    text = re.sub(r'\\s*', '', text)
    
    # 2.2 清除原文中连续的干扰角标，如 [1] [2]
    text = re.sub(r'(\[\d+\]\s*){2,}', '', text)

    # === 3. 标签级“瘦身” (核心：只删冗余属性，保留占位，防错位) ===
    # 3.1 剥离所有 HTML 标签上的 style 属性
    # 这会将 <td style='text-align: center; word-wrap: break-word;'> 变成干净的 <td>
    # 同时完美保留 <td colspan="6"> 这种决定表格结构的属性
    text = re.sub(r'\s+style=[\'"][^\'"]*[\'"]', '', text)
    
    # 3.2 剥离图片节点上无意义的 width 属性
    text = re.sub(r'\s+width=[\'"][^\'"]*[\'"]', '', text)
    
    # 3.3 统一规范空单元格内部的空格，防止匹配遗漏
    text = re.sub(r'<td>\s+</td>', '<td></td>', text)

    # === 4. 极度安全的死数据清理 ===
    # 如果某一整行 (<tr>) 里面全都是纯空的 <td></td>，没有任何文本和图片
    # 这种“纯废行”整行删掉是安全的，绝对不会影响上下其他有效行的列对齐
    text = re.sub(r'<tr>(?:<td></td>)+</tr>', '', text)

    # 清除多余的空行符，紧凑排版
    text = re.sub(r'\n{2,}', '\n', text)

    return {
        "result": text
    }
