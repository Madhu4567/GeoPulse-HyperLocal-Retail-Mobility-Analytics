# GeoPulse – Phase 4 Business Insights Report
## Store Catchment Profiles & Retail Cannibalization Intelligence

**Executive Summary:**
Phase 4 of the GeoPulse platform evaluated hyper-local customer mobility, spatial catchment profiles, and customer cannibalization across **26 active retail stores** and **325 unique store pairs** in New York City. By combining circular lens intersection geometry, visitor-origin spatial attribution, and multi-factor co-visitation analytics, GeoPulse distinguishes between **true retail cannibalization** and **synergistic commercial co-visitation**.

---

## 1. Key Analytical Findings

### 1.1 Catchment Profile Taxonomy
Across 26 active retail stores, customer mobility analysis revealed distinct spatial catchment structures:
- **Hyper-Local (Walkable):** 14 stores draw over 50% of their unique patrons within 1.0 km. These stores (primarily Convenience, Pharmacy, and neighborhood Cafes) function as immediate neighborhood amenities with compact 1–3 km primary spheres of influence.
- **District-Level:** 4 stores capture over 60% of visitors from the 1.0–3.0 km radius.
- **Regional Destination:** 8 stores rely heavily on extended visitor travel (>3.0 km), drawing patrons from multiple commercial zones and boroughs.

### 1.2 Geographic Catchment Overlap vs. True Cannibalization
A critical finding of Phase 4 is that **geographic buffer overlap does NOT inherently signify sales cannibalization**:
- **325 Store Pairs Evaluated:** 159 pairs exhibit >50% geographic catchment overlap at a standard 3 km catchment radius due to retail density in Midtown and SoHo.
- **True Direct Cannibalization (Same Category):** Only **3 store pairs** exhibit severe direct cannibalization (Risk Score >= 60.0). These represent stores offering identical retail propositions within overlapping walking distance.
- **Synergistic Cross-Shopping:** High overlap between non-competing categories (e.g., *Macy Plaza* Department Store and *Roast & Bean* Cafe) generates beneficial commercial footfall agglomeration rather than sales destruction.

---

## 2. Store Vulnerability Distribution

| Store Vulnerability Tier | Store Count | Percentage | Business Implication |
|---|---|---|---|
| **High Vulnerability** | 6 | 23.1% | Subject to immediate footfall attrition from proximate direct competitors. |
| **Moderate Vulnerability** | 16 | 61.5% | Shared zone footfall with potential customer splitting during peak hours. |
| **Low Vulnerability** | 4 | 15.4% | Well-defended spatial monopoly or distinct destination brand draw. |

---

## 3. Top High-Risk Cannibalization Pairs

The following store pairs represent the most critical competitive frictions identified in the retail network:

| Store A | Store B | Category | Distance (km) | Shared Visitors | Overlap % | Risk Score | Relationship Classification |
|---|---|---|---|---|---|---|---|
| Roast & Bean - Midtown | Roast & Bean - Midtown | Same Category (Cafe & Bakery) | 0.287 km | 22 | 93.9% | **71.02** | Internal Brand Cannibalization |
| Barneys Corner - Upper East Side Commercial | Barneys Corner - Upper East Side Commercial | Same Category (Department Store) | 0.286 km | 31 | 93.9% | **61.63** | Internal Brand Cannibalization |
| 7-Express - Union Square | QuickStop - Union Square | Same Category (Convenience) | 0.181 km | 26 | 96.2% | **61.02** | Intense Direct Category Competition |
| Macy Plaza - Midtown | Hudson Emporium - Midtown | Same Category (Department Store) | 0.586 km | 31 | 87.6% | **58.13** | Moderate Category Competition |
| UrbanBrew - Midtown | Roast & Bean - Midtown | Same Category (Cafe & Bakery) | 0.78 km | 33 | 83.5% | **56.02** | Moderate Category Competition |

---

## 4. Top Most Vulnerable Stores

The individual retail assets most exposed to peer cannibalization and customer interception:

| Store ID | Store Name | Category | Max Peer Risk Score | Most Threatening Peer | Same-Cat High Risk Peers | Vulnerability Tier |
|---|---|---|---|---|---|---|
| STR_021 | Roast & Bean - Midtown | Cafe & Bakery | **71.02** | Roast & Bean - Midtown | 1 | High Vulnerability |
| STR_028 | Roast & Bean - Midtown | Cafe & Bakery | **71.02** | Roast & Bean - Midtown | 1 | High Vulnerability |
| STR_025 | Barneys Corner - Upper East Side Commercial | Department Store | **61.63** | Barneys Corner - Upper East Side Commercial | 1 | High Vulnerability |
| STR_017 | Barneys Corner - Upper East Side Commercial | Department Store | **61.63** | Barneys Corner - Upper East Side Commercial | 1 | High Vulnerability |
| STR_003 | 7-Express - Union Square | Convenience | **61.02** | QuickStop - Union Square | 1 | High Vulnerability |

---

## 5. Strategic Recommendations for Retail Operations

1. **Category Differentiation for High-Risk Clusters:**
   - Where same-category stores are co-located within 500 meters (e.g. pharmacy and convenience clusters in Union Square and SoHo), operators should differentiate inventory assortments (e.g., prescription clinical focus vs. grab-and-go convenience).
2. **Promotional Cadence Staggering:**
   - Co-located stores should desynchronize promotional events to avoid competing for the exact same peak shopping hours.
3. **Optimized Store Network Expansion:**
   - Future site selection models in Phase 5 must mandate a minimum distance threshold of **1.5 km** for same-category units unless footfall density exceeds 1,500 hourly visits.
4. **Leveraging Cross-Category Agglomeration:**
   - High cross-category co-visitation (e.g. cafes near department stores and electronics retailers) should be formalized through cross-promotional loyalty programs and joint retail marketing.

---
*Report generated automatically by GeoPulse Phase 4 Analytics Engine.*
