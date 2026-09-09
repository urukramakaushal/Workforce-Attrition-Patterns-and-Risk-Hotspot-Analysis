# Workforce Attrition Patterns & Risk Hotspot Analysis — Palo Alto Networks

Diagnostic HR analytics on 1,470 employee records: where attrition happens and which groups are most affected.

## Contents

| File | Description |
|---|---|
| `app.py` | Streamlit dashboard (5 modules, 8 filters) |
| `research_paper.md` | Full paper: methodology, EDA, findings, limitations, recommendations |
| `executive_summary.md` | Two-page summary for HR leadership and government stakeholders |
| `requirements.txt` | Python dependencies |

## Running the dashboard

```bash
pip install -r requirements.txt
# place the dataset next to app.py, named Palo_Alto_Networks.csv
streamlit run app.py
```

## Dashboard modules

1. **Attrition Overview** — baseline rate, retained vs exited, Workload Attrition Index, exit treemap
2. **Department & Role Hotspots** — configurable heatmap, role ranking, automatic high-risk flagging
3. **Demographic Explorer** — age, gender, marital status, education level and field
4. **Tenure & Workload** — tenure bands, career stage, early-tenure curve, overtime/travel/distance/promotion, workload interaction heatmap
5. **Risk Scorecard** — risk-factor stacking curve, exportable segment hotspot table

Filters: department, job role, tenure range, age range, overtime toggle, business travel, gender, education level.

## Headline results

- Overall attrition: **16.1%** (237 of 1,470)
- First-year attrition: **34.9%**
- Overtime 30.5% vs no overtime 10.4% — **Workload Attrition Index 2.93**
- Overtime + frequent travel: **41.9%**; neither: **4.3%**
- Four roles account for **84%** of all exits
- Sales Representative: **39.8%** (highest); Research Director: **2.5%** (lowest)

## Caveat

All findings are descriptive associations in a cross-sectional snapshot — not causal effects and not individual predictions. See the limitations section of the research paper.
