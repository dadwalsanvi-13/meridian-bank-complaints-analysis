# Meridian Bank plc: Complaints Diagnostic & Investment Recommendation

**Client question:** *Why are customer complaints rising in selected branches, and where should the bank invest to fix them?*

**Bottom line:** The complaint problem is real but narrower than leadership believed. **20 of 180 branches (11%) generate half of all complaints**, and the causes leaders suspected explain only **3%** of the difference. I recommend a **targeted ~£0.8m AI analytics pilot** in those 20 branches, in place of a **~£7.6m bank-wide rollout**, plus redirecting existing improvement spend at **no additional budget**.

| Scope | Data | Approach | Output |
|---|---|---|---|
| UK retail bank · 180 branches · 3.5m customers · 5,000 staff | 9 internal & external datasets, incl. complaint records, branch performance, staff network, improvement history, industry benchmarks | Hypothesis-driven diagnostic in Python: data-quality audit → root-cause testing → network & strategic analysis → costed options | Board-ready report with two recommendations, implementation roadmap and governance plan |

---

## 1. Situation

Leadership was preparing to approve a bank-wide investment in AI-enabled service analytics. The case for it rested on three beliefs that had never been tested:

1. Complaints had risen **27% year on year**.
2. The rise was driven by **staffing, technology, management practices, customer demographics or communication**.
3. Past improvement programmes (self-service kiosks, staff training) had been **well targeted** but delivered only temporary gains.

With the **FCA Consumer Duty** raising the regulatory stakes, the Executive Leadership Team needed to know where the problem actually sat before committing capital.

## 2. Approach

Each leadership belief was treated as a **hypothesis to be tested against evidence**, not as a premise.

| Hypothesis | Test | Result |
|---|---|---|
| Complaints are rising sharply | Year-on-year trend on complaint records | **Not supported**: +0.3%, not +27% |
| The problem is network-wide | Outlier detection (Q3 + 3 × IQR) across 180 branches | **Not supported**: concentrated in 20 hotspots |
| Suspected operational factors drive it | 10% gap test on 7 factors + least-squares regression | **Not supported**: no factor differs by ≥10%; R² = 0.033 |
| Improvement spend was targeted at need | Allocation of initiatives & spend vs. complaint share | **Not supported**: hotspots got 11% of spend for 50% of complaints |
| Best practice spreads from strong branches | Social network analysis (degree, betweenness, reciprocity) | **Not supported**: it spreads *from* the hotspots |

Every dataset was audited for completeness, duplicates, date validity and plausibility before use, and every figure in the report can be reproduced from the script.

---

## 3. Key findings

### Finding 1: Half of all complaints come from 11% of branches
Twenty "hotspot" branches sit far above the rest and produce **49.9%** of complaints. Overall volume is essentially flat (**+0.3%**). This is a **concentration problem, not a growth problem**, and a bank-wide fix would spend roughly 90% of its budget where the problem isn't.

![Twenty branches generate half of all complaints](figures/fig1_concentration.png)

### Finding 2: Leadership's suspected causes don't explain it
Hotspots complain about the **same things in the same proportions** as every other branch. None of the seven suspected factors differs meaningfully between the two groups, and together they explain only **3.3%** of the variation in complaints. **The real driver is still unidentified**, which is precisely what a targeted pilot should be designed to find.

![Hotspot complaint mix matches all other branches](figures/fig2_mix.png)

### Finding 3: Improvement spend followed branch count, not need
Hotspots received **3.9 initiatives per branch versus 3.8 elsewhere**, and **11.5% of spend for 50% of complaints**. One in three initiatives was discontinued. The bank has been treating symptoms evenly rather than concentrating resources on the source.

![Hotspots received the same improvement effort as every other branch](figures/fig3_initiatives.png)

### Finding 4: "Best practice" flows out of the struggling branches
Network analysis shows **12 hotspot branches are the sole source of best practice** for the other 168, with almost no flow back (reciprocity 0.25). These branches average **380 complaints versus 47** elsewhere. The bank may be **systematically spreading the habits of its weakest branches**, a risk no one had identified.

![Best practice flows out of 12 hotspot branches to every other branch](figures/fig_net2_network.png)

---

## 4. Recommendations

| | Recommendation | Investment | Timeline | Expected outcome |
|---|---|---|---|---|
| **1** | **Pilot AI complaint analytics in the 20 hotspot branches**, with a governance safeguard signed off by Risk/Compliance and staff training before launch | **~£0.8m** (vs ~£7.6m bank-wide; indicative) | Launch months 0–3 · run months 3–9 · scale/stop decision months 9–18 | Identifies the root cause the current data can't, covering 50% of complaints at ~10% of the cost |
| **2** | **Redirect existing improvement initiatives and spend to the hotspots**, with every initiative given a success measure and an early-stop rule | **£0 new budget** (reuses the existing £28.5m programme) | Months 0–6 | Aligns spend with need; protects the other 160 branches via a monitored baseline of 1.07 complaints per 1,000 customers |

**Why the business case holds:**
- **Cost:** about a 90% lower initial outlay than a bank-wide rollout, with the larger investment deferred until the pilot has proved value.
- **Regulatory:** 49% of vulnerable-customer complaints and higher Consumer Duty alert rates sit in the hotspots, so the pilot targets the bank's greatest conduct risk first.
- **Readiness:** Meridian's AI analytics maturity (65.9) is above the sector benchmark (52), so the capability exists.
- **Adoption risk addressed:** staff use of AI tracks support (r = 0.63) and perceived usefulness (r = 0.62), not role or age, so training is built in before launch.

**Risks & governance:** model bias against vulnerable customers (mitigated by human review of every case), decoupling of AI policy from practice (only 36% of logged model-governance risks are closed, so Risk signs off before go-live), data protection (DPO approval), and neglect of non-hotspot branches (monthly tracking against baseline).

---

## 5. Supporting analysis

| | |
|---|---|
| **Sector benchmark:** analytics maturity vs. complaint rate<br>![Benchmark](figures/fig_strat1_benchmark.png) | **Dynamic capabilities scorecard:** sensing, seizing, transforming<br>![Capabilities](figures/fig_strat3_capabilities.png) |
| **What drives staff AI adoption**<br>![Adoption drivers](figures/fig_staff_adoption_drivers.png) | **Stakeholder salience:** who needs attention<br>![Salience](figures/fig_stake1_salience.png) |
| **Governance: policy vs. practice**<br>![Decoupling](figures/fig_inst_decoupling.png) | **Sector diffusion of AI analytics**<br>![Diffusion](figures/fig_inst_diffusion.png) |

---

## 6. Skills demonstrated

| Area | Detail |
|---|---|
| **Problem structuring** | Hypothesis-driven diagnostic; reframed a "rising complaints" narrative into a concentration problem |
| **Data analysis** | Python (pandas, NumPy), data-quality auditing, outlier detection, regression (R²), correlation, benchmarking |
| **Network analytics** | networkx: degree and betweenness centrality, reciprocity, broker removal scenarios |
| **Data storytelling** | Action-titled charts in matplotlib with a consistent visual system (one highlight colour, sourced, minimal) |
| **Strategy & governance** | VRIN, dynamic capabilities, institutional theory, stakeholder salience, FCA Consumer Duty, AI governance |
| **Commercial judgement** | Costed options, phased roadmap, risk register, success measures and stop rules |

---

## Repository

```
analysis/meridian_analysis.py   end-to-end analysis, 28 documented steps, runs top to bottom
figures/                        charts generated by the script
data/README.md                  data note (source data not included)
requirements.txt
```

```bash
pip install -r requirements.txt
cd analysis && python meridian_analysis.py
```

**Data limitations, stated upfront:** single-bank case with a 10-bank benchmark; 4.5% of complaint records post-date the cut-off; customer free-text feedback is too sparse (11 distinct comments in 12,000 responses) to measure sentiment. Conclusions about *where* complaints concentrate are high-confidence; conclusions about *why* are deliberately left for the pilot to establish.

---

*Meridian Bank plc is a fictional organisation. This project was completed as part of the MSc Business Analytics programme at the University of Greenwich (2026). Source datasets were provided as course material and are not redistributed.*
