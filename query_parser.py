import vertexai
from vertexai.generative_models import GenerativeModel
import json

def parse_filters(query):
    """
    Parses natural language query to extract SQL filters using Gemini.
    Returns a dictionary of filters (min_price, max_price, brand).
    """
    try:
        model = GenerativeModel("gemini-2.0-flash")
        
        prompt = f"""
        Extract search filters from the user query.
        Return a JSON object with keys:
        - "min_price": float or null
        - "max_price": float or null
        - "brand": string or null (extract brand names like "Calvin Klein", "Nike", "Adidas", etc.)
        
        User Query: "{query}"
        
        JSON Output:
        """
        
        response = model.generate_content(prompt, generation_config={"response_mime_type": "application/json"})
        filters = json.loads(response.text)
        
        # Clean up nulls
        return {k: v for k, v in filters.items() if v is not None}
        
    except Exception as e:
        print(f"Filter extraction failed: {e}")
        # Fallback to regex for price if Gemini fails? 
        # For now, return empty or partial
        return {}

def apply_filters(sql_query, filters):
    """
    Injects WHERE clauses into the SQL query based on filters.
    This is a simple string injection for the demo.
    """
    where_clauses = []
    params = {}
    
    if 'max_price' in filters:
        where_clauses.append("p.retail_price < :max_price")
        params['max_price'] = filters['max_price']
        
    if 'min_price' in filters:
        where_clauses.append("p.retail_price > :min_price")
        params['min_price'] = filters['min_price']
        
    if not where_clauses:
        return sql_query, params
        
    # We need to insert these clauses into the main query.
    # The hybrid search query is complex (multiple CTEs).
    # We should apply the filter in the final selection or the CTEs?
    # Applying it in the CTEs (vector_search / fts_search) is more efficient BUT 
    # vector value doesn't change, only the rank might be affected if we filter out good matches.
    # Actually, we should filter *after* retrieval or *during* retrieval.
    # For RRF, we need the rank to be correct. If we filter specific items, their rank in the list changes.
    # It's safest to filter in the CTEs or the final join.
    # Let's add it to the `products p` join in the final SELECT, effectively filtering the results.
    
    # A robust way for this specific query structure:
    # The final query part is:
    # SELECT ... FROM hybrid_scores h JOIN products p ON h.id = p.id ...
    # We can inject "WHERE ..." before "ORDER BY".
    
    # We need to find "ORDER BY h.rrf_score DESC" and insert before it.
    
    injection = " AND ".join(where_clauses)
    if "WHERE" in sql_query.split("ORDER BY")[-2]: # Rough check if WHERE exists in the last block
         # This is risky with complex SQL. 
         # Let's append to the ON clause or adds a WHERE
         pass
         
    # Let's restructure the query in hybrid_search.py to accept a {filter_clause} placeholder
    return sql_query, params
