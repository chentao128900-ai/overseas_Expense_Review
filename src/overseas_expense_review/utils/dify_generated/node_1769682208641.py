"""Generated from Dify code node 1769682208641: 信息格式化."""

import json
import re

def fix_complex_json(json_str: str) -> str:
    """
    基于括号栈的状态机：修复多余括号、提前闭合、尾部逗号等常见大模型幻觉
    """
    json_str = re.sub(r',\s*([\}\]])', r'\1', json_str)
    
    stack = []
    in_string = False
    escape = False
    repaired = []
    
    for i, char in enumerate(json_str):
        if in_string:
            repaired.append(char)
            if escape:
                escape = False
            elif char == '\\':
                escape = True
            elif char == '"':
                in_string = False
            continue
            
        if char == '"':
            in_string = True
            repaired.append(char)
            continue
            
        if char.isspace() or char not in '{}[]':
            repaired.append(char)
            continue
            
        if char in '{[':
            stack.append(char)
            repaired.append(char)
        elif char == '}':
            if stack and stack[-1] == '{':
                if len(stack) == 1:
                    remaining = json_str[i+1:]
                    if re.search(r'["\w]', remaining):
                        continue 
                stack.pop()
                repaired.append(char)
            else:
                continue 
        elif char == ']':
            if stack and stack[-1] == '[':
                stack.pop()
                repaired.append(char)
            else:
                continue 

    while stack:
        repaired.append('}' if stack.pop() == '{' else ']')
        
    return "".join(repaired)


def parse_single_json(payload) -> dict:
    """
    处理单段LLM生成的数据，执行正则清洗、错乱修复，并转化为标准字典。
    """
    # 兼容节点直接将子部分解析为字典的情况
    if isinstance(payload, dict):
        return payload
        
    if not isinstance(payload, str) or not payload.strip():
        return {}
        
    content = payload.strip()
    
    # 1. 去除外层 Markdown 标记
    pattern = r"^`{3}(?:json)?\s*|\s*`{3}$"
    clean_json_str = re.sub(pattern, "", content, flags=re.MULTILINE | re.IGNORECASE).strip()

    # 2. 解包逻辑
    try:
        initial_parse = json.loads(clean_json_str)
        if isinstance(initial_parse, dict) and 'text' in initial_parse and isinstance(initial_parse['text'], str):
            clean_json_str = initial_parse['text'].strip()
            clean_json_str = re.sub(pattern, "", clean_json_str, flags=re.MULTILINE | re.IGNORECASE).strip()
    except json.JSONDecodeError:
        pass

    # 3. 强制截取首尾括号
    start_idx = clean_json_str.find('{')
    end_idx = clean_json_str.rfind('}')
    if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
        clean_json_str = clean_json_str[start_idx:end_idx+1]

    # 4. 解析与修复
    try:
        parsed_data = json.loads(clean_json_str)
    except json.JSONDecodeError:
        # 遇到括号错乱，启用状态机修复
        repaired_str = fix_complex_json(clean_json_str)
        try:
            parsed_data = json.loads(repaired_str)
        except json.JSONDecodeError:
            return {} # 彻底失败时返回空字典，不阻断其他部分的合并
            
    if isinstance(parsed_data, list):
        merged_dict = {}
        for item in parsed_data:
            if isinstance(item, dict):
                merged_dict.update(item)
        return merged_dict
        
    return parsed_data if isinstance(parsed_data, dict) else {}


def main(text=None, text_part1=None, text_part2=None, text_part3=None, **kwargs) -> dict:
    """
    万能适配入口：可以接收单一JSON字符串、字典，也可以接收独立的参数变量。
    """
    fallback_result = {
        "var_2": "error",
        "var_1": {} 
    }

    parts_to_process = []

    # --- 场景一：平台通过单个输入变量 (如 text) 传入了整个 JSON 对象/字符串 ---
    if isinstance(text, dict):
        parts_to_process = [
            text.get("text_part1", ""),
            text.get("text_part2", ""),
            text.get("text_part3", "")
        ]
    elif isinstance(text, str) and text.strip().startswith("{"):
        try:
            parsed_input = json.loads(text)
            if isinstance(parsed_input, dict) and any(k in parsed_input for k in ["text_part1", "text_part2", "text_part3"]):
                parts_to_process = [
                    parsed_input.get("text_part1", ""),
                    parsed_input.get("text_part2", ""),
                    parsed_input.get("text_part3", "")
                ]
            else:
                parts_to_process = [text]
        except json.JSONDecodeError:
            parts_to_process = [text]
            
    # --- 场景二：平台通过三个独立的输入变量传入 ---
    else:
        if text and isinstance(text, str):
            parts_to_process.append(text)
        if text_part1: parts_to_process.append(text_part1)
        if text_part2: parts_to_process.append(text_part2)
        if text_part3: parts_to_process.append(text_part3)


    # 开始合并数据
    combined_data = {}
    success_count = 0

    for part_payload in parts_to_process:
        if not part_payload:
            continue
        try:
            parsed_part = parse_single_json(part_payload)
            if parsed_part:
                combined_data.update(parsed_part)
                success_count += 1
        except Exception:
            continue

    if success_count == 0:
        return fallback_result

    # 业务逻辑数据标准化：处理汇率表中的 rate
    try:
        rate_key = "exchange_rate" if "exchange_rate" in combined_data else ("exchange_rat" if "exchange_rat" in combined_data else None)
        if rate_key:
            rate_value = combined_data[rate_key]
            if isinstance(rate_value, dict):
                combined_data[rate_key]["rate"] = float(rate_value.get("rate", 0))
            elif isinstance(rate_value, list) and len(rate_value) > 0 and isinstance(rate_value[0], dict):
                first_item = rate_value[0]
                if "today_rata" in first_item:
                    first_item["rate"] = float(first_item.get("today_rata", 0))
                elif "rate" in first_item:
                    first_item["rate"] = float(first_item.get("rate", 0))
    except Exception:
        pass 
    var_3 = str(combined_data)
    return {
        "var_2": "success",
        "var_1": combined_data,
        "var_3":var_3
    }
