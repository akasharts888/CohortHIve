import re


def sanitize_json_like_string(text: str) -> str:
    # Strip out tags like <tool-use> or Markdown fences
    text = re.sub(r"<[^>]+>", "", text)
    text = text.strip().removeprefix("```json").removesuffix("```").strip()

    lines = text.splitlines()
    joined = " ".join(line.strip() for line in lines)

    return joined
