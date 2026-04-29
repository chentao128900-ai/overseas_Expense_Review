"""Generated from Dify code node 1772534300252: 查询聚合."""

import json

def main(rank_data: list[dict], allowance_data: list[dict], transport_data: list[dict]):
    
    def format_result(data_list, label):
        if not data_list:
            return f"⚠️ 【{label}】: 无数据"
        
        text_blocks = []
        
        # 遍历列表中的每一项
        for i, item in enumerate(data_list):
            
            # =======================================================
            # 核心修复逻辑：智能识别数据结构
            # =======================================================
            chunks = []
            
            # 1. 你的情况：Item 直接就是检索到的片段 (有 content 和 metadata)
            if isinstance(item, dict) and "content" in item:
                chunks = [item]
                
            # 2. 标准情况：Item 是个包装器，里面包含 output 数组
            elif isinstance(item, dict) and "output" in item:
                chunks = item.get("output", [])
                
            # 3. 其他情况：Item 本身就是列表
            elif isinstance(item, list):
                chunks = item

            # =======================================================
            # 格式化输出
            # =======================================================
            segment_str = f"🔹 第 {i+1} 条记录 ({label})"
            
            if not chunks:
                segment_str += "\n   (未检索到匹配结果)"
            else:
                for chunk in chunks:
                    # 获取内容，防止为空
                    content = chunk.get("content", "").strip()
                    # 获取元数据，防止 metadata 字段本身为 None
                    meta = chunk.get("metadata") or {}

                    # 安全获取分数，设默认值
                    score = meta.get("score", 0)
                    
                    # 拼接证据：[来源](分数) 内容
                    # 我保留了完整内容，如果你觉得太长，可以将 content 改为 content[:100] + "..."
                    segment_str += f"\n  (匹配度:{score:.2f})\n   {content}"
            
            text_blocks.append(segment_str)

        return "\n\n".join(text_blocks)

    return {
        "str_rank": format_result(rank_data, "职级标准"),
        "str_allowance": format_result(allowance_data, "食宿标准"),
        "str_transport": format_result(transport_data, "交通标准")
    }
