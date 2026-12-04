# 16. Downstream Risk Map & Architectural Failure Propagation

## Executive Summary
This document analyzes how specific upstream data characteristics and quality issues propagate downstream into **Vector RAG**, **LightRAG**, **KG-RAG**, and **HyperGraphRAG** retrieval and answer synthesis.

---

## 1. Downstream Risk Matrix

| Risk Domain | Upstream Cause | Affected Retrieval / RAG Architecture | Severity | Downstream Failure Mode |
| :--- | :--- | :--- | :--- | :--- |
| **BENCHMARK** | 100% cross-document & multi-evidence benchmark structure (avg 13.3 evidence items) | **Standard Vector RAG** | **CRITICAL** | Retrieval context truncation; Top-$k$ ($k \le 10$) fails to retrieve the full evidence set across 4 quarters, producing near-zero complete answers. |
| **DATA** | Flattened tabular presentation text in dense slides (>3,000 chars) | **All RAG Systems** | **HIGH** | Row-to-column numerical misalignment; LLM hallucinates values when generating answers from unstructured table text dumps. |
| **EVENT EXTRACTION** | 14.2% transcript events omit quantitative values from `financial_attributes` | **KG-RAG** | **HIGH** | Missing `MEASURES` edges in Knowledge Graph prevent graph traversals on metric-specific queries (e.g. "Find all EBITDA numbers"). |
| **LINKING** | 0.70 similarity threshold accepts borderline topical links (44 links between 0.70-0.73) | **HyperGraphRAG** | **MEDIUM** | Merging loosely related events into a single hyperedge creates composite retrieval targets with mild semantic drift. |
| **NORMALIZATION** | 18.4% numerical facts have `unit: null` | **All RAG Systems** | **MEDIUM** | Answer synthesis LLM must deduce whether a figure is in Crores, Millions, or Percentage from surrounding prose. |
| **DATA** | 242 transcript chunks (<100 chars) contain conversational filler | **Vector RAG & LightRAG** | **LOW** | Top-$k$ retrieval slots wasted on procedural chunks ("Over to you, Karan"). |
