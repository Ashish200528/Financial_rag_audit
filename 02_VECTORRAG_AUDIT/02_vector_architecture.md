# 02. Reconstructed VectorRAG End-to-End Architecture — APSEZ FY24

## Pipeline Flowchart

```mermaid
flowchart TD
    subgraph Offline Ingestion & Indexing
        EC_CORPUS["ADANIPORTS_FY24_Transcript_Only.jsonl (679 chunks)"] -->|BGE-Large-en-v1.5| EC_EMB["ADANIPORTS_FY24_Transcript_Embeddings_Cleaned.jsonl (679x1024)"]
        PPT_CORPUS["ADANIPORTS_FY24_PPT_Only.jsonl (295 slides)"] -->|BGE-Large-en-v1.5| PPT_EMB["ADANIPORTS_FY24_PPT_Embeddings.jsonl (295x1024)"]
        EC_EMB & EC_CORPUS -->|Load to Memory| RAM_T["RAM Transcript Matrix (679x1024)"]
        PPT_EMB & PPT_CORPUS -->|Load to Memory| RAM_P["RAM Presentation Matrix (295x1024)"]
    end

    subgraph Online Query & Dual Retrieval
        Q["Benchmark Query q"] -->|Prefix Injection| Q_PREF["'Represent this sentence for searching relevant passages: ' + q"]
        Q_PREF -->|BGE-Large-en-v1.5 normalize=True| Q_VEC["Query Vector (1x1024)"]
        Q_VEC & RAM_T -->|Dot Product np.dot| T_SCORES["Transcript Similarities (679 scores)"]
        Q_VEC & RAM_P -->|Dot Product np.dot| P_SCORES["Presentation Similarities (295 scores)"]
        T_SCORES -->|np.argsort Top-5| T_CAND["Top 5 Transcript Chunks"]
        P_SCORES -->|np.argsort Top-5| P_CAND["Top 5 Presentation Slides"]
        T_CAND & P_CAND -->|Pool 10 Candidates| POOL["10 Candidate Chunks"]
        POOL -->|Global Sort by Score| SORT["Sorted by Cosine Similarity"]
        SORT -->|Slice [:5]| TOP5["Top 5 Global Chunks"]
    end

    subgraph Context Construction & Generation
        TOP5 -->|Format Markdown Blocks| CONTEXT["### RETRIEVED EVIDENCE Block"]
        CONTEXT & Q -->|Inject into Template| PROMPT["Final User Prompt + System Instruction"]
        PROMPT -->|Vertex AI Gemini 2.5 Flash temp=0.1| GEN["Generated Text: Answer + Sufficiency + Supporting Evidence"]
    end

    subgraph Multi-Layer Evaluation
        TOP5 -->|Map to Original IDs| L1["Layer 1: Precision@5, Recall@5, HitRate@5, MRR@5"]
        TOP5 & GEN & Q -->|Gemini Judge| L2["Layer 2/2B: Relevance, Noise, Sufficiency (29.6%)"]
        GEN & Q & TOP5 -->|RAGAS + Deterministic| L3["Layer 3: Faithfulness, Relevancy, Correctness, BERTScore"]
    end
```

---

## Detailed Step-by-Step Architecture Specifications

### 1. Offline Index Ingestion
- **Source Files**: `ADANIPORTS_FY24_Transcript_Embeddings_Cleaned.jsonl` (679 records) and `ADANIPORTS_FY24_PPT_Embeddings.jsonl` (295 records).
- **Execution Mechanism**: Vectors and text lookups are ingested directly into NumPy floating-point 2D arrays (`t_matrix` of shape `(679, 1024)` and `p_matrix` of shape `(295, 1024)`), accompanied by dictionary lookups for metadata (`t_meta`, `p_meta`) and text (`t_text`, `p_text`).
- **Memory Footprint**: Lightweight (<20 MB RAM), enabling sub-millisecond in-memory matrix multiplication without requiring on-disk FAISS server overhead.

### 2. Query Preprocessing & Dense Embedding
- **Input**: Raw benchmark question string $q \in \text{Benchmark}$ (e.g., *"What was the total cargo volume handled by APSEZ in FY24 and what was the growth rate?"*).
- **Query Transformation**: Prefix prepended deterministically:
  $$q_{\text{input}} = \text{"Represent this sentence for searching relevant passages: "} + q$$
- **Embedding Generation**: `embedding_model.encode(q_input, normalize_embeddings=True, convert_to_numpy=True)` using `BAAI/bge-large-en-v1.5`.
- **Output**: 1,024-dimensional normalized vector $\mathbf{q} \in \mathbb{R}^{1024}$, where $\|\mathbf{q}\|_2 = 1.0$.

### 3. Dual Similarity Search & Global Re-ranking
- **Transcript Search**:
  $$\mathbf{s}_T = \mathbf{T} \cdot \mathbf{q} \in \mathbb{R}^{679}, \quad \mathcal{I}_T = \text{argsort}(\mathbf{s}_T)[::-1][:5]$$
- **Presentation Search**:
  $$\mathbf{s}_P = \mathbf{P} \cdot \mathbf{q} \in \mathbb{R}^{295}, \quad \mathcal{I}_P = \text{argsort}(\mathbf{s}_P)[::-1][:5]$$
- **Candidate Pooling & Global Selection**:
  $$\mathcal{C} = \{(s_i, \text{chunk}_i) \mid i \in \mathcal{I}_T\} \cup \{(s_j, \text{chunk}_j) \mid j \in \mathcal{I}_P\}, \quad |\mathcal{C}| = 10$$
  $$\mathcal{R}_{\text{top5}} = \text{sort\_descending}(\mathcal{C})[:5]$$

### 4. Context Construction & Markdown Assembly
- The 5 selected chunks are formatted into structured evidence text blocks:
  ```
  ================================================
  Evidence {idx}
  Chunk ID: {chunk_id}
  Quarter: {quarter}
  Document: {document_type}
  Speaker: {speaker}
  Topic: {topic}
  Content:
  {text}
  ```

### 5. LLM Answer Generation
- **Model**: `gemini-2.5-flash` initialized with strict `system_instruction=SYS_PROMPT`.
- **Generation Parameters**: `temperature = 0.1`, max retries = 3 with exponential backoff (2.0s).
- **Enforced Output Structure**:
  - `Answer:` Concise, evidence-grounded answer citing chunk IDs.
  - `Evidence Sufficiency:` `Complete` / `Partial` / `Insufficient`.
  - `Supporting Evidence:` Comma-separated list of utilized chunk IDs.
