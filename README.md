<!-- header:start: banner and badges are generated; edit the generator, not this block -->
<p>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.svg">
  <img alt="Greenwashing, ESG ratings and stock returns. S&amp;P 500 10-Ks, 2010–2024: no reliable return penalty for greenwashing. Ridgeline of the share of environmental sentences in the 10-Ks of S&amp;P 500 companies, one curve per fiscal year from 2010 to 2024 (7,451 firm-years, log scale): the median, marked on each curve, rises from 0.52% to 1.69%, and the bar for filings without a single environmental sentence shrinks from 74 filings to 6." src=".github/assets/banner-light.svg" width="100%">
</picture>
</p>
<!-- CI badge, off until .github/workflows/tests.yml has had a green run on GitHub; then show it (at most three badges in the row):
<a href="https://github.com/yannikoleschiffner-afk/greenwashing-esg-stock-returns/actions/workflows/tests.yml"><img alt="check: tests.yml" src="https://img.shields.io/github/actions/workflow/status/yannikoleschiffner-afk/greenwashing-esg-stock-returns/tests.yml?style=flat-square&labelColor=1c1b19&label=check"></a>
-->
<!-- header:end -->

Group project (team of four) for *BMF5324 AI and Statistics for Financial Decision-Making* at the National University of Singapore (S03 Group 10, October 2026).

**My part:** the *Talk* side, that is, the NLP pipeline in [`talk_score/`](talk_score/). It downloads ~7,500 S&P 500 10-K filings from SEC EDGAR, extracts Items 1, 1A and 7, and scores how positively each firm talks about the environment with FinBERT and the Loughran-McDonald word lists. Its output is [`data/talk_scores.csv`](data/talk_scores.csv). The rest of the project (the LSEG-based Walk, return and control data, the analysis notebook and the memo) is the group's work; I also contributed to the analysis notebook.

## The question

A firm can sound greener than it is. We measure the gap as a **Greenwashing Index (GWI) = Talk − Walk**:

- **Talk:** share of positive environmental sentences in the 10-K (Items 1, 1A and 7), measured with FinBERT (FinBERT-ESG and FinBERT-tone) and with the Loughran-McDonald word lists. The two percentiles are averaged; each is also used alone as a robustness check.
- **Walk:** how clean the firm's emissions intensity actually is (reported Scope 1+2 emissions per unit of revenue, from LSEG).

Both are ranked against sector peers in the same year. If investors eventually see through the gap, high-GWI firms should earn lower returns (H1), especially after the 2015 Paris Agreement (H2).

## Findings

1. **No reliable return penalty.** The regression estimate puts the top GWI quintile 0.9 pp a year below the bottom quintile, but p = 0.35, and the gap *shrinks* after Paris instead of growing. The data rule out a penalty larger than about 2.8 pp a year.
2. **The ESG rating is the problem.** LSEG's Environmental Pillar score rewards disclosure and green talk, not lower emissions, so a screen built on it misses most of the firms our index flags. This is the strongest result and the basis of the memo's recommendation.

![Green talk against actual emissions](figures/figure1_talk_vs_walk.png)

*Figure 1. Talk against Walk for the 5,635 firm-years with a GWI, both ranked within sector and year. The two are almost unrelated (Spearman −0.17).*

### Key estimates

From the stored outputs of [`analysis/Talk_vs_Walk_analysis.ipynb`](analysis/Talk_vs_Walk_analysis.ipynb). Return effects are on the next-year total return in pp unless stated, with sector and year fixed effects and standard errors clustered by company.

| | Estimate |
|---|---|
| Regression sample | 5,600 firm-years, 673 firms, 651 company clusters |
| H1: GWI, per unit (1 unit = 45.2 rank points) | −0.32 (s.e. 0.34, p = 0.354) |
| H1: top vs bottom fifth (2.82 units) | −0.89 pp a year, 95% range −2.79 to +1.00 |
| Penalty of 1 pp or more per unit | rejected, one-sided p = 0.023 |
| H2: change in the GWI slope after Paris | +0.50 (p = 0.47) |
| 3-day reaction to the 10-K filing, per unit | −0.087 pp (p = 0.051; Holm p = 0.101) |
| Robustness: 11 alternative specifications | smallest p = 0.18 |
| Pillar score, emission reporters vs non-reporters, same sector-year | +37.3 percentile points (t = 26.0); +31.3 after size |
| Pillar score per +50 ranks of Talk / of Walk, the other held fixed | +7.9 (t = 5.1) / −2.0 (t = −1.2) |
| Top-fifth GWI firms still top fifth when the rating replaces Walk | 43% |

![Binned scatter of the H1 regression](figures/figure4_h1_binned_scatter.png)

*Figure 4. The H1 regression as a binned scatter: 20 groups of 280 firm-years, after removing sector, year and control effects. The line is the Table 1 estimate with its 95% interval.*

## How the Talk score is built

Each box names the modules in [`talk_score/talk/`](talk_score/talk/) that do the work; each frame is a stage of `python -m talk.cli`.

```mermaid
flowchart TD
    subgraph S1["universe-github, firms"]
        A["Firm-years 2010–2024<br/>S&P 500 members on 31 December<br/>firms.py"] --> B["SEC CIK for each firm<br/>overrides, ticker, fuzzy name match<br/>firms.py, edgar.py"]
    end
    subgraph S2["download"]
        C["10-K main document from EDGAR<br/>fiscal year assigned<br/>edgar.py, years.py"] --> D["Items 1, 1A and 7<br/>MD&A from Exhibit 13 if Item 7 has none<br/>parse.py"]
    end
    subgraph S3["score"]
        E["Sentences<br/>at least 5 words and 50% letters<br/>parse.py"] --> F["Environmental keyword filter<br/>keywords.py"]
        F --> G["FinBERT-ESG: environmental?<br/>FinBERT-tone: positive?<br/>finbert.py"]
        F --> H["Loughran-McDonald word lists<br/>with negation rule<br/>lm.py"]
    end
    subgraph S4["panel"]
        I["One 10-K per firm-year<br/>Talk share and percentile within year × industry<br/>panel.py"]
    end
    S1 --> S2
    S2 --> S3
    S3 --> S4
    I --> J[("talk_panel.csv<br/>published as data/talk_scores.csv")]
```

Talk is a share, not a count: positive environmental sentences divided by all sentences of the three items, so that longer 10-Ks do not score higher. [`talk_score/README.md`](talk_score/README.md) gives the method, the fiscal-year and sample conventions, the command-line interface and the validation checks.

## Repository layout

| Path | Contents |
|---|---|
| `talk_score/` | Python package for the Talk score: S&P 500 universe and CIK matching, EDGAR download, 10-K section parsing, FinBERT and Loughran-McDonald scoring, industry-year percentiles. 65 offline unit tests (`pytest`). A Colab notebook runs the pipeline on a GPU. |
| `analysis/Talk_vs_Walk_analysis.ipynb` | The full analysis (sector and year fixed effects, clustered standard errors, event study, permutation test with a fixed seed, Holm correction) with the outputs of the archived run. Section 11 checks the numbers quoted in the memo against the computed values (72 of 72 match). See [`analysis/README.md`](analysis/README.md). |
| `data/talk_scores.csv` | Talk score per firm-year (S&P 500, fiscal years 2010–2024); columns defined in `data/talk_scores_dictionary.csv` |
| `data/data_dictionary.csv`, `data/PULL_DATES.csv` | Column definitions of the analysis panel (not included, see below) and data sources with pull dates. See [`data/README.md`](data/README.md). |
| `figures/` | Figures 1–6 of the memo (the memo itself is not included) |
| `.github/workflows/tests.yml` | Runs the Talk tests on pushes to `main` and on pull requests |

## Data note

The Walk side, ESG ratings and returns come from LSEG (Refinitiv) under a university licence and **are not included** here. The notebook therefore shows the outputs of our run but cannot be re-run without that data. The Talk scores are built only from public SEC filings and are included.

## Reproduce

**1. Run the Talk tests** (offline, a few seconds; no network, GPU or model download). The tests run the whole pipeline on synthetic 10-Ks with stand-ins for SEC EDGAR and FinBERT.

```bash
cd talk_score
pip install -r requirements.txt
python -m pytest tests            # 65 tests
```

**2. Rebuild the Talk scores from SEC EDGAR.** This needs an SEC User-Agent (name and e-mail), the Loughran-McDonald Master Dictionary (free for academic use, downloaded separately) and, for FinBERT, a GPU and `requirements-finbert.txt`. The Colab notebook [`talk_score/notebooks/talk_score_colab.ipynb`](talk_score/notebooks/talk_score_colab.ipynb) runs every stage and keeps its data on Google Drive; the same steps from a terminal are in [`talk_score/README.md`](talk_score/README.md#running-it). The firm list reads the live Wikipedia page, so a later rerun may differ slightly from the published file.

**3. Check the published file against the analysis package.** `data/talk_scores.csv` is byte-for-byte the file the course package shipped as `data/raw/talk_scores.csv`: its SHA-256 as stored in git begins `049a638cff6c4166`, the value notebook section 2.1 prints for that file.

```bash
git show HEAD:data/talk_scores.csv | sha256sum
```

**4. The analysis notebook** cannot be re-run without the licensed panel. The stored run used Python 3.12.10 with the versions pinned in [`analysis/requirements.txt`](analysis/requirements.txt) and seed 5324, and took 8 seconds; [`analysis/README.md`](analysis/README.md) lists what can still be checked from its outputs.

## References

- Bolton, P. and Kacperczyk, M. (2021). Do investors care about carbon risk? *Journal of Financial Economics* 142(2), 517–549.
- Huang, A. H., Wang, H. and Yang, Y. (2023). FinBERT: A large language model for extracting information from financial text. *Contemporary Accounting Research* 40(2), 806–841. Models: [`yiyanghkust/finbert-esg`](https://huggingface.co/yiyanghkust/finbert-esg), [`yiyanghkust/finbert-tone`](https://huggingface.co/yiyanghkust/finbert-tone).
- Loughran, T. and McDonald, B. (2011). When is a liability not a liability? Textual analysis, dictionaries, and 10-Ks. *Journal of Finance* 66(1), 35–65.

## Stack

Python · Hugging Face Transformers (FinBERT) · pandas · statsmodels · BeautifulSoup · SEC EDGAR API · pytest
