"""
Samples ~100K users from the KKBox churn dataset and filters the large
user_logs.csv file down to just those users.

Sampling strategy (see project README / STAR answer for the reasoning):
  - Sample at the USER level (msno), not the row level, so each user's full
    history stays intact across all tables.
  - Stratify by churn label (is_churn) so the sample preserves the true
    churn rate rather than accidentally over/under-representing churners.
  - user_logs.csv is too large to load fully into memory, so it's streamed
    in chunks and filtered down to the sampled user set as it goes.

Run from the project root:
    python src/sampling.py
"""

import pandas as pd
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parent.parent / "data" / "raw"
PROCESSED_DIR = Path(__file__).resolve().parent.parent / "data" / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

SAMPLE_SIZE = 100_000
RANDOM_STATE = 42
LOG_CHUNKSIZE = 2_000_000  # rows per chunk when streaming user_logs.csv


def sample_user_ids() -> pd.Series:
    """Stratified sample of msno (user IDs) from the labeled churn set."""
    train = pd.read_csv(RAW_DIR / "train.csv")  # columns: msno, is_churn
    print(f"Full labeled set: {len(train):,} users "
          f"({train['is_churn'].mean():.2%} churn rate)")

    sample = (
    train.groupby("is_churn", group_keys=False)
    .apply(
        lambda g: g.sample(
            n=min(len(g), int(SAMPLE_SIZE * len(g) / len(train))),
            random_state=RANDOM_STATE,
        ),
        include_groups=True,
    )
)

    # Top up to exactly SAMPLE_SIZE if rounding left us short
    if len(sample) < SAMPLE_SIZE:
        remainder = train.drop(sample.index).sample(
            n=SAMPLE_SIZE - len(sample), random_state=RANDOM_STATE
        )
        sample = pd.concat([sample, remainder])

    sample.to_csv(PROCESSED_DIR / "train_sample.csv", index=False)
    print(f"Sampled: {len(sample):,} users "
          f"({sample['is_churn'].mean():.2%} churn rate) -> train_sample.csv")
    return sample["msno"]


def filter_members(user_ids: pd.Series) -> None:
    members = pd.read_csv(RAW_DIR / "members.csv")
    filtered = members[members["msno"].isin(user_ids)]
    filtered.to_csv(PROCESSED_DIR / "members_sample.csv", index=False)
    print(f"members_sample.csv: {len(filtered):,} rows")


def filter_transactions(user_ids: pd.Series) -> None:
    # transactions.csv is moderate-sized; a single filtered read is fine.
    transactions = pd.read_csv(RAW_DIR / "transactions.csv")
    filtered = transactions[transactions["msno"].isin(user_ids)]
    filtered.to_csv(PROCESSED_DIR / "transactions_sample.csv", index=False)
    print(f"transactions_sample.csv: {len(filtered):,} rows")


def filter_user_logs(user_ids: pd.Series) -> None:
    """Stream user_logs.csv in chunks — it's too large to load at once."""
    user_id_set = set(user_ids)
    out_path = PROCESSED_DIR / "user_logs_sample.csv"
    first_chunk = True
    rows_kept = 0

    reader = pd.read_csv(RAW_DIR / "user_logs.csv", chunksize=LOG_CHUNKSIZE)
    for i, chunk in enumerate(reader, start=1):
        filtered = chunk[chunk["msno"].isin(user_id_set)]
        rows_kept += len(filtered)
        filtered.to_csv(
            out_path, mode="w" if first_chunk else "a",
            header=first_chunk, index=False,
        )
        first_chunk = False
        print(f"  chunk {i}: scanned {len(chunk):,} rows, "
              f"kept {len(filtered):,} (running total {rows_kept:,})")

    print(f"user_logs_sample.csv: {rows_kept:,} rows total")


def main():
    print("Step 1/4: sampling user IDs from train.csv")
    user_ids = sample_user_ids()

    print("\nStep 2/4: filtering members.csv")
    filter_members(user_ids)

    print("\nStep 3/4: filtering transactions.csv")
    filter_transactions(user_ids)

    print("\nStep 4/4: streaming + filtering user_logs.csv (this is the slow one)")
    filter_user_logs(user_ids)

    print("\nDone. Processed files are in data/processed/")


if __name__ == "__main__":
    main()
