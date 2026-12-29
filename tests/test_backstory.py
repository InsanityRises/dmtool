import os
import unittest
from unittest.mock import MagicMock, patch
import backstory

class TestGetClient(unittest.TestCase):

    @patch("backstory.OpenAI")
    def test_get_client_with_provided_api_key(self, mock_openai):
        client = backstory.get_client("test-api-key")
        mock_openai.assert_called_once_with(api_key="test-api-key", base_url=backstory.BASE_URL)
        self.assertEqual(client, mock_openai.return_value)

    @patch("backstory.OpenAI")
    @patch.dict(os.environ, {"OPENROUTER_API_KEY": "environment-key"})
    def test_get_client_with_environment_key(self, mock_openai):
        client = backstory.get_client()
        mock_openai.assert_called_once_with(api_key="environment-key", base_url=backstory.BASE_URL)
        self.assertEqual(client, mock_openai.return_value)

    @patch.dict(os.environ, {}, clear=True)
    def test_get_client_without_api_key(self):
        with self.assertRaises(RuntimeError) as context:
            backstory.get_client()
        self.assertEqual(str(context.exception), "Missing OPENROUTER_API_KEY. Add it to your .env file.")

class TestCheckOpenAIAPIKey(unittest.TestCase):

    @patch("backstory.get_client")
    def test_valid_api_key(self, mock_get_client):
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        result = backstory.check_openai_api_key("valid-key")
        self.assertTrue(result)
        mock_get_client.assert_called_once_with("valid-key")
        mock_client.models.list.assert_called_once()

    def test_invalid_api_key(self):
        class TestAuthError(Exception):
            pass
        mock_client = MagicMock()
        mock_client.models.list.side_effect = TestAuthError()
        with patch("backstory.AuthenticationError", TestAuthError):
            with patch("backstory.get_client", return_value=mock_client):
                result = backstory.check_openai_api_key("invalid-key")
        self.assertFalse(result)
        mock_client.models.list.assert_called_once()

class TestGenerateBackstory(unittest.TestCase):

    @patch("backstory.get_client")
    def test_generate_backstory(self, mock_get_client):
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        expected_story = "A wandering ranger from the northern lands."
        mock_response = MagicMock()
        mock_response.choices[0].message.content = expected_story
        mock_client.chat.completions.create.return_value = mock_response
        result = backstory.generate_backstory("Aragorn", "Human")
        self.assertEqual(result, expected_story)
        mock_get_client.assert_called_once_with()
        mock_client.chat.completions.create.assert_called_once_with(model="openrouter/free", messages=[{"role": "system", "content": "You are a helpful assistant for a D&D Dungeon Master." },
                {"role": "user", "content": ("Write a backstory of no more than 3 paragraphs for a D&D character named Aragorn, who is a Human. Do not introduce an alternate name.")}  ],
            temperature=0.7)
    
    @patch("backstory.get_client")
    def test_generate_backstory_default_species(self, mock_get_client):
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        mock_response = MagicMock()
        mock_response.choices[0].message.content = "A mysterious adventurer."
        mock_client.chat.completions.create.return_value = mock_response
        result = backstory.generate_backstory("Mystery")
        self.assertEqual(result, "A mysterious adventurer.")
        request = mock_client.chat.completions.create.call_args
        prompt = request.kwargs["messages"][1]["content"]
        self.assertIn("who is a Any", prompt)

    @patch("backstory.get_client")
    def test_generate_backstory_api_error(self, mock_get_client):
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        mock_client.chat.completions.create.side_effect = RuntimeError("API unavailable")
        with self.assertRaises(RuntimeError) as context:
            backstory.generate_backstory("Aragorn", "Human")
        self.assertEqual(str(context.exception), "API unavailable")

if __name__ == "__main__":
    unittest.main()
