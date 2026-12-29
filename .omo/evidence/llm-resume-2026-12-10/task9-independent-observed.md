# Task 9 independent CLI observations

Invocation from `C:/Users/Dell/Desktop/quant-wt/llm-research-library-remediation`: `python -B -X utf8 ../../quant/.omo/evidence/llm-resume-2026-12-10/task9-independent-probe.py`.

Observed qualified statements (paths relative to Research):

- `Machine Learning/Machine learning.md:5`: **Unverified lead (not a finding):** Financial datasets often have lower signal-to-noise, stronger distribution shift, and more dependence than benchmark ML tasks. 8 original wikilinks preserved.
- `Mathematics/Probability.md:7`: **Unverified lead (not a finding):** Real financial returns often violate simple iid Gaussian assumptions through heavy tails, volatility clustering, jumps, and changing regimes. 10 original wikilinks preserved.
- `Machine Learning/Unsupervised learning and regimes.md:21`: **Unverified lead (not a finding):** Historical cluster labels are often assigned using full-sample centroids. 4 original wikilinks preserved.
- `Econometrics/Volatility models.md:3`: **Unverified lead (not a finding):** Volatility is time-varying and clusters: large moves tend to occur near other large moves.
- `Econometrics/Volatility models.md:37`: **Execution costs — unverified lead (not a finding):** spread/impact often depend on volatility, so costs should be state-dependent. 9 original wikilinks preserved in this note.

Parsed output:

```text
NAVIGATION 39 58 58
RETURN CONTROL Records/Econometrics/concept-531a15ad-c4e5-468c-b7ec-889e4923cae4.md -> Econometrics/ARIMA and Kalman filtering in real time.md
RESULT authored 0 True 0 0 exact chosen set: False diagnostics: 0 Counter()
RESULT typed 0 True 58 58 exact chosen set: True diagnostics: 0 Counter()
RESULT combined 0 True 58 58 exact chosen set: True diagnostics: 0 Counter()
```

Each result reports scope, native process exit, valid flag, record count, distinct path count, and equality with the 58 on-disk scoped typed paths. Native arguments: `python -B -X utf8 Research/Tools/validate_llm_research_library.py --root Research --paths <scope directories> --strict --report <absolute evidence JSON path>`. Scopes use Mathematics, Economics, Econometrics, and Machine Learning under `Research/`, `Research/Records/`, or both, respectively.
