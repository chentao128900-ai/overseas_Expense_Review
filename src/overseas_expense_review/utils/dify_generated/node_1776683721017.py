"""Generated from Dify code node 1776683721017: 凭证清洗."""

import json
import re

def main(text):
    """
    Dify 代码节点入口
    入参:
        text: 上游大模型输出的文本，可能是：
              1. JSON 字符串，格式如 {"text": "..."}
              2. 普通字符串
    返回:
        dict，供 Dify 下游节点使用
    """

    def extract_text_field(raw_text):
        raw_text = str(raw_text).strip()

        # 情况1：整体就是 JSON
        try:
            obj = json.loads(raw_text)
            if isinstance(obj, dict) and "text" in obj:
                return str(obj["text"])
        except Exception:
            pass

        # 情况2：文本里包了一层 ```json ... ```
        match = re.search(r"```json\s*(\{.*?\})\s*```", raw_text, flags=re.S)
        if match:
            try:
                obj = json.loads(match.group(1))
                if isinstance(obj, dict) and "text" in obj:
                    return str(obj["text"])
            except Exception:
                pass

        # 情况3：直接就是原始文本
        return raw_text

    def normalize_text(content):
        content = content.replace("\r\n", "\n").replace("\r", "\n")
        content = content.replace("\ufeff", "")
        return content.strip()

    def extract_structured_section(content):
        # 优先保留“### 凭证结构化清单 ###”开始后的全部内容
        match = re.search(r"(###\s*凭证结构化清单\s*###.*)$", content, flags=re.S)
        if match:
            return match.group(1).strip()

        # 兜底：如果没有标题，则从第一个“--- 凭证 x ---”开始截取
        match = re.search(r"(?=---\s*凭证\s*\d+\s*---)", content, flags=re.S)
        if match:
            return content[match.start():].strip()

        # 再兜底：去掉 think 段后返回
        content = re.sub(r"#think#.*?#think#", "", content, flags=re.S)
        return content.strip()

    def post_clean(content):
        # 删除残留 think 段
        content = re.sub(r"#think#.*?#think#", "", content, flags=re.S)

        # 删除标题下可能存在的说明文字
        content = re.sub(
            r"`[^`\n]*请严格按照以下\s*Markdown\s*格式输出[^`\n]*`\n*",
            "",
            content,
            flags=re.I
        )

        # 压缩多余空行
        content = re.sub(r"\n{3,}", "\n\n", content)

        return content.strip()

    raw_content = extract_text_field(text)
    raw_content = normalize_text(raw_content)
    cleaned_content = extract_structured_section(raw_content)
    cleaned_content = post_clean(cleaned_content)

    return {
        "result": cleaned_content
    }
