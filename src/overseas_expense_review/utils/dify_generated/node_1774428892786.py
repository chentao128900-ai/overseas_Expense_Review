"""Generated from Dify code node 1774428892786: 计算细化."""

import json
import re

def safe_float(val, default=0.0):
    if val is None or val == "": return default
    try: return float(val)
    except (ValueError, TypeError): return default

def safe_int(val, default=0):
    if val is None or val == "": return default
    try: return int(float(val))
    except (ValueError, TypeError): return default

def main(base_info: dict, calc_results: dict):
    base_info = base_info or {}
    calc_results = calc_results or {}
    
    calc_key_mapping = {
        "住宿费": "住宿费(元)",
        "伙食费": "伙食费(元)",
        "公杂费": "公杂费(元)",
        "往返机场交通费": "往返机场交通费(元)",
        "城市间交通费": "国外城市间交通费(元)"
    }
    
    expense_rows = base_info.get('budget_breakdown_table', {}).get('expense_rows', []) or []
    calc_keys = list(calc_results.keys())
    valid_units = [k for k in calc_keys if k not in ["全局费用汇总", "合计"]]
    
    # 获取默认单位（从人员名单或预算名单中提取）
    default_unit = None
    if valid_units:
        default_unit = valid_units[0]
    elif base_info.get('personnel_list'):
        default_unit = base_info['personnel_list'][0].get('unit')

    def match_unit_name(ref_name):
        if not ref_name: return None
        clean_ref = re.sub(r'\(.*?\)|（.*?）|\d+人$', '', str(ref_name)).strip()
        if clean_ref in calc_keys: return clean_ref
        for k in calc_keys:
            if clean_ref in k or k in clean_ref: return k
        return None

    cleaned_audit_data = []

    for row in expense_rows:
        raw_category = str(row.get('category', '')).replace(" ", "") 
        matched_category = None
        if "住宿" in raw_category: matched_category = "住宿费"
        elif "伙食" in raw_category: matched_category = "伙食费"
        elif "公杂" in raw_category: matched_category = "公杂费"
        elif "机场" in raw_category: matched_category = "往返机场交通费"
        elif "城间交通" in raw_category or "城市间交通" in raw_category: matched_category = "城市间交通费"
        
        if not matched_category:
            continue
            
        item_node = {
            "项目名称": f"{matched_category}审计",
            "审计科目": matched_category,
            "单位明细": []
        }

        # 核心逻辑修正：如果 unit_breakdown 为空，则手动构造一个基于 row_total 的明细
        unit_breakdown = row.get('unit_breakdown') or []
        if not unit_breakdown and default_unit:
            unit_breakdown = [{
                "unit_name_ref": default_unit,
                "rmb_subtotal": row.get('row_total', {}).get('rmb_total', 0)
            }]

        for unit in unit_breakdown:
            raw_name = unit.get('unit_name_ref', '')
            matched_key = match_unit_name(raw_name) or default_unit
            
            if not matched_key: continue
                
            unit_calc = calc_results.get(matched_key, {}) or {}
            calc_params = unit_calc.get('计算参数与依据', {}) or {}
            rmb_subtotal = safe_float(unit.get('rmb_subtotal'))
            
            unit_audit_packet = {
                "单位名称": matched_key, 
                "申报金额_RMB": rmb_subtotal,
                "核定人数": safe_int(calc_params.get("单位核定人数")),
                "系统计算上限_RMB": safe_float(unit_calc.get(calc_key_mapping.get(matched_category, ""))),
                "适用的计算标准": []
            }
            
            if rmb_subtotal == 0:
                unit_audit_packet["计算逻辑说明"] = "申请金额为0，无需推演计算"
            else:
                if matched_category == "往返机场交通费":
                    unit_audit_packet["适用的计算标准"] = calc_params.get("人员交通费计算明细") or []
                    airport_count = safe_int(calc_params.get("往返机场次数", 1))
                    unit_audit_packet["前往国家数量"] = airport_count  # 将变量名改为更贴切的国家数量
                    # 更新说明文案，准确反映“每个国家算一次”
                    unit_audit_packet["计算逻辑说明"] = "Σ(每个途经国家的职级标准 × 1次 × 该国汇率) × 人数"
                elif matched_category == "城市间交通费":
                    unit_audit_packet["适用的计算标准"] = calc_params.get("人员交通费计算明细") or []
                    transfer_count = safe_int(calc_params.get("城间交通次数"))
                    unit_audit_packet["城间移动次数"] = transfer_count
                    unit_audit_packet["计算逻辑说明"] = f"各职级标准累加 × {transfer_count}次 × 汇率"
                else:
                    unit_audit_packet["适用的计算标准"] = calc_params.get("城市行程与标准明细") or []
                    unit_audit_packet["计算逻辑说明"] = "Σ(城市标准 × 天数) × 人数 × 汇率"

            item_node["单位明细"].append(unit_audit_packet)
            
        if item_node["单位明细"]:
            cleaned_audit_data.append(item_node)

    final_json_str = json.dumps(cleaned_audit_data, ensure_ascii=False, indent=2)
    return {"cleaned_audit_str": final_json_str, "cleaned_audit_data": cleaned_audit_data}
