from sqlalchemy import text
import pandas as pd
import vertexai
from vertexai.language_models import TextEmbeddingModel
from vertexai.vision_models import MultiModalEmbeddingModel
import streamlit as st
from query_parser import parse_filters
from types import SimpleNamespace

# Function to get embedding (reused from app.py concept, but we need to pass the model)
def get_embedding(text_input, model_name="text-embedding-005"):
    model = TextEmbeddingModel.from_pretrained(model_name)
    embeddings = model.get_embeddings([text_input])
    return embeddings[0].values

def hybrid_search(query_text, db_pool, top_k=6, rrf_k=60):
    """
    Performs Hybrid Search:
    1. Vector Search (Cosine Similarity)
    2. Full-Text Search (ts_rank)
    3. RRF (Reciprocal Rank Fusion)
    4. Optional: ai.rank reranking (if enabled)
    """
    try:
        embedding = get_embedding(query_text)
        
        # Parse filters
        filters = parse_filters(query_text)
        
        # Construct WHERE clause
        where_conditions = []
        # We'll use direct value injection for simplicty in this demo, 
        # protecting against basic injection by ensuring float conversion in parse_filters
        
        if 'max_price' in filters:
            where_conditions.append(f"p.retail_price < {filters['max_price']}")
        
        if 'min_price' in filters:
            where_conditions.append(f"p.retail_price > {filters['min_price']}")

        if 'brand' in filters:
            # simple injection protection (though semantic extraction usually safe-ish for demo)
            # better to use bind param, but for this demo structure we inject into WHERE string
            # we need to pass it as param if possible, but the current code handles params awkwardly for dynamic where
            # let's try to use bind param :brand
            where_conditions.append("p.brand ILIKE :brand")

        where_clause = ""
        if where_conditions:
            where_clause = "WHERE " + " AND ".join(where_conditions)
        
        # Hybrid Search Query using RRF
        # We get top 20 from each method and fuse them
        sql = text(f"""
            WITH vector_search AS (
                SELECT id, 
                       RANK() OVER (ORDER BY product_description_embedding <=> CAST(:embedding AS vector(768))) as vector_rank
                FROM products
                ORDER BY product_description_embedding <=> CAST(:embedding AS vector(768))
                LIMIT 20
            ),
            fts_search AS (
                SELECT id,
                       RANK() OVER (ORDER BY ts_rank(to_tsvector('english', product_description), plainto_tsquery('english', :query)) DESC) as fts_rank
                FROM products
                WHERE to_tsvector('english', product_description) @@ plainto_tsquery('english', :query)
                ORDER BY ts_rank(to_tsvector('english', product_description), plainto_tsquery('english', :query)) DESC
                LIMIT 20
            ),
            hybrid_scores AS (
                SELECT 
                    COALESCE(v.id, f.id) as id,
                    COALESCE(1.0 / ({rrf_k} + v.vector_rank), 0.0) +
                    COALESCE(1.0 / ({rrf_k} + f.fts_rank), 0.0) as rrf_score
                FROM vector_search v
                FULL OUTER JOIN fts_search f ON v.id = f.id
            )
            SELECT 
                p.id,
                p.name,
                p.product_description,
                p.product_image_uri,
                p.retail_price,
                h.rrf_score,
                COALESCE(s.qty, 0) as stock_qty
            FROM hybrid_scores h
            JOIN products p ON h.id = p.id
            LEFT JOIN LATERAL (
                SELECT COUNT(*) as qty 
                FROM inventory_items i
                WHERE i.product_id = p.id AND i.sold_at IS NULL
            ) s ON true
            {where_clause}
            ORDER BY h.rrf_score DESC
            LIMIT :top_k
        """)
        
        # Prepare execution params
        rerank_limit = 50 # Increase candidate pool for better reranking quality
        search_params = {
            "embedding": str(embedding),
            "query": query_text,
            "top_k": rerank_limit
        }
        if 'brand' in filters:
            search_params['brand'] = f"%{filters['brand']}%"

        # Capture SQL for debug display
        st.session_state.last_sql = str(sql)
        st.session_state.last_params_display = {
            "query": query_text,
            "top_k": top_k,
            "filters": filters,
            "embedding": "VECTOR(768) [...]"
        }
        st.session_state.last_params_real = search_params.copy()
        
        
        # Rerank parameters
        
        with db_pool.connect() as conn:
            # 1. Get Candidates (Hybrid Search)
            # We override top_k for the retrieval phase to get a candidate pool
            
            candidates = conn.execute(sql, search_params).fetchall()
            
            if not candidates:
                return []

            # 2. Rerank using ai.rank
            try:
                # Extract documents (product descriptions)
                # Helper to clean docs: ensure string and handle None
                docs = [str(row.product_description or "") for row in candidates]
                
                # ai.rank(model_id, search_string, documents)
                # We use the semantic-ranker-512@latest model
                # We explicitly request 'index' and 'score' and limit to top_k
                rerank_sql = text("""
                    SELECT index, score FROM ai.rank(
                        model_id => 'semantic-ranker-512@latest',
                        search_string => :query,
                        documents => CAST(:docs AS text[]),
                        top_n => :top_n
                    )
                """)
                
                # Capture SQL for debug
                st.session_state.last_rerank_sql = str(rerank_sql)
                st.session_state.last_rerank_params = {
                    "query": query_text,
                    "docs": docs,
                    "top_n": top_k
                }
                
                # Execute rerank
                # Output: index (1-based), score
                rank_results = conn.execute(rerank_sql, {
                    "query": query_text,
                    "docs": docs,
                    "top_n": top_k
                }).fetchall()
                
                # store debug info
                st.session_state.last_rerank_debug = {
                    "input_count": len(docs),
                    "output_count": len(rank_results),
                    "top_score": rank_results[0][1] if rank_results else None
                }
                
                # Map scores back to candidates
                # Create a list of dicts to modify scores
                reranked_candidates = []
                
                # Convert candidates to dicts first
                candidate_dicts = [row._asdict() for row in candidates]
                
                for row in rank_results:
                    # Parse index (1-based text -> 0-based int)
                    idx = int(row[0]) - 1 
                    score = float(row[1])
                    
                    if 0 <= idx < len(candidate_dicts):
                        cand = candidate_dicts[idx]
                        cand['original_rrf_score'] = cand['rrf_score'] # Keep original for debug?
                        cand['rrf_score'] = score # Overwrite with specific semantic score
                        # Convert to SimpleNamespace to support dot notation in app.py
                        reranked_candidates.append(SimpleNamespace(**cand))
                
                # Sort by new score (high to low)
                # Sort by new score (high to low)
                reranked_candidates.sort(key=lambda x: x.rrf_score, reverse=True)
                
                # Return top_k
                return reranked_candidates[:top_k]

            except Exception as e:
                # Fallback to original RRF order if reranking fails
                st.warning(f"Reranking failed: {e}")
                st.session_state.last_rerank_error = str(e)
                return candidates[:top_k]

    except Exception as e:
        st.error(f"Hybrid Search failed: {e}")
        return []
