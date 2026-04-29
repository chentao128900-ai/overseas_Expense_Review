"""Generated from Dify code node 1774949399622: 提取预算分解表."""

import json

def main(input_data: str) -> dict:
    try:
        # 支持字符串输入或字典输入
        data = json.loads(input_data) if isinstance(input_data, str) else input_data
    except Exception:
        return {
            "exchange_rate_json": "[]",
            "personnel_list_json": "[]",
            "travel_route_json": "[]",
            "annual_budget_json": "[]",
            "expense_details_json": "[]",
            "budget_breakdown_json": "{}"
        }

    # 动态定位 input_data 节点
    if isinstance(data.get("input_data"), dict):
        input_data_node = data["input_data"]
    elif isinstance(data.get("var_1"), dict):
        input_data_node = data["var_1"]
    elif isinstance(data.get("raw_json"), dict):
        input_data_node = data["raw_json"]
    else:
        input_data_node = data

    # 1. 提取汇率表 (exchange_rat)
    exchange_rate_list = input_data_node.get("exchange_rat", [])
    exchange_rate_result = []
    for item in exchange_rate_list:
        exchange_rate_result.append({
            "foreign_currency": item.get("foreign_currency", ""),
            "today_rata": item.get("today_rata", 0),
            "fixed_rata": item.get("fixed_rata", 0),
            "diffrence_rata": item.get("diffrence_rata", ""),
            "rata_excess": item.get("rata_excess", "")
        })

    # 2. 提取人员名单 (personnel_list)
    personnel_list = input_data_node.get("personnel_list", [])
    personnel_result = []
    for person in personnel_list:
        personnel_result.append({
            "name": person.get("name", ""),
            "gender": person.get("gender", ""),
            "age": person.get("age", 0),
            "unit": person.get("unit", ""),
            "job_title": person.get("job_title", "")
        })

    # 3. 提取出访路线 (travel_route_list)
    travel_route_list = input_data_node.get("travel_route_list", [])
    travel_route_result = []
    for route in travel_route_list:
        travel_route_result.append({
            "sequence": route.get("sequence", 0),
            "country_region": route.get("country_region", ""),
            "city": route.get("city", ""),
            "stay_days": route.get("stay_days", 0)
        })

    # 4. 提取年度预算表 (annual_budget_list)
    annual_budget_list = input_data_node.get("annual_budget_list", [])
    annual_budget_result = []
    for budget in annual_budget_list:
        annual_budget_result.append({
            "unit_name": budget.get("unit_name", ""),
            "num_people": budget.get("num_people", 0),
            "initial_budget": budget.get("initial_budget", 0),
            "adjusted_budget": budget.get("adjusted_budget", 0),
            "annual_budget_total": budget.get("annual_budget_total", 0)
        })

    # 5. 提取费用明细表 (expense_details_list)
    expense_details_list = input_data_node.get("expense_details_list", [])
    expense_details_result = []
    for detail in expense_details_list:
        expense_details_result.append({
            "unit_name": detail.get("unit_name", ""),
            "num_people": detail.get("num_people", 0),
            "intl_flight_fee": detail.get("intl_flight_fee", 0),
            "other_fees": detail.get("other_fees", 0),
            "apply_hotel": detail.get("apply_hotel", 0),
            "calc_hotel": detail.get("calc_hotel", ""),
            "apply_food": detail.get("apply_food", 0),
            "calc_food": detail.get("calc_food", ""),
            "apply_misc": detail.get("apply_misc", 0),
            "calc_misc": detail.get("calc_misc", ""),
            "apply_transport": detail.get("apply_transport", 0),
            "calc_transport": detail.get("calc_transport", ""),
            "apply_total": detail.get("apply_total", 0),
            "calc_total": detail.get("calc_total", ""),
            "check_result": detail.get("check_result", "")
        })

    # 6. 提取预算分解表 (budget_breakdown_table)
    budget_table = input_data_node.get("budget_breakdown_table", {})
    budget_breakdown_result = {}
    
    if budget_table:
        # 处理明细行 (expense_rows)
        expense_rows = budget_table.get("expense_rows", [])
        for row in expense_rows:
            category = row.get("category", "未知科目")
            rate = row.get("exchange_rate")
            
            # 提取单位分摊明细
            breakdowns = row.get("unit_breakdown", [])
            for b in breakdowns:
                unit_ref = b.get("unit_name_ref", "未知单位")
                if unit_ref not in budget_breakdown_result:
                    budget_breakdown_result[unit_ref] = {}
                
                budget_breakdown_result[unit_ref][category] = {
                    "usd": b.get("usd_subtotal", 0),
                    "rmb": b.get("rmb_subtotal", 0),
                    "rate": rate
                }

        # 提取总计 (grand_total)
        grand_total = budget_table.get("grand_total", {})
        if grand_total:
            budget_breakdown_result["全团总计汇总"] = {
                "total_usd": grand_total.get("usd_grand_total", 0),
                "total_rmb": grand_total.get("rmb_grand_total", 0)
            }

    # 返回多个变量
    return {
        "exchange_rate_json": json.dumps(exchange_rate_result, ensure_ascii=False, indent=2),
        "personnel_list_json": json.dumps(personnel_result, ensure_ascii=False, indent=2),
        "travel_route_json": json.dumps(travel_route_result, ensure_ascii=False, indent=2),
        "annual_budget_json": json.dumps(annual_budget_result, ensure_ascii=False, indent=2),
        "expense_details_json": json.dumps(expense_details_result, ensure_ascii=False, indent=2),
        "budget_breakdown_json": json.dumps(budget_breakdown_result, ensure_ascii=False, indent=2)
    }
