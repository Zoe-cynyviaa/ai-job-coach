import os
import base64

from dotenv import load_dotenv
from openai import OpenAI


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
    Convert local image to base64.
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
    Analyze a local image with a vision-capable model.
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

    return (
        response
        .choices[0]
        .message
        .content
    )


