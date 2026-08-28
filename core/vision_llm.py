# core/vision_llm.py

import os
import base64

from dotenv import load_dotenv
from openai import OpenAI


# 加载环境变量
load_dotenv()


# 初始化 DeepSeek Client

client = OpenAI(

    api_key=os.getenv(
        "API_KEY"
    ),

    base_url=os.getenv(
        "BASE_URL"
    )

)


VISION_MODEL = os.getenv(
    "VISION_MODEL_NAME"
)



def encode_image(image_path):

    """
    Convert local image to base64
    """

    with open(
        image_path,
        "rb"
    ) as f:

        image_data = base64.b64encode(
            f.read()
        ).decode(
            "utf-8"
        )


    return (
        f"data:image/png;base64,{image_data}"
    )



def analyze_image(
    image_path,
    prompt
):

    """
    Analyze image with vision model

    Args:
        image_path:
            local image path

        prompt:
            instruction for model

    Returns:
        text response
    """


    image_data = encode_image(
        image_path
    )


    response = client.chat.completions.create(

        model=VISION_MODEL,

        messages=[

            {

                "role": "user",

                "content": [

                    {

                        "type": "text",

                        "text": prompt

                    },

                    {

                        "type": "image_url",

                        "image_url": {

                            "url": image_data

                        }

                    }

                ]

            }

        ]

    )


    return response.choices[0].message.content



if __name__ == "__main__":

    result = analyze_image(

        "test.png",

        """
        请识别这张JD截图。

        提取：

        公司名称

        岗位名称

        岗位职责

        任职要求

        技能关键词
        """

    )


    print(result)