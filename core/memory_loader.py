import os


# ============================
# Memory路径配置
# ============================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)


MEMORY_DIR = os.path.join(
    BASE_DIR,
    "memory"
)


# ============================
# 基础读取函数
# ============================

def read_markdown(path):
    """
    读取markdown文件
    """

    if not os.path.exists(path):
        return ""

    with open(
        path,
        "r",
        encoding="utf-8"
    ) as f:
        return f.read()



# ============================
# Core Memory
# ============================

def load_profile():
    """
    加载个人画像
    """

    path = os.path.join(
        MEMORY_DIR,
        "core",
        "profile.md"
    )

    return read_markdown(path)



def load_skills():
    """
    加载技能矩阵
    """

    path = os.path.join(
        MEMORY_DIR,
        "core",
        "skills.md"
    )

    return read_markdown(path)



def load_career_goal():
    """
    加载职业目标
    """

    path = os.path.join(
        MEMORY_DIR,
        "core",
        "career_goal.md"
    )

    return read_markdown(path)



# ============================
# Project Memory
# ============================

def load_projects():

    projects_dir = os.path.join(
        MEMORY_DIR,
        "projects"
    )


    results = []


    if not os.path.exists(projects_dir):
        return ""


    for filename in os.listdir(projects_dir):

        if filename.endswith(".md"):

            content = read_markdown(
                os.path.join(
                    projects_dir,
                    filename
                )
            )

            results.append(
                f"""
========
项目文件:
{filename}

{content}
========
"""
            )


    return "\n".join(results)



# ============================
# Interview Memory
# ============================

def load_interviews():

    interview_dir = os.path.join(
        MEMORY_DIR,
        "interviews"
    )


    results = []


    if not os.path.exists(interview_dir):
        return ""


    for filename in os.listdir(interview_dir):

        if filename.endswith(".md"):

            content = read_markdown(
                os.path.join(
                    interview_dir,
                    filename
                )
            )


            results.append(
                f"""
========
面试记录:
{filename}

{content}
========
"""
            )


    return "\n".join(results)



# ============================
# 总Memory
# ============================

def load_career_memory():

    """
    加载完整职业记忆
    """

    memory = {

        "profile":
            load_profile(),

        "skills":
            load_skills(),

        "career_goal":
            load_career_goal(),

        "projects":
            load_projects(),

        "interviews":
            load_interviews()

    }


    return memory



# ============================
# 测试
# ============================

if __name__ == "__main__":


    memory = load_career_memory()


    for key,value in memory.items():

        print(
            "\n\n==========",
            key,
            "=========="
        )

        print(
            value[:500]
        )