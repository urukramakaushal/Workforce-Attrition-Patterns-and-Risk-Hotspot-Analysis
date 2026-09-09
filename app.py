"""
Workforce Attrition Patterns and Risk Hotspot Analysis - Palo Alto Networks
Streamlit diagnostic dashboard.

Run with:  streamlit run app.py
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Attrition Risk Hotspots | Palo Alto Networks",
                   page_icon="📊", layout="wide")

DATA_PATH = "Palo_Alto_Networks.csv"

EDU_MAP = {1: "Below College", 2: "College", 3: "Bachelor", 4: "Master", 5: "Doctor"}
SAT_MAP = {1: "1 - Low", 2: "2 - Medium", 3: "3 - High", 4: "4 - Very High"}
WLB_MAP = {1: "1 - Poor", 2: "2 - Fair", 3: "3 - Good", 4: "4 - Excellent"}
TRAVEL_MAP = {"Non-Travel": "Non-Travel",
              "Travel_Rarely": "Travel Rarely",
              "Travel_Frequently": "Travel Frequently"}
TRAVEL_ORDER = ["Non-Travel", "Travel Rarely", "Travel Frequently"]
TENURE_ORDER = ["<1 yr", "1-2 yrs", "3-5 yrs", "6-10 yrs", "10+ yrs"]
AGE_ORDER = ["18-25", "26-30", "31-35", "36-45", "46-60"]

RED, GREEN, GREY = "#D64545", "#2E8B77", "#8A94A6"


# --------------------------------------------------------------------------
# Data loading, validation and cleaning
# --------------------------------------------------------------------------
@st.cache_data
def load_data(path: str) -> tuple[pd.DataFrame, dict]:
    df = pd.read_csv(path)
    log = {"rows_raw": len(df)}

    # 1. Validate the attrition label. Accept 0/1 or Yes/No, coerce to 0/1.
    if df["Attrition"].dtype == object:
        df["Attrition"] = (df["Attrition"].astype(str).str.strip().str.lower()
                           .map({"yes": 1, "no": 0, "1": 1, "0": 0}))
    df["Attrition"] = pd.to_numeric(df["Attrition"], errors="coerce")

    # 2. Drop records with an unusable label or missing key structural fields.
    key_fields = ["Attrition", "Department", "JobRole", "Age",
                  "YearsAtCompany", "OverTime", "BusinessTravel"]
    before = len(df)
    df = df.dropna(subset=key_fields)
    log["dropped_missing_key"] = before - len(df)

    # 3. Remove exact duplicate employee records.
    before = len(df)
    df = df.drop_duplicates()
    log["dropped_duplicates"] = before - len(df)

    # 4. Standardise text categories (trim, title-case, consistent labels).
    for col in ["Department", "JobRole", "EducationField", "MaritalStatus", "Gender"]:
        df[col] = df[col].astype(str).str.strip().str.replace(r"\s+", " ", regex=True)
    df["Department"] = df["Department"].replace({"R&D": "Research & Development",
                                                 "HR": "Human Resources"})
    df["OverTime"] = df["OverTime"].astype(str).str.strip().str.capitalize()
    df["BusinessTravelLabel"] = df["BusinessTravel"].map(TRAVEL_MAP).fillna(df["BusinessTravel"])

    df["Attrition"] = df["Attrition"].astype(int)
    df["Status"] = np.where(df["Attrition"] == 1, "Exited", "Retained")

    # 5. Derived analytical bands.
    df["AgeBand"] = pd.cut(df["Age"], [17, 25, 30, 35, 45, 100], labels=AGE_ORDER)
    df["TenureBand"] = pd.cut(df["YearsAtCompany"], [-1, 0.99, 2, 5, 10, 100],
                              labels=TENURE_ORDER)
    df["DistanceBand"] = pd.cut(df["DistanceFromHome"], [0, 5, 10, 20, 100],
                                labels=["0-5 km", "6-10 km", "11-20 km", "20+ km"],
                                include_lowest=True)
    df["CareerStage"] = pd.cut(df["TotalWorkingYears"], [-1, 5, 15, 100],
                               labels=["Early career (0-5 yrs)",
                                       "Mid career (6-15 yrs)",
                                       "Senior (15+ yrs)"])
    df["PromotionGap"] = pd.cut(df["YearsSinceLastPromotion"], [-1, 0, 2, 4, 100],
                                labels=["0 yrs", "1-2 yrs", "3-4 yrs", "5+ yrs"])
    df["EducationLabel"] = df["Education"].map(EDU_MAP)
    df["IncomeQuartile"] = pd.qcut(df["MonthlyIncome"], 4,
                                   labels=["Q1 (lowest)", "Q2", "Q3", "Q4 (highest)"])

    # 6. Composite risk-factor count used for hotspot scoring.
    df["RiskFactors"] = (
        df["OverTime"].eq("Yes").astype(int)
        + df["JobLevel"].eq(1).astype(int)
        + df["YearsAtCompany"].le(2).astype(int)
        + df["BusinessTravel"].eq("Travel_Frequently").astype(int)
        + df["MaritalStatus"].eq("Single").astype(int)
        + df["StockOptionLevel"].eq(0).astype(int)
    )

    log["rows_clean"] = len(df)
    return df, log


def rate_table(frame: pd.DataFrame, col: str, baseline: float) -> pd.DataFrame:
    """Headcount, exits, attrition rate and lift vs baseline for one dimension."""
    g = (frame.groupby(col, observed=True)["Attrition"]
         .agg(Headcount="count", Exits="sum", Rate="mean").reset_index())
    g["Rate"] = (g["Rate"] * 100).round(2)
    g["Lift vs baseline"] = (g["Rate"] / (baseline * 100)).round(2)
    return g


def rate_bar(frame, col, baseline, title, order=None, horizontal=True):
    t = rate_table(frame, col, baseline)
    if order:
        t[col] = pd.Categorical(t[col], categories=order, ordered=True)
        t = t.sort_values(col)
    else:
        t = t.sort_values("Rate", ascending=True)
    colors = [RED if r >= baseline * 100 else GREEN for r in t["Rate"]]
    fig = go.Figure(go.Bar(
        x=t["Rate"] if horizontal else t[col].astype(str),
        y=t[col].astype(str) if horizontal else t["Rate"],
        orientation="h" if horizontal else "v",
        marker_color=colors,
        text=[f"{r:.1f}%" for r in t["Rate"]],
        textposition="outside",
        customdata=np.stack([t["Headcount"], t["Exits"]], axis=-1),
        hovertemplate="<b>%{y}</b><br>Rate: %{x:.1f}%<br>"
                      "Headcount: %{customdata[0]}<br>Exits: %{customdata[1]}<extra></extra>"
        if horizontal else
        "<b>%{x}</b><br>Rate: %{y:.1f}%<br>"
        "Headcount: %{customdata[0]}<br>Exits: %{customdata[1]}<extra></extra>",
    ))
    line = dict(type="line", line=dict(color=GREY, dash="dash"))
    if horizontal:
        fig.add_shape(**line, x0=baseline * 100, x1=baseline * 100, y0=-0.5, y1=len(t) - 0.5)
        fig.update_xaxes(title="Attrition rate (%)")
    else:
        fig.add_shape(**line, y0=baseline * 100, y1=baseline * 100, x0=-0.5, x1=len(t) - 0.5)
        fig.update_yaxes(title="Attrition rate (%)")
    fig.update_layout(title=title, height=90 + 46 * len(t) if horizontal else 400,
                      margin=dict(l=10, r=40, t=50, b=10), showlegend=False)
    return fig, t


# --------------------------------------------------------------------------
# Load
# --------------------------------------------------------------------------
try:
    df, clean_log = load_data(DATA_PATH)
except FileNotFoundError:
    st.error(f"Could not find `{DATA_PATH}`. Place the CSV next to app.py and reload.")
    st.stop()

st.title("Workforce Attrition Patterns & Risk Hotspot Analysis")
st.caption("Palo Alto Networks · diagnostic HR analytics · "
           f"{clean_log['rows_clean']:,} validated employee records")

# --------------------------------------------------------------------------
# Sidebar filters
# --------------------------------------------------------------------------
st.sidebar.header("Filters")
depts = st.sidebar.multiselect("Department", sorted(df["Department"].unique()),
                               default=sorted(df["Department"].unique()))
roles = st.sidebar.multiselect("Job role", sorted(df["JobRole"].unique()),
                               default=sorted(df["JobRole"].unique()))
tenure = st.sidebar.slider("Tenure at company (years)",
                           int(df["YearsAtCompany"].min()), int(df["YearsAtCompany"].max()),
                           (int(df["YearsAtCompany"].min()), int(df["YearsAtCompany"].max())))
age = st.sidebar.slider("Age", int(df["Age"].min()), int(df["Age"].max()),
                        (int(df["Age"].min()), int(df["Age"].max())))
ot_choice = st.sidebar.radio("Overtime", ["All", "Overtime only", "No overtime"], horizontal=False)
travel = st.sidebar.multiselect("Business travel", TRAVEL_ORDER, default=TRAVEL_ORDER)
gender = st.sidebar.multiselect("Gender", sorted(df["Gender"].unique()),
                                default=sorted(df["Gender"].unique()))
edu = st.sidebar.multiselect("Education level", [EDU_MAP[k] for k in sorted(EDU_MAP)],
                             default=[EDU_MAP[k] for k in sorted(EDU_MAP)])

mask = (df["Department"].isin(depts) & df["JobRole"].isin(roles)
        & df["YearsAtCompany"].between(*tenure) & df["Age"].between(*age)
        & df["BusinessTravelLabel"].isin(travel) & df["Gender"].isin(gender)
        & df["EducationLabel"].isin(edu))
if ot_choice == "Overtime only":
    mask &= df["OverTime"].eq("Yes")
elif ot_choice == "No overtime":
    mask &= df["OverTime"].eq("No")

fdf = df[mask]
if fdf.empty:
    st.warning("No employees match the current filters. Widen the selection in the sidebar.")
    st.stop()

org_base = df["Attrition"].mean()
sel_base = fdf["Attrition"].mean()

st.sidebar.markdown("---")
st.sidebar.metric("Employees in selection", f"{len(fdf):,}",
                  f"{len(fdf)/len(df)*100:.0f}% of workforce")
st.sidebar.caption(f"Cleaning log — duplicates removed: {clean_log['dropped_duplicates']}, "
                   f"records dropped for missing key fields: {clean_log['dropped_missing_key']}")

# --------------------------------------------------------------------------
# Tabs
# --------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Attrition Overview", "Department & Role Hotspots", "Demographic Explorer",
    "Tenure & Workload", "Risk Scorecard"])

# ---------------------------- Tab 1: Overview -----------------------------
with tab1:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Attrition rate (selection)", f"{sel_base*100:.1f}%",
              f"{(sel_base-org_base)*100:+.1f} pts vs org", delta_color="inverse")
    c2.metric("Employees exited", f"{int(fdf['Attrition'].sum()):,}")
    c3.metric("Employees retained", f"{int((1-fdf['Attrition']).sum()):,}")
    ot_r = fdf[fdf.OverTime == "Yes"]["Attrition"].mean()
    no_r = fdf[fdf.OverTime == "No"]["Attrition"].mean()
    wai = ot_r / no_r if no_r and not np.isnan(no_r) and no_r > 0 else np.nan
    c4.metric("Workload Attrition Index", "n/a" if np.isnan(wai) else f"{wai:.2f}×",
              help="Attrition rate of overtime employees ÷ rate of non-overtime employees. "
                   "Above 1.0 means overtime is associated with higher exit risk.")

    st.markdown("---")
    left, right = st.columns([1, 1.4])
    with left:
        counts = fdf["Status"].value_counts()
        fig = go.Figure(go.Pie(labels=counts.index, values=counts.values, hole=0.55,
                               marker_colors=[GREEN if s == "Retained" else RED
                                              for s in counts.index],
                               textinfo="label+percent"))
        fig.update_layout(title="Retained vs exited", height=380, showlegend=False,
                          annotations=[dict(text=f"{len(fdf):,}<br>employees",
                                            showarrow=False, font_size=15)])
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig, _ = rate_bar(fdf, "Department", org_base, "Attrition rate by department")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Where the exits actually sit")
    exits = fdf[fdf.Attrition == 1]
    if not exits.empty:
        tree = exits.groupby(["Department", "JobRole"], observed=True).size().reset_index(name="Exits")
        fig = px.treemap(tree, path=["Department", "JobRole"], values="Exits",
                         color="Exits", color_continuous_scale="Reds")
        fig.update_layout(height=420, margin=dict(t=30, l=0, r=0, b=0))
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Box size = number of employees who left. A large box can mean a big team "
                   "rather than a high rate — read alongside the rate charts.")

# ------------------- Tab 2: Department & role hotspots --------------------
with tab2:
    st.markdown("#### Attrition intensity heatmap")
    dim = st.selectbox("Break job role down by",
                       ["TenureBand", "AgeBand", "OverTime", "BusinessTravelLabel",
                        "JobLevel", "MaritalStatus", "IncomeQuartile"], index=0,
                       format_func=lambda c: {"TenureBand": "Tenure band", "AgeBand": "Age band",
                                              "OverTime": "Overtime", "JobLevel": "Job level",
                                              "BusinessTravelLabel": "Business travel",
                                              "MaritalStatus": "Marital status",
                                              "IncomeQuartile": "Income quartile"}[c])
    min_n = st.slider("Suppress cells with fewer than N employees", 1, 30, 5,
                      help="Small cells produce unstable rates. Suppressed cells appear blank.")

    pivot_rate = fdf.pivot_table(index="JobRole", columns=dim, values="Attrition",
                                 aggfunc="mean", observed=True) * 100
    pivot_n = fdf.pivot_table(index="JobRole", columns=dim, values="Attrition",
                              aggfunc="count", observed=True)
    pivot_rate = pivot_rate.where(pivot_n >= min_n)
    if dim == "TenureBand":
        pivot_rate = pivot_rate.reindex(columns=[c for c in TENURE_ORDER if c in pivot_rate.columns])
    if dim == "AgeBand":
        pivot_rate = pivot_rate.reindex(columns=[c for c in AGE_ORDER if c in pivot_rate.columns])
    if dim == "BusinessTravelLabel":
        pivot_rate = pivot_rate.reindex(columns=[c for c in TRAVEL_ORDER if c in pivot_rate.columns])

    fig = px.imshow(pivot_rate.round(1), text_auto=True, aspect="auto",
                    color_continuous_scale="Reds", labels=dict(color="Attrition %"))
    fig.update_layout(height=120 + 48 * len(pivot_rate), margin=dict(t=30, l=0, r=0, b=0),
                      xaxis_title="", yaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        fig, role_tbl = rate_bar(fdf, "JobRole", org_base, "Attrition rate by job role")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        st.markdown("#### High-risk roles")
        flagged = role_tbl[(role_tbl["Rate"] > org_base * 100) & (role_tbl["Headcount"] >= 20)] \
            .sort_values("Rate", ascending=False)
        if flagged.empty:
            st.info("No role in this selection is above the organisational baseline "
                    "with a headcount of 20 or more.")
        else:
            for _, r in flagged.iterrows():
                st.error(f"**{r['JobRole']}** — {r['Rate']:.1f}% attrition "
                         f"({int(r['Exits'])} of {int(r['Headcount'])} employees, "
                         f"{r['Lift vs baseline']:.2f}× the organisational baseline)")
        st.dataframe(role_tbl.sort_values("Rate", ascending=False),
                     use_container_width=True, hide_index=True)

# --------------------- Tab 3: Demographic explorer ------------------------
with tab3:
    c1, c2 = st.columns(2)
    with c1:
        fig, _ = rate_bar(fdf, "AgeBand", org_base, "Attrition by age band",
                          order=AGE_ORDER, horizontal=False)
        st.plotly_chart(fig, use_container_width=True)
        fig, _ = rate_bar(fdf, "MaritalStatus", org_base, "Attrition by marital status")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig, _ = rate_bar(fdf, "Gender", org_base, "Attrition by gender")
        st.plotly_chart(fig, use_container_width=True)
        fig, _ = rate_bar(fdf, "EducationField", org_base, "Attrition by education field")
        st.plotly_chart(fig, use_container_width=True)

    fig, _ = rate_bar(fdf, "EducationLabel", org_base, "Attrition by education level",
                      order=[EDU_MAP[k] for k in sorted(EDU_MAP)], horizontal=False)
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Age distribution: who leaves vs who stays")
    fig = px.histogram(fdf, x="Age", color="Status", barmode="overlay", nbins=30,
                       color_discrete_map={"Exited": RED, "Retained": GREEN}, opacity=0.7)
    fig.update_layout(height=380, margin=dict(t=30))
    st.plotly_chart(fig, use_container_width=True)

# ---------------------- Tab 4: Tenure & workload --------------------------
with tab4:
    c1, c2 = st.columns(2)
    with c1:
        fig, _ = rate_bar(fdf, "TenureBand", org_base, "Attrition by tenure band",
                          order=TENURE_ORDER, horizontal=False)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig, _ = rate_bar(fdf, "CareerStage", org_base, "Attrition by career stage",
                          order=["Early career (0-5 yrs)", "Mid career (6-15 yrs)",
                                 "Senior (15+ yrs)"], horizontal=False)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Early-tenure attrition curve")
    curve = (fdf[fdf.YearsAtCompany <= 10].groupby("YearsAtCompany")["Attrition"]
             .agg(Rate="mean", Headcount="count").reset_index())
    fig = go.Figure(go.Scatter(x=curve["YearsAtCompany"], y=curve["Rate"] * 100,
                               mode="lines+markers", line=dict(color=RED, width=3),
                               customdata=curve["Headcount"],
                               hovertemplate="Year %{x}<br>Rate: %{y:.1f}%<br>"
                                             "Headcount: %{customdata}<extra></extra>"))
    fig.add_hline(y=org_base * 100, line_dash="dash", line_color=GREY,
                  annotation_text="Organisational baseline")
    fig.update_layout(height=380, xaxis_title="Years at company",
                      yaxis_title="Attrition rate (%)", margin=dict(t=30))
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        fig, _ = rate_bar(fdf, "OverTime", org_base, "Overtime vs attrition", horizontal=False)
        st.plotly_chart(fig, use_container_width=True)
        fig, _ = rate_bar(fdf, "PromotionGap", org_base, "Years since last promotion",
                          order=["0 yrs", "1-2 yrs", "3-4 yrs", "5+ yrs"], horizontal=False)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        fig, _ = rate_bar(fdf, "BusinessTravelLabel", org_base, "Business travel vs attrition",
                          order=TRAVEL_ORDER, horizontal=False)
        st.plotly_chart(fig, use_container_width=True)
        fig, _ = rate_bar(fdf, "DistanceBand", org_base, "Distance from home vs attrition",
                          order=["0-5 km", "6-10 km", "11-20 km", "20+ km"], horizontal=False)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Workload interaction: overtime × business travel")
    pv = fdf.pivot_table(index="BusinessTravelLabel", columns="OverTime",
                         values="Attrition", aggfunc="mean", observed=True) * 100
    pv = pv.reindex([t for t in TRAVEL_ORDER if t in pv.index])
    fig = px.imshow(pv.round(1), text_auto=True, aspect="auto",
                    color_continuous_scale="Reds", labels=dict(color="Attrition %"))
    fig.update_layout(height=320, margin=dict(t=30), xaxis_title="Overtime", yaxis_title="")
    st.plotly_chart(fig, use_container_width=True)

# ------------------------ Tab 5: Risk scorecard ---------------------------
with tab5:
    st.markdown("#### Risk-factor stacking")
    st.caption("Each employee is scored 0-6 on concurrent risk markers: works overtime, "
               "job level 1, two years' tenure or less, frequent business travel, single, "
               "and no stock options. The chart shows observed attrition at each score.")
    stack = (fdf.groupby("RiskFactors")["Attrition"]
             .agg(Headcount="count", Exits="sum", Rate="mean").reset_index())
    stack["Rate"] = (stack["Rate"] * 100).round(1)
    fig = go.Figure(go.Bar(x=stack["RiskFactors"], y=stack["Rate"],
                           marker_color=[RED if r >= org_base * 100 else GREEN
                                         for r in stack["Rate"]],
                           text=[f"{r:.1f}%" for r in stack["Rate"]], textposition="outside",
                           customdata=np.stack([stack["Headcount"], stack["Exits"]], axis=-1),
                           hovertemplate="%{x} risk factors<br>Rate: %{y:.1f}%<br>"
                                         "Headcount: %{customdata[0]}<br>"
                                         "Exits: %{customdata[1]}<extra></extra>"))
    fig.add_hline(y=org_base * 100, line_dash="dash", line_color=GREY,
                  annotation_text="Organisational baseline")
    fig.update_layout(height=420, xaxis_title="Number of concurrent risk factors",
                      yaxis_title="Attrition rate (%)", margin=dict(t=30))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Segment hotspot table")
    st.caption("Every department × role × tenure segment, ranked by attrition rate. "
               "Use it to size an intervention: a high rate on a large segment is where "
               "retention spend returns the most.")
    seg = (fdf.groupby(["Department", "JobRole", "TenureBand"], observed=True)["Attrition"]
           .agg(Headcount="count", Exits="sum", Rate="mean").reset_index())
    seg = seg[seg["Headcount"] >= 10].copy()
    seg["Rate %"] = (seg["Rate"] * 100).round(1)
    seg["Lift"] = (seg["Rate"] / org_base).round(2)
    seg["% of all exits"] = (seg["Exits"] / max(fdf["Attrition"].sum(), 1) * 100).round(1)
    seg = seg.drop(columns="Rate").sort_values("Rate %", ascending=False)
    st.dataframe(seg, use_container_width=True, hide_index=True)
    st.download_button("Download hotspot table (CSV)", seg.to_csv(index=False),
                       "attrition_hotspots.csv", "text/csv")

    st.markdown("#### Diagnostic caveat")
    st.info("These figures are descriptive associations in historical data, not causal effects "
            "and not individual predictions. Overtime, for example, may be a symptom of "
            "understaffing in an already-strained team rather than the cause of departures. "
            "Treat every hotspot as a prompt to investigate, and confirm with exit interviews "
            "and manager input before acting.")
