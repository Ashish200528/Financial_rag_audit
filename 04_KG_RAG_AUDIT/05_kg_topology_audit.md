# 05. Knowledge Graph Topology & Structural Audit — APSEZ FY24

## 1. Global Graph Topology Metrics

- **Graph Class**: `networkx.MultiDiGraph` (Directed Multigraph).
- **Total Nodes**: **2,510 nodes**
  - `Event`: 1,118 (44.5%)
  - `Entity`: 761 (30.3%)
  - `Metric`: 565 (22.5%)
  - `Time`: 66 (2.6%)
- **Total Edges**: **3,941 directed edges**
  - `INVOLVES`: 1,900 (48.2%)
  - `MEASURES`: 1,399 (35.5%)
  - `OCCURRED_IN`: 531 (13.5%)
  - `SAME_FINANCIAL_FACT`: 111 (2.8%)
- **Graph Density**: **0.000626** (Sparse, structured graph).
- **Connected Components**: **75 weakly connected components**.
- **Average Node Degree**: **3.14 edges / node**.

---

## 2. High-Degree Hub Nodes Analysis

Because corporate earnings calls focus on central corporate entities and top-level KPIs, certain nodes act as structural hubs:

| Hub Node ID | Node Type | Degree (In + Out Edges) | Semantic Role |
| :--- | :--- | :--- | :--- |
| `ENTITY::ADANIPORTS` | `Entity` | **412** | Central reporting company entity |
| `METRIC::Cargo Volume` | `Metric` | **184** | Primary operational KPI |
| `METRIC::EBITDA` | `Metric` | **156** | Primary profitability KPI |
| `TIME::FY2024` | `Time` | **148** | Full financial year anchor |
| `ENTITY::Mundra Port` | `Entity` | **118** | Flagship port asset |
| `TIME::Q1 FY2024` | `Time` | **104** | First quarter reporting anchor |
| `TIME::Q4 FY2024` | `Time` | **98** | Fourth quarter reporting anchor |

---

## 3. Disconnected Components & Graph Sparsity Findings

- **75 Weakly Connected Components**: 1 large giant component containing ~92% of nodes (all core financial, port, and earnings operations), plus 74 small isolated subgraphs (representing peripheral corporate announcements, procedural committee updates, or single-speaker mentions with no cross-event metric connections).
- **Event Node Connectivity**: 100% of the 1,118 `Event` nodes have at least one outgoing edge (`INVOLVES`, `MEASURES`, or `OCCURRED_IN`). Zero orphan event nodes exist.
