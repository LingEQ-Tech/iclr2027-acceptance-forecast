# ICLR 2027 acceptance forecast

On 2026-11-03 we forecast acceptance for 10,368 ICLR 2027 submissions, before the reviews (2026-11-05) and the final decisions (2026-12-16) were released. The forecast file was sealed that day with a SHA-256 fingerprint and a Bitcoin timestamp. The decisions are now out, so the file is published here, unchanged, together with an evaluation.

## Files

- `predictions_2027.csv`: the sealed forecast. One row per paper, 10,368 papers in 31 research tracks. Columns: `forum_id`, `title`, `link`, `track`, `primary_area`, `p_accept`, `lingeq`, `track_rank`, `track_size`, `area_rank` (rank within the primary area).
- `predictions_2027.csv.ots`: OpenTimestamps proof of the fingerprint.
- `evaluate.py`: recomputes every number in the results below.

## Check the seal

1. `sha256sum predictions_2027.csv` gives

   ```
   4052e12ee062b851fa02d22e4481453feffa8488ec59f125ed01450122cfd37b
   ```

2. `ots verify predictions_2027.csv.ots`, or upload both files at https://opentimestamps.org. The fingerprint is anchored in Bitcoin block 974389 (2026-11-03 13:03 UTC).

## What the forecast contains

- `p_accept`: the predicted probability of acceptance. The overall acceptance rate was not known in advance; `p_accept` is the average over four assumed overall rates (15.8%, 18.3%, 25.8% and 27.0%), which comes to 21.725%.
- `lingeq`: a value of up to 200, derived from the rank of `p_accept` among the sealed papers. A higher value means the paper is more likely to be accepted.
- `track_rank`: rank within the track by LingEQ value; papers with the same value are ordered by `p_accept`.

## Results

The decisions come from the Paper Copilot archive of 2026-12-17 (Hugging Face dataset `papercopilot/openreview`, file `venues/iclr/iclr2027/iclr2027.12172026.jsonl.zst`). It lists the final status of all 42,762 submissions: 10,876 accepted and 19 conditionally accepted (25.5% together).

10,303 of the 10,368 sealed papers appear in that record; 65 do not. Their status: Accept 2,688, Conditional Accept 2, Reject 5,348, Withdrawn 1,773, Desk rejected 492. Conditional Accept counts as accepted.

**Ranking**

| | All 10,303 papers (withdrawn and desk-rejected count as not accepted) | 8,038 papers with a final decision |
|---|---|---|
| Accepted | 2,690 (26.1%) | 2,690 (33.5%) |
| AUC | 0.730 | 0.715 |
| Mean AUC within the 31 tracks | 0.726 | 0.712 |

The 2,690 highest-ranked papers include 1,253 accepted papers (46.6%). A random pick of 2,690 papers would include about 26.1%.

**Probabilities** (all 10,303 papers)

| | Log loss | Brier |
|---|---|---|
| As sealed (mean 22.8%) | 0.512 | 0.171 |
| Shifted to the actual number of accepted papers | 0.508 | 0.169 |
| The same rate (26.1%) for every paper | 0.574 | 0.193 |

The shift adds one constant (+0.21) to the logit of every `p_accept`, so that the probabilities sum to 2,690, the actual number of accepted papers. Ranks and LingEQ values do not change. This rule was written down on 2026-11-03, but it is not part of the sealed file.

After the shift, by tenth of the forecast:

| Tenth (1 = lowest) | Papers | Predicted | Accepted |
|---|---|---|---|
| 1 | 1,031 | 4.2% | 3.7% |
| 2 | 1,030 | 8.3% | 7.2% |
| 3 | 1,030 | 12.3% | 14.0% |
| 4 | 1,030 | 16.6% | 18.6% |
| 5 | 1,031 | 21.0% | 23.9% |
| 6 | 1,030 | 26.0% | 25.2% |
| 7 | 1,030 | 31.5% | 32.0% |
| 8 | 1,030 | 37.6% | 37.5% |
| 9 | 1,030 | 45.2% | 44.6% |
| 10 | 1,031 | 58.4% | 54.4% |

## Limits

- The overall acceptance rate was underestimated: the sealed probabilities average 22.8% on these papers, against 26.1% actual.
- Some tracks are off by about ten percentage points even after the shift. For example, `llm agents · agent evaluation` was forecast at 21% and had 11% accepted; `world models · video generation` was forecast at 30% and had 41%.
- The forecast used only the submitted papers. The reviewers' mean recommendation, released two days after the seal, separates accepted from rejected papers much better (AUC 0.926 on the 8,038 papers with a final decision).
- The decisions come from a third-party archive, not from an official list. The archive does not yet separate oral, spotlight and poster papers.

## History

The first commits of this repository sealed the same data file together with a description file (fingerprint of `MANIFEST.sha256`, whose list already contained the hash above). On 2026-11-03 the seal was reduced to the data file alone. On 2026-12-19 the sealed file and this evaluation were published.
