# AI Prompt Evaluation | Paired simulation

Would you release the candidate prompt? Each row compares two versions on one simulated case. Passing requires grounding and a score of at least four. Results demonstrate a release review and do not describe production model performance.

**600 rows** · 298 baseline passes · 322 candidate passes · 51 improvements · 27 regressions

[Python simulation, generate_ai, seed 73057](https://github.com/andreokhoury/analytics-portfolio/blob/main/build_portfolio.py) · [SQL comparison](https://github.com/andreokhoury/analytics-portfolio/blob/main/01_prompt.sql) · [Evaluation project and benchmark](https://github.com/andreokhoury/ai-evaluation-platform)

## Field dictionary

| Field | Meaning and use |
|---|---|
| Case Key | Unique simulated case identifier. |
| Intent | Task family. |
| Complexity | Scenario difficulty label. |
| Baseline Score | Original rubric score, 1–5. Average. |
| Candidate Score | New rubric score, 1–5. Average. |
| Baseline Grounded | 1 if grounded in the simulated reference, else 0. |
| Candidate Grounded | Candidate grounding indicator, 1 or 0. |
| Baseline Pass | Original binary pass. Average for rate. |
| Candidate Pass | New binary pass. Average for rate. |
| Outcome | Both pass, both fail, improved or regressed. |
| Pass Change | Candidate pass minus baseline pass. Values −1, 0 or 1. |
| Regression Flag | 1 when the baseline passed and the candidate failed. Sum for count. |
| Baseline MS | Baseline response time in milliseconds. Average. |
| Candidate MS | Candidate response time in milliseconds. Average. |
| Latency Change MS | Candidate minus baseline. Positive means slower. Average. |
| Extra USD per 1000 | Candidate minus baseline microdollars divided by 1,000. Average across cases for incremental USD per 1,000 responses. |

## Tableau calculations

The source includes derived columns. These aggregate formulas adapt to filters and the dimensions in a view.

**Pass rate lift (percentage points)**

~~~text
100 * AVG([Pass Change])
~~~

**Regression rate (%)**

~~~text
100 * AVG([Regression Flag])
~~~

**Candidate pass rate (%)**

~~~text
100 * AVG([Candidate Pass])
~~~

