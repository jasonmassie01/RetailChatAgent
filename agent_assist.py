import vertexai
from vertexai.generative_models import GenerativeModel, SafetySetting
import streamlit as st

class AgentAssist:
    def __init__(self, project_id, region):
        self.model = None
        self.project_id = project_id
        self.location = region
        try:
            vertexai.init(project=project_id, location=region)
            # Try to initialize with the best available model, but don't fail yet if it doesn't work locally
            # We will handle model selection in the methods or init
            self.model_name = "gemini-1.5-flash-001" 
            self.model = GenerativeModel(self.model_name)
        except Exception as e:
            print(f"Agent Assist Init Failed: {e}")

    def analyze_intent(self, query, last_results, chat_history=None):
        """Analyzes the user query and results to provide sales guidance."""
        if not self.model:
            return self._fallback_analysis(query)

        # Format history for context
        history_context = ""
        if chat_history:
             # Get last 5 messages for context
             recent = chat_history[-5:] 
             history_str = "\n".join([f"{msg['role']}: {msg['content']}" for msg in recent])
             history_context = f"Chat History:\n{history_str}\n"

        prompt = f"""
        You are a helpful Shopping Assistant.
        {history_context}
        The user just searched for: "{query}"
        We found {len(last_results)} products. Top result: {last_results[0].name if last_results else 'None'}
        
        Generate 3 short, engaging follow-up search queries that the user might want to ask next.
        These should be natural next steps (e.g. "Show me matching shoes", "Filter by blue color", "What is the material?").
        Return ONLY the 3 queries, one per line.
        """
        
        
        # Prioritize newer models
        models_to_try = ["gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.0-pro"]
        
        for model_name in models_to_try:
            try:
                model = GenerativeModel(model_name)
                response = model.generate_content(prompt)
                return response.text
            except Exception as e:
                # print(f"Model {model_name} failed: {e}") # Debug
                continue
                
        print(f"GenAI Failed: All models failed.")
        return self._fallback_analysis(query)

    def rewrite_query(self, query, chat_history):
        """Rewrites the user query to be standalone based on chat history."""
        if not self.model or not chat_history:
            return query

        # Format history
        recent = chat_history[-5:]
        history_str = "\n".join([f"{msg['role']}: {msg['content']}" for msg in recent])
        
        prompt = f"""
        You are a helpful query rewriter for a product search engine.
        
        Chat History:
        {history_str}
        
        User's new query: "{query}"
        
        Task:
        Rewrite the user's new query to be a standalone search query that includes necessary context from the history.
        - Resolve pronouns like "it", "this", "them" to the specific product or category mentioned in history.
        - If the user asks for a specific attribute (e.g. "red"), combine it with the previous product context (e.g. "red dress").
        - If the query is already standalone, return it as is.
        - Do NOT add unnecessary conversational filler. Just the search terms.
        
        Example 1:
        History: 
        user: Show me red dresses
        assistant: Here are some red dresses...
        User: do you have it in blue?
        Rewritten: blue dress
        
        Example 2:
        History:
        user: I need running shoes
        assistant: Here are our running shoes...
        User: Show me nike
        Rewritten: nike running shoes

        Rewritten Query:
        """
        
        # Prioritize newer models
        models_to_try = ["gemini-2.0-flash", "gemini-1.5-flash", "gemini-1.0-pro"]
        
        for model_name in models_to_try:
            try:
                # print(f"Trying model: {model_name}...")
                model = GenerativeModel(model_name)
                response = model.generate_content(prompt)
                cleaned = response.text.strip()
                # Safety check
                if not cleaned or len(cleaned) > 200:
                     print(f"Model {model_name} returned empty or too long response.")
                     return query
                print(f"Rewrite Success ({model_name}): '{query}' -> '{cleaned}'")
                return cleaned
            except Exception as e:
                print(f"Model {model_name} failed: {e}") 
                continue

        print(f"Query Rewrite Failed: All models failed.")
        return query

    def _fallback_analysis(self, query):
        """Rule-based fallback if GenAI fails."""
        # Return 3 dummy follow-ups based on keywords
        query_lower = query.lower()
        if "dress" in query_lower:
            return "Show me matching shoes\nFilter for size M\nDo you have this in red?"
        elif "shoe" in query_lower:
            return "Show me socks\nFilter by brand\nWhat are the top rated ones?"
        else:
            return "Show cheapest items\nShow new arrivals\nWhat is the top selling item?"
