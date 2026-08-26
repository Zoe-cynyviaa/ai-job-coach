import re


def extract_score(text):

    match = re.search(
        r'总评分.*?\*\*(\d+)/100\*\*',
        text,
        re.S
    )


    if match:
        return int(
            match.group(1)
        )

    return None