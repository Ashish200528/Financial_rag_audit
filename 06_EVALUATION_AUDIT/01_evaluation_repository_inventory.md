# 01. Evaluation Repository & Artifact Inventory — APSEZ FY24

## Executive Summary
This document provides a comprehensive inventory of all evaluation pipelines, benchmark files, gold references, scoring scripts, and output files across the four evaluated APSEZ FY24 financial RAG architectures.

---

## 1. Master Evaluation Inventory

| Architecture | Pipeline / Evaluation Script | Master Output / Evaluation File | Benchmark Dependency | Scoring Evaluator Engine | Status |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **VectorRAG** | `RAG/VectorRAG/Stage7_Layer1_to_4_Eval.py` | `Final results/ADANIPORTS/evaluation_results_vectorrag.jsonl` | `benchmark_metadata.jsonl` | Vertex AI Gemini 2.5 Flash, BGE-Large, DeBERTa-v3 | **ACTIVE / PRODUCTION** |
| **LightRAG** | `RAG/LightRAG/Stage7_MultiLayer_Evaluation.py` | `Final results/ADANIPORTS/evaluation_results_lightrag.jsonl` | `benchmark_metadata.jsonl` | Vertex AI Gemini 2.5 Flash, BGE-Large, DeBERTa-v3 | **ACTIVE / PRODUCTION** |
| **Deterministic KG-RAG** | `RAG/KG/Stage7_Layer1_to_4_Eval.py` | `Final results/ADANIPORTS/evaluation_results_kgrag.jsonl` | `benchmark_metadata.jsonl` | Vertex AI Gemini 2.5 Flash, BGE-Large, DeBERTa-v3 | **ACTIVE / PRODUCTION** |
| **Financial HyperGraphRAG** | `RAG/Hypergraph/Hypergraph/Stage7_Layer1_to_4_Eval/` | `Final results/ADANIPORTS/evaluation_results_hypergraphrag.jsonl` | `benchmark_metadata.jsonl` | Vertex AI Gemini 2.5 Flash, BGE-Large, DeBERTa-v3 | **ACTIVE / PRODUCTION** |
| **Benchmark Suite** | `benchmark_generation_pipeline.py` | `Final results/ADANIPORTS/benchmark_metadata.jsonl` | 4 EC Audio + 4 PPT Slide Decks | Expert Financial Analyst + Gemini Flash Judge | **ACTIVE / PRODUCTION** |
| **Cross-Arch Dashboard** | `Final results/ADANIPORTS/master_comparison_dataset.jsonl` | `Final results/ADANIPORTS/reasoning_category_summary.json` | 4 Evaluation JSONLs | Automated Statistical Aggregator | **ACTIVE / PRODUCTION** |
