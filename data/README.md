# Data

| File | Contents |
|---|---|
| [`talk_scores.csv`](talk_scores.csv) | Talk scores, one row per S&P 500 firm-year: 7,529 firm-years, fiscal years 2010–2024, 793 tickers and 784 SEC CIKs. A Talk score is available for 7,497 firm-years. Built only from public SEC filings. |
| [`talk_scores_dictionary.csv`](talk_scores_dictionary.csv) | Definitions of the 19 columns of `talk_scores.csv`. |
| [`data_dictionary.csv`](data_dictionary.csv) | Definitions of the 58 columns of the analysis panel (`panel.csv`). The panel itself is **not included**: it contains LSEG data used under a university licence. |
| [`PULL_DATES.csv`](PULL_DATES.csv) | Every data source with the fields taken and the pull date. The column `file in this package` refers to the original course package: of those files, only `raw/talk_scores.csv` is distributed here, as `data/talk_scores.csv`. |

## Talk scores and the analysis

The percentiles in `talk_scores.csv` are ranked within **year × Fama-French 12 industry**
over the full S&P 500 list. The regressions in the analysis notebook use a different
Talk: the FinBERT and Loughran-McDonald measures ranked within **TRBC economic sector and
year** on the 5,635 firm-years that also have emissions data, averaged and ranked again
(notebook sections 2.2 and 4). The TRBC sectors come from LSEG and are not included.

`talk_scores.csv` is byte-for-byte the file the course package shipped as
`data/raw/talk_scores.csv` (the analysis itself starts from the panel). Its SHA-256 as
stored in git begins `049a638cff6c4166`, the value notebook section 2.1 prints for that
file:

```bash
git show HEAD:data/talk_scores.csv | sha256sum
```

(A Windows checkout with `core.autocrlf` converts line endings, so hash the git copy as
above rather than the working file.)

## Notes on single columns

* `talk_raw`, `env_share` and `env_pos_share` are the FinBERT measures. The raw
  Loughran-McDonald share is not in this file; only its percentile (`talk_score_lm`) is.
* `talk_score` can be rebuilt from `talk_raw` with the percentile rule in the
  dictionary. Because `talk_raw` is rounded to six decimals, a few firms that differ only
  beyond the sixth decimal appear tied, and their rebuilt percentile differs slightly.
* `late_filer` was not checked by hand. Two of the 12 flagged filings (AEE 2011, filed
  2012-02-28; UNM 2010, filed 2011-02-25) were filed within two months of the end of the
  calendar year, which points to an irregular period of report on EDGAR. The flag is not
  used in the analysis.
* `name` is the latest name for the ticker; for reused tickers it can belong to a
  different company. For example, Q in 2010 carries the name and CIK of Qnity
  Electronics, which held the ticker when the list was built, and has no Talk score.
