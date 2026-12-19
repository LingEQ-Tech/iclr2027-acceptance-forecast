# ICLR 2027 acceptance forecast

**AUC 0.730** on the 10,303 sealed papers with a known outcome, with the probabilities shifted so that they sum to the actual number of accepted papers (2,690). The shift keeps the ranking, so the AUC is the same as for the sealed file.

**AUC 0.739** when each of the 31 tracks is shifted on its own, so that its probabilities sum to the actual number of accepted papers in that track. The order within each track stays the same; only the order across tracks changes. This version uses each track's accepted count, which was known only after the decisions.

On 2026-11-03 we forecast acceptance for 10,368 ICLR 2027 submissions, before the reviews (2026-11-05) and the final decisions (2026-12-16) were released. The forecast file was sealed that day with a SHA-256 fingerprint and a Bitcoin timestamp. The decisions are now out, so the file is published here, unchanged, together with an evaluation.

## Files

- `predictions_2027.csv`: the sealed forecast. One row per paper, 10,368 papers in 31 research tracks. Columns: `forum_id`, `title`, `link`, `track`, `primary_area`, `p_accept`, `lingeq`, `track_rank`, `track_size`, `area_rank` (rank within the primary area).
- `predictions_2027.csv.ots`: OpenTimestamps proof of the fingerprint.
- `evaluate.py`: recomputes the AUC values above.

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
