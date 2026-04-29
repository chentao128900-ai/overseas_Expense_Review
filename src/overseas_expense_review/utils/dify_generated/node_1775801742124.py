"""Generated from Dify code node 1775801742124: 培训计算."""

import json
import re
import traceback
import ast

def main(args) -> dict:
    """
    Dify 代码节点：培训费审核（修复天数 stay_days 字段匹配）
    完全剔除多余状态信息，仅输出大模型需要的核心文本，消除噪音干扰。
    """
    try:
        # ==============================================================
        # 1. 终极容错与清洗基础数据
        # ==============================================================
        var_1_raw = args
        payload = {}

        if isinstance(var_1_raw, str):
            cleaned_raw = re.sub(r'```json\s*|\s*```', '', var_1_raw, flags=re.IGNORECASE).strip()
            match_json = re.search(r'(\{.*\})', cleaned_raw, re.DOTALL)
            if match_json:
                cleaned_raw = match_json.group(1)
            try:
                payload = json.loads(cleaned_raw)
            except Exception:
                try:
                    payload = ast.literal_eval(cleaned_raw)
                except Exception:
                    payload = {}
        elif isinstance(var_1_raw, dict):
            payload = var_1_raw

        # 深度解包 Dify 常见嵌套
        while isinstance(payload, dict):
            if "args" in payload and isinstance(payload["args"], (dict, str)):
                inner = payload["args"]
                if isinstance(inner, str):
                    try: payload = json.loads(inner)
                    except: 
                        try: payload = ast.literal_eval(inner)
                        except: break
                else: payload = inner
            elif "var_1" in payload and isinstance(payload["var_1"], dict):
                payload = payload["var_1"]
            else:
                break

        if not isinstance(payload, dict):
            payload = {}

        # ==============================================================
        # 2. 提取核心数据
        # ==============================================================
        budget_table = payload.get("budget_breakdown_table") or {}
        budget_list = budget_table.get("expense_rows", []) if isinstance(budget_table, dict) else budget_table
        if not isinstance(budget_list, list): budget_list = []

        itinerary_list = payload.get("travel_route_list") or []
        if not isinstance(itinerary_list, list): itinerary_list = []

        TRAINING_STANDARDS_ATTACHMENT = {
            "韩国": {"standard": 80, "currency": "美元"},
            "日本": {"standard": 8400, "currency": "日元"},
            "印度": {"standard": 51, "currency": "美元"},
            "以色列": {"standard": 65, "currency": "美元"},
            "泰国": {"standard": 41, "currency": "美元"},
            "新加坡": {"standard": 80, "currency": "美元"},
            "香港": {"standard": 500, "currency": "港币"},
            "德国": {"standard": 66, "currency": "欧元"},
            "英国": {"standard": 56, "currency": "英镑"},
            "荷兰": {"standard": 57, "currency": "欧元"},
            "瑞典": {"standard": 90, "currency": "美元"},
            "丹麦": {"standard": 79, "currency": "美元"},
            "挪威": {"standard": 90, "currency": "美元"},
            "意大利": {"standard": 48, "currency": "欧元"},
            "比利时": {"standard": 67, "currency": "欧元"},
            "奥地利": {"standard": 48, "currency": "欧元"},
            "瑞士": {"standard": 95, "currency": "美元"},
            "法国": {"standard": 60, "currency": "欧元"},
            "西班牙": {"standard": 48, "currency": "欧元"},
            "芬兰": {"standard": 66, "currency": "欧元"},
            "爱尔兰": {"standard": 59, "currency": "欧元"},
            "匈牙利": {"standard": 63, "currency": "美元"},
            "俄罗斯": {"standard": 67, "currency": "美元"},
            "美国": {"standard": 87, "currency": "美元"},
            "加拿大": {"standard": 80, "currency": "美元"},
            "巴西": {"standard": 65, "currency": "美元"},
            "澳大利亚": {"standard": 86, "currency": "美元"},
            "新西兰": {"standard": 81, "currency": "美元"},
            "南非": {"standard": 65, "currency": "美元"}
        }

        # ==============================================================
        # 3. 筛查培训费项目
        # ==============================================================
        has_training = False
        for row in budget_list:
            if not isinstance(row, dict): continue
            category = str(row.get("category", row.get("项目名称", "")))
            if "培训" in category:
                has_training = True
                break

        if not has_training:
            # 如果没有培训，直接返回一个空的标记
            return {
                "training_audit_details": "[]"
            }

        # ==============================================================
        # 4. 提取行程国家及天数，并匹配标准计算
        # ==============================================================
        country_days_map = {}
        for route in itinerary_list:
            if not isinstance(route, dict): continue
            country_name = str(route.get("country_region", route.get("country", route.get("国家", "")))).strip()
            
            # 兼容多种天数字段命名，优先抓取当前数据的 stay_days
            days_raw = route.get("stay_days", route.get("days", route.get("天数", route.get("travel_days", 0))))
            if days_raw in [None, ""]:
                days_raw = 0
            
            try:
                days = float(days_raw)
            except (ValueError, TypeError):
                days = 0.0

            if country_name:
                # 累加同一国家在不同行程段中的天数
                country_days_map[country_name] = country_days_map.get(country_name, 0.0) + days

        matched_details = []
        for country, days in country_days_map.items():
            # 为了美观，如果是整数天数（如 15.0），则去掉小数点显示为 15
            days_display = int(days) if float(days).is_integer() else days

            if country in TRAINING_STANDARDS_ATTACHMENT:
                std = TRAINING_STANDARDS_ATTACHMENT[country]
                rate = std['standard']
                currency = std['currency']
                
                # 计算总金额
                total = rate * days
                total_display = int(total) if float(total).is_integer() else round(total, 2)

                matched_details.append({
                    "国家": country,
                    "培训费标准": f"{rate} {currency}/人天",
                    "行程天数": f"{days_display} 天",
                    "计算公式": f"{rate} * {days_display}",
                    "计算结果": f"{total_display} {currency}/人"
                })
            else:
                matched_details.append({
                    "国家": country,
                    "培训费标准": "未检索该国家培训费标准",
                    "行程天数": f"{days_display} 天",
                    "计算公式": "-",
                    "计算结果": "-"
                })

        # ==============================================================
        # 5. 返回极简结果
        # ==============================================================
        return {
            "training_audit_details": json.dumps(matched_details, ensure_ascii=False)
        }

    except Exception as e:
        return {
            "training_audit_details": f"[{{\"错误\": \"代码节点解析异常: {str(e)}\"}}]"
        }
