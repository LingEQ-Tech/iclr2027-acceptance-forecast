"""Evaluate the sealed ICLR 2027 forecast against the final decisions.

Usage:
    python evaluate.py predictions_2027.csv iclr2027.12172026.jsonl.zst

The second file is the Paper Copilot daily archive of 2026-12-17
(Hugging Face dataset papercopilot/openreview, venues/iclr/iclr2027/).
It lists the final status of all 42,762 ICLR 2027 submissions.

Requires: pandas, numpy, scipy, scikit-learn, zstandard.
"""
import io
import json
import sys

import numpy as np
import pandas as pd
import zstandard
from scipy.special import expit, logit
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score

ACCEPTED = {"Accept", "Conditional Accept"}
DECIDED = ACCEPTED | {"Reject"}


def read_archive(path):
    with open(path, "rb") as f:
        raw = f.read()
    if path.endswith(".zst"):
        raw = zstandard.ZstdDecompressor().stream_reader(io.BytesIO(raw)).read()
    rows = [json.loads(line) for line in raw.decode("utf-8").split("\n") if line.strip()]

    def mean_recommendation(v):
        if isinstance(v, list):
            return float(v[0]) if v else np.nan
        return np.nan

    return pd.DataFrame({
        "forum_id": [r["id"] for r in rows],
        "status": [r["status"] for r in rows],
        "reviewer_mean": [mean_recommendation(r.get("rating_avg")) for r in rows],
    })


def shift_to_count(p, k):
    """Add one constant to every logit so that the probabilities sum to k."""
    z = logit(np.clip(p, 1e-9, 1 - 1e-9))
    lo, hi = -20.0, 20.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if expit(z + mid).sum() < k:
            lo = mid
        else:
            hi = mid
    c = (lo + hi) / 2
    return expit(z + c), c


def within_track_auc(df):
    aucs = [roc_auc_score(g.y, g.p_accept) for _, g in df.groupby("track") if g.y.nunique() == 2]
    return np.mean(aucs), len(aucs)


def main(pred_path, archive_path):
    pred = pd.read_csv(pred_path, dtype={"forum_id": str})
    dec = read_archive(archive_path)
    all_status = dec.status.value_counts()
    n_acc_all = int(dec.status.isin(ACCEPTED).sum())
    print(f"Archive: {len(dec)} submissions, {n_acc_all} accepted incl. conditional "
          f"({n_acc_all / len(dec):.1%})")
    print(all_status.to_string(), "\n")

    df = pred.merge(dec, on="forum_id", how="inner")
    df["y"] = df.status.isin(ACCEPTED).astype(int)
    print(f"Sealed papers: {len(pred)}, found in the archive: {len(df)}")
    print(df.status.value_counts().to_string(), "\n")

    for label, part in [("All found papers (withdrawn and desk-rejected = not accepted)", df),
                        ("Papers with a final decision (accept vs reject)", df[df.status.isin(DECIDED)])]:
        wt, nt = within_track_auc(part)
        print(f"{label}: n={len(part)}, accepted={part.y.sum()} ({part.y.mean():.1%})")
        print(f"  AUC {roc_auc_score(part.y, part.p_accept):.3f}, mean AUC within {nt} tracks {wt:.3f}")
        ok = part.reviewer_mean.notna()
        if label.startswith("Papers") and ok.any():
            print(f"  for context, reviewers' mean recommendation (released after the seal): "
                  f"AUC {roc_auc_score(part.y[ok], part.reviewer_mean[ok]):.3f}")
    print()

    y, p = df.y.values, df.p_accept.values
    k = int(y.sum())
    p_shift, c = shift_to_count(p, k)
    const = np.full(len(y), y.mean())
    print(f"Probabilities on all {len(df)} found papers (sealed mean {p.mean():.1%}, actual {y.mean():.1%}):")
    for label, q in [("as sealed", p), (f"shifted to the actual count (logit + {c:.2f})", p_shift),
                     ("same rate for every paper", const)]:
        print(f"  {label:45s} log loss {log_loss(y, q):.3f}  Brier {brier_score_loss(y, q):.3f}")

    df["p_track"] = np.nan
    for _, g in df.groupby("track"):
        df.loc[g.index, "p_track"] = shift_to_count(g.p_accept.values, int(g.y.sum()))[0]
    print(f"\nEach track shifted to its own actual count: AUC {roc_auc_score(y, df.p_track):.3f}, "
          f"log loss {log_loss(y, df.p_track):.3f}, Brier {brier_score_loss(y, df.p_track):.3f}")

    df["p_shift"] = p_shift
    df["tenth"] = pd.qcut(df.p_accept.rank(method="first"), 10, labels=range(1, 11))
    table = df.groupby("tenth", observed=True).agg(
        papers=("y", "size"), predicted=("p_shift", "mean"), accepted=("y", "mean"))
    print("\nBy tenth of the forecast (1 = lowest), after the shift:")
    print((table.assign(predicted=table.predicted.map("{:.1%}".format),
                        accepted=table.accepted.map("{:.1%}".format))).to_string())

    top = df.sort_values("p_accept", ascending=False).head(k)
    print(f"\nThe {k} highest-ranked papers: {top.y.sum()} accepted ({top.y.mean():.1%}); "
          f"random pick: {y.mean():.1%}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
