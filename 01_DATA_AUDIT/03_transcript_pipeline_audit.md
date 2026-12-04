# 03. Transcript Pipeline Audit — APSEZ FY24

## 1. Pipeline Overview & Sources
The APSEZ FY24 transcript pipeline processes earnings call audio transcripts from the four quarters of Fiscal Year 2024:
- `Data/ADANIPORTS/tran_Q1.txt` (Q1 FY24: 32,192 characters, 440 lines, 15 pages)
- `Data/ADANIPORTS/tran_Q2.txt` (Q2 FY24: 37,235 characters, 475 lines, 14 pages)
- `Data/ADANIPORTS/tran_Q3.txt` (Q3 FY24: 30,561 characters, 398 lines, 12 pages)
- `Data/ADANIPORTS/tran_Q4.txt` (Q4 FY24: 48,754 characters, 626 lines, 17 pages)

---

## 2. Processing Steps & Methodologies
1. **Noise Filtering & Header Stripping**:
   - Headers like `Adani Ports and SEZ Limited`, `Classification - Internal`, and `Sensitivity: Public` are filtered out.
   - Page markers (`--- Page X ---`) are parsed to track document pagination.
2. **Speaker Identification & Turn Segmentation**:
   - Regex `^([A-Z][a-zA-Z\s\.']{2,40}):(.*)` identifies speaker turns (e.g. `Karan Adani:`, `D. Muthukumaran:`, `Moderator:`).
3. **Sentence-Level Lineage Mapping**:
   - `map_sentences.py` splits turns into sentences using punctuation rules and assigns persistent sentence lineage identifiers: `ADANIPORTS-tran_Q1-p3-s1`.
4. **Semantic Chunking**:
   - `2. Transcript Chunker.ipynb` groups sentences belonging to the same speaker and topic into semantic chunks, producing `tran_Q[1-4]_semantic_chunks.json`.
5. **Final Transcript Chunk Count**:
   - **Q1**: 150 chunks
   - **Q2**: 174 chunks
   - **Q3**: 141 chunks
   - **Q4**: 214 chunks
   - **Total Pure Transcript Chunks**: **679 chunks**

---

## 3. Structural & Quality Metrics
- **Length Distribution**: Min: 4 characters, Max: 1,115 characters, Average: 205.3 characters.
- **Short Chunk Rate**: 242 chunks (35.6%) are under 100 characters, primarily consisting of brief acknowledgments, short Q&A transitions, or single-sentence confirmations.
- **Long Chunk Rate**: 0 chunks exceed 2,000 characters (chunk boundaries are tightly maintained).
- **Duplicate Chunk IDs**: 0 duplicates found across the 679 records.

---

## 4. Representative Sample Analysis

### A. High-Quality Samples (5 Selected Examples)
1. **`ADANIPORTS_FY24_Q1_EC_P003_C0003`** (Speaker: *Mohit Kumar*):
   - *Text*: "Key management personnel present include Mr. Karan Adani, CEO and Whole-Time Director; Mr. Subrata Tripathy, CEO of Ports Business; Mr. Sushant Kumar Mishra, CEO, Adani Logistics; Mr. D Muthukumaran, CFO of Adani ports; and Mr. Charanjit Singh, Head of Investor Relations and ESG."
   - *Lineage*: `['ADANIPORTS-tran_Q1-p3-s9']`
   - *Audit Assessment*: Accurate speaker attribution, complete personnel enumeration, valid lineage.
2. **`ADANIPORTS_FY24_Q1_EC_P004_C0006`** (Speaker: *Karan Adani*):
   - *Text*: "Good afternoon, everyone. I am pleased to share the highlights of our financial and operational performance for Q1 FY '24. Our company delivered another strong operational performance, clocking 101.4 MMT of cargo during the quarter, a growth of 11.5%."
   - *Lineage*: `['ADANIPORTS-tran_Q1-p4-s1', 'ADANIPORTS-tran_Q1-p4-s2']`
   - *Audit Assessment*: Clear quantitative metric (101.4 MMT, 11.5% growth) with exact period grounding.
3. **`ADANIPORTS_FY24_Q2_EC_P004_C0007`** (Speaker: *Karan Adani*):
   - *Text*: "Our revenue grew by 27% to INR 6,646 crores, and our EBITDA grew by 35% to INR 4,028 crores."
   - *Lineage*: `['ADANIPORTS-tran_Q2-p4-s4', 'ADANIPORTS-tran_Q2-p4-s5']`
   - *Audit Assessment*: Core financial metrics accurately preserved.
4. **`ADANIPORTS_FY24_Q3_EC_P003_C0005`** (Speaker: *Ashwani Gupta*):
   - *Text*: "APSEZ recorded its highest ever quarterly cargo volume of 108.6 MMT in Q3 FY24, which is a growth of 44% year-on-year."
   - *Lineage*: `['ADANIPORTS-tran_Q3-p3-s3']`
   - *Audit Assessment*: Operational record statement with explicit comparative delta.
5. **`ADANIPORTS_FY24_Q4_EC_P004_C0008`** (Speaker: *Ashwani Gupta*):
   - *Text*: "For FY24, APSEZ achieved a total cargo volume of 420 MMT, exceeding the top end of our revised guidance range of 400-410 MMT."
   - *Lineage*: `['ADANIPORTS-tran_Q4-p4-s2']`
   - *Audit Assessment*: Full-year guidance vs. actual comparison.

### B. Problematic / Suspicious Samples (5 Selected Examples)
1. **`ADANIPORTS_FY24_Q1_EC_P003_C0000`** (Speaker: *Moderator*):
   - *Text*: "Ladies and gentlemen, good day and welcome to the Adani Ports & SEZ Limited Q1 FY '24 Earnings Conference Call."
   - *Issue*: Pure procedural noise chunk ingested into the corpus without downstream financial value.
2. **`ADANIPORTS_FY24_Q1_EC_P003_C0004`** (Speaker: *Mohit Kumar*):
   - *Text*: "Over to you, Karan."
   - *Issue*: Extremely short conversational handover (18 chars). Should have been stripped during chunking.
3. **`ADANIPORTS_FY24_Q2_EC_P008_C0015`** (Speaker: *Alok Deora*):
   - *Text*: "Thank you."
   - *Issue*: 10-character greeting fragment.
4. **`ADANIPORTS_FY24_Q4_EC_P003_C0010`** (Speaker: *Moderator*):
   - *Text*: "We will now begin the question and answer session."
   - *Issue*: Operational call logistics chunk; caused 1 failed record during event extraction due to zero financial content.
5. **`ADANIPORTS_FY24_Q3_EC_P007_C0012`** (Speaker: *Management*):
   - *Text*: "Yes."
   - *Issue*: 4-character isolated affirmative answer stripped of context from preceding analyst inquiry.
