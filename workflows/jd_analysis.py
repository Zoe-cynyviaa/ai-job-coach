import os
import json

from core.memory_loader import load_career_memory
from core.llm import llm


# =========================================================
# 基础路径
# =========================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

PROMPT_PATH = os.path.join(
    BASE_DIR,
    "prompts",
    "jd_analysis_prompt.md"
)


# =========================================================
# Prompt加载
# =========================================================

def load_prompt():

    with open(
        PROMPT_PATH,
        "r",
        encoding="utf-8"
    ) as f:

        return f.read()

# =========================================================
# JD分析
# =========================================================

def analyze_jd(jd_json):

    """
    JD岗位匹配分析 Workflow

    输入：
        jd_json
        由 jd_parser.py 生成的结构化JD

    输出：
        岗位分析报告文本
    """

    # -----------------------------------------------------
    # 1. 加载 Career Memory
    # -----------------------------------------------------

    memory = load_career_memory()

    memory_text = "\n\n".join(
        [
            f"""## {key}

{value}
"""
            for key, value in memory.items()
        ]
    )


    # -----------------------------------------------------
    # 2. JD转换为JSON文本
    # -----------------------------------------------------

    jd_text = json.dumps(
        jd_json,
        ensure_ascii=False,
        indent=2
    )


    # -----------------------------------------------------
    # 3. 加载 Prompt
    # -----------------------------------------------------

    prompt = load_prompt()


    # -----------------------------------------------------
    # 4. 填充 Prompt
    #
    # 注意：
    # 不使用 .format()
    # 防止 Prompt 中 JSON 的 {} 被误识别
    # -----------------------------------------------------

    final_prompt = (
        prompt
        .replace(
            "{jd}",
            jd_text
        )
        .replace(
            "{career_memory}",
            memory_text
        )
    )


    # -----------------------------------------------------
    # 5. 调用 LLM
    # -----------------------------------------------------

    response = llm.invoke(
        final_prompt
    )


    return response.content


# =========================================================
# 单独测试
# =========================================================

if __name__ == "__main__":

    test_jd = {

        "company": "测试公司",

        "position": "AI产品实习生",

        "location": "深圳",

        "responsibilities": [
            "用户需求分析",
            "AI产品功能设计",
            "项目推进"
        ],

        "requirements": [
            "熟悉AI产品",
            "具备用户研究能力"
        ],

        "skills": [
            "AI",
            "PRD",
            "用户研究"
        ]

    }

    result = analyze_jd(
        test_jd
    )

    print(
        "\n====== JD分析结果 ======\n"
    )

    print(
        result
    )