import sys
import os

# Mock Streamlit to avoid errors if imported in agent_assist
import unittest.mock as mock
sys.modules['streamlit'] = mock.MagicMock()

from agent_assist import AgentAssist

def test_rewrite():
    # Setup
    project_id = "alloydbtest-374215" 
    region = "us-central1"
    
    agent = AgentAssist(project_id, region)
    
    # Simulate history
    history = [
        {"role": "user", "content": "Show me dresses"},
        {"role": "assistant", "content": "Here are some dresses..."},
        {"role": "user", "content": "Do you have this in red?"} # processing this query
    ]
    
    query = "Do you have this in red?"
    
    print(f"Testing rewrite with query: '{query}'")
    rewritten = agent.rewrite_query(query, history)
    print(f"Rewritten: '{rewritten}'")
    
    if "dress" in rewritten.lower():
        print("SUCCESS: Context preserved (found 'dress')")
    else:
        print("FAILURE: Context lost (missing 'dress')")

if __name__ == "__main__":
    test_rewrite()
