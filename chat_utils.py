import vertexai
from vertexai.generative_models import GenerativeModel, ChatSession
import streamlit as st

def get_chat_model():
    return GenerativeModel("gemini-1.5-flash-001")

def generate_response(query, search_results, chat_history=[]):
    """
    Generates a conversational response using Gemini based on search results.
    """
    model = get_chat_model()
    
    # Format search results for context
    context = "Found the following products:\n"
    for row in search_results:
        context += f"- Name: {row.name}\n"
        context += f"  Price: ${row.retail_price}\n"
        context += f"  Description: {row.product_description}\n"
        context += f"  Stock: {row.stock_qty}\n\n"
        
    system_instruction = """You are a helpful virtual retail sales representative. 
    Use the provided product information to answer the user's request enthusiastically.
    If products are found, recommend them based on the user's needs.
    If no products are found, apologize and ask for more details.
    Keep the response concise and friendly.
    Do NOT invent products not listed in the context.
    """
    
    prompt = f"""
    Context:
    {context}
    
    User Query: {query}
    
    Please answer the user's query based on the context.
    """
    
    models_to_try = [
        "gemini-1.5-flash-001",
        "gemini-1.5-flash",
        "gemini-1.0-pro",
        "gemini-pro"
    ]
    
    last_error = None
    
    for model_name in models_to_try:
        try:
            model = GenerativeModel(model_name)
            response = model.generate_content(
                [system_instruction, prompt],
                stream=False
            )
            return response.text
        except Exception as e:
            last_error = e
            # Continue to next model
            continue
            
    return f"I found these products matching '{query}'. check them out in the gallery!"
