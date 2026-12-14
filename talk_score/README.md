# Talk score: positive environmental language in 10-Ks

This package produces the **Talk** half of the Greenwashing Index (GWI = Talk − Walk) for
S&P 500 firms, fiscal years 2010–2024. The output is one row per firm-year, ready to
merge with emissions (Walk) and return data. The published result is
[`../data/talk_scores.csv`](../data/talk_scores.csv); its columns are defined in
[`../data/talk_scores_dictionary.csv`](../data/talk_scores_dictionary.csv).

## Pipeline

| Stage (`python -m talk.cli …`) | What it does | Modules | Writes to `data/` |
|---|---|---|---|
| `universe-github` (optional) | S&P 500 members on 31 December of each year from the public history, with names and CIKs from Wikipedia | `firms.py` | `universe.csv` |
| `firms` | match each firm to its SEC CIK: manual overrides, a CIK supplied with the list (Wikipedia), then ticker, then fuzzy name match against current and historical EDGAR names | `firms.py`, `edgar.py` | `firm_cik_map.csv`, `firms_review.csv` |
| `download` | fetch each 10-K's main document, label its fiscal year, keep Items 1, 1A and 7 (the MD&A from Exhibit 13 when Item 7 has none) | `edgar.py`, `years.py`, `parse.py`, `pipeline.py` | `filings/`, `firm_info.csv` |
| `score` | split into sentences, find environmental sentences, classify their tone with FinBERT and with the Loughran-McDonald lists | `parse.py`, `keywords.py`, `finbert.py`, `lm.py`, `pipeline.py` | `scores_finbert.csv`, `scores_lm.csv`, `sentences_finbert.jsonl.gz` |
| `panel` | one 10-K per firm-year, Talk shares, percentiles within year × industry | `panel.py` | `talk_panel.csv` |

Every stage can be stopped and restarted; finished work is skipped.

## What is measured

For every 10-K the code reads **Item 1 (Business), Item 1A (Risk Factors) and Item 7
(MD&A)**, splits them into sentences, and counts sentences that are *environmental* and
*positive*, in two ways:

| Measure | Environmental? | Positive? |
|---|---|---|
| `fb_*` FinBERT | FinBERT-ESG label = Environmental | FinBERT-tone label = Positive |
| `lm_*` Loughran-McDonald | environmental keyword list (`talk/keywords.py`) | more LM positive than LM negative words (negation-adjusted) |

```
talk_raw     = positive environmental sentences / all sentences
             = env_share            x  env_pos_share
               (how much the firm      (how positively it talks
                talks about the         about it)
                environment)
```

The score is a **share**, not a count. 10-Ks grew a lot longer over 2010–2024 and large
firms write longer reports, so a count would mostly pick up size and time.

**Percentiles** (`talk_pct`, `talk_pct_lm`): the firm's rank within its
**year × industry** group, from 0 (least green talk) to 100 (most), with
`pct = (rank − 1)/(n − 1) × 100` and ties sharing the average rank. The industry is the
2-digit TRBC economic sector when TRBC codes are supplied, otherwise the Fama-French 12
industry from the firm's SEC SIC code (`--industry-ff12`), which is how the published
file was built.

**How the two measures are combined.** In the group's analysis (`../analysis/`), Talk is
the average of the FinBERT and Loughran-McDonald percentiles, ranked again within TRBC
sector and year on the firm-years that also have emissions data. Each measure is also
used on its own as a robustness check (notebook section 8, Table 3). The two agree
closely: Pearson correlation 0.87 on the raw shares and 0.69 after ranking within
sector-year (notebook section 4).

Only sentences with at least five words and at least 50% letters count as sentences.
This drops headings and leftover table rows. FinBERT only sees sentences that match
the environmental keyword list (the "prefilter"); see *Checks* below for how to measure
what this misses.

## Conventions

**Year.** `year` is the calendar year in which the fiscal year ends. The exception is
fiscal years ending in January or in the first week of February (retailers such as
Walmart, Target and Home Depot, and Nvidia): they count as the *previous* year. For
example:

| Firm | Fiscal year ends | `year` |
|---|---|---|
| most firms | 2015-12-31 | 2015 |
| Apple | 2015-09-26 | 2015 |
| Microsoft | 2015-06-30 | 2015 |
| Target / Walmart | 2016-01-30 / 2016-01-31 | 2015 (Walmart itself calls it "fiscal 2016") |

Firms' own fiscal-year labels are not used: Walmart and Target label the same period
differently.

**Returns.** Talk for `year` t is matched with the calendar-year return of t+1
(`return_year`). This assumes each 10-K is known on 1 January of t+1; in practice most
10-Ks are filed between January and March (see *Limitations*).

**Sample.** Firm-year (i, t) is in the sample if firm i was in the S&P 500 on
**31 December of year t**, including firms that later left the index (no survivorship
bias).

**Share classes.** GOOGL/GOOG, FOXA/FOX, NWSA/NWS and similar pairs are one company with
one 10-K. They get the same Talk value; `secondary_share_class = True` marks the rows to
drop in a regression. Percentiles are ranked on primary share classes only.

## The firm list

**Public list (used for the published data).** `universe-github` builds the firm-year
list from the public ticker history at
[fja05680/sp500](https://github.com/fja05680/sp500) and adds names and CIKs from
Wikipedia's "List of S&P 500 companies":
* current members come with their CIK;
* removed firms get their name from the table of index changes;
* ticker renames (FB → META) are detected and linked to the same company.

Firms that still cannot be identified go to a manual review file. Industries are then
the Fama-French 12 industries (`panel --industry-ff12`).

**Your own list.** Any CSV or Excel file with one row per firm and year works, for
example Datastream's historical constituent lists (list mnemonic plus month and year,
such as `LS&PCOMP1215` for December 2015):

| column | example | needed? |
|---|---|---|
| `isin` (or another firm code) | US0378331005 | yes, used as `firm_id` |
| `name` | APPLE | yes, for matching firms that no longer exist |
| `ticker` | @AAPL or AAPL | strongly recommended |
| `year` | 2015 | yes |
| `trbc` (TRBC code such as 5710101010, or the economic sector) | 5710101010 | for percentiles |

Column names are detected automatically (`isin`/`dscd`/`firm_id`, `name`/`company`,
`ticker`/`symbol`, `year`); otherwise pass `--id-col`, `--name-col` and so on. Switching
lists reuses every download and score; only firms the first list missed are fetched.

## Running it

**Google Colab.** Open `notebooks/talk_score_colab.ipynb` in Colab (Runtime → Change
runtime type → GPU) and run the cells. It keeps all data on Google Drive, so a
disconnect loses nothing.

**Terminal**, inside `talk_score/`:

```bash
pip install -r requirements.txt -r requirements-finbert.txt
export SEC_USER_AGENT="Your Name your.email@example.com"   # SEC requires name and e-mail

# 1. firm-year list (or use your own file in the later steps)
python -m talk.cli universe-github            # -> data/universe.csv

# 2. firm -> SEC CIK. Check data/firms_review.csv, add firm_id,cik rows to
#    data/firm_cik_overrides.csv (look up CIKs at https://www.sec.gov/edgar/search/)
#    and rerun until the review file is empty.
python -m talk.cli firms --universe data/universe.csv

# 3. download 10-Ks, keep Items 1/1A/7 (~7,500 filings, a few hours, ~1 GB kept)
python -m talk.cli download

# 4. score. LM: download the Master Dictionary CSV from
#    https://sraf.nd.edu/loughranmcdonald-master-dictionary/
python -m talk.cli score --method lm --lm-dict Loughran-McDonald_MasterDictionary_1993-2024.csv
python -m talk.cli score --method finbert          # GPU: ~1-2 h; CPU: a day or more

# 5. panel with percentiles
python -m talk.cli panel --universe data/universe.csv --industry-ff12       # Fama-French 12
python -m talk.cli panel --universe my_firms.csv --industry-col trbc        # own list with TRBC
#   (or --industry-file trbc.csv if TRBC codes come separately: firm_id[,year],trbc)
```

Test the whole chain on a few firms first with `download --limit-firms 5`.

## Output: `data/talk_panel.csv`

One row per firm-year of the firm list. Talk is **missing, never 0**, when no usable
10-K was found.

| column | meaning |
|---|---|
| `firm_id`, `name`, `ticker`, `year` | from the firm list; merge keys for other datasets |
| `return_year` | `year + 1` (the return to match) |
| `cik`, `sec_name`, `match_method` | SEC identifier and how it was matched |
| `accession`, `filing_date`, `period_of_report`, `form` | the 10-K used |
| `n_sentences` | sentences in Items 1, 1A, 7 (denominator) |
| `fb_n_env`, `fb_n_env_pos`, `fb_n_env_neg` | FinBERT environmental sentences and their tone |
| **`fb_talk_raw`** | FinBERT Talk share (positive environmental sentences / all sentences) |
| `fb_env_share`, `fb_env_pos_share` | the two parts of `fb_talk_raw` |
| `lm_*` | the same for the Loughran-McDonald method |
| **`talk_pct`**, `talk_pct_lm` | percentile within year × industry (0–100) |
| `industry`, `industry_year_n` | industry used (2-digit TRBC, or Fama-French 12) and how many firms were ranked in the group |
| `section_source` | `items`, or `fulltext` when no Item 1/1A headings exist (Citi, GE, Morgan Stanley use an annual-report layout) |
| `item7_source` | where the MD&A came from: `item7`; `mda_heading` (Item 7 only points to a "Financial Section" in the same document: Exxon, Chevron, JPMorgan); `ex13` (MD&A in Exhibit 13: IBM, Wells Fargo); `missing`; `fulltext` |
| `item7_short` | True when no MD&A was found (`item7_source == "missing"`) |
| `late_filer` | 10-K filed more than 90 days after the period of report |
| `n_10k_in_year` | >1 if the firm filed two 10-Ks mapped to the same year (fiscal year change) |
| `secondary_share_class` | drop these rows in a regression |

The published [`../data/talk_scores.csv`](../data/talk_scores.csv) corresponds to this
panel with shorter column names and one extra column, `talk_score_combined` (the
re-ranked average of the two percentiles); the export step itself is not part of this
repository. Its 19 columns are defined in
[`../data/talk_scores_dictionary.csv`](../data/talk_scores_dictionary.csv).

Other files in `data/`: `firm_cik_map.csv`, `firms_review.csv`, `firm_info.csv` (SEC
name, SIC code), `download_errors.csv`, `scores_*.csv` (per filing), and
`sentences_finbert.jsonl.gz`, which holds every candidate sentence with its FinBERT
labels and is useful for reading examples by hand.

## Checks

1. **Coverage:** share of firm-years with `fb_talk_raw` by year; see
   `download_errors.csv` and `firms_review.csv`.
2. **Section extraction:** share of `section_source == "fulltext"` and of each
   `item7_source` by year. Results should also hold without the `fulltext` and
   `missing` rows.
3. **Prefilter recall:**
   `python -m talk.cli score --method finbert --no-prefilter --sample 30` scores every
   sentence of 30 filings. Comparing `fb_n_env` in `scores_finbert_noprefilter.csv` with
   `scores_finbert.csv` shows the share of FinBERT's environmental sentences that the
   prefilter finds (the target is at least 90%).
4. **Face validity:** read 20 random sentences from `sentences_finbert.jsonl.gz` labelled
   environmental and positive, and check that utilities, energy and materials firms have
   a high `fb_env_share`.
5. **Agreement of the two methods:** correlation of `fb_talk_raw` and `lm_talk_raw`
   (expected clearly positive, but not 1).

## Limitations

* 10-Ks become public about two to three months into the return year (see *Returns*).
  A natural check is to start returns in April of t+1; the analysis does this in its
  robustness table.
* The MD&A is not always under Item 7; the code follows it to the Financial Section or
  to Exhibit 13 (`item7_source`). Filings without Item 1/1A headings use the full text
  (`section_source == "fulltext"`).
* The Loughran-McDonald dictionary was built for general financial tone, not
  environmental text; FinBERT reads context but can be wrong on long, list-like
  sentences (it truncates at 512 tokens).
* Talk captures 10-K language only, not sustainability reports or press releases.

## Tests

`python -m pytest tests` runs the whole pipeline offline on synthetic 10-Ks, with
stand-ins for SEC EDGAR and FinBERT (65 tests; `requirements.txt` is enough, no GPU or
model download).

The section extraction and the keyword list were also checked by hand on 47 real recent
10-Ks (Apple, Exxon, Chevron, JPMorgan, Walmart, Tesla, utilities, banks and others; the
filings are not included here):
* in 37, Items 1, 1A and 7 were found directly;
* in 4, the MD&A was found under its own heading;
* in 2 (IBM, Wells Fargo), the MD&A is in Exhibit 13, which the download step fetches
  (that fetch is only tested on synthetic data);
* 4 fall back to the flagged full text.

With the LM method, the highest raw Talk in that check came from Exxon, the utilities,
Chevron and Tesla, and the lowest from banks and software firms. This is expected: Talk
alone rewards heavy emitters that talk a lot, which is why the GWI subtracts Walk.
