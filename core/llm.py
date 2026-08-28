import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI


# 加载环境变量
load_dotenv()


# 初始化模型

llm = ChatOpenAI(

    model=os.getenv(
        "MODEL_NAME"
    ),

    api_key=os.getenv(
        "API_KEY"
    ),

    base_url=os.getenv(
        "BASE_URL"
    ),

    temperature=0.3

)


if __name__ == "__main__":

    response = llm.invoke(
        "你好，请介绍一下自己"
    )

    print(
        response.content
    )