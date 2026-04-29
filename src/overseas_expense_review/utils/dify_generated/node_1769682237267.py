"""Generated from Dify code node 1769682237267: 吃住公杂标准筛选."""

import json

def main(arg1: str):
    data = {}
    if isinstance(arg1, str):
        try:
            parsed = json.loads(arg1)
            data = parsed.get("var_1", parsed) if isinstance(parsed, dict) else {}
        except json.JSONDecodeError:
            pass
    elif isinstance(arg1, dict):
        data = arg1.get("var_1", arg1)

    # 2. 准备三个独立的输出列表
    list_for_rank_db = []       # 用于职级库
    list_for_allowance_db = []  # 用于吃住杂费库
    list_for_transport_db = []  # 用于交通费库

    # 辅助去重集合
    seen_ranks = set()
    seen_allowance = set()
    seen_transport = set()

    # 3. 处理职级 (Personnel)
    personnel_list = data.get("personnel_list", [])
    for person in personnel_list:
        unit = (person.get("unit") or "").strip()
        job = (person.get("job_title") or "").strip()
        
        if unit and job:
            query_str = f"单位名称：{unit}，单位职级：{job}"
            list_for_rank_db.append(query_str)

    # =======================================================
    # 4. 处理行程 (Routes)
    # =======================================================
    travel_routes = data.get("travel_route_list", [])
    
    for route in travel_routes:
        # 4.1 检查停留天数 (0天跳过)
        stay_days = route.get("stay_days")
        if stay_days is not None:
            try:
                if float(stay_days) == 0:
                    continue 
            except (ValueError, TypeError):
                pass

        # 4.2 提取国家和城市
        country = (route.get("country_region") or route.get("country") or "").strip()
        city = (route.get("city") or "").strip()

        # 如果国家和城市都为空，则跳过
        if not country and not city:
            continue

        # 4.3 按照要求的格式拼接并去重
        
        # 格式1：国家：“...”，城市：“...”，吃住公杂费
        allowance_q = f"国家：{country}，城市：{city}，吃住公杂费"
        list_for_allowance_db.append(allowance_q)

        # 格式2：国家：“...”，交通费 (通常交通费以国家/区域为准)
        if country:
            transport_q = f"{country}，交通费"
            list_for_transport_db.append(transport_q)

    # =======================================================
    # 5. 返回结果
    # =======================================================
    return {
        "rank_queries": list_for_rank_db,
        "allowance_queries": list_for_allowance_db,
        "transport_queries": list_for_transport_db
    }
