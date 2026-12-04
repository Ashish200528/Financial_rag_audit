# 12. Storage Mapping & FAISS Index Bijectivity Truth — APSEZ FY24

## 1. Verified Multi-Artifact Mapping Integrity

| Artifact | File Name | Format | Record Count | Bijective Alignment Status |
| :--- | :--- | :---: | :---: | :---: |
| **Hyperedge Database** | `Financial_Hyperedges.jsonl` | JSONL | **1,029** | Row $i \leftrightarrow \text{HYPEREDGE\_}(i+1)$ |
| **Serialized Index Text** | `Indexed_Financial_Hyperedges.jsonl` | JSONL | **1,029** | Row $i \leftrightarrow \text{HYPEREDGE\_}(i+1)$ |
| **Dense Vector Array** | `hyperedge_embeddings.npy` | NumPy float32 | **1,029** | Vector $i \leftrightarrow \text{HYPEREDGE\_}(i+1)$ |
| **FAISS Vector Index** | `financial_hypergraph.index` | `IndexFlatIP` | **1,029** | Index $i \leftrightarrow \text{HYPEREDGE\_}(i+1)$ |
| **Metadata Dictionary** | `hyperedge_metadata_mapping.json` | JSON Object | **1,029** | Key "$i$" $\leftrightarrow \text{HYPEREDGE\_}(i+1)$ |

---

## 2. Forensic Verification
Independent checking across all 1,029 rows confirmed **0 bijective alignment mismatches**, **0 orphan vectors**, and **0 duplicate IDs**.
