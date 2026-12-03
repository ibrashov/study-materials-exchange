"""Gemini retry/fallback in chatbot._generate. No network: httpx.post and time.sleep are mocked."""
import unittest
from unittest import mock

import httpx

from backend.app.core.config import settings
from backend.app.services import chatbot

BODY = {'contents': [{'role': 'user', 'parts': [{'text': 'hi'}]}]}


def reply(status, text='ok'):
    response = mock.Mock(status_code=status)
    response.json.return_value = {'candidates': [{'content': {'parts': [{'text': text}]}}]}
    return response


class GeminiRetry(unittest.TestCase):
    def setUp(self):
        for name, value in (('gemini_api_key', 'AQ.test-key'), ('gemini_model', 'main-model'),
                            ('gemini_fallback_model', 'lite-model')):
            patcher = mock.patch.object(settings, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        sleeper = mock.patch('backend.app.services.chatbot.time.sleep')
        self.sleep = sleeper.start()
        self.addCleanup(sleeper.stop)

    def run_generate(self, responses):
        with mock.patch('backend.app.services.chatbot.httpx.post', side_effect=responses) as post:
            return chatbot._generate(dict(BODY)), post

    def test_retries_503_then_succeeds_on_main_model(self):
        parts, post = self.run_generate([reply(503), reply(503), reply(200, 'done')])
        self.assertEqual(parts, [{'text': 'done'}])
        self.assertEqual(post.call_count, 3)
        self.assertTrue(all('main-model' in call.args[0] for call in post.call_args_list))
        self.assertEqual([c.args[0] for c in self.sleep.call_args_list], [1, 2])

    def test_falls_back_to_lighter_model_after_three_failures(self):
        parts, post = self.run_generate([reply(503), reply(429), reply(500), reply(200, 'lite')])
        self.assertEqual(parts, [{'text': 'lite'}])
        self.assertIn('main-model', post.call_args_list[2].args[0])
        self.assertIn('lite-model', post.call_args_list[3].args[0])

    def test_network_error_is_retried(self):
        parts, post = self.run_generate([httpx.ConnectTimeout('x'), reply(200, 'back')])
        self.assertEqual(parts, [{'text': 'back'}])
        self.assertEqual(post.call_count, 2)

    def test_gives_up_after_five_tries_with_friendly_error(self):
        with mock.patch('backend.app.services.chatbot.httpx.post', side_effect=[reply(503)] * 5) as post:
            with self.assertRaises(chatbot.ChatbotError) as raised:
                chatbot._generate(dict(BODY))
        self.assertEqual(post.call_count, 5)
        self.assertEqual(raised.exception.status, 503)
        self.assertIn('busy', raised.exception.message)
        self.assertNotIn('AQ.test-key', raised.exception.message)

    def test_non_retryable_status_stops_immediately(self):
        with mock.patch('backend.app.services.chatbot.httpx.post', side_effect=[reply(401)]) as post:
            with self.assertRaises(chatbot.ChatbotError):
                chatbot._generate(dict(BODY))
        self.assertEqual(post.call_count, 1)


if __name__ == '__main__':
    unittest.main()
