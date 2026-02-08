import unittest
from unittest.mock import MagicMock, patch
import sys
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent_assist import AgentAssist

class TestAgentAssist(unittest.TestCase):
    def setUp(self):
        # Patch vertexai.init and GenerativeModel
        self.vertexai_patch = patch('agent_assist.vertexai')
        self.gen_model_patch = patch('agent_assist.GenerativeModel')
        
        self.mock_vertexai = self.vertexai_patch.start()
        self.mock_gen_model_cls = self.gen_model_patch.start()
        
        # Setup mock model instance
        self.mock_model = MagicMock()
        self.mock_gen_model_cls.return_value = self.mock_model
        
        self.agent = AgentAssist("test-project", "us-central1")

    def tearDown(self):
        self.vertexai_patch.stop()
        self.gen_model_patch.stop()

    def test_rewrite_query_success(self):
        # Setup mock response
        mock_response = MagicMock()
        mock_response.text = "blue dress"
        self.mock_model.generate_content.return_value = mock_response

        history = [{"role": "user", "content": "red dress"}, {"role": "assistant", "content": "here is red dress"}]
        query = "blue one"
        
        rewritten = self.agent.rewrite_query(query, history)
        
        self.assertEqual(rewritten, "blue dress")
        self.mock_model.generate_content.assert_called()
        
        # Verify prompt contains history
        call_args = self.mock_model.generate_content.call_args
        prompt = call_args[0][0]
        self.assertIn("red dress", prompt)
        self.assertIn("blue one", prompt)

    def test_rewrite_query_fallback(self):
        # Setup mock to raise exception for all models
        self.mock_model.generate_content.side_effect = Exception("API Error")
        
        history = [{"role": "user", "content": "red dress"}]
        query = "blue one"
        
        # Should return original query on failure
        rewritten = self.agent.rewrite_query(query, history)
        
        self.assertEqual(rewritten, "blue one")

    def test_analyze_intent_success(self):
        mock_response = MagicMock()
        mock_response.text = "Query 1\nQuery 2\nQuery 3"
        self.mock_model.generate_content.return_value = mock_response
        
        suggestions = self.agent.analyze_intent("dress", [], [])
        self.assertEqual(suggestions, "Query 1\nQuery 2\nQuery 3")

    def test_analyze_intent_fallback(self):
        self.mock_model.generate_content.side_effect = Exception("API Error")
        
        suggestions = self.agent.analyze_intent("dress", [], [])
        # Fallback returns hardcoded suggestions for "dress"
        self.assertIn("Show me matching shoes", suggestions)

if __name__ == '__main__':
    unittest.main()
