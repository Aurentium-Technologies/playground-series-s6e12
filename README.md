# Predicting employee attrition

Aurentium Technologies · [Kaggle Playground Series S6E12](https://www.kaggle.com/competitions/playground-series-s6e12/overview) · December 2026

[**v2_gp_new.csv**](v2_gp_new.csv) is the exact file that earned our highest private ROC AUC across 54 submissions. We verified the archived bytes against the file downloaded from Kaggle.

| Entry | Public ROC AUC | Private ROC AUC | Final selection |
| --- | ---: | ---: | --- |
| **60322859** · Part 4 ranks, archived here | 0.83883 | **0.83880** | Unselected |
| 60227426 · Our 15-model stack | 0.83856 | 0.83835 | Counted |

Kaggle received this file on 23 December 2026 at 08:01 UTC. We learned its private score after the selection deadline. Our [official finish](https://www.kaggle.com/competitions/playground-series-s6e12/leaderboard) was 1,120th, based on the 15-model stack. Team members can check [the submission history](https://www.kaggle.com/competitions/playground-series-s6e12/submissions) by ID.

## Where the predictions came from

**goodpjw2008** produced the predictions in [S6E12 Part 4, version 47](https://www.kaggle.com/code/goodpjw2008/s6e12-part-4-265-oof-gentf-bag-lb-0-84600/versions/47). We used the output named `submission_stack_p4.csv`. The notebook publishes several CSVs, and its main `submission.csv` contains a different ranking. The number in the notebook URL refers to a later title.

Our step was to sort the 299,867 distinct scores from lowest to highest, give them ranks starting at 1 and divide each rank by 299,867. We kept the original ID order and wrote ten decimal places with LF line endings. For example, ID 699689 had rank 239,065, giving `0.7972367750`.

This preserves the ordering used by ROC AUC. The values are percentile ranks. A value of 0.80 means the employee ranked above about 80% of the test set. It does **not** mean an 80% probability of leaving.

## Reproduce the file

The following commands use a POSIX shell. We tested Python 3.12 and the Kaggle CLI 2.2.5. The script never uploads anything.

### 1. Clone and verify the submission offline

```sh
git clone https://github.com/Aurentium-Technologies/playground-series-s6e12.git
cd playground-series-s6e12
python3 reproduce.py --verify
python3 -m unittest -v
```

These checks use only the Python standard library. They verify the archived file and test the ranking and input checks.

### 2. Rebuild from the published predictions

With a [configured Kaggle account](https://www.kaggle.com/settings) that can access the notebook output, run the following from the repository root. Keep authentication details outside the repository.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python reproduce.py --download
```

The script downloads only the named prediction file and the Kaggle run log into `.tmp/source/`. It checks the input hash, IDs, row count, score range and uniqueness. It writes `.tmp/v2_gp_new.csv` only if the result matches the committed submission byte for byte.

If you already have the exact source CSV, you can skip installation and network access. Supply its path directly.

```sh
python3 reproduce.py --source .tmp/source/submission_stack_p4.csv
cmp v2_gp_new.csv .tmp/v2_gp_new.csv
```

Expected result from the script

```text
Exact match for all 299,867 rows. Wrote .tmp/v2_gp_new.csv
SHA-256 61c0d8858ac83ea2e09ff47b9aa9582ce5210a7325921d3da045d4578377946a
```

### 3. Optional independent check against Kaggle

With access to the submitting account and the CLI installed, download the original entry and compare it locally. A successful `cmp` prints nothing.

```sh
kaggle competitions submission-download 60322859 -p .tmp/official -q
cmp v2_gp_new.csv .tmp/official/60322859.raw
```

## Scope and checksums

This reproduces our submission from a published model output. The upstream models and competition dataset are outside this repository. Kaggle retains the private labels, so the historical score cannot be recalculated from the CSV alone.

| File | SHA-256 |
| --- | --- |
| Upstream `submission_stack_p4.csv` | `8e116baa232b985f9f219f8b2d82e5ce663006fb7854a0f80eafd783b4c6cc7f` |
| Submitted `v2_gp_new.csv` | `61c0d8858ac83ea2e09ff47b9aa9582ce5210a7325921d3da045d4578377946a` |

If Kaggle renames the notebook again, locate version 47 under [goodpjw2008](https://www.kaggle.com/goodpjw2008), download `submission_stack_p4.csv` and use `--source`. The input hash guards against using a different version or prediction file.
