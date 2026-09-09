# Workforce Attrition Patterns and Risk Hotspot Analysis at Palo Alto Networks

*A diagnostic exploratory data analysis of 1,470 employee records*

---

## Abstract

Palo Alto Networks holds detailed employee data but lacks a structured account of where attrition is concentrated. This study analyses 1,470 employee records across 31 attributes to locate attrition hotspots by department, job role, demographics, tenure and workload. The organisational attrition rate is 16.1% (237 exits). Attrition is not evenly distributed: it concentrates sharply in early-tenure, entry-level, high-workload segments. Employees working overtime exit at 30.5% against 10.4% for those who do not — a Workload Attrition Index of 2.93. Employees with under one year of service exit at 34.9%, more than double the baseline. Four job roles account for 84% of all departures. The paper closes with six targeted, evidence-linked recommendations and an explicit statement of the analysis' limits.

**Keywords:** employee attrition, HR analytics, workforce retention, exploratory data analysis, risk segmentation

---

## 1. Introduction

In a high-skill cybersecurity organisation, losing an employee is expensive in ways that a headcount figure does not capture. Departures take with them accumulated technical expertise, interrupt multi-quarter engineering and threat-research programmes, impose recruitment and onboarding costs, and place additional load on the colleagues who remain — which can itself seed further departures.

The instinct in such an environment is to move straight to predictive modelling: build a classifier, score every employee, intervene on the high scores. That instinct skips a necessary step. A model that predicts attrition without a prior understanding of where attrition lives produces scores that HR cannot act on and cannot explain to the managers who must act on them.

This study performs that prior step. It is deliberately diagnostic rather than predictive. The question is not *who will leave* but *where is the organisation losing people, and what do those places have in common*.

### 1.1 Research questions

1. What is the baseline organisational attrition rate, and how does it distribute across departments and job roles?
2. Is attrition concentrated in particular age groups, tenure bands or career stages?
3. Do workload factors — overtime, business travel, commute distance — associate with elevated attrition?
4. Do early-career employees leave more frequently than experienced ones, and if so, by how much?
5. Which combinations of factors identify the highest-risk workforce segments?

---

## 2. Data and Methodology

### 2.1 Dataset

The dataset contains 1,470 employee records with 31 fields covering demographics (age, gender, marital status, education), organisational placement (department, job role, job level), compensation (monthly income, hourly and daily rates, stock option level, salary hike percentage), tenure history (years at company, in role, since last promotion, with current manager, total working years), workload and mobility (overtime flag, business travel frequency, distance from home), and self-reported satisfaction indices (job, environment, relationship, work-life balance, job involvement) on 1–4 scales.

`Attrition` is a binary indicator: 1 for employees who left, 0 for those retained.

### 2.2 Data validation and cleaning

| Check | Result |
|---|---|
| Total records ingested | 1,470 |
| Missing values across all 31 fields | 0 |
| Exact duplicate records | 0 |
| Attrition label validity | All values in {0, 1}; no ambiguous or missing labels |
| Department name consistency | 3 clean categories; no variant spellings |
| Job role name consistency | 9 clean categories; no variant spellings |
| **Records retained for analysis** | **1,470 (100%)** |

The dataset required no record removal. Cleaning was limited to whitespace normalisation, standardisation of department aliases (`R&D` → `Research & Development`, `HR` → `Human Resources`) and consistent capitalisation of categorical labels. These steps are implemented defensively in the dashboard's `load_data` function so that the pipeline remains correct if a future extract is less tidy than this one.

### 2.3 Derived analytical bands

Continuous variables were binned to make patterns legible to non-technical stakeholders:

- **Age band:** 18–25, 26–30, 31–35, 36–45, 46–60
- **Tenure band:** <1 yr, 1–2 yrs, 3–5 yrs, 6–10 yrs, 10+ yrs
- **Career stage** (total working years): early 0–5, mid 6–15, senior 15+
- **Distance band:** 0–5 km, 6–10 km, 11–20 km, 20+ km
- **Income quartile:** Q1 (lowest) through Q4 (highest)
- **Promotion gap:** 0, 1–2, 3–4, 5+ years since last promotion

### 2.4 Analytical measures

Three measures are used throughout.

**Attrition rate** for any segment is exits divided by segment headcount, expressed as a percentage.

**Lift** is the segment attrition rate divided by the organisational baseline of 16.1%. A lift of 2.0 means the segment loses people at twice the organisational average. Lift is the primary hotspot indicator because it normalises for the fact that large teams generate more exits simply by being large.

**Workload Attrition Index (WAI)** is the ratio of the attrition rate under a workload condition to the rate under its absence — for overtime, the rate among overtime employees divided by the rate among non-overtime employees.

Segments with fewer than 10–20 employees are flagged or suppressed depending on context, since a single departure in a small team swings the rate by many percentage points.

### 2.5 Methodological stance

Every figure in this paper is a descriptive association in a cross-sectional snapshot. No causal claim is made or supported. This constraint is stated here rather than buried in a limitations section because it governs how the recommendations should be read: as prompts to investigate, not as levers proven to work.

---

## 3. Findings

### 3.1 Overall attrition assessment

| Measure | Value |
|---|---|
| Employees retained | 1,233 (83.9%) |
| Employees exited | 237 (16.1%) |
| **Organisational baseline attrition rate** | **16.1%** |

This baseline is the reference against which every subsequent segment is judged. A 16.1% annual rate is moderately elevated for a technology employer, but the aggregate figure conceals a highly uneven distribution — which is the central finding of this study.

### 3.2 Department-wise analysis

| Department | Headcount | Exits | Attrition rate | Lift |
|---|---|---|---|---|
| Sales | 446 | 92 | 20.6% | 1.28 |
| Human Resources | 63 | 12 | 19.0% | 1.18 |
| Research & Development | 961 | 133 | 13.8% | 0.86 |

Sales carries the highest departmental rate at 20.6%. Human Resources is nominally close behind at 19.0%, but with only 63 employees, that rate rests on 12 departures — two or three fewer exits would move it below the organisational baseline. It should be monitored rather than treated as an established hotspot.

Research & Development sits below baseline at 13.8%, yet contributes 133 exits — 56% of all departures — because it holds 65% of the workforce. This is the first instance of a pattern that recurs throughout the analysis: **rate and volume tell different stories, and retention strategy needs both**. R&D is where the largest absolute number of people are lost; Sales is where an individual employee is most likely to leave.

### 3.3 Role-wise analysis

| Job role | Headcount | Exits | Attrition rate | Lift |
|---|---|---|---|---|
| Sales Representative | 83 | 33 | 39.8% | 2.47 |
| Laboratory Technician | 259 | 62 | 23.9% | 1.48 |
| Human Resources | 52 | 12 | 23.1% | 1.43 |
| Sales Executive | 326 | 57 | 17.5% | 1.08 |
| Research Scientist | 292 | 47 | 16.1% | 1.00 |
| Manufacturing Director | 145 | 10 | 6.9% | 0.43 |
| Healthcare Representative | 131 | 9 | 6.9% | 0.43 |
| Manager | 102 | 5 | 4.9% | 0.30 |
| Research Director | 80 | 2 | 2.5% | 0.16 |

Role separates the workforce far more sharply than department does. The spread runs from 2.5% to 39.8% — a sixteen-fold range.

**Sales Representative is the organisation's most acute hotspot.** Two in five leave. The role is junior, sits at the low end of the compensation distribution, and combines quota pressure with travel.

**Four roles account for 199 of 237 exits (84%):** Laboratory Technician (26.2% of all exits), Sales Executive (24.1%), Research Scientist (19.8%) and Sales Representative (13.9%). Any retention programme that does not reach these four roles is addressing a minority of the problem.

At the other end, senior roles are strikingly stable. Research Director (2.5%), Manager (4.9%), Healthcare Representative and Manufacturing Director (6.9% each) all sit far below baseline. Attrition at Palo Alto Networks is overwhelmingly a phenomenon of the organisation's junior layer.

### 3.4 Demographic analysis

**Age.** The gradient is steep and monotonic through the middle of the distribution.

| Age band | Headcount | Exits | Rate | Lift |
|---|---|---|---|---|
| 18–25 | 123 | 44 | 35.8% | 2.22 |
| 26–30 | 263 | 56 | 21.3% | 1.32 |
| 31–35 | 343 | 60 | 17.5% | 1.08 |
| 36–45 | 468 | 43 | 9.2% | 0.57 |
| 46–60 | 273 | 34 | 12.5% | 0.77 |

Employees aged 18–25 leave at 35.8%, more than twice the baseline and nearly four times the 36–45 rate. Attrition falls steadily with age until the mid-forties, then ticks up modestly in the 46–60 band — a rise consistent with late-career transitions and retirement, and a different phenomenon from the early-career churn that dominates the dataset. Mean age of leavers is 33.6 against 37.6 for those retained.

**Marital status.** Single employees leave at 25.5% against 12.5% for married and 10.1% for divorced. The effect intensifies at younger ages: 47.6% of single employees aged 18–25 left. Marital status here is best read as a correlate of life stage and mobility rather than as a driver in its own right, and it is not an appropriate basis for differential treatment of individuals.

**Gender.** Male 17.0%, female 14.8%. The gap is small and the two sit either side of the baseline. Gender is not a meaningful discriminator of attrition risk in this dataset.

**Education.** Attrition declines as education level rises — 18.2% at Below College against 10.4% at Doctor — but the relationship is weak and confounded with job level and age. By field, Human Resources (25.9%, n=27), Technical Degree (24.2%) and Marketing (22.0%) run above baseline, while Life Sciences and Medical run below. The HR field figure rests on a small base and should be treated cautiously.

### 3.5 Tenure and career stage analysis

This is the strongest and most actionable pattern in the data.

| Tenure band | Headcount | Exits | Rate | Lift |
|---|---|---|---|---|
| <1 yr | 215 | 75 | 34.9% | 2.16 |
| 1–2 yrs | 127 | 27 | 21.3% | 1.32 |
| 3–5 yrs | 434 | 60 | 13.8% | 0.86 |
| 6–10 yrs | 448 | 55 | 12.3% | 0.76 |
| 10+ yrs | 246 | 20 | 8.1% | 0.50 |

**More than a third of first-year employees leave.** Risk then falls steadily with every additional year of service, reaching 8.1% past the ten-year mark. In total, 102 of 237 exits (43%) come from employees with two years' service or less, a group comprising just 23% of the workforce.

Total professional experience shows the same shape even more starkly:

| Career stage (total working years) | Rate | Lift |
|---|---|---|
| 0–2 years | 43.9% | 2.72 |
| 3–5 years | 19.2% | 1.19 |
| 6–10 years | 15.0% | 0.93 |
| 11–20 years | 11.5% | 0.71 |
| 20+ years | 7.7% | 0.48 |

Employees with under three years of total professional experience leave at 43.9% — the single highest rate for any segment defined by one variable. **The answer to research question 4 is unambiguous: early-career employees leave far more frequently, at roughly four to six times the rate of experienced staff.**

Job level tells the same story from another angle: Level 1 attrition is 26.3% against 4.7% at Level 4. The lowest income quartile loses 29.3% of its people against 10.3% in the highest, and median monthly income among leavers is 3,202 against 5,204 among those retained.

**Promotion stagnation does not behave as expected.** The highest attrition sits with employees promoted within the last year (18.9%), not those waiting longest; the 5+ year group runs slightly below baseline at 14.2%. Mean years since last promotion is actually *lower* among leavers (1.9) than among those retained (2.2). The explanation is structural rather than counterintuitive: recent hires trivially have a short time since their last promotion, and recent hires are the population that leaves. Promotion stagnation is not a visible driver of attrition in this dataset, and a retention programme built on that assumption would be misdirected.

One tenure-adjacent relationship does hold: mean years with current manager is 2.9 for leavers against 4.4 for those retained. Manager relationship stability is associated with retention, though it too is entangled with overall tenure.

### 3.6 Workload and mobility analysis

**Overtime is the strongest single association in the dataset.**

| Overtime | Headcount | Exits | Rate |
|---|---|---|---|
| Yes | 416 | 127 | 30.5% |
| No | 1,054 | 110 | 10.4% |

**Workload Attrition Index = 2.93.** Employees working overtime leave at nearly three times the rate of those who do not. Overtime employees are 28% of the workforce but 54% of all exits.

The effect appears in every department: R&D 27.3% vs 8.6%, Sales 37.5% vs 13.8%, HR 29.4% vs 15.2%. It is not an artefact of one function's culture.

**Business travel shows a comparable gradient.**

| Business travel | Headcount | Exits | Rate |
|---|---|---|---|
| Travel Frequently | 277 | 69 | 24.9% |
| Travel Rarely | 1,043 | 156 | 15.0% |
| Non-Travel | 150 | 12 | 8.0% |

**Travel WAI = 3.11** (frequent travel against non-travel).

**The two factors compound.** Employees who work overtime *and* travel frequently leave at 41.9% (n=86). Employees who do neither leave at 4.3% (n=115). That is a tenfold difference between the least and most workload-exposed segments of the same organisation.

**Commute distance** shows a milder but consistent gradient: 13.8% at 0–5 km rising to 22.1% at 21–29 km. Mean commute among leavers is 10.6 km against 8.9 km among those retained.

Among the satisfaction indices, low work-life balance (31.3% at rating 1), low job involvement (33.7% at rating 1) and low environment satisfaction (25.4% at rating 1) all associate with elevated exit. Performance rating shows essentially no relationship with attrition (16.4% for rating 4 vs 16.1% for rating 3) — **the organisation is not losing predominantly low performers, and it is not predominantly retaining high performers.** Attrition here is not a quality filter.

### 3.7 Risk hotspot synthesis

Individual factors compound in a way that is more informative than any of them alone. Scoring each employee on six binary markers — works overtime, job level 1, two years' tenure or less, travels frequently, single, holds no stock options — produces a clean dose-response:

| Concurrent risk factors | Headcount | Exits | Attrition rate |
|---|---|---|---|
| 0 | 288 | 14 | 4.9% |
| 1 | 376 | 24 | 6.4% |
| 2 | 355 | 41 | 11.5% |
| 3 | 266 | 67 | 25.2% |
| 4 | 139 | 55 | 39.6% |
| 5 | 37 | 28 | 75.7% |
| 6 | 9 | 8 | 88.9% |

Risk climbs gently to two factors, then accelerates sharply. Employees carrying four or more markers — 185 people, 13% of the workforce — account for 91 exits, 38% of all departures. The 46 employees with five or six markers lost 36 of their number.

The highest-density hotspots, combining rate and volume:

1. **Sales Representatives with under one year of service** — 56.7% attrition
2. **Laboratory Technicians working overtime** — 50.0% attrition (n=62)
3. **Laboratory Technicians with under one year of service** — 45.9% attrition
4. **Research Scientists working overtime** — 34.0% attrition (n=97)
5. **Sales Executives working overtime** — 33.0% attrition (n=94)

---

## 4. Discussion

Three conclusions follow from the findings.

**Attrition at Palo Alto Networks is an early-tenure, entry-level, high-workload phenomenon.** It is not a general organisational problem requiring general organisational remedies. Senior staff are stable; long-tenured staff are stable; well-compensated staff are stable. The losses are concentrated in a young, junior, heavily-loaded population that has not yet completed its second year.

**Workload exposure is the most actionable association identified.** Unlike age, tenure or marital status, overtime and travel frequency are conditions the organisation directly sets. The compounding effect — 41.9% for those exposed to both against 4.3% for those exposed to neither — indicates that workload allocation is not a marginal factor.

**Attrition is not selecting for performance.** Because exit rates are flat across performance ratings, roughly one in six departures involves a top-rated employee, and the organisation cannot treat its attrition as a self-correcting quality mechanism.

### 4.1 Limitations

- **Cross-sectional.** The data is a single snapshot with no exit dates, so no trend over time can be established and no seasonality detected.
- **Association is not causation.** Overtime may cause exits, or may mark teams that are understaffed for reasons that independently drive exits. Distinguishing these requires longitudinal data this study does not have.
- **No voluntary/involuntary split.** The `Attrition` flag does not distinguish resignations from terminations and redundancies, which have different causes and different remedies.
- **Confounding is pervasive.** Age, tenure, job level and income move together. The analysis reports each separately without disentangling their independent contributions — appropriate for a diagnostic study, but it means no single figure should be read as an isolated effect.
- **Small-base fragility.** Human Resources as a department (n=63), the HR education field (n=27) and several heatmap cells rest on few observations. These are flagged in the dashboard and should not drive decisions on their own.
- **Absent context.** Compensation benchmarks against market, manager identity and team structure, exit-interview text and post-departure destination are all outside this dataset and are all likely to matter.

---

## 5. Recommendations

Each recommendation names the finding it rests on and what would confirm it.

**1. Rebuild the first-year experience, starting with the four hotspot roles.**
*Basis:* 34.9% first-year attrition; 43% of all exits come from employees with ≤2 years' service.
Structured onboarding through month twelve for Sales Representatives, Laboratory Technicians, Research Scientists and Sales Executives, with check-ins at 30, 90 and 180 days. The first year is where the largest single block of loss sits.

**2. Audit and cap sustained overtime in the highest-exposure teams.**
*Basis:* WAI of 2.93; 54% of exits come from the 28% of employees working overtime; Laboratory Technicians on overtime leave at 50%.
Identify teams with persistent overtime and establish whether the cause is headcount shortfall, workload distribution or process. Treat sustained overtime as a staffing signal rather than an individual choice.

**3. Review business travel loading, especially where it coincides with overtime.**
*Basis:* Travel WAI of 3.11; 41.9% attrition where frequent travel and overtime coincide.
Flag the overtime-plus-frequent-travel combination as a defined risk condition and redistribute where operationally possible.

**4. Diagnose the Sales Representative role directly.**
*Basis:* 39.8% attrition, 2.47× baseline; 56.7% in the first year.
This role has the sharpest exit rate in the organisation. The dataset cannot say why. Structured exit interviews, quota and compensation benchmarking against market, and manager interviews are the necessary next step.

**5. Review entry-level compensation and stock option coverage.**
*Basis:* Lowest income quartile 29.3% vs highest 10.3%; zero-stock-option employees 24.4% vs 9.4% at level 1; Job Level 1 at 26.3%.
Benchmark entry-level bands externally and examine whether extending equity participation to junior staff is warranted.

**6. Do not build a retention programme around promotion stagnation.**
*Basis:* Leavers show a *shorter* mean time since last promotion (1.9 yrs) than those retained (2.2 yrs).
The intuitive hypothesis is not supported here. Directing resources at long-unpromoted staff would target a below-baseline group while the actual losses occur elsewhere.

### 5.1 Suggested next steps

Adding exit dates would enable trend and cohort analysis. Splitting voluntary from involuntary exits would sharpen every figure in this paper. Once those are in place — and only then — a predictive model becomes worth building, with the segments identified here as its feature backbone.

---

## 6. Conclusion

This study set out to establish where Palo Alto Networks is losing people. The answer is specific. Against a 16.1% baseline, attrition concentrates in the first year of service (34.9%), the entry job level (26.3%), the under-25 age band (35.8%), overtime-exposed employees (30.5%) and four job roles that together account for 84% of all departures. These populations overlap heavily, and where they overlap most — four or more concurrent risk markers, 13% of the workforce — attrition reaches 39.6% and above.

The practical consequence is that retention effort at Palo Alto Networks does not need to be broad. It needs to be aimed. A programme covering first-year employees in four roles, combined with a workload audit in the highest-exposure teams, would reach the great majority of the organisation's losses. The accompanying Streamlit dashboard makes these segments explorable, so HR leaders can size an intervention before committing to it.

What this analysis cannot do is explain *why* any of these groups leave. That requires exit interviews, manager conversations and longitudinal data. This paper identifies where to point those instruments.

---

## Appendix A — Dashboard modules

| Module | Contents |
|---|---|
| Attrition Overview | Baseline rate, retained/exited split, WAI, departmental rates, exit treemap |
| Department & Role Hotspots | Configurable role heatmap, role rate ranking, automatic high-risk flagging |
| Demographic Explorer | Age, gender, marital status, education level and field breakdowns |
| Tenure & Workload | Tenure bands, career stage, year-by-year early-tenure curve, overtime/travel/distance/promotion analysis, workload interaction heatmap |
| Risk Scorecard | Risk-factor stacking curve, exportable segment hotspot table |

Filters: department, job role, tenure range, age range, overtime toggle, business travel, gender, education level.

## Appendix B — Reference figures

| Metric | Value |
|---|---|
| Records analysed | 1,470 |
| Overall attrition rate | 16.1% (237 exits) |
| Highest-risk role | Sales Representative, 39.8% |
| Lowest-risk role | Research Director, 2.5% |
| First-year attrition | 34.9% |
| Workload Attrition Index (overtime) | 2.93 |
| Workload Attrition Index (travel) | 3.11 |
| Overtime + frequent travel | 41.9% |
| No overtime + no travel | 4.3% |
| Exit concentration | 4 roles = 84% of exits |
