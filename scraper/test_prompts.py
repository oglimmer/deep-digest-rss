"""Wiring tests for the AI prompts. No network, no API calls.
Run: cd scraper && bin/python -m unittest test_prompts -v
"""
import json
import os
import unittest
from unittest.mock import MagicMock, patch

os.environ.setdefault("NO_ENV_FILE", "1")
os.environ.setdefault("URL", "http://test")
os.environ.setdefault("MODEL", "test-model")
os.environ.setdefault("SCRAPER_API_KEY", "test")

import create_tag_groups
import generate_ai_interest
import generate_ai_summary
from tags import CATEGORY_TAGS, VALID_TAGS


def fake_openai(reply):
    """Return (OpenAI class mock, create mock) whose create() answers with reply."""
    create = MagicMock()
    create.return_value.choices = [MagicMock(message=MagicMock(content=reply))]
    client = MagicMock()
    client.chat.completions.create = create
    return MagicMock(return_value=client), create


class TagsTest(unittest.TestCase):
    def test_every_tag_is_in_exactly_one_category(self):
        self.assertEqual(len(VALID_TAGS), len(set(VALID_TAGS)))


class SummaryPromptTest(unittest.TestCase):
    def test_page_is_data_in_user_message_and_tags_are_an_enum(self):
        openai, create = fake_openai("{}")
        with patch.object(generate_ai_summary, "OpenAI", openai), \
                patch.object(generate_ai_summary, "count_tokens", return_value=True):
            generate_ai_summary.chatgpt("PAGE-CONTENT")

        kwargs = create.call_args.kwargs
        system, user = kwargs["messages"]
        self.assertNotIn("PAGE-CONTENT", system["content"])
        self.assertIn("<seite>\nPAGE-CONTENT\n</seite>", user["content"])
        schema = kwargs["response_format"]["json_schema"]["schema"]
        self.assertEqual(schema["properties"]["tags"]["items"]["enum"], VALID_TAGS)


class InterestTest(unittest.TestCase):
    def run_interest(self, score, headlines=("H1", "H2")):
        news = {"id": 7, "title": "T", "text": "X"}
        with patch.object(generate_ai_interest, "retrieve_news", return_value=news), \
                patch.object(generate_ai_interest, "retrieve_relevant_top_headlines", return_value=list(headlines)), \
                patch.object(generate_ai_interest, "ask_ai_relevance_flag",
                             return_value=json.dumps({"reason": "r", "score": score})) as ask, \
                patch.object(generate_ai_interest, "push_relevance_flag") as push:
            generate_ai_interest.generate_interest(1)
        return ask, push

    def test_score_4_or_more_flags_the_news(self):
        for score in (4, 5):
            _, push = self.run_interest(score)
            push.assert_called_once_with(7)

    def test_score_below_4_does_not_flag(self):
        _, push = self.run_interest(3)
        push.assert_not_called()

    def test_no_voted_headlines_skips_the_ai(self):
        ask, push = self.run_interest(5, headlines=())
        ask.assert_not_called()
        push.assert_not_called()

    def test_headlines_are_one_per_line(self):
        openai, create = fake_openai("{}")
        with patch.object(generate_ai_interest, "OpenAI", openai):
            generate_ai_interest.ask_ai_relevance_flag_chatgpt("X", "T", ["H1", "H2"])
        user = create.call_args.kwargs["messages"][1]["content"]
        self.assertIn("- H1\n- H2", user)


class TagGroupsTest(unittest.TestCase):
    def test_schema_has_fixed_categories_and_result_is_patched(self):
        groups = {c: [] for c in CATEGORY_TAGS}
        openai, create = fake_openai(json.dumps(groups))
        get = MagicMock(status_code=200, json=MagicMock(return_value=["Politik", "Politik"]))
        with patch.object(create_tag_groups, "OpenAI", openai), \
                patch.object(create_tag_groups.requests, "get", return_value=get), \
                patch.object(create_tag_groups.requests, "patch",
                             return_value=MagicMock(status_code=200)) as patch_call:
            create_tag_groups.create_tag_groups()

        schema = create.call_args.kwargs["response_format"]["json_schema"]["schema"]
        self.assertEqual(schema["required"], list(CATEGORY_TAGS))
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(patch_call.call_args.kwargs["json"], {"tags": groups})


if __name__ == "__main__":
    unittest.main()
