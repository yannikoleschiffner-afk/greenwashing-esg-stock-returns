"""Talk score: positive environmental language in 10-K filings.

Pipeline stages (python -m talk.cli <stage>; see README.md):
    universe-github -> firm-year list from the public S&P 500 history (optional)
    firms           -> map the firm list to SEC CIKs
    download        -> fetch 10-K main documents from EDGAR and extract Items 1, 1A, 7
    score           -> FinBERT and Loughran-McDonald sentence scoring
    panel           -> one row per firm-year with the raw Talk measures and,
                       given industry codes, percentiles within year x industry
"""
