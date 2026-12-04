# 06. LightRAG Graph Construction Audit — APSEZ FY24

## 1. Extraction Pipeline & Architecture

- **Extraction Model**: `gemini-2.5-flash` (`temperature = 0.1`).
- **Graph Topology**: Directed labeled multigraph with edge weights, persisted in NetworkX GraphML format (`graph_chunk_entity_relation.graphml`).
- **Total Entity Nodes**: Exactly **3,468 nodes**.
- **Total Relationship Edges**: Exactly **6,146 edges**.

---

## 2. Entity Type Distribution Across 3,468 Nodes

| Entity Type Category | Node Count | Percentage of Graph | Description / Examples |
| :--- | :--- | :--- | :--- |
| **`concept`** | **1,159** | 33.4% | Abstract business operations (`Logistics Business`, `Guidance`, `Operational Excellence`, `Volumes`) |
| **`data`** | **1,024** | 29.5% | Quantitative metrics and data points (`16% YoY Volume Growth`, `INR 14,907 Cr`, `EBITDA Margin 71%`) |
| **`organization`** | **286** | 8.2% | Corporate bodies and counterparties (`APSEZ`, `Goldman Sachs`, `Shipping Lines`, `ICICI Securities`) |
| **`location`** | **212** | 6.1% | Ports, countries, and geographies (`Mundra`, `Vizhinjam`, `Dhamra`, `Haifa`, `Karaikal`, `India`) |
| **`artifact`** | **193** | 5.6% | Infrastructure assets and contracts (`Railway Line`, `CT2 Container Terminal`, `Concession Agreement`) |
| **`UNKNOWN`** | **145** | 4.2% | Unclassified entities produced during LLM extraction |
| **`event`** | **118** | 3.4% | Corporate and financial milestones (`FY24 Earnings Call`, `Acquisition of Gopalpur Port`) |
| **`content` / `method`** | **162** | 4.7% | Reporting sections and analytical methodologies |
| **Other / Granular Types** | **169** | 4.9% | `person` (53), `date` (15), `cargo` (9), `businesssegment` (9), etc. |

---

## 3. Relationship Description Merging Strategy

When an entity or relationship is extracted across multiple chunks, LightRAG concatenates the descriptions using the delimiter `<SEP>`:
```text
Entity: "Acquisitions"
Description: "A strategy for gaining port interest, particularly outside India.<SEP>A method used by ADANIPORTS to expand logistics infrastructure.<SEP>Advances paid against future port concessions."
```
- **Consequence**: Entity descriptions grow progressively longer as documents are ingested, providing rich semantic context for vector retrieval but increasing token overhead.
