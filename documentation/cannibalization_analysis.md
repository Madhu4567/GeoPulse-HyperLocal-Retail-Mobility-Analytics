# GeoPulse – Cannibalization Analysis Guide

## Multi-Factor Cannibalization Risk Modeling

**Module:** `analytics/cannibalization/`  
**Outputs Generated:**
1. `data/processed/shared_visitor_analysis.csv`
2. `data/processed/cannibalization_risk_scores.csv`
3. `data/processed/store_cannibalization_summary.csv`
4. `documentation/phase4_business_insights.md`

---

## 1. Core Concepts

### Cannibalization vs. Agglomeration Synergy
A frequent fallacy in retail analytics is assuming that two stores close to each other always harm each other. In reality:
- **Direct Cannibalization:** Two stores of the *same brand* or *same category* within walking distance divide a fixed pool of customers without expanding the total basket.
- **Footfall Agglomeration:** Complementary stores (e.g. a specialty coffee shop next to a luxury apparel boutique) create mutual footfall attraction, increasing dwell time and total retail spend.

The GeoPulse Cannibalization Scorer explicitly factors in category matching and brand matching to avoid penalizing healthy retail co-location.

---

## 2. Risk Scoring Indicators & Weights

| Indicator | Weight | Measurement Basis | Formula / Description |
|---|---|---|---|
| **Catchment Overlap** | 30% | Circular Lens Intersection Area | Average % overlap of 3 km catchment buffers |
| **Shared Visitors** | 30% | Co-visiting Unique Patrons | Average % of store unique patrons that visited both |
| **Spatial Proximity** | 15% | Haversine Distance | Distance decay: $100 \times \max(0, 1 - d/3.0\text{ km})$ |
| **Co-visitation Similarity** | 15% | Jaccard Index | $|U_A \cap U_B| / |U_A \cup U_B| \times 100$ |
| **Commercial Zone Co-location** | 10% | Zone Spatial Containment | 100 if both stores are within same zone, 0 otherwise |

### Multiplier Adjustments:
- **Same Brand:** $\times 1.20$ (Highest danger: self-inflicted revenue dilution)
- **Same Category, Different Brand:** $\times 1.00$ (Direct category competition)
- **Cross-Category:** $\times 0.40$ (Cross-shopping / agglomeration synergy)

---

## 3. Store Vulnerability Levels
- **High Vulnerability:** Store has at least one high-risk peer ($\ge 60$ risk score) or high-risk direct category competitor.
- **Moderate Vulnerability:** Store has multiple medium-risk peers ($30 \le S < 60$) with shared commercial zone footfall.
- **Low Vulnerability:** Store has low risk scores ($< 30$) across all evaluated peers.
