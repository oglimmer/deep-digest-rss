
import sys
import requests
import json
from openai import OpenAI, BadRequestError
import config
from loguru import logger

def retrieve_news(feed_item_to_process_id):
    response = requests.get(f"{config.URL}/api/v1/news/by-ref/{feed_item_to_process_id}", headers=config.AUTH_HEADERS, auth=config.AUTH_BASIC, timeout=30)
    if response.status_code != 200:
        logger.error(f"Call to news-api failed. {response.status_code}: {response.text}")
        raise Exception(f"Call to news-api failed. {response.status_code}: {response.text}")
    return response.json()


def retrieve_relevant_top_headlines(user_id):
    response = requests.get(f"{config.URL}/api/v1/user/{user_id}/voted-news?hours=1344&max=7", headers=config.AUTH_HEADERS, auth=config.AUTH_BASIC, timeout=30)
    if response.status_code != 200:
        logger.error(f"Call to news-api failed. {response.status_code}: {response.text}")
        raise Exception(f"Call to news-api failed. {response.status_code}: {response.text}")
    return response.json()


def push_relevance_flag(news_id):
    data = {"tagsToAdd": ["Interessant"]}
    response = requests.patch(f"{config.URL}/api/v1/news/{news_id}", headers=config.AUTH_HEADERS, auth=config.AUTH_BASIC, json=data, timeout=30)
    if response.status_code != 200:
        logger.error(f"Call to news-api failed. {response.status_code}: {response.text}")
        raise Exception(f"Call to news-api failed. {response.status_code}: {response.text}")
    return response.json()

def ask_ai_relevance_flag(text, title, top_headlines):
    if config.GENERATION_ENGINE == "chatgpt":
        return ask_ai_relevance_flag_chatgpt(text, title, top_headlines)
    else:
        raise Exception(f"Invalid generation engine specified: {config.GENERATION_ENGINE}")

def ask_ai_relevance_flag_chatgpt(text, title, top_headlines):
    client = OpenAI(
        api_key=config.API_KEY,
    )
    try:
        response = create_interest(client, text, title, top_headlines)
    except BadRequestError as e:
        logger.error(f"OpenAI rejected the interest request. Check MODEL and the JSON schema: {e}")
        raise
    return response.choices[0].message.content


def create_interest(client, text, title, top_headlines):
    return client.chat.completions.create(
        model=config.MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Du bewertest, ob eine Nachricht zu den Interessen eines Lesers passt. "
                    "Die Interessen zeigen sich an den Überschriften, die der Leser zuletzt positiv bewertet hat.\n\n"
                    "Skala für \"score\":\n"
                    "5 = gleiches Thema wie mindestens eine der Überschriften\n"
                    "4 = eng verwandtes Thema, der Leser will das sehr wahrscheinlich lesen\n"
                    "3 = gleiches grobes Gebiet, aber anderer Schwerpunkt\n"
                    "2 = nur entfernt verwandt\n"
                    "1 = kein Bezug\n\n"
                    "Schreibe zuerst in \"reason\" einen kurzen Satz, welche Überschrift passt und warum. Gib dann den Score."
                )
            },
            {
                "role": "user",
                "content": (
                    "Überschriften, die der Leser positiv bewertet hat:\n"
                    + "\n".join(f"- {h}" for h in top_headlines)
                    + f"\n\nZu bewertende Nachricht:\n<nachricht>\n{title}\n\n{text}\n</nachricht>"
                )
            }
        ],
        stream=False,
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "news_interest",
                "strict": True,
                "schema": {
                    "type": "object",
                    "properties": {
                        "reason": {"type": "string"},
                        "score": {"type": "integer", "enum": [1, 2, 3, 4, 5]}
                    },
                    "required": ["reason", "score"],
                    "additionalProperties": False
                }
            }
        },
    )



def generate_interest(feed_item_to_process_id):
    news = retrieve_news(feed_item_to_process_id)

    logger.info(f"Generating interest flag for {news.get('id')}")

    USER_ID = "1"
    top_headlines = retrieve_relevant_top_headlines(USER_ID)
    if not top_headlines:
        logger.info("No relevant news found, skipping relevance flag generation")
        return

    relevance_flag = ask_ai_relevance_flag(news.get("text"), news.get("title"), top_headlines)

    try:
        relevance_flag_json = json.loads(relevance_flag)
    except json.JSONDecodeError as e:
        logger.error("Failed to parse relevance_flag as JSON", e)
        raise e

    score = relevance_flag_json.get("score", 0)
    logger.info(f"Detected interest score {score} for {news.get('id')}: {relevance_flag_json.get('reason')}")
    if score >= 4:
        logger.info(f"Tagging {news.get('id')} as 'Interessant' (score {score} >= 4)")
        push_relevance_flag(news.get("id"))
