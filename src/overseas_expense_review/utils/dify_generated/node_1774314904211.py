"""Generated from Dify code node 1774314904211: 代码计算."""

import json
import re
import traceback

# ================= 容错与清洗转换函数 =================
def to_float(val, default=0.0):
    try:
        return float(val) if val not in [None, ""] else default
    except Exception:
        return default

def to_int(val, default=0):
    try:
        return int(float(val)) if val not in [None, ""] else default
    except Exception:
        return default

def normalize_currency(currency_str):
    if not currency_str:
        return ""
    
    clean_str = str(currency_str).strip()
    synonyms = {
        "港币": "港元", "港纸": "港元", "美金": "美元", "澳币": "澳元",
        "日币": "日元", "韩币": "韩元", "马币": "林吉特", "加币": "加元",
        "欧币": "欧元", "新币": "新加坡元", "新元": "新加坡元",
        "台币": "新台币", "人民币": "人民币", "RMB": "人民币"
    }
    return synonyms.get(clean_str, clean_str)

def parse_kv_string_to_dict(text):
    result = {}
    text = text.replace('；', ';').replace('：', ':')
    pairs = [p for p in text.split(';') if p.strip()]
    for pair in pairs:
        if ':' in pair:
            k, v = pair.split(':', 1)
            result[k.strip()] = v.strip()
    return result

def main(args: dict, str_allowance: str = "", str_transport: str = "", str_rank: str = "") -> dict:
    try:
        # ================= 1. 获取并清洗基础数据 =================
        if isinstance(args, str):
            try:
                args = json.loads(args)
            except Exception:
                args = {}
                
        str_allowance = str_allowance or args.get("str_allowance", "")
        str_transport = str_transport or args.get("str_transport", "")
        str_rank = str_rank or args.get("str_rank", "")
        
        var_1_raw = args
        var_1 = {}
        
        if isinstance(var_1_raw, str):
            cleaned_raw = re.sub(r'```json\s*|\s*创意*```', '', var_1_raw, flags=re.IGNORECASE).strip()
            match_json = re.search(r'(\{.*\})', cleaned_raw, re.DOTALL)
            if match_json:
                cleaned_raw = match_json.group(1)
            try:
                var_1 = json.loads(cleaned_raw)
            except Exception:
                var_1 = {}
        elif isinstance(var_1_raw, dict):
            var_1 = var_1_raw

        if "var_1" in var_1 and isinstance(var_1["var_1"], dict):
            var_1 = var_1["var_1"]

        # ================= 2. 动态清洗知识库检索文本 =================
        allowance_standards_list = []
        if str_allowance:
            json_matches = re.findall(r'(\{.*?\})', str_allowance, re.DOTALL)
            if json_matches:
                for match in json_matches:
                    try:
                        allowance_standards_list.append(json.loads(match)) 
                    except Exception:
                        continue
            else:
                for line in str_allowance.split('\n'):
                    if '国家' in line and '城市' in line and '住宿费' in line:
                        data = parse_kv_string_to_dict(line)
                        if data:
                            allowance_standards_list.append(data)
                
        transport_standards_list = []
        if str_transport:
            parsed_raw_list = []
            json_matches = re.findall(r'(\{.*?\})', str_transport, re.DOTALL)
            if json_matches:
                for match in json_matches:
                    try:
                        parsed_raw_list.append(json.loads(match))
                    except Exception:
                        pass
            else:
                for line in str_transport.split('\n'):
                    if '国家' in line and '交通费' in line:
                        t_data = parse_kv_string_to_dict(line)
                        if t_data:
                            parsed_raw_list.append(t_data)
                            
            for t_data in parsed_raw_list:
                raw_curr = t_data.get("币别", t_data.get("币种", "")).strip()
                curr = normalize_currency(raw_curr)
                country = t_data.get("国家", "未知国家")
                ranks = {}
                for key, val in t_data.items():
                    if "交通费" in key and isinstance(val, (int, float, str)):
                        clean_rank = key.replace("交通费", "").strip()
                        ranks[clean_rank] = to_float(val)
                transport_standards_list.append({
                    "country": country,
                    "currency": curr,
                    "ranks": ranks,
                    "raw": t_data
                })

        rank_mapping_list = []
        if str_rank:
            clean_str_rank = str_rank.replace("；", ";").replace("：", ":")
            rank_matches = re.findall(r'单位职称:\s*(.*?)\s*;\s*标准职级:\s*(.*?)(?=\n|$)', clean_str_rank)
            for title, rank in rank_matches:
                rank_mapping_list.append({
                    "title": title.strip(),
                    "rank": rank.strip()
                })

        # ================= 3. 提取业务计算所需变量 =================
        global_warnings = [] 
        exchange_rates_dict = {}
        fallback_exchange_rate = None 
        exchange_list = var_1.get("exchange_rat", [])
        
        # 3.1 首选：从独立汇率表中提取
        if exchange_list and isinstance(exchange_list, list) and len(exchange_list) > 0:
            for er in exchange_list:
                if isinstance(er, dict):
                    raw_curr = er.get("foreign_currency", er.get("币种", "")).strip()
                    curr = normalize_currency(raw_curr)
                    rate_val = er.get("fixed_rata")
                    if rate_val not in [None, "", 0, 0.0]:
                        rate = to_float(rate_val)
                        if curr:
                            exchange_rates_dict[curr] = rate
                        if fallback_exchange_rate is None:
                            fallback_exchange_rate = rate 
        
        # 3.2 次选方案，如果汇率表缺失/不全，从预算分解表中抢救汇率
        budget_table = var_1.get("budget_breakdown_table", {})
        if isinstance(budget_table, dict):
            expense_rows = budget_table.get("expense_rows", [])
            if isinstance(expense_rows, list):
                for row in expense_rows:
                    if isinstance(row, dict):
                        row_rate = row.get("exchange_rate")
                        if row_rate not in [None, "", 0, 0.0]:
                            parsed_rate = to_float(row_rate)
                            
                            # 补充全局兜底汇率
                            if fallback_exchange_rate is None:
                                fallback_exchange_rate = parsed_rate
                            
                            # 如果该行包含外币结构(如usd_total)，说明该汇率为美元，安全绑定到字典中
                            row_total = row.get("row_total", {})
                            if isinstance(row_total, dict) and "usd_total" in row_total:
                                if "美元" not in exchange_rates_dict:
                                    exchange_rates_dict["美元"] = parsed_rate
        
        if not exchange_rates_dict and fallback_exchange_rate is None:
            global_warnings.append("未提取到任何有效的汇率数值（独立汇率表与预算表均无）。申请表中可能缺失汇率填报，计算结果仅供参考！")

        routes = var_1.get("travel_route_list", [])
        if not isinstance(routes, list): routes = []
        
        unique_cities = set()
        for route in routes:
            if isinstance(route, dict):
                city_name = route.get("city", "")
                if city_name:
                    unique_cities.add(city_name)
        intercity_count = max(0, len(unique_cities) - 1)

        unique_countries = set()
        for route in routes:
            if not isinstance(route, dict): continue
            
            country_name = route.get("country_region", route.get("country", "")).strip()
            days = to_float(route.get("stay_days", 0))
            
            if country_name and days > 0:
                unique_countries.add(country_name)
                
        airport_count = len(unique_countries) if unique_countries else 1

        personnel_list = var_1.get("personnel_list", [])
        if not isinstance(personnel_list, list): personnel_list = []
      
        for i, p in enumerate(personnel_list):
            if isinstance(p, dict):
                if i < len(rank_mapping_list):
                    p["匹配到的知识库职称"] = rank_mapping_list[i]["title"]
                    p["分配的标准职级"] = rank_mapping_list[i]["rank"]
                else:
                    p["匹配到的知识库职称"] = "超出检索数量，无结果"
                    p["分配的标准职级"] = "处级及以下"

        expense_details = var_1.get("expense_details_list", [])
        if not isinstance(expense_details, list): expense_details = []

        # ================= 3.5 全局人员统筹分配算法 =================
        unit_capacities = {detail.get("unit_name", ""): to_int(detail.get("num_people", 0)) for detail in expense_details if isinstance(detail, dict)}
        person_assigned_to = {}
        match_scores = []
        
        for p_idx, p in enumerate(personnel_list):
            if not isinstance(p, dict): continue
            p_unit_full = p.get("unit", "")
            clean_full = p_unit_full.replace("江西省", "省").replace("江西", "").replace("人民政府", "政府").replace("中共", "").replace("委", "")
            
            for unit_name in unit_capacities.keys():
                if not unit_name: continue
                
                if unit_name in p_unit_full:
                   score = 100 
                elif unit_name in clean_full:
                    score = 90  
                else:
                    set_full = set(clean_full)
                    set_unit = set(unit_name)
                    overlap = len(set_full & set_unit)
                    score = overlap / len(set_unit) if set_unit else 0
                
                match_scores.append((score, p_idx, unit_name))
                
        match_scores.sort(key=lambda x: x[0], reverse=True)
        for score, p_idx, unit_name in match_scores:
            if p_idx not in person_assigned_to and unit_capacities.get(unit_name, 0) > 0:
                if score > 0: 
                    person_assigned_to[p_idx] = unit_name
                    unit_capacities[unit_name] -= 1

        # ================= 4. 开始按单位进行循环计算 =================
        results = {}
        
        grand_totals = {
            "住宿费合计(元)": 0.0,
            "伙食费合计(元)": 0.0,
            "公杂费合计(元)": 0.0,
            "往返机场交通费合计(元)": 0.0,
            "国外城市间交通费合计(元)": 0.0
        }
        
        for detail in expense_details:
            if not isinstance(detail, dict): continue
            
            unit_name = detail.get("unit_name", "未知单位")
            num_people = to_int(detail.get("num_people", 0))
            
            if num_people <= 0:
                continue
                
            unit_matched_people = []
            for p_idx, p in enumerate(personnel_list):
                if p_idx in person_assigned_to and person_assigned_to[p_idx] == unit_name:
                    unit_matched_people.append(p)
                    
            unit_result = {
                "住宿费(元)": 0.0,
                "伙食费(元)": 0.0,
                "公杂费(元)": 0.0,
                "往返机场交通费(元)": 0.0, 
                "国外城市间交通费(元)": 0.0
            }

            city_details = []
            unit_warnings = [] 
            valid_route_index = 0 

            for route in routes:
                if not isinstance(route, dict): continue
                
                city = route.get("city", "")
                days = to_float(route.get("stay_days", 0))
                
                if days <= 0:
                    continue
                    
                city_std = {}
                if valid_route_index < len(allowance_standards_list):
                    city_std = allowance_standards_list[valid_route_index]
                valid_route_index += 1

                raw_city_currency = city_std.get("币种", city_std.get("币别", "")).strip()
                city_currency = normalize_currency(raw_city_currency)
                
                current_exchange_rate = 0.0
                if city_currency:
                    if city_currency in exchange_rates_dict:
                        current_exchange_rate = exchange_rates_dict[city_currency]
                    elif len(exchange_rates_dict) == 1 and fallback_exchange_rate is not None:
                        unit_warnings.append(f"食宿标准要求【{city_currency}】，但申请表提供的汇率币种不匹配，无法合规换算！")
                    else:
                        unit_warnings.append(f"缺少食宿标准所需的【{city_currency}】汇率配置！")
                else:
                    if fallback_exchange_rate is not None:
                        current_exchange_rate = fallback_exchange_rate
                    else:
                        unit_warnings.append(f"【{city}】标准未标明币种，且预算表无可用汇率。")

                acc_std = to_float(city_std.get("住宿费(每人每天)", 0.0))
                food_std = to_float(city_std.get("伙食费(每人每天)", 0.0))
                misc_std = to_float(city_std.get("公杂费(每人每天)", 0.0))
                
                unit_result["住宿费(元)"] += (acc_std * days) * num_people * current_exchange_rate
                unit_result["伙食费(元)"] += (food_std * days) * num_people * current_exchange_rate
                unit_result["公杂费(元)"] += (misc_std * days) * num_people * current_exchange_rate

                city_details.append({
                    "行程城市": city,
                    "按顺序分配的标准城市": city_std.get("城市", "未匹配(超出检索结果数量)"),
                    "停留天数": days,
                    "住宿标准_外币": acc_std,
                    "伙食标准_外币": food_std,
                    "公杂标准_外币": misc_std,
                    "应用币种": city_currency or "默认",
                    "应用汇率": current_exchange_rate
                })

            traffic_details = []
            total_airport_fee = 0.0
            total_intercity_fee = 0.0
            
            target_countries = unique_countries if unique_countries else ["未匹配(默认兜底)"]
            
            # 预定义欧元区国家名单（解决字面不匹配的问题，替代宽泛的就高借用）
            eurozone_countries = ["奥地利", "比利时", "克罗地亚", "塞浦路斯", "爱沙尼亚", "芬兰", 
                                  "法国", "德国", "希腊", "爱尔兰", "意大利", "拉脱维亚", "立陶宛", 
                                  "卢森堡", "马耳他", "荷兰", "葡萄牙", "斯洛伐克", "斯洛文尼亚", "西班牙"]
            
            for i in range(num_people):
                if i < len(unit_matched_people):
                    p_obj = unit_matched_people[i]
                    p_name = p_obj.get("name", f"人员{i+1}")
                    p_title_actual = p_obj.get("job_title", "未知") 
                    p_title_kb = p_obj.get("匹配到的知识库职称", "未知") 
                    p_rank = p_obj.get("分配的标准职级", "处级及以下")
                else:
                    p_name = f"未匹配/非实名人员{i+1}"
                    p_title_actual = "无提取数据"
                    p_title_kb = "无提取数据"
                    p_rank = "处级及以下" 

                # ================= 1. 往返机场费计算（去掉就高借用，改为精准匹配+欧元区映射） =================
                person_airport_fee = 0.0
                airport_calc_records = [] 
                
                for u_country in target_countries:
                    country_std = 0.0
                    country_curr = ""
                    matched_rule_name = ""
                    
                    # 1.1 尝试对该国家进行字面精准匹配（如 "挪威" -> "挪威"）
                    if transport_standards_list:
                        for t_std in transport_standards_list:
                            if u_country in t_std["country"] or t_std["country"] in u_country:
                                country_curr = normalize_currency(t_std["currency"])
                                matched_rule_name = t_std["country"]
                                for std_rank, amount in t_std["ranks"].items():
                                    if std_rank in p_rank or p_rank in std_rank:
                                        country_std = amount
                                        break
                                break
                    
                    # 1.2 如果字面没匹配上，但属于欧元区国家，专门去知识库找“欧元区”的标准
                    if not country_std and any(euro_c in u_country for euro_c in eurozone_countries):
                        if transport_standards_list:
                            for t_std in transport_standards_list:
                                if "欧元区" in t_std["country"]:
                                    country_curr = normalize_currency(t_std["currency"])
                                    matched_rule_name = "欧元区(定向映射)"
                                    for std_rank, amount in t_std["ranks"].items():
                                        if std_rank in p_rank or p_rank in std_rank:
                                            country_std = amount
                                            break
                                    break
                        
                    # 1.3 【彻底移除同行程借用】如果还是没匹配到，直接走底层独联体兜底标准
                    if not country_std:
                        country_curr = "美元"
                        matched_rule_name = "未匹配(使用独联体兜底)"
                        if "省" in p_rank: country_std = 400.0
                        elif "厅" in p_rank: country_std = 300.0
                        else: country_std = 200.0
                        
                    # 1.4 确定汇率
                    country_rate = 0.0
                    if country_curr in exchange_rates_dict:
                        country_rate = exchange_rates_dict[country_curr]
                    elif fallback_exchange_rate is not None:
                        country_rate = fallback_exchange_rate
                    else:
                        country_rate = 1.0
                    
                    # 1.5 累加该国的机场费并留痕
                    person_airport_fee += country_std * country_rate * 1.0
                    airport_calc_records.append(f"{u_country}: {country_std}{country_curr}×{country_rate}")

                total_airport_fee += person_airport_fee
                
                # ================= 2. 城间交通费计算（保留原取最高标准算基数的逻辑） =================
                traffic_standard_max = 0.0
                transport_currency_max = "美元"
                trans_exchange_rate_max = fallback_exchange_rate if fallback_exchange_rate else 1.0
                matched_country_max = "未匹配(使用兜底)"

                if transport_standards_list:
                    max_rmb_value = -1.0
                    for t_std in transport_standards_list:
                        temp_curr = normalize_currency(t_std["currency"])
                        temp_country = t_std["country"]
                        temp_std = 0.0
                        
                        for std_rank, amount in t_std["ranks"].items():
                            if std_rank in p_rank or p_rank in std_rank:
                                temp_std = amount
                                break
                        
                        if temp_std > 0:
                            temp_rate = exchange_rates_dict.get(temp_curr, fallback_exchange_rate or 1.0)
                            temp_rmb = temp_std * temp_rate
                            if temp_rmb > max_rmb_value:
                                max_rmb_value = temp_rmb
                                traffic_standard_max = temp_std
                                transport_currency_max = temp_curr
                                matched_country_max = temp_country
                                trans_exchange_rate_max = temp_rate
                
                if not traffic_standard_max:
                    if "省" in p_rank: traffic_standard_max = 400.0
                    elif "厅" in p_rank: traffic_standard_max = 300.0
                    else: traffic_standard_max = 200.0

                person_intercity_fee = traffic_standard_max * trans_exchange_rate_max * intercity_count
                total_intercity_fee += person_intercity_fee
                
                # 记录明细供审计代码2使用
                traffic_details.append({
                    "姓名": p_name,
                    "人员职级": p_rank,
                    "机场费核算依据": f"累加各国: {', '.join(airport_calc_records)}",
                    "城间费核算国家": matched_country_max,
                    "城间费标准_外币": traffic_standard_max,
                    "城间费应用汇率": trans_exchange_rate_max
                })

            unit_result["往返机场交通费(元)"] = total_airport_fee
            unit_result["国外城市间交通费(元)"] = total_intercity_fee

            for key in ["住宿费(元)", "伙食费(元)", "公杂费(元)", "往返机场交通费(元)", "国外城市间交通费(元)"]:
                val = round(to_float(unit_result[key]), 2)
                unit_result[key] = val
                grand_totals[key.replace("(元)", "合计(元)")] += val
            
            dedup_warnings = list(set(unit_warnings))
            
            unit_result["计算参数与依据"] = {
                "异常警示": dedup_warnings, 
                "单位核定人数": num_people,
                "往返机场次数": airport_count, 
                "城间交通次数": intercity_count,
                "人员交通费计算明细": traffic_details,
                "城市行程与标准明细": city_details
            }
                    
            results[unit_name] = unit_result

        # ================= 5. 返回 Dify 要求的结构 =================
        if not results:
            results = {"系统提示": "未生成有效单位的计算数据。请检查原始提取数据。"}
            if global_warnings:
                results["全局异常警示"] = global_warnings
            return {
                "detail_results": json.dumps(results, ensure_ascii=False), 
                "summary_text": results  
            }
            
        for k, v in grand_totals.items():
            grand_totals[k] = round(v, 2)
        results["全局费用汇总"] = grand_totals
        if global_warnings:
            results["全局异常警示"] = global_warnings
            
        return {
            "detail_results": json.dumps(results, ensure_ascii=False), 
            "summary_text": results  
        }

    except Exception as e:
        error_msg = str(e)
        if "阻断性错误" not in error_msg:
            error_msg = f"代码内部异常：{str(e)}\n堆栈：{traceback.format_exc()}"
            
        return {
            "detail_results": error_msg,
            "summary_text": {
                "审计阻断": "是",
                "错误原因": error_msg,
                "处理建议": "严重异常崩溃，请检查输入变量结构。"
            }
        }
