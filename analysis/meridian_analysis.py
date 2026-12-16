# APPENDIX A: PYTHON NOTEBOOK / SCRIPT - Meridian Bank plc complaints analysis
# Run the boxes in order, top to bottom. Data files must be in the same folder as the notebook.
# [Box 1] The toolkit: requirements, settings and reusable functions
# ------------------------------------------------------------------
# 1. REQUIREMENTS: load the libraries this analysis needs
import sys                                   # information about the Python we are running
import datetime                              # today's date, to record when the analysis was run
import numpy as np                           # numpy: calculations on numbers
import pandas as pd                          # pandas: tables of data (like Excel in Python)
import matplotlib                            # the charting library (imported to print its version)
import matplotlib.pyplot as plt              # matplotlib: charts
import networkx as nx                         # networkx: network analysis (Boxes 9 and 10)
import textwrap                              # textwrap: wraps long labels in charts (Box 13c)
# 2. SETTINGS: every setting in one place, so it is easy to find and change
TODAY = datetime.date.today().isoformat()    # today's date, e.g. 2026-11-29
IQR_MULTIPLIER = 3                           # outlier rule: complaints above Q3 + 3 x IQR
HOT = "#e07b00"                              # orange: the 20 hotspot branches, in every chart
OTHER = "#9aa5b1"                            # grey: all other branches, in every chart
G_HOT = "20 hotspot branches"                # label for the hotspot group
G_OTHER = "Other 160 branches"               # label for everyone else
SRC_COMPLAINTS = "Meridian complaints dataset, 2025-2026"                    # source note for complaint charts
SRC_INITIATIVES = "Meridian historical improvement records, 2022-2025"       # source note for initiative charts
plt.rcParams["figure.figsize"] = (9, 4.5)    # default chart size (width, height)
plt.rcParams["axes.spines.top"] = False      # remove the top border of charts (less clutter)
plt.rcParams["axes.spines.right"] = False    # remove the right border of charts (less clutter)
# 3. REUSABLE FUNCTIONS: write once, use many times
def finish_chart(fig, ax, title, source, filename):                  # define a reusable function (its job is described on the next line)
    """Give every chart the same finish: a title that states the finding, a source note, and a saved file."""
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")  # title on the left: it states the finding
    fig.text(0.01, -0.03, f"Source: {source}", fontsize=8, color="grey")   # every chart says where its data came from
    fig.savefig(filename, dpi=300, bbox_inches="tight")              # save a picture file for the report
    plt.show()                                                       # draw the chart
def section(title):                                                  # define a reusable function (its job is described on the next line)
    """Print a clear heading above results."""
    print("\n" + title.upper())                                      # the heading in capitals
    print("-" * len(title))                                          # a line underneath, the same length
print("Toolkit ready. Python", sys.version.split()[0], "| pandas", pd.__version__,
      "| matplotlib", matplotlib.__version__, "| run on", TODAY)      # record the environment and the date
# [Box 1a] Check the quality of every dataset before any analysis (Week 3 lab)
# ------------------------------------------------------------------
CUT_OFF = pd.Timestamp("2026-11-28")                       # <-- the date your report treats as 'today'; records after it are suspicious
# 1. LOAD each dataset as supplied (the raw files are never changed)
complaints = pd.read_excel("Meridian_Bank_Customer_Complaints_Dataset.xlsx", sheet_name="Complaint_Records")        # one row per complaint
feedback = pd.read_excel("Meridian_Bank_Customer_Feedback_Dataset.xlsx", sheet_name="Customer_Feedback")           # one row per feedback response
branch_perf = pd.read_excel("Meridian_Bank_Branch_Performance_Dataset1.xlsx", sheet_name="Branch_Performance")     # one row per branch per month
survey = pd.read_excel("Meridian_Bank_Technology_Adoption_Survey.xlsx", sheet_name="Staff_Survey")                  # one row per staff response
benchmark = pd.read_excel("Meridian_Bank_Competitor_Benchmark_Dataset_v2.xlsx")                                     # one row per bank per year
risks = pd.read_excel("Meridian_Bank_Governance_and_Risk_Dataset.xlsx", sheet_name="Risk_Register")                 # one row per logged risk
# 2. A REUSABLE CHECK: the same basic questions for every dataset
def quality_check(name, df, id_column=None):                    # define a reusable function (its job is described on the next line)
    """Report the basic quality of one table before any analysis."""
    duplicates = int(df.duplicated(id_column).sum()) if id_column else int(df.duplicated().sum())   # rows that appear more than once
    print(f"{name:<22} rows: {len(df):>6,}   duplicates: {duplicates:>3}   missing cells: {int(df.isna().sum().sum()):>4}")   # one line per dataset
section("Data quality check: the basics")                       # heading
quality_check("Complaints", complaints, "Complaint_ID")         # check the complaints
quality_check("Customer feedback", feedback, "Feedback_ID")     # check the feedback
quality_check("Branch performance", branch_perf)                # check the monthly branch data
quality_check("Staff survey", survey)                           # check the staff survey
quality_check("Competitor benchmark", benchmark)                # check the benchmark
quality_check("Risk register", risks)                           # check the risk register
# 3. SPECIFIC CHECKS: the problems that matter for this report
complaint_dates = pd.to_datetime(complaints["Complaint_Date"])  # complaint dates as real dates
late_share = (complaint_dates > CUT_OFF).mean()                 # share of complaints dated after the cut-off date
months = pd.to_datetime(branch_perf["Month"])                   # branch months as real dates
late_months = (months > CUT_OFF).mean()                         # share of branch-month rows after the cut-off
distinct_comments = feedback["Customer_Comment"].nunique()      # number of different feedback comments
implausible = int(((survey["Age_Group"] == "18-24") & (survey["Tenure_Years"] > 6)).sum())   # 18 to 24 year olds with over 6 years' tenure
customers = branch_perf.groupby("Branch_ID")["Customer_Count"].mean().sum()   # total customers across all branches
complaints_2025 = int((complaint_dates.dt.year == 2025).sum())  # complaints in 2025
own_rate = complaints_2025 / customers * 1000                   # our complaint rate per 1,000 customers
bench_rate = benchmark[(benchmark["Organisation"] == "Meridian Bank") & (benchmark["Year"] == 2025)]["Complaint_Rate_per_1000_Customers"].iloc[0]   # the benchmark's figure for Meridian
section("Data quality check: problems found")                   # heading
print(f"Complaints dated after {CUT_OFF.date()}:        {late_share:.1%} of records")                       # date problem
print(f"Branch data after {CUT_OFF.date()}:             {late_months:.1%} of rows (data run to {months.max():%b %Y})")   # date problem
print(f"Distinct feedback comments:            {distinct_comments} in {len(feedback):,} responses")          # repeated text
print(f"Implausible tenure in staff survey:    {implausible} of {len(survey):,} responses")                  # impossible values
print(f"Complaint rate per 1,000 customers:    {own_rate:.1f} in our records vs {bench_rate:.1f} in the benchmark (2025)")   # cannot be reconciled
# [Box 2] Evidence quality: your evidence scorecard (Week 3 lab)
# ------------------------------------------------------------------
# Same idea as the Week 3 scorecard: score each source for TRUSTWORTHINESS and for RELEVANCE to our question,
# then see which evidence is strong enough to lean on. The scores are YOUR judgement from what you know about each source, before the data is loaded.
QUESTION = "Why are complaints rising in selected branches, and what should Meridian prioritise?"   # the question every source is judged against
MY_SCORES = {                                                   # <-- these are your scores (1 = low, 5 = high); change them if your judgement changes
    "Complaint records":      {"type": "Organisational", "trust": 4, "relevance": 5},   # EBM type, then your trust and relevance scores
    "Branch performance":     {"type": "Organisational", "trust": 3, "relevance": 4},   # EBM type, then your trust and relevance scores
    "Improvement records":    {"type": "Organisational", "trust": 4, "relevance": 4},   # EBM type, then your trust and relevance scores
    "Communication network":  {"type": "Organisational", "trust": 4, "relevance": 2},   # EBM type, then your trust and relevance scores
    "Staff survey":           {"type": "Stakeholder",    "trust": 2, "relevance": 3},   # EBM type, then your trust and relevance scores
    "Customer feedback":      {"type": "Stakeholder",    "trust": 2, "relevance": 2},   # EBM type, then your trust and relevance scores
    "Competitor benchmark":   {"type": "Organisational", "trust": 3, "relevance": 3},   # EBM type, then your trust and relevance scores
    "Governance and risk":    {"type": "Organisational", "trust": 4, "relevance": 3},   # EBM type, then your trust and relevance scores
}                                                               # end of the list
scorecard = pd.DataFrame(MY_SCORES).T                           # turn the scores into a table (one row for each source)
scorecard["trust"] = scorecard["trust"].astype(int)             # make sure the trust scores are whole numbers
scorecard["relevance"] = scorecard["relevance"].astype(int)     # make sure the relevance scores are whole numbers
scorecard["strong"] = (scorecard["trust"] > 3) & (scorecard["relevance"] > 3)   # strong = above the middle on BOTH scores
section("Evidence quality: the scorecard")                      # heading
print(scorecard[["type", "trust", "relevance", "strong"]].to_string())   # the scores behind the chart
print("\nEvidence types covered:", ", ".join(sorted(scorecard["type"].unique())))   # which EBM source types we used (triangulation)
fig, ax = plt.subplots(figsize=(7.5, 5.2))                      # a square-ish chart
ax.axvline(3, color=OTHER, linestyle="--")                      # dividing line: middle of trustworthiness
ax.axhline(3, color=OTHER, linestyle="--")                      # dividing line: middle of relevance
seen = {}                                                       # how many labels already sit at each point
for name, row in scorecard.iterrows():                          # for each source...
    ax.scatter(row["trust"], row["relevance"], s=120,           # ...draw a dot (orange if it is strong evidence)
               color=HOT if row["strong"] else "#1f4e79")       # (continued from the line above)
    spot = (row["trust"], row["relevance"])                     # ...where its dot sits
    seen[spot] = seen.get(spot, 0) + 1                          # ...count the labels already at this spot
    side = "mid" if row["trust"] == 3 else ("right" if row["trust"] > 3 else "left")   # ...where the label goes: below (middle), right, or left of the dot
    dx, ha = {"mid": (0, "center"), "right": (8, "left"), "left": (-8, "right")}[side]   # ...sideways shift and text alignment for that place
    dy = -14 if side == "mid" else 6                            # ...labels in the middle column sit below the dot, the others just above it
    ax.annotate(name, spot, xytext=(dx, dy - 12 * (seen[spot] - 1)),   # ...repeated labels at one spot shift down
                textcoords="offset points", fontsize=8, ha=ha)  # ...and label it
for x, y, words in [(4.3, 5.35, "USE: trustworthy and relevant"),      # name the four corners
                    (1.2, 5.35, "CHECK: relevant but weak"),            # (continued from the line above)
                    (4.3, 0.55, "CONTEXT: reliable but off-topic"),     # (continued from the line above)
                    (1.2, 0.55, "SET ASIDE")]:                          # (continued from the line above)
    ax.text(x, y, words, fontsize=8, color="grey", ha="center") # write each corner's name
ax.set(xlim=(0.5, 5.8), ylim=(0.3, 5.7),                        # axis ranges
       xlabel="Trustworthiness (1 to 5)", ylabel="Relevance to the question (1 to 5)")   # axis labels
finish_chart(fig, ax, "Only some of the evidence is strong enough to lean on",   # title: it states the finding
             "My own appraisal of each source (Week 3 lab)", "fig_evidence_scorecard.png")   # source note and saved file
strong_list = scorecard[scorecard["strong"]].index.tolist()     # the strong evidence
weak_list = scorecard[~scorecard["strong"]].index.tolist()      # the evidence to treat with care
print("Strong evidence:", ", ".join(strong_list) if strong_list else "none")   # list it
print("Use with care:  ", ", ".join(weak_list) if weak_list else "none")       # list it
# [Box 2] Load the complaints data and check its quality
# ------------------------------------------------------------------
raw = pd.read_excel("Meridian_Bank_Customer_Complaints_Dataset.xlsx")   # the raw data: we never change this
def quality_check(df):                                               # define a reusable function (its job is described on the next line)
    """Report the basic quality of the complaints table before any analysis."""
    section("Data quality check")                                    # heading
    print("Rows:", len(df))                                          # how many complaints
    print("Duplicate complaint IDs:", df["Complaint_ID"].duplicated().sum())   # IDs that appear more than once
    print("Missing values:", int(df.isnull().sum().sum()))           # blank cells anywhere in the table
    print("Date range:", df["Complaint_Date"].min().date(), "to", df["Complaint_Date"].max().date())   # first and last dates
quality_check(raw)                                                   # check the raw data
c = raw.copy()                                                       # a CLEAN COPY to work on; raw stays untouched
# [Box 3] Finding 1: where are the complaints concentrated?
# ------------------------------------------------------------------
bc = c["Branch_ID"].value_counts()                                   # number of complaints for each branch
q1 = bc.quantile(0.25)                                               # first quartile: 25% of branches are below this
q3 = bc.quantile(0.75)                                               # third quartile: 75% of branches are below this
iqr = q3 - q1                                                        # the spread of the middle half of branches
threshold = q3 + IQR_MULTIPLIER * iqr                                # outlier rule: far above the typical range
hot = bc[bc > threshold]                                             # the hotspot branches (above the threshold)
share = hot.sum() / bc.sum() * 100                                   # their share of all complaints (%)
c["group"] = np.where(c["Branch_ID"].isin(hot.index), G_HOT, G_OTHER)   # label every complaint hotspot or other
section("Finding 1: concentration")                                  # heading
print(f"Threshold: {threshold:.0f} complaints")                      # the cut-off
print(f"Hotspot branches: {len(hot)} of {len(bc)}")                  # how many branches are above it
print(f"Their share of all complaints: {share:.1f}%")                # the headline figure
print(f"Average complaints: hotspot {hot.mean():.0f}, other {bc[bc <= threshold].mean():.0f}")   # the gap in size
print(f"Highest ordinary branch: {bc[bc <= threshold].max()}, lowest hotspot: {hot.min()}")      # the gap between groups
ranked = bc.sort_values(ascending=False)                             # branches from most to fewest complaints
colours = [HOT if v > threshold else OTHER for v in ranked.values]   # orange for hotspots, grey for the rest
fig, ax = plt.subplots(figsize=(10, 4.5))                            # create an empty chart
ax.bar(range(len(ranked)), ranked.values, color=colours, width=0.8)  # one bar per branch
ax.axhline(threshold, color="black", linestyle="--", linewidth=1)    # draw the threshold line
ax.text(len(ranked) - 1, threshold + 10, f"Threshold = {threshold:.0f}", ha="right")   # label the line
ax.text(len(hot) + 2, ranked.iloc[0] * 0.85, f"{G_HOT}\n= {share:.1f}% of all complaints",
        color=HOT, fontweight="bold", va="top")                      # label the hotspot group with its share
ax.text(len(ranked) * 0.6, threshold + 45, f"{G_OTHER}\n= {100 - share:.1f}% of all complaints",
        color="#5d6772", fontweight="bold")                          # label the other group with its share
ax.set_xlabel("180 branches, ranked by number of complaints")        # label the bottom axis
ax.set_ylabel("Number of complaints")                                # label the side axis
ax.set_xticks([])                                                    # hide the branch numbers (too many to read)
finish_chart(fig, ax, "Twenty branches generate half of all complaints", SRC_COMPLAINTS, "fig1_concentration.png")   # title, source, save
# [Box 3a] Is the reported rise in complaints visible in the data?
# ------------------------------------------------------------------
REPORTED_RISE = 27                                              # <-- the rise the briefing reports (%)
per_year = complaint_dates.dt.year.value_counts().sort_index()  # complaints in each calendar year
change = (per_year[2026] / per_year[2025] - 1) * 100            # % change, all records as supplied
same_days = lambda d: (d.dt.month < CUT_OFF.month) | ((d.dt.month == CUT_OFF.month) & (d.dt.day <= CUT_OFF.day))   # keep 1 Jan to 28 Nov of any year
like_2025 = int((same_days(complaint_dates) & (complaint_dates.dt.year == 2025)).sum())   # 2025, 1 Jan to 28 Nov
like_2026 = int((same_days(complaint_dates) & (complaint_dates.dt.year == 2026)).sum())   # 2026, 1 Jan to 28 Nov
like_change = (like_2026 / like_2025 - 1) * 100                 # % change, like for like
section("Is the reported rise in complaints visible in the data?")   # heading
print(f"All records:           2025 = {per_year[2025]:,}   2026 = {per_year[2026]:,}   change = {change:+.1f}%")   # whole years as supplied
print(f"1 Jan to 28 Nov only:  2025 = {like_2025:,}   2026 = {like_2026:,}   change = {like_change:+.1f}%")   # same dates in both years
print(f"The briefing reports +{REPORTED_RISE}%; the data show about {change:+.1f}%.")   # the comparison
# [Box 4] Finding 2: do hotspot branches complain about different things?
# ------------------------------------------------------------------
LEADER_FACTOR = {"Waiting Time": "Staffing", "Digital Banking Failure": "Technology",      # which suspected factor each
                 "Staff Conduct": "Management practice", "Communication Failure": "Communication",   # complaint type relates to
                 "Mortgage Processing": "not on leaders' list"}      # (our judgement, explained in the text)
mix = c.groupby("group")["Complaint_Category"].value_counts(normalize=True).unstack(0) * 100   # % of each group's complaints, by type
top5 = mix[G_HOT].sort_values(ascending=False).head(5).index         # the five biggest types in the hotspots
mix = mix.loc[top5][::-1]                                            # keep those five; reverse so the biggest is on top
section("Finding 2: complaint mix (% of each group's complaints)")   # heading
print(mix.round(1))                                                  # the numbers behind the chart
y = np.arange(len(mix))                                              # one position for each complaint type
h = 0.38                                                             # height of each bar
fig, ax = plt.subplots(figsize=(9, 4.8))                             # create an empty chart
ax.barh(y + h / 2, mix[G_HOT], h, color=HOT, label=G_HOT)            # orange bars: the hotspot branches
ax.barh(y - h / 2, mix[G_OTHER], h, color=OTHER, label=G_OTHER)      # grey bars: all other branches
for i, (a, b) in enumerate(zip(mix[G_HOT], mix[G_OTHER])):           # label each bar with its value
    ax.text(a + 0.3, i + h / 2, f"{a:.1f}%", va="center", fontsize=9)    # hotspot value
    ax.text(b + 0.3, i - h / 2, f"{b:.1f}%", va="center", fontsize=9)    # other value
ax.set_yticks(y)                                                     # one label per complaint type
ax.set_yticklabels([f"{k}\n({LEADER_FACTOR[k]})" for k in mix.index])    # complaint type plus the suspected factor
ax.set_xlim(0, 26)                                                   # axis starts at zero
ax.set_xlabel("Share of each group's complaints (%)")                # label the bottom axis
ax.legend(frameon=False, loc="lower right")                          # key for the two colours
finish_chart(fig, ax, "Hotspot branches have the same complaint mix as all others", SRC_COMPLAINTS, "fig2_mix.png")   # title, source, save
# [Box 5] Finding 3: did hotspot branches get different improvement effort?
# ------------------------------------------------------------------
r = pd.read_excel("Meridian_Bank_Historical_Improvement_Records.xlsx")   # one row per improvement initiative
r["group"] = np.where(r["Branch_ID"].isin(hot.index), G_HOT, G_OTHER)    # label each initiative hotspot or other
branches_in_group = pd.Series({G_HOT: len(hot), G_OTHER: len(bc) - len(hot)})   # number of branches in each group
per_branch = r.groupby("group").size() / branches_in_group           # initiatives per branch
spend = r.groupby("group")["Investment_GBP"].mean() / 1000           # average spend per initiative (£000)
dropped = r.groupby("group")["Implementation_Status"].apply(lambda s: (s == "Discontinued").mean() * 100)   # % discontinued
section("Finding 3: improvement effort")                             # heading
print(pd.DataFrame({"per_branch": per_branch, "spend_k": spend, "discontinued_pct": dropped}).round(2))   # the numbers
panels = [("Initiatives per branch", per_branch, "{:.1f}"),          # (panel title, values, number format)
          ("Spend per initiative (£000)", spend, "£{:.0f}k"),
          ("Initiatives discontinued (%)", dropped, "{:.0f}%")]
fig, axes = plt.subplots(1, 3, figsize=(11, 3.8))                    # three small charts side by side
for ax, (name, vals, fmt) in zip(axes, panels):                      # draw each panel
    vals = vals[[G_HOT, G_OTHER]]                                    # hotspot first, then other
    ax.bar(["Hotspot\n(20)", "Other\n(160)"], vals.values, color=[HOT, OTHER])   # two bars per panel
    for i, v in enumerate(vals.values):                              # label each bar with its value
        ax.text(i, v, fmt.format(v), ha="center", va="bottom", fontsize=10)      # the number above the bar
    ax.set_ylim(0, vals.max() * 1.25)                                # axis starts at zero, with room for labels
    ax.set_title(name, fontsize=10)                                  # panel title
fig.suptitle("Hotspot branches received the same improvement effort as every other branch",
             x=0.01, ha="left", fontweight="bold")                   # one title for the whole chart
fig.text(0.01, -0.03, f"Source: {SRC_INITIATIVES}", fontsize=8, color="grey")   # source note
fig.savefig("fig3_initiatives.png", dpi=300, bbox_inches="tight")    # save a picture file for the report
plt.show()                                                           # draw the chart
# [Box 6] Do the data support the leaders' suspected factors?
# ------------------------------------------------------------------
GAP_THRESHOLD = 10                           # a gap of 10% or more counts as a 'clear gap' (a screening rule, not a statistical test)
b = pd.read_excel("Meridian_Bank_Branch_Performance_Dataset1.xlsx")   # monthly branch data: staffing, waits, digital, and so on
bm = b.groupby("Branch_ID").mean(numeric_only=True)                  # average each branch over the 24 months
bm["customers_per_fte"] = bm["Customer_Count"] / bm["Staffing_Levels_FTE"]   # workload: customers for each member of staff
bm["group"] = np.where(bm.index.isin(hot.index), G_HOT, G_OTHER)     # label each branch hotspot or other
by_branch = bm.groupby("group").mean(numeric_only=True)              # average of each measure for the two groups
by_complaint = c.groupby("group").agg(avg_age=("Customer_Age", "mean"),   # customer averages for the two groups
    pct_vulnerable=("Vulnerable_Customer", lambda s: (s == "Y").mean() * 100))   # % of complaints from vulnerable customers
share = c.groupby("group")["Complaint_Category"].value_counts(normalize=True).unstack(0) * 100   # complaint type shares (%)
CLAIMS = [                                   # (suspected factor, indicator we can measure, values for the two groups)
    ("Staffing shortages", "Staff (FTE) per branch", by_branch["Staffing_Levels_FTE"]),
    ("Staffing shortages", "Customers per FTE", by_branch["customers_per_fte"]),
    ("Staffing shortages", "Average wait time (min)", by_branch["Avg_Wait_Time_Minutes"]),
    ("Technology failures", "Digital adoption rate (%)", by_branch["Digital_Adoption_Rate"]),
    ("Technology failures", "Self-service kiosks per branch", by_branch["Self_Service_Kiosks"]),
    ("Technology failures", "Digital failure share of complaints (%)", share.loc["Digital Banking Failure"]),
    ("Management practices", "Staff turnover (%), indirect indicator", by_branch["Employee_Turnover_Percent"]),
    ("Customer demographics", "Average customer age", by_complaint["avg_age"]),
    ("Customer demographics", "Vulnerable customers (% of complaints)", by_complaint["pct_vulnerable"]),
    ("Communication issues", "Communication failure share of complaints (%)", share.loc["Communication Failure"]),
]                                            # end of the list
rows = []                                    # an empty list to hold one row per indicator
for belief, indicator, v in CLAIMS:          # go through each suspected factor
    gap = (v[G_HOT] / v[G_OTHER] - 1) * 100  # % difference: hotspot compared with other
    rows.append({"Suspected factor": belief, "Indicator": indicator,   # save one row of the table
                 "Hotspot": round(v[G_HOT], 1), "Other": round(v[G_OTHER], 1),
                 "Gap (%)": round(gap, 1),
                 "Reading": "Clear gap" if abs(gap) >= GAP_THRESHOLD else "No clear gap"})   # apply the stated rule
claims = pd.DataFrame(rows)                  # turn the list into a table
section("Do the data support the leaders' suspected factors?")       # heading
print(claims.to_string(index=False))         # show the whole table
# [Box 7a] How much of the difference in complaints do the leaders' factors explain? (R-squared)
# ------------------------------------------------------------------
FACTORS = ["Staffing_Levels_FTE", "Avg_Wait_Time_Minutes", "Self_Service_Kiosks",   # measures linked to the leaders' suspected factors
           "Digital_Adoption_Rate", "Employee_Turnover_Percent", "Customer_Count"]   # (continued from the line above)
branch = branch_perf.groupby("Branch_ID")[FACTORS].mean()            # one row per branch: its average on each measure over the months
branch["complaints"] = complaints.groupby("Branch_ID").size()        # add each branch's total number of complaints
X = np.column_stack([np.ones(len(branch)), branch[FACTORS].values])  # the measures, plus a column of ones for the intercept
y = branch["complaints"].values                                      # what we are trying to explain: complaints per branch
coef = np.linalg.lstsq(X, y, rcond=None)[0]                          # best-fitting straight-line weights (ordinary least squares)
pred = X @ coef                                                      # complaints the measures would predict for each branch
r2 = 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()       # R-squared: share of the differences the measures explain
section("Finding 2: how much do the leaders' factors explain? (R-squared)")   # heading
print(f"Branches: {len(branch)}")                                    # number of branches used
print(f"R-squared = {r2:.3f}  (the six measures explain about {r2 * 100:.0f}% of the differences in complaints)")   # the result
# [Box 8] Network 1: do hotspot branches talk to head office less?
# ------------------------------------------------------------------
EDGES_FILE = "Meridian_Bank_Communication_Network_v2.xlsx"           # the communication network workbook (two sheets)
SRC_NETWORK = "Meridian communication network, 2025-2026"            # source note for network charts
e = pd.read_excel(EDGES_FILE, sheet_name="Edges")                    # one row per message type, per pair, per month
nodes = pd.read_excel(EDGES_FILE, sheet_name="Nodes")                # one row per branch or central function
BRANCHES = set(nodes.loc[nodes["Node_Type"] == "Branch", "Node_ID"])   # the 180 branch IDs
e["group"] = np.where(e["Source_Node"].isin(hot.index), G_HOT, G_OTHER)   # label every message by the sending branch's group
to_hq = e[e["Source_Node"].isin(BRANCHES) & ~e["Target_Node"].isin(BRANCHES)]   # messages from branches to central functions
hq = to_hq.groupby(["Communication_Type", "group"])["Communication_Frequency"].sum().unstack()   # total contacts by type and group
hq[G_HOT] = hq[G_HOT] / len(hot)                                     # average per hotspot branch
hq[G_OTHER] = hq[G_OTHER] / (len(bc) - len(hot))                     # average per other branch
hq = hq.sort_values(G_OTHER)                                         # smallest to largest, so the biggest sits on top
section("Network 1: contacts with head office (average per branch)")  # heading
print(hq.round(0).astype(int))                                       # the numbers behind the chart
print("Total per branch: hotspot", int(hq[G_HOT].sum()), "| other", int(hq[G_OTHER].sum()))   # the headline comparison
y = np.arange(len(hq))                                               # one position for each message type
h = 0.38                                                             # height of each bar
fig, ax = plt.subplots(figsize=(9, 4.8))                             # create an empty chart
ax.barh(y + h / 2, hq[G_HOT], h, color=HOT, label=G_HOT)             # orange bars: hotspot branches
ax.barh(y - h / 2, hq[G_OTHER], h, color=OTHER, label=G_OTHER)       # grey bars: all other branches
ax.set_yticks(y)                                                     # one label per message type
ax.set_yticklabels(hq.index)                                         # the message type names
ax.set_xlabel("Contacts with central functions per branch, 2025-2026")   # label the bottom axis
ax.legend(frameon=False, loc="lower right")                          # key for the two colours
finish_chart(fig, ax, "Hotspot branches contact head office about as often as other branches", SRC_NETWORK, "fig_net1_hq.png")   # title, source, save
# [Box 9] Network 2: draw who shares best practice with whom
# ------------------------------------------------------------------
bb = e[e["Source_Node"].isin(BRANCHES) & e["Target_Node"].isin(BRANCHES)]   # branch-to-branch messages only
bp = bb[bb["Communication_Type"] == "Best Practice Sharing"]         # keep the best-practice messages
senders = set(bp["Source_Node"])                                     # branches that ever send best practice
hot_set = set(hot.index)                                             # the 20 hotspot IDs, as a set
other_set = BRANCHES - hot_set                                       # the 160 other branch IDs
G = nx.DiGraph()                                                     # the full branch network: sender -> receiver (knowledge AND best-practice sharing)
G.add_nodes_from(BRANCHES)                                           # every branch is a node
for (s, t), w in bb.groupby(["Source_Node", "Target_Node"])["Communication_Frequency"].sum().items():   # total messages per pair
    G.add_edge(s, t, weight=w)                                       # one tie per pair of branches
GB = nx.DiGraph()                                                    # a second network: best-practice sharing only (used for the drawing)
GB.add_nodes_from(BRANCHES)                                          # every branch is a node
GB.add_edges_from(set(zip(bp["Source_Node"], bp["Target_Node"])))    # one tie per sender-receiver pair
section("Network 2: best-practice sharing")                          # heading
print(f"Branches that send best practice: {len(senders)} of {len(BRANCHES)}")   # how many senders
print(f"  of which hotspots: {len(senders & hot_set)} of {len(hot_set)} | others: {len(senders & other_set)} of {len(other_set)}")   # who they are
print(f"Each sender reaches on average {bp.groupby('Source_Node')['Target_Node'].nunique().mean():.0f} different branches")   # their reach
print(f"Network density (all branch-to-branch sharing): {nx.density(G):.2f}")   # how connected overall
print(f"Reciprocity (all branch-to-branch sharing): {nx.reciprocity(G):.2f} (share of ties that are returned)")     # how often a tie is two-way
ring1 = sorted(senders)                                              # inner ring: the 12 branches that send best practice
ring2 = sorted(hot_set - senders)                                    # middle ring: the other 8 hotspot branches
ring3 = sorted(other_set)                                            # outer ring: the 160 other branches
pos = nx.shell_layout(GB, nlist=[ring1, ring2, ring3])               # fixed positions: three circles
fig, ax = plt.subplots(figsize=(8, 8))                               # a square canvas
nx.draw_networkx_edges(GB, pos, ax=ax, edge_color=HOT, alpha=0.06, arrows=False, width=0.6)   # the ties, faint because there are so many
nx.draw_networkx_nodes(GB, pos, nodelist=ring3, ax=ax, node_color=OTHER, node_size=40)   # grey dots: the 160 other branches
nx.draw_networkx_nodes(GB, pos, nodelist=ring2, ax=ax, node_color=HOT, node_size=140, edgecolors="white")   # small orange: hotspots that do not send
nx.draw_networkx_nodes(GB, pos, nodelist=ring1, ax=ax, node_color=HOT, node_size=380, edgecolors="black")   # large orange: the 12 senders
nx.draw_networkx_labels(GB, pos, labels={n: n for n in ring1}, ax=ax, font_size=6)   # name the 12 senders
ax.axis("off")                                                       # no axes on a network drawing
ax.set_aspect("equal")                                               # keep the circles round
finish_chart(fig, ax, "Best practice flows out of 12 hotspot branches to every other branch", SRC_NETWORK, "fig_net2_network.png")   # title, source, save
# [Box 10] Network 3: who are the brokers, and what if they stop sharing?
# ------------------------------------------------------------------
U = G.to_undirected()                                                # ignore direction: who is connected to whom
degree = pd.Series(dict(U.degree()))                                 # degree: number of branches each branch is tied to
between = pd.Series(nx.betweenness_centrality(U))                    # betweenness: how often a branch sits between two others (brokerage)
pos_df = pd.DataFrame({"degree": degree, "betweenness": between})    # one table with both measures
pos_df["group"] = np.where(pos_df.index.isin(hot_set), G_HOT, G_OTHER)   # hotspot or other
section("Network 3: position of each group")                         # heading
print(pos_df.groupby("group")[["degree", "betweenness"]].mean().round(3))   # average position of each group
print("\nTop 5 brokers:")                                            # heading for the list
print(pos_df.sort_values("betweenness", ascending=False).head(5).round(3))   # the five biggest brokers
fig, ax = plt.subplots(figsize=(8, 4.8))                             # create an empty chart
for g, colour in [(G_OTHER, OTHER), (G_HOT, HOT)]:                   # draw grey first, orange on top
    sub = pos_df[pos_df["group"] == g]                               # the branches in this group
    ax.scatter(sub["degree"], sub["betweenness"], s=60, color=colour, label=g)   # one dot per branch
ax.text(pos_df["degree"].max(), pos_df["betweenness"].max() * 0.82, "The 12 best-practice\nsenders (e.g. BR027)", ha="right", color=HOT, fontweight="bold")   # one label for the whole cluster
ax.set_xlabel("Degree (number of branches it is tied to)")           # label the bottom axis
ax.set_ylabel("Betweenness (brokerage)")                             # label the side axis
ax.legend(frameon=False, loc="center right")                         # key for the two colours
finish_chart(fig, ax, "The 12 best-practice senders are the hubs and brokers of the network", SRC_NETWORK, "fig_net3_brokers.png")   # title, source, save
reach = bp.groupby("Source_Node")["Target_Node"].nunique() / (len(BRANCHES) - 1) * 100   # % of other branches each sender reaches directly
reach = reach.sort_values()                                          # smallest to largest, so the biggest sits on top
print(f"\nEach sender reaches {reach.min():.0f}% to {reach.max():.0f}% of the other branches directly")   # the range of reach
print(f"The 12 senders together are the only source of best practice for the other {len(BRANCHES) - len(senders)} branches")   # dependence
fig, ax = plt.subplots(figsize=(8, 4))                               # create an empty chart
ax.barh(reach.index, reach.values, color=HOT)                        # one bar per sender
ax.set_xlim(0, 100)                                                  # axis starts at zero
ax.set_xlabel("% of other branches reached directly")                # label the bottom axis
finish_chart(fig, ax, "Each of the 12 senders reaches about two-thirds of the network", SRC_NETWORK, "fig_net3_reach.png")   # title, source, save
# [Box 11] Strategic 1: does spending on analytics buy fewer complaints? (Week 7 benchmark)
# ------------------------------------------------------------------
SRC_BENCH = "Meridian competitor benchmark dataset, 2022-2026"      # source note for the benchmark chart
bm_all = pd.read_excel("Meridian_Bank_Competitor_Benchmark_Dataset_v2.xlsx")   # 10 banks x 5 years
bm_all.columns = ["bank", "year", "satisfaction", "complaints_per_1000", "analytics_gbp_m", "digital_index", "ai_maturity"]   # shorter column names
latest = bm_all[bm_all["year"] == bm_all["year"].max()].set_index("bank")    # the most recent year
first = bm_all[bm_all["year"] == bm_all["year"].min()].set_index("bank")     # the first year
change = (latest["complaints_per_1000"] - first["complaints_per_1000"]).sort_values()   # change in complaint rate, 2022 to 2026
slope, intercept = np.polyfit(latest["analytics_gbp_m"], latest["complaints_per_1000"], 1)   # a simple straight-line trend
latest["expected"] = intercept + slope * latest["analytics_gbp_m"]           # complaint rate the trend line predicts for each bank
gap = latest.loc["Meridian Bank", "complaints_per_1000"] - latest.loc["Meridian Bank", "expected"]   # Meridian above (+) or below (-) the trend
section(f"Strategic 1: analytics spending and complaints, {bm_all['year'].max()}")   # heading
print(latest[["analytics_gbp_m", "ai_maturity", "complaints_per_1000"]].sort_values("complaints_per_1000").round(1))   # the numbers behind the chart
print(f"\nChange in complaints per 1,000 customers since 2022: Meridian {change['Meridian Bank']:+.1f} (largest fall of the 10 banks: {change.idxmin() == 'Meridian Bank'})")   # Meridian's improvement
print(f"Meridian is {gap:+.1f} complaints per 1,000 away from the trend line for its spending (+ = more complaints than expected)")   # its position against the trend
print(f"Correlation between spending and complaint rate: {latest['analytics_gbp_m'].corr(latest['complaints_per_1000']):.2f} (10 banks only)")   # strength of the link
fig, ax = plt.subplots(figsize=(8, 4.8))                             # create an empty chart
xs = np.linspace(latest["analytics_gbp_m"].min(), latest["analytics_gbp_m"].max(), 50)   # points along the trend line
ax.plot(xs, intercept + slope * xs, color="#c8c8c8", linestyle="--", linewidth=1.2)   # draw the trend line in light grey
OFFSET = {"Meridian Bank": (8, 10), "Unity Financial": (-80, 8), "Britannia Banking": (-95, -14)}   # label positions, so close banks do not overlap
for bank, row in latest.iterrows():                                  # one dot per bank
    colour = HOT if bank == "Meridian Bank" else OTHER               # Meridian in orange, the rest in grey
    ax.scatter(row["analytics_gbp_m"], row["complaints_per_1000"], s=110, color=colour, zorder=3)   # the dot
    ax.annotate(bank, (row["analytics_gbp_m"], row["complaints_per_1000"]), xytext=OFFSET.get(bank, (6, 5)), textcoords="offset points",
                fontsize=9 if bank == "Meridian Bank" else 8, fontweight="bold" if bank == "Meridian Bank" else "normal",
                color=HOT if bank == "Meridian Bank" else "black")   # the bank's name (Meridian in bold orange)
ax.set_xlabel("Analytics investment 2026 (£m)")                      # label the bottom axis
ax.set_ylabel("Complaints per 1,000 customers 2026")                 # label the side axis
ax.set_ylim(0, latest["complaints_per_1000"].max() + 3)              # axis starts at zero
finish_chart(fig, ax, "Banks that spend more on analytics have fewer complaints, and Meridian sits on the trend", SRC_BENCH, "fig_strat1_benchmark.png")   # title, source, save
# [Box 12] Strategic 2: are hotspot staff less ready to use AI? (Week 8 TAM)
# ------------------------------------------------------------------
SRC_SURVEY = "Meridian technology adoption staff survey (6,000 staff)"  # source note for the survey chart
sv = pd.read_excel("Meridian_Bank_Technology_Adoption_Survey.xlsx")  # one row per member of staff
sv["group"] = np.where(sv["Branch_ID"].isin(hot.index), G_HOT, G_OTHER)   # label each member of staff by their branch's group
MEASURES = {"Performance_Expectancy": "Expects AI to help (usefulness)",   # TAM belief 1
            "Effort_Expectancy": "Expects AI to be easy to use",          # TAM belief 2
            "Social_Influence": "Colleagues encourage use",               # social influence
            "Facilitating_Conditions": "Has the support needed",          # enabling conditions
            "Trust_in_AI": "Trusts AI",                                   # trust
            "AI_Anxiety": "Anxious about AI",                             # anxiety
            "Behavioural_Intention": "Intends to use AI",                 # intention
            "Actual_Usage": "Actually uses AI"}                           # usage
sg = sv.groupby("group")[list(MEASURES)].mean().T                    # average score (1-7) for each group
sg.index = list(MEASURES.values())                                   # readable names
sg["gap_%"] = (sg[G_HOT] / sg[G_OTHER] - 1) * 100                    # hotspot compared with other, in %
section("Strategic 2: staff readiness to use AI (average score, 1 to 7)")   # heading
print(sg.round(2))                                                   # the numbers behind the chart
print(f"\nLargest gap between hotspot and other staff: {sg['gap_%'].abs().max():.1f}%")   # how big the biggest difference is
y = np.arange(len(sg))                                               # one position for each measure
h = 0.38                                                             # height of each bar
fig, ax = plt.subplots(figsize=(9, 4.8))                             # create an empty chart
ax.barh(y + h / 2, sg[G_HOT], h, color=HOT, label=G_HOT)             # orange bars: hotspot staff
ax.barh(y - h / 2, sg[G_OTHER], h, color=OTHER, label=G_OTHER)       # grey bars: all other staff
ax.set_yticks(y)                                                     # one label per measure
ax.set_yticklabels(sg.index)                                         # the measure names
ax.invert_yaxis()                                                    # first measure at the top
ax.set_xlim(0, 7)                                                    # the survey scale is 1 to 7; axis starts at zero
ax.set_xlabel("Average score (1 = low, 7 = high)")                   # label the bottom axis
ax.legend(frameon=False, loc="lower right")                          # key for the two colours
finish_chart(fig, ax, "Staff in hotspot branches are as ready to use AI as staff elsewhere", SRC_SURVEY, "fig_strat2_ai_readiness.png")   # title, source, save
# [Box 13a] Strategic 3a: why Pioneer Banking is the comparison bank (Week 7 benchmark, as Harbour & Hale in the lab)
# ------------------------------------------------------------------
M = "Meridian Bank"                                                  # Meridian's name in the benchmark
yr0, yr1 = bm_all["year"].min(), bm_all["year"].max()                # first and last year (from Box 11)
a = bm_all[bm_all["year"] == yr0].set_index("bank")                  # every bank in the first year
b = bm_all[bm_all["year"] == yr1].set_index("bank")                  # every bank in the latest year
change = pd.DataFrame({"satisfaction_gain": b["satisfaction"] - a["satisfaction"],                     # satisfaction points gained
                       "complaints_fall": -(b["complaints_per_1000"] - a["complaints_per_1000"]),      # complaints per 1,000 removed (positive = fewer complaints)
                       "ai_gain": b["ai_maturity"] - a["ai_maturity"],                                 # AI maturity gained
                       "spend_2026_gbp_m": b["analytics_gbp_m"]})                                      # analytics spend in the latest year
PEER = change.drop(M)["satisfaction_gain"].idxmax()                  # the competitor improving fastest on customer satisfaction (the lab's rule)
top_on_complaints = change.drop(M)["complaints_fall"].idxmax()       # the competitor with the biggest fall in complaints
rank_ai = int(change.drop(M)["ai_gain"].rank(ascending=False)[PEER]) # where the chosen bank ranks among the nine on AI maturity gain
section(f"Strategic 3a: choosing the comparison bank, {yr0} to {yr1}")   # heading
print(change.sort_values("satisfaction_gain", ascending=False).round(1).to_string())   # all ten banks, fastest satisfaction gain first
print(f"\nSelected: {PEER}, the competitor with the largest satisfaction gain since {yr0} ({change.loc[PEER, 'satisfaction_gain']:+.1f} points; Meridian {change.loc[M, 'satisfaction_gain']:+.1f}).")   # the rule and the result
print(f"Largest fall in complaints among competitors: {top_on_complaints} ({change.loc[top_on_complaints, 'complaints_fall']:.1f} per 1,000); {PEER}: {change.loc[PEER, 'complaints_fall']:.1f}.")   # second check
print(f"{PEER} ranks {rank_ai} of 9 competitors on AI maturity gain, so the choice rests on outcomes, not on AI maturity.")   # the honest limit
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=False)      # two rankings side by side
for ax, col, xlab in [(axes[0], "satisfaction_gain", "Satisfaction score gained, 2022 to 2026 (points)"),            # left: the selection rule
                      (axes[1], "complaints_fall", "Complaints per 1,000 removed, 2022 to 2026")]:                  # right: the problem we are solving
    d = change[col].sort_values(ascending=True)                      # smallest at the bottom, largest at the top
    ax.barh([n.replace(" Banking", "").replace(" Bank", "").replace(" Financial", "").replace(" Finance", "").replace(" Trust", "") for n in d.index],
            d.values, color=[HOT if n == M else OTHER for n in d.index])   # Meridian orange, every competitor grey
    ax.axvline(0, color="black", linewidth=0.8)                      # zero line (some banks got worse)
    ax.set_xlabel(xlab, fontsize=9)                                  # what each panel measures
fig.subplots_adjust(bottom=0.2, wspace=0.45)                         # room for the labels and the source note
if top_on_complaints == PEER:                                        # the chosen bank leads on both outcome measures
    title = f"{PEER} improved most of the nine competitors on both satisfaction and complaints"   # the finding, stated from the numbers
else:                                                                # otherwise name only what the rule shows
    title = f"{PEER} improved customer satisfaction most of the nine competitors"   # the claim the rule supports
finish_chart(fig, axes[0], title, f"Meridian competitor benchmark dataset, {yr0}-{yr1}", "fig_strat3a_peer_choice.png")   # title, source, save
# [Box 13b] Strategic 3b: Meridian against Pioneer Banking on measurable proxies (Week 7 benchmark)
# ------------------------------------------------------------------
PEER = "Pioneer Banking"                                             # <-- the comparison bank (change to another bank in the benchmark if you prefer)
M = "Meridian Bank"                                                  # Meridian's name in the benchmark
yr0, yr1 = bm_all["year"].min(), bm_all["year"].max()                # first and last year (from Box 11)
a = bm_all[bm_all["year"] == yr0].set_index("bank")                  # every bank in the first year
b = bm_all[bm_all["year"] == yr1].set_index("bank")                  # every bank in the latest year
def proxies(bank):                                                   # reusable function: the measurable proxies for one bank
    """Speed of change and spend efficiency for one bank, 2022 to 2026."""
    return {"ai_gain": b.loc[bank, "ai_maturity"] - a.loc[bank, "ai_maturity"],                 # AI maturity gained
            "digital_gain": b.loc[bank, "digital_index"] - a.loc[bank, "digital_index"],        # digital capability gained
            "complaints_removed_per_gbp_m":                                                      # complaints removed per extra GBP 1m of analytics spend
                -(b.loc[bank, "complaints_per_1000"] - a.loc[bank, "complaints_per_1000"]) / (b.loc[bank, "analytics_gbp_m"] - a.loc[bank, "analytics_gbp_m"])}   # (a positive number = complaints fell)
pm, pp = proxies(M), proxies(PEER)                                   # Meridian's and the peer's proxies
LABELS = {"ai_gain": "AI maturity gained\n(transforming proxy)",     # readable names for the chart
          "digital_gain": "Digital capability gained\n(transforming proxy)",   # (continued from the line above)
          "complaints_removed_per_gbp_m": "Complaints per 1,000 removed\nper extra GBP 1m spend (seizing proxy)"}   # (continued from the line above)
section(f"Strategic 3b: Meridian against {PEER}, {yr0} to {yr1}")    # heading
print(pd.DataFrame({M: pm, PEER: pp}).round(2).to_string())   # the numbers behind the chart
print(f"\n{yr1} levels:       complaints per 1,000: Meridian {b.loc[M, 'complaints_per_1000']:.1f} vs {PEER} {b.loc[PEER, 'complaints_per_1000']:.1f}"
      f" | satisfaction: {b.loc[M, 'satisfaction']:.1f} vs {b.loc[PEER, 'satisfaction']:.1f}"
      f" | analytics spend GBP m: {b.loc[M, 'analytics_gbp_m']:.1f} vs {b.loc[PEER, 'analytics_gbp_m']:.1f}")   # where each bank ends up
print("Sensing has no proxy in the benchmark, so it stays your own judgement in Box 13.")   # the limit on this comparison
gap = b.loc[M, "complaints_per_1000"] - b.loc[PEER, "complaints_per_1000"]   # Meridian's complaint rate above (+) the peer's
keeps_pace = all(pm[k] >= pp[k] for k in pm)                         # Meridian at least matches the peer on all three proxies
if keeps_pace and gap > 0:                                           # same pace of change, yet more complaints
    title = f"Meridian has kept pace with {PEER} since {yr0}, yet has {gap:.1f} more complaints per 1,000"   # the finding, stated from the numbers
else:                                                                # otherwise stay neutral
    title = f"Meridian and {PEER} compared on speed of change since {yr0}"   # no claim beyond the comparison
fig, axes = plt.subplots(1, 3, figsize=(11, 4))                    # one small chart per proxy
for ax, key in zip(axes, pm):                                        # draw each proxy
    ax.bar([M.replace(" Bank", ""), PEER.replace(" Banking", "")], [pm[key], pp[key]], color=[HOT, OTHER], width=0.6)   # Meridian orange, peer grey
    ax.set_xlabel(LABELS[key], fontsize=9)                           # what this panel measures (under the bars, so the main title stays clear)
    ax.set_ylim(0, max(pm[key], pp[key]) * 1.25)                     # axis starts at zero
    for i, v in enumerate([pm[key], pp[key]]):                       # write the value on each bar
        ax.text(i, v, f"{v:.1f}" if key != "complaints_removed_per_gbp_m" else f"{v:.2f}", ha="center", va="bottom", fontsize=9)   # the number
fig.subplots_adjust(bottom=0.25, wspace=0.35)                         # room for the source note
finish_chart(fig, axes[0], title, f"Meridian competitor benchmark dataset, {yr0}-{yr1}; proxies calculated from it", "fig_strat3b_pioneer.png")   # title, source, save
# [Box 13c] Strategic 3: dynamic capabilities, Meridian against Pioneer Banking (Week 7 dynamic capabilities, as the lab's Box 5)
# ------------------------------------------------------------------
BLUE = "#1f4e79"                                                     # the comparison bank's colour (the lab's blue)
SCORECARD = {                                # <-- type your own score (1 = weak, 5 = strong) in place of None; leave Pioneer's as None where there is no data
    "Sensing":      {"Meridian": 2, "Pioneer": None,                          # spotting problems and causes
                     "evidence": "Meridian: none of seven suspected factors differs by 10% or more between hotspot and other branches, largest 9.8% (Finding 2). Pioneer: no data in the benchmark"},   # the evidence behind the scores
    "Seizing":      {"Meridian": 1, "Pioneer": None,                          # turning insight into targeted action
                     "evidence": "Meridian: hotspots got 11% of initiatives and spend but produce 50% of complaints; a third discontinued (Finding 3). Pioneer: largest fall in complaints of the nine competitors (3.2 per 1,000), though less per GBP 1m than Meridian (0.25 vs 0.40) (benchmark)"},   # the evidence behind the scores
    "Transforming": {"Meridian": 3, "Pioneer": None,                          # changing routines and how the bank learns
                     "evidence": "Meridian: best practice flows one way (reciprocity 0.25); 31% of initiatives completed (network, Finding 3). Pioneer: AI maturity +18.7 vs Meridian's +20.9, digital capability +11.6 vs +11.7 (benchmark)"},   # the evidence behind the scores
}                                            # end of the list
MEANING = {"Sensing": "spotting problems and their causes",          # what each capability means
           "Seizing": "turning insight into targeted action",       # (continued from the line above)
           "Transforming": "changing routines and how the bank learns"}   # (continued from the line above)
section("Strategic 3: dynamic capabilities, Meridian against Pioneer Banking")   # heading
for k, v in SCORECARD.items():                                       # print the scores and the evidence behind them
    print(f"{k:<13} Meridian {v['Meridian']}  Pioneer {v['Pioneer']}")   # the two scores
    print(textwrap.fill(f"evidence: {v['evidence']}", width=120, initial_indent="              ", subsequent_indent="              "))   # the evidence, wrapped
caps = list(SCORECARD)                                               # the three capabilities
if any(SCORECARD[c]["Meridian"] is None for c in caps):              # Meridian's scores must be entered first
    print("\nEnter your own Meridian score (1 to 5) for all three capabilities, then run this box again to draw the chart.")   # tell the user what to do
else:                                                                # otherwise draw the lab's gap chart
    ours = [SCORECARD[c]["Meridian"] for c in caps]                  # Meridian's scores
    both = [c for c in caps if SCORECARD[c]["Pioneer"] is not None]  # capabilities where the peer has a score
    gaps = {c: SCORECARD[c]["Pioneer"] - SCORECARD[c]["Meridian"] for c in both}   # peer minus Meridian
    biggest = max(gaps, key=gaps.get) if gaps else None              # the capability with the largest gap in the peer's favour
    if biggest and gaps[biggest] > 0:                                # a real gap exists
        title = f"Meridian's biggest gap to Pioneer is in {biggest.lower()}"   # the finding, from the scores
    else:                                                            # no gap in the peer's favour
        title = "Meridian's capability scores against Pioneer Banking"   # no claim beyond the scores
    fig, ax = plt.subplots(figsize=(8, 3.6))                         # a gap chart (dumbbell)
    for i, c in enumerate(caps):                                     # one row per capability
        if c in both:                                                # draw the gap only where the peer has a score
            ax.plot([ours[i], SCORECARD[c]["Pioneer"]], [i, i], color=OTHER, linewidth=4, zorder=1)   # the gap, as a grey bar
    ax.scatter(ours, range(3), s=90, color=HOT, label="Meridian", zorder=3)   # Meridian's scores (smaller and on top, so a tied score still shows both dots)
    ax.scatter([SCORECARD[c]["Pioneer"] for c in both], [caps.index(c) for c in both], s=240, color=BLUE, label="Pioneer Banking", zorder=2)   # the peer's scores
    ax.set_yticks(range(3), [f"{c}\n({MEANING[c]})" for c in caps], fontsize=9)   # capability names and meanings
    ax.set(xlim=(0.5, 5.5), xlabel="Capability score (1 = weak, 5 = strong), my judgement from the evidence")   # score range
    ax.invert_yaxis()                                                # Sensing at the top
    ax.legend(fontsize=8, loc="lower right", frameon=False)          # key for the two banks
    fig.subplots_adjust(left=0.38, bottom=0.28)                      # room for the labels and the source note
    finish_chart(fig, ax, title, "Own assessment from Findings 1-3, the network and the competitor benchmark", "fig_strat3_capabilities.png")   # title, source, save
# [Box 14] Strategic 4: the VRIN test on Meridian's resources (Week 7 RBV and KBV)
# ------------------------------------------------------------------
import textwrap                                                      # wraps long evidence lines so they stay readable
def vrin_outcome(answers):                                           # reusable function: Barney's (1991) logic
    """Turn four yes/no answers (V, R, I, N) into a competitive implication."""
    v, r, i, n = [a == "Y" for a in answers]                         # True for each 'Y'
    if not v: return "Competitive disadvantage"                      # not valuable
    if not r: return "Competitive parity"                            # valuable but common
    if not (i and n): return "Temporary advantage"                   # rare, but can be copied or replaced
    return "Sustained advantage (if organised to use it)"            # passes all four tests
RESOURCES = {                                                        # each resource with the evidence from the datasets
    "Branch network and customer base":
        "180 branches in 5 regions, 3.5m customers; every benchmarked bank also has branches (Branch Performance, benchmark)",
    "Analytics spend and AI maturity":
        "Spend GBP 12.0m to 22.7m (2022-26); AI maturity 65.9 vs sector 52, but 3 of 9 peers are ahead; on the peer trend (Boxes 11, 15)",
    "AI-ready staff":
        "6,000 survey responses; hotspot and other staff score the same, largest gap 3.4% (Box 12); no peer comparison available",
    "Cross-branch knowledge network":
        "Best-rated of 8 initiative types (41% High, +0.57 satisfaction); 12 senders score about 4 points higher on Performance Index every year; no peer data on rarity; sector table calls it Advanced practice (Boxes 9, 10, 15)",
    "Complaint-handling performance":
        "Resolution 8.7 days vs sector 10; first-contact resolution 66% vs 68%; complaint rate 13.7 vs 14, top quartile 8 (Complaints, Industry Benchmark)",
    "Data and governance infrastructure":
        "15,000 complaint and 12,000 feedback records; data quality about 95 in both groups; proactive analytics is Advanced practice in the sector",
    "Central functions (e.g. Learning & Development)":
        "8 central functions linked to all branches (Network nodes); every bank has comparable functions; training support is the lightest channel",
    "Improvement programme":
        "678 initiatives, GBP 28.5m, same effort in every branch, about a third discontinued (Finding 3)",
}                                                                    # end of the list
MY_VRIN = {                                  # <-- your four letters for each resource, Y or N, in the order V R I N
    "Branch network and customer base":                "YNNN",   # your four letters for this resource
    "Analytics spend and AI maturity":                 "YNNN",   # your four letters for this resource
    "AI-ready staff":                                  "YNNN",   # your four letters for this resource
    "Cross-branch knowledge network":                  "YYYY",   # your four letters for this resource
    "Complaint-handling performance":                  "YNNN",   # your four letters for this resource
    "Data and governance infrastructure":              "YYNN",   # your four letters for this resource
    "Central functions (e.g. Learning & Development)": "YNNN",   # your four letters for this resource
    "Improvement programme":                           "YNNN",   # your four letters for this resource
}                                            # end of the list
section("Strategic 4: VRIN test (V = valuable, R = rare, I = inimitable, N = non-substitutable)")   # heading
valid = {}                                                           # the answers that are entered correctly
for name, answers in MY_VRIN.items():                                # check every answer
    answers = answers.upper().replace(" ", "")                       # tidy: capitals, no spaces
    if len(answers) != 4 or any(a not in "YN" for a in answers):     # must be exactly four Y/N letters
        print(f"{name:<50} -> please enter four letters, Y or N (you typed '{MY_VRIN[name]}')")   # tell the user what to fix
    else:                                                            # otherwise the answer is valid, so...
        valid[name] = answers                                        # keep it
        print(f"{name:<50} {answers}  -> {vrin_outcome(answers)}")   # Barney's implication
        print(textwrap.fill(f"evidence: {RESOURCES[name]}", width=110, initial_indent=" " * 51, subsequent_indent=" " * 61))   # wrapped evidence line
if len(valid) == len(MY_VRIN):                                       # draw the grid only when every resource has valid answers
    grid = np.array([[1 if a == "Y" else 0 for a in valid[n]] for n in valid])   # Y/N as 1s and 0s
    passed = int((grid.sum(axis=1) == 4).sum())                      # resources that pass all four tests
    fig, ax = plt.subplots(figsize=(8.5, 5))                         # create an empty chart
    ax.imshow(grid, cmap="Oranges", vmin=0, vmax=1.6, aspect="auto") # orange = yes, white = no
    ax.set_xticks(range(4), ["Valuable", "Rare", "Inimitable", "Non-substitutable"])   # test names
    ax.set_yticks(range(len(valid)), list(valid))                    # resource names
    ax.xaxis.tick_top()                                              # tests along the top
    for i in range(grid.shape[0]):                                   # write Y or N in each square
        for j in range(4):                                           # ...and every column
            ax.text(j, i, "Y" if grid[i, j] else "N", ha="center", va="center", fontsize=11, color="white" if grid[i, j] else "black")   # the letter
    for s in ax.spines.values(): s.set_visible(False)                # tidy: no border
    finish_chart(fig, ax, f"{passed} of {len(valid)} Meridian resources pass all four VRIN tests", "Own VRIN judgement from the datasets, Findings 1-3, the network and the benchmark", "fig_strat4_vrin.png")   # title, source, save
# [Box 15] Strategic 5: the figures behind the VRIN evidence (Week 7 benchmark, KBV)
# ------------------------------------------------------------------
section("Strategic 5a: Meridian against the nine competitors, 2026 (peers ahead of Meridian)")   # heading
M = "Meridian Bank"                                                  # shorthand for Meridian's name in the benchmark
lat = bm_all[bm_all["year"] == bm_all["year"].max()].set_index("bank")   # latest year, one row per bank (from Box 11)
fst = bm_all[bm_all["year"] == bm_all["year"].min()].set_index("bank")   # first year
for col, lower_is_better in [("ai_maturity", False), ("analytics_gbp_m", False), ("digital_index", False),
                             ("complaints_per_1000", True), ("satisfaction", False)]:   # the five benchmark measures
    peers = lat.drop(M)[col]                                         # the nine competitors
    ahead = int((peers < lat.loc[M, col]).sum()) if lower_is_better else int((peers > lat.loc[M, col]).sum())   # how many beat Meridian
    print(f"{col:<20} Meridian {lat.loc[M, col]:6.1f} | peer median {peers.median():6.1f} | peers ahead: {ahead} of 9")   # one line per measure
section("Strategic 5b: complaint change per extra GBP 1m of analytics spend, 2022 to 2026")   # heading
eff = ((lat["complaints_per_1000"] - fst["complaints_per_1000"]) / (lat["analytics_gbp_m"] - fst["analytics_gbp_m"])).sort_values()   # more negative = more efficient
print(eff.round(2).to_string())                                      # all ten banks, most efficient first
print(f"\nMeridian is {list(eff.index).index(M) + 1} of {len(eff)} (it started from a higher complaint rate, so it had more room to fall)")   # its place and the caution
section("Strategic 5c: do the 12 best-practice senders perform differently? (Performance Index, 2022-2025)")   # heading
pt = pd.read_excel("Meridian_Bank_Historical_Improvement_Records.xlsx", sheet_name="Performance_Trends")   # yearly performance by branch
pt["group"] = np.where(pt["Branch_ID"].isin(senders), "12 senders", "other 168")   # label each branch
print(pt.pivot_table(index="Year", columns="group", values="Performance_Index").round(1))   # the yearly gap
print("The network data starts in 2025, so this gap cannot show whether the network has failed to transfer it.")   # the limit on the claim
section("Strategic 5d: outcome ratings by initiative type (share rated High)")   # heading
ih = pd.read_excel("Meridian_Bank_Historical_Improvement_Records.xlsx", sheet_name="Improvement_Initiatives")   # 678 initiatives
share = (ih["Outcome_Rating"].eq("High").groupby(ih["Initiative_Name"]).mean() * 100).sort_values(ascending=False)   # % rated High
print(share.round(0).to_string())                                    # compare the eight types (Meridian's own comparison, not a peer one)
# [Box 16] Which stakeholders get attention? Salience (Week 10, Mitchell, Agle and Wood, 1997)
# ------------------------------------------------------------------
# Runs on its own after Box 1 (toolkit): it loads what it needs, so it can sit before the findings.
SRC_STAKE = "Meridian datasets (complaints, governance, survey, improvement records)"                     # source note for the chart
# 1. FACTS: what the data says about each group (facts only; the judgements come later)
c16 = pd.read_excel("Meridian_Bank_Customer_Complaints_Dataset.xlsx")                                     # complaints (loaded again so this box stands alone)
bc16 = c16["Branch_ID"].value_counts()                                                                    # complaints per branch
thr16 = bc16.quantile(0.75) + IQR_MULTIPLIER * (bc16.quantile(0.75) - bc16.quantile(0.25))                # same outlier rule as Finding 1
hot16 = bc16[bc16 > thr16].index                                                                          # the hotspot branch IDs
kri = pd.read_excel("Meridian_Bank_Governance_and_Risk_Dataset.xlsx", sheet_name="Key_Risk_Indicators")   # Consumer Duty alerts
reg = pd.read_excel("Meridian_Bank_Industry_Benchmark_Information.xlsx", sheet_name="Regulatory_Expectations")   # regulatory expectations
st = pd.read_excel("Meridian_Bank_Technology_Adoption_Survey.xlsx")                                       # staff survey on AI
bmaster = pd.read_excel("Meridian_Bank_Branch_Performance_Dataset1.xlsx", sheet_name="Branch_Master")    # customers per branch
vuln = (c16["Vulnerable_Customer"] == "Y").mean() * 100                                                   # % of complaints from vulnerable customers
fos = (c16["Escalated_To_FOS"] == "Y").mean() * 100                                                       # % escalated to the Ombudsman
alerts = kri.assign(hot=kri["Branch_ID"].isin(hot16)).groupby("hot")["Consumer_Duty_Alerts"].mean()       # average alerts, other vs hotspot
alert_gap = (alerts[True] / alerts[False] - 1) * 100                                                      # hotspot alerts vs other (%)
cust_share = bmaster[bmaster["Branch_ID"].isin(hot16)]["Customer_Count"].sum() / bmaster["Customer_Count"].sum() * 100   # customers in hotspots (%)
comp_share = c16["Branch_ID"].isin(hot16).mean() * 100                                                    # complaints in hotspots (%)
bperf = pd.read_excel("Meridian_Bank_Branch_Performance_Dataset1.xlsx", sheet_name="Branch_Performance")   # monthly profit by branch
profit = bperf.assign(hot=bperf["Branch_ID"].isin(hot16)).groupby("hot")["Monthly_Profit_GBP"].mean() / 1000   # average monthly profit (£k), other vs hotspot
is_mgr = st["Role"] == "Branch Manager"                                                                   # survey respondents who are branch managers
intent = st.groupby(is_mgr)["Behavioural_Intention"].mean()                                               # intention to use AI: other staff vs managers
EVIDENCE = {                                                                                              # one evidence line per group (the seven in the brief)
    "Customers":         f"{len(hot16)} hotspot branches serve {cust_share:.0f}% of customers but produce {comp_share:.0f}% of complaints; {vuln:.0f}% of complaints come from vulnerable customers",   # evidence line
    "Branch Employees":  f"{(~is_mgr).sum():,} survey responses from non-managers; about a fifth of comments say they need more training before using AI, and a fifth worry about over-reliance",   # evidence line
    "Branch Managers":   f"{is_mgr.sum():,} survey responses from managers; intention to use AI {intent[True]:.2f} vs {intent[False]:.2f} for other staff (scale 1-7)",   # evidence line
    "Senior Leadership": "Sponsors the AI analytics proposal; controls the budget (678 past initiatives, £28.5m); concerned about reputation and profitability",   # evidence line
    "Regulators":        f"{fos:.1f}% of complaints reach the Ombudsman; hotspot Consumer Duty alerts are {alert_gap:.1f}% higher; the benchmark lists {len(reg)} regulatory areas",   # evidence line
    "Shareholders":      f"Hotspot branches are more profitable (£{profit[True]:.1f}k vs £{profit[False]:.1f}k a month)",   # evidence line
    "Data & Analytics Team": "Would build and run the AI analytics; no data on their capacity or views in the datasets",   # evidence line
}                                                                                                         # end of the list
STAKEHOLDERS = list(EVIDENCE)                                                                             # the seven groups, in order
# 2. YOUR JUDGEMENT: three letters per group, in the order Power, Legitimacy, Urgency
MY_SALIENCE = {                               # <-- three letters, Y or N, in the order P L U
    "Customers":             "YYY",           # P = can they force a change? L = is their claim legitimate? U = is it pressing now?
    "Branch Employees":      "NYY",           # your three letters for this group
    "Branch Managers":       "NYY",           # your three letters for this group
    "Senior Leadership":     "YYN",           # your three letters for this group
    "Regulators":            "YYY",           # your three letters for this group
    "Shareholders":          "YYN",           # your three letters for this group
    "Data & Analytics Team": "NYY",           # your three letters for this group
}                                                                                                         # end of the list
def salience(power, legitimacy, urgency):                                                                  # define a reusable function (its job is described on the next line)
    """Mitchell, Agle and Wood's (1997) stakeholder types, from three yes/no attributes."""
    types = {(1, 0, 0): "Dormant", (0, 1, 0): "Discretionary", (0, 0, 1): "Demanding",                     # (continued from the line above)
             (1, 1, 0): "Dominant", (1, 0, 1): "Dangerous", (0, 1, 1): "Dependent",                        # attribute combinations and their type
             (1, 1, 1): "Definitive", (0, 0, 0): "Not a stakeholder"}                                      # attribute combinations and their type
    return types[(int(power), int(legitimacy), int(urgency))]                                              # look up the type
section("Stakeholder salience")                                                                           # heading
rows, held = [], {}                                                                                       # table rows, attributes held
for group in STAKEHOLDERS:                                                                                # one row per stakeholder
    mine = MY_SALIENCE[group].upper().replace(" ", "")                                                    # your answer, tidied
    valid = len(mine) == 3 and all(ch in "YN" for ch in mine)                                             # exactly three Y/N letters?
    if valid: held[group] = mine.count("Y")                                                               # count the attributes held
    rows.append({"stakeholder": group, "you": mine if valid else "???",                                   # (continued from the line above)
                 "your type": salience(*[ch == "Y" for ch in mine]) if valid else "(enter three letters)"})   # one column of the table
print(pd.DataFrame(rows).to_string(index=False))                                                          # the table
print("\nEVIDENCE FOR YOUR JUDGEMENT")                                                                     # show the facts
for group in STAKEHOLDERS:                                                                                # one line per group
    print(f"- {group}: {EVIDENCE[group]}")                                                                # evidence line
if len(held) == len(STAKEHOLDERS):                                                                        # only draw once every group is answered
    counts = pd.Series(held).sort_values()                                                                # attributes held, fewest first
    top = counts[counts == counts.max()].index.tolist()                                                   # group(s) holding the most attributes
    fig, ax = plt.subplots(figsize=(8, 3.6))                                                              # salience bar chart
    ax.barh(counts.index, counts.values, color=[HOT if g in top else OTHER for g in counts.index])        # orange = most attributes, grey = the rest
    ax.set(xlim=(0, 3), xticks=[0, 1, 2, 3], xlabel="Number of attributes (power, legitimacy, urgency)")   # label the chart
    title = (f"{top[0]} holds the most attributes ({counts.max()} of 3)" if len(top) == 1                  # title from the answers: one leader...
             else f"{' and '.join(top)} tie on the most attributes ({counts.max()} of 3)")                  # ...or name the tied groups
    fig.subplots_adjust(bottom=0.28)                                                                      # leave room so the source note does not touch the axis label
    finish_chart(fig, ax, title, SRC_STAKE, "fig_stake1_salience.png")                                     # title, source, save
# [Box 17] The options, the data and the trade-offs (Week 10, Boxes 1 and 3 in one box)
# ------------------------------------------------------------------
# Needs Box 16 (STAKEHOLDERS, c16, hot16, st, bmaster, kri) and the toolkit (np, pd, plt).
MAIN, HIGHLIGHT, GREY = "#1f4e79", "#e07b00", "#b0b7bf"                      # blue, orange, grey
SOURCE = "Meridian Bank datasets (complaints, survey, governance, network, improvement records)"   # source note for every chart
OPTIONS = ["A. Bank-wide AI", "B. Redirect to hotspots", "C. Hotspot pilot", "D. Share best practice"]   # the four options
# A = the leaders' bank-wide AI analytics | B = redirect improvement effort to the 20 hotspots | C = small AI pilot in the hotspots with governance | D = quality-check what the 12 senders share
edges = pd.read_excel("Meridian_Bank_Communication_Network_v2.xlsx", sheet_name="Edges")                # branch communication records
bp17 = edges[(edges["Communication_Type"] == "Best Practice Sharing") & edges["Source_Node"].str.startswith("BR") & edges["Target_Node"].str.startswith("BR")]   # best-practice messages
SENDERS = sorted(set(bp17["Source_Node"]))                                                              # the 12 best-practice senders
SCOPE = {OPTIONS[0]: list(bmaster["Branch_ID"]), OPTIONS[1]: list(hot16),                               # A: all 180 branches; B: the 20 hotspots
         OPTIONS[2]: list(hot16), OPTIONS[3]: SENDERS}                                                  # C: the 20 hotspots; D: the 12 senders
COST_PER_INITIATIVE = 28.5e6 / 678                                                                     # past average cost of one initiative (£)
# 3. FACTS about each option (from the data; not a forecast of results)
METRICS = pd.DataFrame({                                                                               # (continued from the line above)
    "Branches in scope":                    [len(SCOPE[o]) for o in OPTIONS],                          # how many branches
    "Complaints in scope (%)":              [round(c16["Branch_ID"].isin(SCOPE[o]).mean() * 100, 1) for o in OPTIONS],   # share of all complaints
    "Customers in scope (thousands)":       [round(bmaster[bmaster["Branch_ID"].isin(SCOPE[o])]["Customer_Count"].sum() / 1000) for o in OPTIONS],   # customers served
    "Staff survey responses in scope":      [int(st["Branch_ID"].isin(SCOPE[o]).sum()) for o in OPTIONS],   # staff affected
    "Vulnerable-customer complaints (%)":   [round(((c16["Vulnerable_Customer"] == "Y") & c16["Branch_ID"].isin(SCOPE[o])).sum() / (c16["Vulnerable_Customer"] == "Y").sum() * 100, 1) for o in OPTIONS],   # share of vulnerable-customer complaints
    "Consumer Duty alerts in scope (%)":    [round(kri[kri["Branch_ID"].isin(SCOPE[o])]["Consumer_Duty_Alerts"].sum() / kri["Consumer_Duty_Alerts"].sum() * 100, 1) for o in OPTIONS],   # share of alerts
    "Past-cost anchor (£m)":                [round(len(SCOPE[o]) * COST_PER_INITIATIVE / 1e6, 1) for o in OPTIONS],   # NOT a budget: past average cost x branches
}, index=OPTIONS)                                                                                      # end of the list
# 4. IMPACT ON EACH STAKEHOLDER: -2 (strongly harmed) to +2 (strongly helped), judged from the data above
IMPACT = pd.DataFrame({                       # <-- YOUR judgements: replace each 0 (0 is only a placeholder)
    "A. Bank-wide AI":         [+1, -1, 0, +2, -1, -1, 0],                                                  # impact of A on the seven groups, in order
    "B. Redirect to hotspots": [+1, 0, 0, -1, +2, +1, 0],                                                  # impact of B on the seven groups, in order
    "C. Hotspot pilot":        [+1, -1, 0, +1, +1, +1, +1],                                                  # impact of C on the seven groups, in order
    "D. Share best practice":  [0, -1, 0, -1, 0, 0, 0],                                                  # impact of D on the seven groups, in order
}, index=STAKEHOLDERS)                                                                                 # rows in order: Customers, Branch Employees, Branch Managers, Senior Leadership, Regulators, Shareholders, Data & Analytics Team
# 5. REUSABLE FUNCTION
def finish(ax, title, source=SOURCE, filename=None):                                                   # define a reusable function (its job is described on the next line)
    """Give every chart the same finish: a title stating the finding, a source note, and a saved file."""
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")                                    # title on the left
    ax.figure.text(0.01, -0.05, f"Source: {source}", fontsize=8, color="grey")                         # where the data came from
    if filename: ax.figure.savefig(filename, dpi=300, bbox_inches="tight")                             # save the picture for the report
    plt.show()                                                                                         # draw it
if (IMPACT.values == 0).all(): print("Note: every IMPACT square is still 0 (placeholder). Enter your own judgements.\n")   # reminder
# 6. THE TRADE-OFFS (lab Box 3)
print("WHAT EACH OPTION COVERS\n")                                                                     # show the result
print(METRICS.T.map(lambda v: f"{v:,.1f}".rstrip("0").rstrip(".")).to_string())                        # measures as rows, options as columns
print("\nPast-cost anchor = past average cost per initiative (about £42k) x branches in scope: a scale, not a budget.")   # what the cost row means
fig, axes = plt.subplots(1, 3, figsize=(12, 3.4))                                                      # three key measures side by side
for ax, measure, colour in zip(axes, ["Complaints in scope (%)", "Customers in scope (thousands)",     # (continued from the line above)
                                      "Past-cost anchor (£m)"], [MAIN, "#55a868", "#c0392b"]):
    ax.bar([o[0] for o in OPTIONS], METRICS[measure], color=colour)                                    # one bar per option (A, B, C, D)
    ax.set_title(measure, loc="left", fontsize=9)                                                      # what the panel shows
    ax.axhline(0, color="black", linewidth=0.6)                                                        # zero line
cover = METRICS.loc[OPTIONS[1], "Complaints in scope (%)"] / METRICS.loc[OPTIONS[0], "Complaints in scope (%)"] * 100   # B's complaint coverage as % of A's
cost = METRICS.loc[OPTIONS[1], "Past-cost anchor (£m)"] / METRICS.loc[OPTIONS[0], "Past-cost anchor (£m)"] * 100   # B's cost anchor as % of A's
fig.suptitle(f"Targeting the 20 hotspots reaches {cover:.0f}% of the complaints A reaches at about {cost:.0f}% of its cost anchor",   # title from the numbers
             x=0.01, ha="left", fontweight="bold")                                                      # (continued from the line above)
fig.text(0.01, -0.04, f"Source: {SOURCE}", fontsize=8, color="grey")                                    # source note
plt.tight_layout(); fig.savefig("fig_stake0_options.png", dpi=300, bbox_inches="tight"); plt.show()    # save for the report, then draw
fig, ax = plt.subplots(figsize=(8, 4.2))                                                               # impact grid: stakeholders x options
ax.imshow(IMPACT.values, cmap="RdYlGn", vmin=-2, vmax=2)                                               # red = harmed, green = helped
ax.set_xticks(range(4), OPTIONS, rotation=20, ha="right", fontsize=8)                                  # draw or label the chart
ax.set_yticks(range(len(STAKEHOLDERS)), STAKEHOLDERS, fontsize=9)                                      # draw or label the chart
for i in range(len(STAKEHOLDERS)):                                                                     # write each score in its square
    for j in range(4):                                                                                 # ...and every column
        ax.text(j, i, f"{IMPACT.iloc[i, j]:+d}", ha="center", va="center", fontsize=10)                 # draw or label the chart
ax.figure.subplots_adjust(bottom=0.28)                                                                 # room for the source note
finish(ax, "Every option helps some stakeholders and harms others", filename="fig_stake2_impact.png")   # title, source, save
# [Box 20] Name the pressure behind each practice (Week 9 Box 3; DiMaggio and Powell, 1983)  -> Section 5
# ------------------------------------------------------------------
# Runs on its own after Box 1 (toolkit). Loads its own data.
reg = pd.read_excel("Meridian_Bank_Industry_Benchmark_Information.xlsx", sheet_name="Regulatory_Expectations")   # what regulators expect
prac = pd.read_excel("Meridian_Bank_Industry_Benchmark_Information.xlsx", sheet_name="Customer_Service_Practices")   # sector adoption of practices
prio = reg.set_index("Regulatory_Area")["Priority"]                                                      # priority of each regulatory area
level = prac.set_index("Practice")["Adoption_Level"]                                                     # sector adoption level of each practice
CLUES = {                                                                                                # practice -> what the data says about it
    "Consumer Duty":                 f"Regulatory expectation, priority {prio['Consumer Duty']}",       # clue
    "AI Governance":                 f"Regulatory expectation, priority {prio['AI Governance']}",       # clue
    "Proactive complaint analytics": f"Sector adoption level: {level['Proactive Complaint Analytics']}",# clue
    "Knowledge Sharing Networks":    f"Sector adoption level: {level['Knowledge Sharing Networks']}",   # clue
    "Employee Digital Training":     f"Sector adoption level: {level['Employee Digital Training']}",    # clue
}                                                                                                        # end of the list
MY_PRESSURES = {                              # <-- replace each ? with C (coercive: rules), M (mimetic: copying under uncertainty) or N (normative: professional standards)
    "Consumer Duty":                 "C",     # your choice for this one
    "AI Governance":                 "M",     # your choice for this one
    "Proactive complaint analytics": "M",     # your choice for this one
    "Knowledge Sharing Networks":    "M",     # your choice for this one
    "Employee Digital Training":     "N",     # your choice for this one
}                                                                                                        # end of the list
NAMES = {"C": "coercive", "M": "mimetic", "N": "normative"}                                              # the three pressures
evidence = pd.DataFrame({                                                                                # the justification table for the report
    "Practice": list(CLUES),                                                                             # one row per practice
    "Pressure": [NAMES.get(MY_PRESSURES[p].strip().upper(), "(choose C, M or N)") for p in CLUES],       # your choice, spelled out
    "Evidence from the data": list(CLUES.values()),                                                      # the clue that supports it
})                                                                                                       # end of the table
section("Which pressure drives each practice?")                                                          # heading
print(evidence.to_string(index=False))                                                                   # show the table
evidence.to_csv("pressure_justification.csv", index=False)                                               # save it for the report
# [Box 21] Does AI analytics maturity spread across the sector? A diffusion view (Week 9, DiMaggio and Powell, 1983)
# ------------------------------------------------------------------
# Runs on its own after Box 1 (toolkit). Loads its own data.
bench = pd.read_excel("Meridian_Bank_Competitor_Benchmark_Dataset_v2.xlsx")                              # ten banks, five years
sector = pd.read_excel("Meridian_Bank_Industry_Benchmark_Information.xlsx", sheet_name="Sector_Performance")   # sector averages
BENCHMARK = sector.set_index("KPI").loc["AI Analytics Maturity", "Sector_Average"]                      # the sector average (52) used as the line to cross
wide = bench.pivot(index="Organisation", columns="Year", values="AI_Analytics_Maturity_Index")          # one row per bank, one column per year
above = (wide >= BENCHMARK).mean() * 100                                                                 # % of banks at or above the sector average, each year
section("AI analytics maturity across the sector")                                                       # heading
print(f"Sector average used as the line: {BENCHMARK}")                                                   # the benchmark value
print("Share of banks at or above it, by year (%):", ", ".join(f"{y}: {v:.0f}" for y, v in above.items()))   # the curve in numbers
print(f"Spread between banks (standard deviation): {wide.std()[wide.columns.min()]:.1f} in {wide.columns.min()} to {wide.std()[wide.columns.max()]:.1f} in {wide.columns.max()}")   # do banks converge?
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1.4, 1]})          # two panels side by side
NUDGE = {"Pioneer Banking": 1.2, "Meridian Bank": 0.2, "Alpha Bank": -2.4, "Britannia Banking": 1.5, "Heritage Bank": -1.5}      # small vertical shifts so end labels do not overlap
for name, row in wide.iterrows():                                                                        # one line per bank
    is_me = name == "Meridian Bank"                                                                      # is this Meridian?
    ax1.plot(wide.columns, row.values, color=HOT if is_me else OTHER, linewidth=3 if is_me else 1.5, zorder=3 if is_me else 2)   # Meridian in orange, others in grey
    ax1.text(wide.columns.max() + 0.08, row.values[-1] + NUDGE.get(name, 0), name, fontsize=7, va="center", color=HOT if is_me else "#555")   # label at the end of the line
ax1.axhline(BENCHMARK, color="black", linestyle="--", linewidth=1)                                       # the sector average line
ax1.text(wide.columns.min(), BENCHMARK + 1, f"Sector average ({BENCHMARK})", fontsize=7)                 # label the dashed line
ax1.set(xlabel="Year", ylabel="AI analytics maturity index", xlim=(wide.columns.min(), wide.columns.max() + 1.3), xticks=list(wide.columns))   # axis labels and range
ax2.plot(above.index, above.values, color="#1f4e79", linewidth=3, marker="o")                            # share of banks at or above the line
ax2.set(xlabel="Year", ylabel="% of banks at or above sector average", ylim=(0, 100), xticks=list(above.index))   # axis labels and range
fig.subplots_adjust(bottom=0.2, wspace=0.35)                                                             # room for the source note
finish_chart(fig, ax1, "Every bank's AI maturity rose each year, and the gap between banks widened", "Meridian competitor benchmark, 2022-2026 (10 banks)", "fig_inst_diffusion.png")   # title, source, save
# [Box 22] Decoupling: are governance policies backed by practice? (Week 9 Box 5; Meyer and Rowan, 1977)  -> Section 7
# ------------------------------------------------------------------
# Runs on its own after Box 1 (toolkit). Loads its own data.
risk_reg = pd.read_excel("Meridian_Bank_Governance_and_Risk_Dataset.xlsx", sheet_name="Risk_Register")   # every risk logged by branch
GOV_RISKS = ["Model Governance Weakness", "Data Privacy Breach", "Vulnerable Customer Harm", "Poor Customer Outcomes"]   # risks linked to the regulatory expectations
logged = risk_reg["Risk_Type"].value_counts()[GOV_RISKS]                                                 # how many risks of each type were logged
share = pd.crosstab(risk_reg["Risk_Type"], risk_reg["Status"], normalize="index").loc[GOV_RISKS, ["Closed", "Mitigating", "Open"]] * 100   # % of each type by status
section("Governance on paper versus practice")                                                           # heading
print(share.round(0).assign(logged=logged).to_string())                                                  # the table
for risk in ["Vulnerable Customer Harm", "Model Governance Weakness", "Data Privacy Breach"]:            # the three risks used in Section 7
    print(f"{risk}: {share.loc[risk, 'Closed']:.0f}% closed ({logged[risk]} logged)")                    # closed share, for the report text
fig, ax = plt.subplots(figsize=(8, 3.4))                                                                 # stacked bars, one per risk type
left = np.zeros(len(share))                                                                              # where each segment starts
for col, colour in zip(["Closed", "Mitigating", "Open"], ["#1f4e79", OTHER, HOT]):                       # one colour per status
    ax.barh(share.index, share[col], left=left, color=colour, label=col)                                 # draw the segment
    left += share[col].values                                                                            # move the start along
ax.set(xlim=(0, 100), xlabel="Share of logged risks (%)")                                                # axis range and label
ax.legend(ncol=3, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.25))                           # key below the chart
fig.subplots_adjust(bottom=0.32)                                                                         # room for the key and source
finish_chart(fig, ax, f"No more than {share['Closed'].max():.0f}% of any of these risks is closed", "Meridian governance and risk dataset", "fig_inst_decoupling.png")   # title from the numbers
# [Box 22 addition] Paper versus practice: regulatory priority next to risks actually closed (Week 9 Box 5; Meyer and Rowan, 1977)  -> Section 7
# ------------------------------------------------------------------
# Add this at the end of Box 22 (it uses risk_reg from that box).
reg = pd.read_excel("Meridian_Bank_Industry_Benchmark_Information.xlsx", sheet_name="Regulatory_Expectations")   # what regulators expect (the policy on paper)
PRIORITY = reg.set_index("Regulatory_Area")["Priority"]                                                  # priority of each regulatory area
LINKED_RISKS = {                                                                                         # regulatory area -> the logged risks that show it in practice (your judgement; check it)
    "Consumer Duty":                ["Poor Customer Outcomes", "Vulnerable Customer Harm"],              # outcomes and vulnerable customers
    "Complaint Handling Standards": ["Complaints Backlog"],                                              # complaints handled in time
    "Operational Resilience":       ["Operational Resilience Failure"],                                  # services kept running
    "AI Governance":                ["Model Governance Weakness"],                                       # AI models governed
    "Data Protection":              ["Data Privacy Breach"],                                             # customer data protected
    "Conduct Risk":                 ["Conduct Risk"],                                                    # fair treatment
}                                                                                                        # end of the list
rows = []                                                                                                # one row per regulatory area
for area, risks in LINKED_RISKS.items():                                                                 # go through each area
    sub = risk_reg[risk_reg["Risk_Type"].isin(risks)]                                                    # the risks linked to this area
    rows.append({"Regulatory area (paper)": area,                                                        # the area
                 "Priority (paper)": PRIORITY[area],                                                     # how important regulators say it is
                 "Risks logged": len(sub),                                                               # how many risks were logged
                 "% closed (practice)": round((sub["Status"] == "Closed").mean() * 100),                 # share actually closed
                 "% still open": round((sub["Status"] == "Open").mean() * 100)})                         # share still open
paper_vs_practice = pd.DataFrame(rows)                                                                   # the table
section("Paper versus practice")                                                                         # heading
print(paper_vs_practice.to_string(index=False))                                                          # show the table
print(f"\nHighest share closed in any area: {paper_vs_practice['% closed (practice)'].max()}%, even where regulators set the priority to High")   # the headline
paper_vs_practice.to_csv("paper_vs_practice.csv", index=False)                                           # save it for the report
# [Box 23] Choose how to respond to each pressure (Week 9 Box 6; Oliver, 1991)  -> Section 6
# ------------------------------------------------------------------
# Runs on its own after Box 1 (toolkit).
MY_RESPONSES = {                              # <-- choose: acquiesce, compromise, avoid, defy or manipulate
    "Consumer Duty":        "?",              # your choice for this one
    "AI Governance":        "?",              # your choice for this one
    "AI analytics proposal": "?",             # your choice for this one
}                                                                                                        # end of the list
VALID = {"acquiesce", "compromise", "avoid", "defy", "manipulate"}                                       # Oliver's five responses
section("Your chosen responses")                                                                         # heading
for pressure, response in MY_RESPONSES.items():                                                          # check each choice
    ok = response.strip().lower() in VALID                                                               # is it one of Oliver's five?
    print(f"{pressure:<24} {response if ok else 'please choose one of ' + ', '.join(sorted(VALID))}")      # show the result
REPORT_PARAGRAPH = {                          # <-- complete in your own words
    "practice":       "",                     # <-- the practice, e.g. the AI analytics pilot
    "pressure":       "",                     # <-- coercive, mimetic or normative
    "evidence":       "",                     # <-- what the data shows, with a number
    "response":       "",                     # <-- which of Oliver's responses, and why
    "recommendation": "",                     # <-- what Meridian should actually do
    "risk":           "",                     # <-- the main risk of your recommendation
}                                                                                                        # end of the list
r = REPORT_PARAGRAPH                                                                                     # a short name
checks = [                                                                                               # what a strong paragraph needs
    (r["pressure"].lower() in {"coercive", "mimetic", "normative"}, "A named pressure: coercive, mimetic or normative"),   # one check and its message
    (any(ch.isdigit() for ch in r["evidence"]), "Evidence from the data, with a number"),                # one check and its message
    (any(w in r["response"].lower() for w in VALID) and len(r["response"]) > 20, "One of Oliver's responses, with a reason"),   # one check and its message
    (len(r["recommendation"]) > 25, "A specific recommendation"),                                        # one check and its message
    (len(r["risk"]) > 15, "A risk or trade-off"),                                                        # one check and its message
]                                                                                                        # end of the list
section("Check your paragraph")                                                                          # heading
for passed, message in checks:                                                                           # show each check
    print(("  PASS  " if passed else "  ADD   ") + message)                                            # show the result
print(f"Score: {sum(p for p, _ in checks)} out of {len(checks)}")                                        # show the result
# [Box 24] Does copying pay? Do banks with more AI analytics maturity have fewer complaints? (Week 9 Box 4; Tolbert and Zucker, 1983)  -> Sections 5 and 6
# ------------------------------------------------------------------
# Runs on its own after Box 1 (toolkit). Loads its own data.
bench = pd.read_excel("Meridian_Bank_Competitor_Benchmark_Dataset_v2.xlsx")                              # ten banks, five years
by_year = bench.groupby("Year")[["AI_Analytics_Maturity_Index", "Complaint_Rate_per_1000_Customers"]].apply(lambda d: d.corr().iloc[0, 1])   # correlation within each year
last = bench[bench["Year"] == bench["Year"].max()].set_index("Organisation")                             # latest year, one row per bank
r_last = last["AI_Analytics_Maturity_Index"].corr(last["Complaint_Rate_per_1000_Customers"])             # correlation in the latest year
maturity_rank = last["AI_Analytics_Maturity_Index"].rank(ascending=False, method="min")                  # 1 = highest maturity
complaint_rank = last["Complaint_Rate_per_1000_Customers"].rank(ascending=True, method="min")            # 1 = fewest complaints
section("Does AI analytics maturity go with fewer complaints?")                                          # heading
print(f"Correlation between AI maturity and complaint rate, each year: {by_year.min():.2f} to {by_year.max():.2f} (10 banks per year)")   # range over the years
print(f"Meridian ranks {maturity_rank['Meridian Bank']:.0f} of {len(last)} on AI maturity but {complaint_rank['Meridian Bank']:.0f} of {len(last)} on fewest complaints ({bench['Year'].max()})")   # does maturity turn into results?
fig, ax = plt.subplots(figsize=(8, 4.2))                                                                 # scatter: one dot per bank
others = last.drop("Meridian Bank")                                                                      # the nine competitors
ax.scatter(others["AI_Analytics_Maturity_Index"], others["Complaint_Rate_per_1000_Customers"], color=OTHER, s=60)   # competitors in grey
ax.scatter(last.loc["Meridian Bank", "AI_Analytics_Maturity_Index"], last.loc["Meridian Bank", "Complaint_Rate_per_1000_Customers"], color=HOT, s=110)   # Meridian in orange
LABEL_OFFSET = {"Britannia Banking": (-6, 6, "right"), "Unity Financial": (0, 10, "center"), "Meridian Bank": (7, -13, "left")}   # label positions for the three banks that overlap
for name, row in last.iterrows():                                                                        # label every bank
    dx, dy, ha = LABEL_OFFSET.get(name, (5, 4, "left"))                                                  # special position if there is one, else the default
    ax.annotate(name, (row["AI_Analytics_Maturity_Index"], row["Complaint_Rate_per_1000_Customers"]), xytext=(dx, dy), textcoords="offset points", fontsize=7, ha=ha)   # bank name
ax.set(xlabel="AI analytics maturity index", ylabel="Complaints per 1,000 customers")                   # axis labels
fig.subplots_adjust(bottom=0.2)                                                                          # room for the source note
finish_chart(fig, ax, f"Banks with higher AI maturity have fewer complaints (r = {r_last:.2f}, {bench['Year'].max()}), but this is correlation, not cause", "Meridian competitor benchmark (10 banks)", "fig_inst_copying.png")   # title, source, save
# [Box 25] Does the hotspot rule matter? Try other cut-offs (Week 2 decision rules; Week 3 robustness)
# ------------------------------------------------------------------
# Runs after Box 3 (uses `complaints`). Shows who a decision rule treats as ordinary or as a hotspot.
per_branch = complaints.groupby("Branch_ID").size()                                                      # complaints per branch
q1, q3 = per_branch.quantile([0.25, 0.75])                                                               # lower and upper quartile
iqr = q3 - q1                                                                                            # interquartile range
rows = []                                                                                                # one row per cut-off tried
for k in [1.5, 2, 3]:                                                                                    # tight, middle and the cut-off used in the report
    cut = q3 + k * iqr                                                                                   # cut-off for this multiplier
    flagged = per_branch[per_branch > cut]                                                               # branches above the cut-off
    rows.append({"Multiplier (k)": k,                                                                    # the multiplier
                 "Cut-off (complaints)": round(cut),                                                     # the cut-off it gives
                 "Hotspots": len(flagged),                                                               # how many branches are flagged
                 "Share of all complaints (%)": round(flagged.sum() / per_branch.sum() * 100, 1)})       # their share of complaints
sensitivity = pd.DataFrame(rows)                                                                         # the table
ordered = per_branch.sort_values(ascending=False)                                                        # branches from most to fewest complaints
section("Does the hotspot rule matter?")                                                                 # heading
print(sensitivity.to_string(index=False))                                                                # show the table
print(f"\nLowest of the top 20: {ordered.iloc[19]} complaints | highest of the rest: {ordered.iloc[20]} complaints")   # the gap between the two groups
# [Box 26] What goes with staff using AI? Adoption drivers (Week 8, Davis, 1989)
# ------------------------------------------------------------------
# Runs after Box 3 (uses `survey`).
BELIEFS = {                                                                                              # survey column -> plain label
    "Performance_Expectancy":  "Expects AI to help (usefulness)",                                        # usefulness
    "Effort_Expectancy":       "Expects AI to be easy to use",                                           # ease of use
    "Facilitating_Conditions": "Has the support needed",                                                 # support and training
    "Social_Influence":        "Colleagues encourage use",                                               # peer pressure
    "Trust_in_AI":             "Trusts AI",                                                              # trust
    "AI_Anxiety":              "Anxious about AI",                                                       # anxiety
}                                                                                                        # end of the list
drivers = survey[list(BELIEFS)].corrwith(survey["Actual_Usage"]).rename(index=BELIEFS).sort_values()     # correlation of each belief with actual use
section("What goes with actually using AI? (correlation with Actual_Usage)")                             # heading
print(drivers.round(2).to_string())                                                                      # show the correlations
by_role = survey.groupby("Role")["Actual_Usage"].mean()                                                  # average use by job role
by_age = survey.groupby("Age_Group")["Actual_Usage"].mean()                                              # average use by age group
print(f"\nAverage use (1 to 7) by role: {by_role.min():.2f} to {by_role.max():.2f} | by age group: {by_age.min():.2f} to {by_age.max():.2f}")   # do roles or ages differ?
fig, ax = plt.subplots(figsize=(8, 4))                                                                   # bar chart of the correlations
ax.barh(drivers.index, drivers.values, color=[HOT if v == drivers.max() or v == drivers.iloc[-2] else OTHER for v in drivers.values])   # highlight the two strongest
ax.axvline(0, color="black", linewidth=0.8)                                                              # zero line
ax.set_xlabel("Correlation with actual use of AI (6,000 staff)")                                         # axis label
finish_chart(fig, ax, "What goes with staff actually using AI (correlations)", "Meridian technology adoption staff survey", "fig_staff_adoption_drivers.png")   # title, source, save
# [Box 27] Do the best-practice senders have fewer complaints? (Week 6, Burt, 1992)
# ------------------------------------------------------------------
# Runs after Box 3 (uses `complaints`). Loads the network file itself.
per_branch = complaints.groupby("Branch_ID").size()                                                      # complaints per branch
q1, q3 = per_branch.quantile([0.25, 0.75])                                                               # quartiles
hotspots = set(per_branch[per_branch > q3 + 3 * (q3 - q1)].index)                                        # the hotspot branches (same rule as the report)
net_nodes = pd.read_excel("Meridian_Bank_Communication_Network_v2.xlsx", sheet_name="Nodes")             # one row per branch or central function
net_edges = pd.read_excel("Meridian_Bank_Communication_Network_v2.xlsx", sheet_name="Edges")             # one row per message type, pair and month
branch_ids = set(net_nodes.loc[net_nodes["Node_Type"] == "Branch", "Node_ID"])                           # the 180 branch IDs
sharing = net_edges[(net_edges["Communication_Type"] == "Best Practice Sharing") & net_edges["Source_Node"].isin(branch_ids) & net_edges["Target_Node"].isin(branch_ids)]   # branch-to-branch best-practice messages
senders = set(sharing["Source_Node"])                                                                    # branches that send best practice
section("Complaints: senders versus other hotspots")                                                     # heading
print(f"Senders: {len(senders)} branches, all hotspots: {senders <= hotspots}")                          # who the senders are
print(f"Average complaints: senders {per_branch[list(senders)].mean():.0f} | other hotspots {per_branch[list(hotspots - senders)].mean():.0f} | all other branches {per_branch[list(branch_ids - hotspots)].mean():.0f}")   # the comparison
# [Box 28] Baselines to monitor Recommendations 1 and 2 (Week 10, Box 5: a measure to monitor)
# ------------------------------------------------------------------
# Runs after Box 3 (uses `complaints`, `branch_perf` and `CUT_OFF`).
per_branch = complaints.groupby("Branch_ID").size()                                                      # complaints per branch, all years
q1, q3 = per_branch.quantile([0.25, 0.75])                                                               # quartiles
hotspots = set(per_branch[per_branch > q3 + 3 * (q3 - q1)].index)                                        # hotspot branches (same rule as the report)
dates = pd.to_datetime(complaints["Complaint_Date"])                                                     # complaint dates as dates
this_year = complaints[(dates >= "2026-01-01") & (dates <= CUT_OFF)]                                     # 1 January to the cut-off date, 2026
year_counts = this_year.groupby("Branch_ID").size().reindex(per_branch.index, fill_value=0)              # complaints per branch in that period
customers = branch_perf.groupby("Branch_ID")["Customer_Count"].mean()                                    # average customers per branch
rows = []                                                                                                # one row per group
for name, ids in [("20 hotspot branches", sorted(hotspots)), ("160 other branches", sorted(set(per_branch.index) - hotspots))]:   # the two groups
    rows.append({"Group": name,                                                                          # the group
                 "Complaints per branch": round(year_counts[ids].mean(), 1),                             # average per branch
                 "Complaints per 1,000 customers": round(year_counts[ids].sum() / customers[ids].sum() * 1000, 2)})   # rate per 1,000 customers
baseline = pd.DataFrame(rows)                                                                            # the baseline table
section("Baseline: 1 January to the cut-off date, 2026")                                                 # heading
print(baseline.to_string(index=False))                                                                   # show the baselines
baseline.to_csv("baseline_for_monitoring.csv", index=False)                                              # save for the report
