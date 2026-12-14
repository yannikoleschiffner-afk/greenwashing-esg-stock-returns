# Analysis notebook

[`Talk_vs_Walk_analysis.ipynb`](Talk_vs_Walk_analysis.ipynb) is the group's analysis
behind the strategy memo *Talk vs. Walk: Greenwashing, ESG Ratings and Stock Returns*
(the memo itself is not included).

**This is an archived run.** The outputs are those of the run finished on
27 October 2026 (Python 3.12.10, the package versions pinned in
[`requirements.txt`](requirements.txt), random seed 5324, run time 8 seconds; see
section 12). The notebook starts from `data/panel.csv`, which holds LSEG data used under
a university licence and is not distributed, so it cannot be re-run from this
repository. Its "How to run it" instructions refer to the original course package, in
which `data/` and `requirements.txt` sit next to the notebook.

What a reader can still check from the stored outputs:

* **The memo's results are traced.** Section 11 lists 72 entries (a number, or a
  set of numbers, printed in the memo) next to the value computed in the notebook, and
  stops with an error if any differs. The stored run prints "72 of 72 memo entries match
  the notebook".
* **The index is rebuilt from its inputs.** Section 4 recomputes Talk, Walk and GWI from
  the raw measures and matches the panel to within 1.4e-14.
* **The data files are fingerprinted.** Section 2.1 prints a SHA-256 prefix for every
  data file. The one distributed here, `data/talk_scores.csv`, matches its entry (see
  [`../data/README.md`](../data/README.md)).

Two code cells have no stored output: 2.3 (loading the panel) and the sample-flow table
at the start of section 3. The sample counts they produce are given in the text of
section 3 and in the table of section 11 (7,529 firm-years; 7,476 after the identity
corrections; 5,635 with a GWI; 5,600 in the regressions, 673 firms in 651 company
clusters).

Column definitions of the panel are in
[`../data/data_dictionary.csv`](../data/data_dictionary.csv); sources and pull dates in
[`../data/PULL_DATES.csv`](../data/PULL_DATES.csv).
