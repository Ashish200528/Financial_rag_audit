# 08. Deterministic KG-RAG Retrieval Logic Audit — APSEZ FY24

## 1. The Multi-Hop Diversified Retrieval Algorithm

```python
# 1. Phase A: Extract Query Elements via LLM
query_elements = llm_extract_query_elements(question)
q_entities = query_elements["entities"]       # e.g. ["Ports Segment", "Logistics Segment"]
q_metrics = query_elements["metrics"]         # e.g. ["EBITDA", "Operating Revenue"]
q_times = query_elements["time_periods"]      # e.g. ["FY24", "Full Year 2024"]

# 2. Phase B: Seed Node Matching in NetworkX
seed_nodes = []
for ent in q_entities:
    matched = find_matching_node(G, f"ENTITY::{ent}")
    if matched: seed_nodes.append(matched)
for met in q_metrics:
    matched = find_matching_node(G, f"METRIC::{met}")
    if matched: seed_nodes.append(matched)
for tm in q_times:
    matched = find_matching_node(G, f"TIME::{tm}")
    if matched: seed_nodes.append(matched)

# 3. 1-Hop & 2-Hop Traversal (Assemble Candidate Events)
candidate_events = set()
for node in seed_nodes:
    # Get all events pointing to this entity/metric/time
    for u, v, d in G.in_edges(node, data=True):
        if G.nodes[u].get("node_type") == "Event":
            candidate_events.add(u)
            # Expand cross-modal twin events via SAME_FINANCIAL_FACT
            for _, twin, edge_data in G.out_edges(u, data=True):
                if edge_data.get("relation") == "SAME_FINANCIAL_FACT":
                    candidate_events.add(twin)

# 4. Deterministic Multi-Factor Ranking
scored_events = []
for ev in candidate_events:
    score = compute_event_overlap_score(ev, q_entities, q_metrics, q_times)
    scored_events.append((ev, score))

scored_events.sort(key=lambda x: x[1], reverse=True)

# 5. Diversified Top-K Selection (Cap = 20, min 8 EC + min 8 PPT)
final_events = select_diversified_events(scored_events, top_k=20, min_ec=8, min_ppt=8)
```

---

## 2. Retrieval Limits & Capacity Metrics

- **Candidate Pool Size**: Mean **137.85 candidate events per query**.
- **Final Retrieved Events**: Mean **14.33 events per query** (up to 20 events maximum).
- **Source Chunk References Recovered**: Mean **11.2 source transcript chunks** and **14.8 linked presentation slides** recovered per query.
