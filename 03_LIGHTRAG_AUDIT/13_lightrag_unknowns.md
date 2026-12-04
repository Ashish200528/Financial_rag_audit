# 13. Unknowns & Unpersisted Telemetry: LightRAG — APSEZ FY24

1. **LightRAG Graph Building Wall-Clock Latency**: The exact cumulative API duration taken by Gemini 2.5 Flash to extract 3,468 entities and 6,146 relations during offline indexing is unrecorded (cached in `kv_store_llm_response_cache.json` without timestamps).
2. **Community Detection Resolution Parameter**: LightRAG code contains community clustering capabilities via Leiden/Louvain, but the active retrieval execution operated in `mix` mode (which relies primarily on 1-hop neighbor traversal rather than explicit community summary queries).
