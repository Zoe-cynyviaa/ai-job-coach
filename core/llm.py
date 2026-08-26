import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI


# Project root
BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

ENV_PATH = os.path.join(
    BASE_DIR,
    ".env"
)

# Load environment variables from project root
load_dotenv(ENV_PATH)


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
        "Hello, briefly introduce yourself."
    )

    print(
        response.content
    )