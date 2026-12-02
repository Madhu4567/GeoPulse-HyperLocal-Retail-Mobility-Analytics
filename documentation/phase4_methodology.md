# GeoPulse – Phase 4 Analytical Methodology

## Store Catchment Modeling & Cannibalization Risk Assessment

**Project:** GeoPulse – Hyper-Local Retail Mobility Analytics  
**Phase:** Phase 4  
**Date:** November 2026  
**Document Purpose:** Mathematical, geospatial, and statistical methodology underlying the catchment delineation, geometric intersection, co-visitation analytics, and multi-factor cannibalization scoring models.

---

## 1. Store Catchment Delineation Methodology

### 1.1 Customer Origin Anchor Estimation
Because mobility streams consist of anonymized GPS breadcrumbs rather than fixed residential addresses, an anchor coordinate representing the patron's origin is derived. For each user $u \in U$, the representative spatial anchor $(lat_u, lon_u)$ is computed as the geometric median of observed coordinates across the observation window:
$$\text{Origin Lat}_u = \text{median}(\{lat_{u, i}\}_{i=1}^{N_u})$$
$$\text{Origin Lon}_u = \text{median}(\{lon_{u, i}\}_{i=1}^{N_u})$$

The median provides robust spatial central tendency resilient to transit GPS outlier pings.

### 1.2 Customer Travel Distance Calculation
For every confirmed store visit $v \in V$ occurring at store $s$ located at $(lat_s, lon_s)$, the travel distance $d(u, s)$ is calculated via the Haversine great-circle formula:
$$a = \sin^2\left(\frac{\Delta \phi}{2}\right) + \cos(\phi_u) \cos(\phi_s) \sin^2\left(\frac{\Delta \lambda}{2}\right)$$
$$c = 2 \arcsin(\min(1, \sqrt{a}))$$
$$d(u, s) = R \cdot c$$
where $R = 6371.0088\text{ km}$ (mean Earth radius).

### 1.3 Distance Band Segmentation
Visits and unique patrons are classified into four mutually exclusive, standardized spatial tiers:
- **Primary Catchment (0.0 to 1.0 km):** Hyper-local walking sphere; patrons living or working within immediate proximity.
- **Secondary Catchment (1.0 to 3.0 km):** Intermediate district influence; short transit or cycle trip.
- **Tertiary Catchment (3.0 to 5.0 km):** Wider metropolitan reach; vehicular or multi-stop subway journey.
- **Extended Catchment (> 5.0 km):** Regional attraction; destination shoppers from outer boroughs or non-adjacent neighborhoods.

### 1.4 Catchment Profile Taxonomy
Stores are categorized into structural mobility profiles based on their visitor distance distribution:
$$\text{Profile}(s) = \begin{cases} 
\text{Hyper-Local (Walkable)} & \text{if } \text{Primary Visitor } \% \ge 50\% \\
\text{District-Level} & \text{if } \text{Secondary Visitor } \% \ge 40\% \text{ or } (\text{Primary} + \text{Secondary}) \ge 70\% \\
\text{Regional Destination} & \text{otherwise (Tertiary} + \text{Extended} \ge 40\%)
\end{cases}$$

---

## 2. Geodesic Catchment Geometry & Overlap Analytics

### 2.1 Circular Buffer Generation on WGS84
Planar degree buffers suffer severe latitude distortion in mid-latitude regions like New York ($\approx 40.7^\circ\text{N}$). GeoPulse generates true geodesic polygon circles using direct spherical trigonometric forward projection:
For bearing $\theta \in [0, 2\pi]$ sampled across $N=36$ vertices:
$$\phi = \arcsin\left(\sin \phi_0 \cos\left(\frac{r}{R}\right) + \cos \phi_0 \sin\left(\frac{r}{R}\right) \cos \theta\right)$$
$$\lambda = \lambda_0 + \arctan2\left(\sin \theta \sin\left(\frac{r}{R}\right) \cos \phi_0, \cos\left(\frac{r}{R}\right) - \sin \phi_0 \sin \phi\right)$$

### 2.2 Analytical Circular Lens Intersection
For two stores $A$ and $B$ separated by distance $d$ with catchment radii $r_A = r_B = r$:
1. If $d \ge r_A + r_B$: Intersection area $A_{\text{int}} = 0$.
2. If $d \le |r_A - r_B|$: $A_{\text{int}} = \pi \min(r_A, r_B)^2$.
3. When $0 < d < r_A + r_B$, the intersection forms a circular lens whose exact area is:
$$A_{\text{int}} = r_A^2 \arccos\left(\frac{d^2 + r_A^2 - r_B^2}{2dr_A}\right) + r_B^2 \arccos\left(\frac{d^2 + r_B^2 - r_A^2}{2dr_B}\right) - \frac{1}{2}\sqrt{(-d + r_A + r_B)(d + r_A - r_B)(d - r_A + r_B)(d + r_A + r_B)}$$

### 2.3 Overlap Metrics
- **Asymmetric Overlap Percentage:**
  $$P_A = \frac{A_{\text{int}}}{A_A} \times 100\%, \quad P_B = \frac{A_{\text{int}}}{A_B} \times 100\%$$
- **Intersection over Union (IoU / Jaccard Index of Area):**
  $$\text{IoU} = \frac{A_{\text{int}}}{A_A + A_B - A_{\text{int}}}$$

---

## 3. Co-Visitation & Shared Visitor Analysis

For any store pair $(s_A, s_B)$, let $U_A$ and $U_B$ denote the set of unique visitor IDs detected at $s_A$ and $s_B$, respectively.
- **Shared Visitor Count:** $U_{AB} = |U_A \cap U_B|$
- **Store A Customer Overlap Rate:** $\text{Rate}_A = \frac{|U_A \cap U_B|}{|U_A|} \times 100\%$
- **Store B Customer Overlap Rate:** $\text{Rate}_B = \frac{|U_A \cap U_B|}{|U_B|} \times 100\%$
- **Jaccard Co-visitation Index:**
  $$J(s_A, s_B) = \frac{|U_A \cap U_B|}{|U_A \cup U_B|} = \frac{|U_A \cap U_B|}{|U_A| + |U_B| - |U_A \cap U_B|}$$

---

## 4. Multi-Factor Cannibalization Risk Scoring Engine

True cannibalization requires **spatial overlap**, **shared audience**, and **competitive substitution**. Cross-category stores sharing footfall represent commercial synergy rather than revenue cannibalization.

### 4.1 Base Composite Indicator
A weighted base score $S_{\text{base}} \in [0, 100]$ combines five indicators:
$$S_{\text{base}} = 0.30 \cdot S_{\text{overlap}} + 0.30 \cdot S_{\text{shared}} + 0.15 \cdot S_{\text{prox}} + 0.15 \cdot S_{\text{jaccard}} + 0.10 \cdot S_{\text{zone}}$$

Where:
1. **$S_{\text{overlap}}$ (30%):** Average geometric catchment overlap percentage $\frac{P_A + P_B}{2}$.
2. **$S_{\text{shared}}$ (30%):** Average customer overlap rate $\frac{\text{Rate}_A + \text{Rate}_B}{2}$.
3. **$S_{\text{prox}}$ (15%):** Distance decay score:
   $$S_{\text{prox}} = 100 \times \max\left(0, 1 - \frac{d(s_A, s_B)}{3.0\text{ km}}\right)$$
4. **$S_{\text{jaccard}}$ (15%):** Scaled Jaccard co-visitation index: $100 \times J(s_A, s_B)$.
5. **$S_{\text{zone}}$ (10%):** Co-location bonus: 100 if both stores share the same commercial zone, 0 otherwise.

### 4.2 Category & Brand Multiplier
To distinguish between direct sales competition and footfall synergy:
$$\text{Multiplier} = \begin{cases}
1.20 & \text{if Same Brand (Direct Self-Cannibalization)} \\
1.00 & \text{if Same Category, Different Brand (Direct Competitor Cannibalization)} \\
0.40 & \text{if Different Category (Footfall Synergy / Cross-Shopping)}
\end{cases}$$

### 4.3 Final Cannibalization Risk Score & Tiers
$$S_{\text{cannibalization}} = \min(100.0, S_{\text{base}} \times \text{Multiplier})$$

**Risk Tier Classification:**
- **High Risk ($S \ge 60.0$):** Severe cannibalization requiring immediate franchise intervention.
- **Medium Risk ($30.0 \le S < 60.0$):** Moderate customer splitting; monitor promotional scheduling.
- **Low Risk ($S < 30.0$):** Independent trade areas or synergistic co-presence.
