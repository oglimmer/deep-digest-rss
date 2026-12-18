
import json
import requests
from openai import OpenAI, BadRequestError
import config
from tags import CATEGORY_TAGS
from loguru import logger

def create_tag_groups():
    # GET tag groups from /api/v1/tag-group/raw
    raw_url = f"{config.URL}/api/v1/tag-group/raw"
    response = requests.get(raw_url, headers=config.AUTH_HEADERS, auth=config.AUTH_BASIC, timeout=30)
    if response.status_code != 200:
        raise RuntimeError(f"An unexpected HTTP status code was returned from {raw_url}: {response.status_code}")

    tag_groups = response.json()  # may repeat a tag once per news item
    tag_list = "\n".join(f"- {t}" for t in tag_groups)

    question = (
        "Ordne die folgenden Tags von heutigen Nachrichten den festen Kategorien zu.\n\n"
        "Vorgabe, welche bekannten Tags in welche Kategorie gehören:\n"
        f"{json.dumps(CATEGORY_TAGS, ensure_ascii=False)}\n\n"
        "Regeln:\n"
        "- Ordne jeden verschiedenen Tag genau einer Kategorie zu. Bekannte Tags kommen in ihre vorgegebene Kategorie.\n"
        "- Unbekannte Tags kommen in die inhaltlich passendste Kategorie.\n"
        "- Gib jeden Tag in einer Kategorie nur einmal aus, in der exakten Schreibweise aus der Liste.\n"
        "- Hat eine Kategorie mehr als 15 Tags, behalte die 15, die in der Liste am häufigsten vorkommen.\n"
        "- Eine Kategorie ohne Tags bekommt ein leeres Array.\n\n"
        f"Tags (Wiederholungen zeigen, wie oft ein Tag vorkommt):\n{tag_list}"
    )

    client = OpenAI(
        api_key=config.API_KEY,
    )
    try:
        response = client.chat.completions.create(
            model=config.MODEL,
            messages=[{"role": "user", "content": question}],
            stream=False,
            response_format={
                "type": "json_schema",
                "json_schema": {
                    "name": "tag_groups",
                    "strict": True,
                    "schema": {
                        "type": "object",
                        "properties": {c: {"type": "array", "items": {"type": "string"}} for c in CATEGORY_TAGS},
                        "required": list(CATEGORY_TAGS),
                        "additionalProperties": False
                    }
                }
            },
        )
    except BadRequestError as e:
        logger.error(f"OpenAI rejected the tag-group request. Check MODEL and the JSON schema: {e}")
        raise
    gen_result = response.choices[0].message.content

    logger.info(f"Generated tags: {gen_result}")

    # PATCH the /api/v1/tag-group endpoint with the processed tags
    patch_url = f"{config.URL}/api/v1/tag-group"
    try:
        tags_json = json.loads(gen_result)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Failed to parse gen_result as JSON: {e}")

    patch_payload = {"tags": tags_json}
    r_patch = requests.patch(patch_url, headers=config.AUTH_HEADERS, auth=config.AUTH_BASIC, json=patch_payload, timeout=30)
    if r_patch.status_code not in (200, 304):
        raise RuntimeError(f"An unexpected HTTP status code was returned from {patch_url}: {r_patch.status_code}")

    logger.info(f"Patch response status: {r_patch.status_code}")
