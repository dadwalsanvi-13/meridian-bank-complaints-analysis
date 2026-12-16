# Meridian Bank: Why Are Complaints Rising in Some Branches?

A consultancy-style analysis of customer complaints at **Meridian Bank plc**, a fictional UK retail bank with
180 branches and 3.5m customers. Leaders believed complaints were up 27% and blamed staffing, technology,
management, demographics and communication. I tested each belief against nine internal and external
datasets in Python and turned the results into two costed recommendations for the Executive Leadership Team.

*MSc Business Analytics coursework (BUSI1918), University of Greenwich, 2026.*

**Tools:** Python · pandas · NumPy · matplotlib · networkx
**Methods:** data-quality checks · IQR outlier detection · group comparison · least-squares regression (R²) ·
social network analysis (degree, betweenness, reciprocity) · correlation · benchmarking · stakeholder salience

---

## Key findings

### 1. Twenty branches produce half of all complaints
Branches above an outlier threshold (Q3 + 3 × IQR) form a clear group of 20 "hotspots" that generate 49.9% of
complaints. Overall complaints rose by only **0.3%**, not the reported 27%, so the problem is concentrated,
not network-wide.

![Complaints by branch](figures/fig1_concentration.png)

### 2. The factors leaders suspected don't explain it
Hotspots have almost the same complaint mix as every other branch, and none of the seven suspected factors
differs by 10% or more between the two groups. Together they explain only about **3%** of the variation in
complaints (R² = 0.033).

![Complaint mix](figures/fig2_mix.png)

### 3. Improvement effort wasn't aimed at the hotspots
Hotspots received 11.4% of improvement initiatives and 11.5% of spend, in line with their share of branches,
not their share of complaints. About a third of all initiatives were discontinued.

![Improvement effort](figures/fig3_initiatives.png)

### 4. Best practice flows one way, from branches that struggle
Network analysis shows that 12 hotspot branches are the only source of "best practice" for the other 168
(reciprocity 0.25). These senders average 380 complaints against 47 elsewhere, so the bank may be copying
from the branches that struggle most.

![Best-practice network](figures/fig_net2_network.png)

---

## Recommendations

| | Recommendation | Cost | Timing |
|---|---|---|---|
| 1 | **Pilot AI complaint analytics in the 20 hotspots only**, with a governance check by risk/compliance and staff training before launch | ~£0.8m (vs ~£7.6m bank-wide, indicative) | Months 0–9, review at 9–18 |
| 2 | **Redirect existing improvement initiatives and spend to the hotspots**, while tracking the other 160 branches against a baseline (1.07 complaints per 1,000 customers) | No new budget (reuses the existing programme) | Months 0–6 |

Staff use of AI correlates with support (r = 0.63) and perceived usefulness (r = 0.62), not role or age,
which is why training comes first. The report also covers ethics and governance: vulnerable customers,
Consumer Duty, data protection, and decoupling between risk policy and practice.

---

## More analysis

| | |
|---|---|
| ![Benchmark](figures/fig_strat1_benchmark.png) | ![Dynamic capabilities](figures/fig_strat3_capabilities.png) |
| ![Staff AI adoption drivers](figures/fig_staff_adoption_drivers.png) | ![Stakeholder salience](figures/fig_stake1_salience.png) |
| ![Decoupling](figures/fig_inst_decoupling.png) | ![Sector diffusion](figures/fig_inst_diffusion.png) |

---

## Repository structure

```
analysis/meridian_analysis.py   full analysis, 28 commented boxes, run top to bottom
figures/                        charts produced by the script
data/README.md                  about the data (not included)
requirements.txt
```

## Run it

```bash
pip install -r requirements.txt
cd analysis
python meridian_analysis.py
```

The case datasets were provided as course material and aren't included; see [`data/README.md`](data/README.md).

## Limitations

- One bank, and a benchmark of only ten institutions
- 4.5% of complaint records are dated after the data cut-off
- Customer feedback has only 11 distinct comments across 12,000 responses
- The data show *where* complaints are concentrated, not *why*, which is what the pilot is designed to find out
