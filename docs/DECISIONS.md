# Decisions (v2 upgrade)

## Research (searched 2026-12)
- FHFA HPI datasets (public domain): https://www.fhfa.gov/data/hpi/datasets ; CSV used: https://www.fhfa.gov/hpi/download/quarterly_datasets/hpi_at_state.csv (CA rows vendored in `data/fhfa_ca_hpi.csv`).
- Products: Zillow https://www.zillow.com/tech/home-value-estimates , Redfin https://www.redfin.com/news/redfin-estimate-accuracy/ . Praised: instant value + range; complained about: off-market median error ~7%, estimates outside the stated range half the time, unrealistic owner expectations, opacity.
- Techniques: CQR https://arxiv.org/pdf/1905.03222 ; MAPIE https://arxiv.org/pdf/2207.12274 . Conformal guarantees break under covariate shift (weighted conformal needs density ratios), so warning on out-of-range inputs is the cheap honest mitigation.
- Persona: a buyer's agent / lender analyst needing a fast explainable sanity check with a range, in current dollars.

## Elephant / goldfish table

| Item | Elephant (repo memory, deploy limits) | Goldfish (first-time user, 10 s) | Verdict |
|---|---|---|---|
| 1990 dollars output | Data is 1990; cannot redistribute a modern dataset we have not vetted | "$250k for LA?" looks broken | IMPROVE: FHFA CA HPI factor, labelled, toggle |
| Second market (Ames) | Needs separate model, features, schema, UI; Ames is single-city and 2006-10 | Extra complexity | CUT (not now) |
| Comparable lookup | Training split (12,384 rows, 450 KB gz) is public sklearn data, tiny | Real rows build trust | ADD |
| Drift / range warnings | Bounds from training data; model extrapolates silently | Clear warning is understood at once | ADD |
| Occlusion explanation | Works, no SHAP dependency (RAM/cold start) | Grey bars unreadable | IMPROVE: colour, sorted, interval plot |
| Batch API snippet | Batch CSV exists | Devs want code | ADD (expander + README) |
| CQR interval, permutation importance, model card, batch CSV | Tested, calibrated 80.0% | Understandable | KEEP |
| SHAP package | ~100 MB+, slow cold start | - | CUT (occlusion kept) |

## Caveats of the HPI factor
Statewide ratio (1990 Q2 -> latest), not regional; census values are owner-reported; appreciation is not uniform across
price tiers. It rescales the 1990 estimate and does not model today's market.
