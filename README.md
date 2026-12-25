# Ottno Research

Research from OttnoAI on personal health records and the standards they depend on. Each paper is
published here with its data and with the code that recomputes every number in it.

Website: <https://research.ottnoai.com> (GitHub Pages address: <https://ottno-labs.github.io/research/>)

## Publications

| No. | Paper | Date | Materials |
|---|---|---|---|
| 001 | **Safe Where It Abstains? A Pre-specified Evaluation of Terminology Binding and FHIR Export in a Consumer Personal Health Record.** Mike Ortiz. | 25 December 2026 | [Folder](papers/2026-phr-terminology/) · [PDF](papers/2026-phr-terminology/paper/safe-where-it-abstains.pdf) · [Results](papers/2026-phr-terminology/results/SUMMARY.md) · [Data](papers/2026-phr-terminology/data/README.md) |

## How the work is done

- **Fixed in advance.** The questions and pass marks are fixed before the primary runs, and each
  test set is frozen before its primary run. Preliminary checks and later changes are logged.
- **Open to checking.** The test cases, outcomes and judgments behind each reported result are
  published with the paper, with a list of what is withheld. One script recomputes each number
  from that data.
- **A person answers for it.** Studies here may be planned and run by AI research agents. A named
  author reviews each paper and is accountable for it. No AI system is an author.
- **Plain about limits.** OttnoAI evaluates its own products here. That is not independent
  evaluation, and each paper says so. What the platform does is published; how it is built is
  not.

## Layout

```
papers/<year>-<short-name>/   one folder per paper
  README.md                   what was asked, what was found, how to check it
  paper/                      LaTeX source and the PDF
  results/                    results in plain tables, and the supplement
  data/                       test sets, outcomes, judgments
  scripts/                    recompute the numbers; rebuild the supplement
  protocol/                   the protocol and the log of decisions
  literature/                 search strategies and screening records
site/                         the website
scripts/check-site.mjs        checks the website before it is published
docs/website.md               how the website is built, checked and published
```

## Check a paper's numbers

```sh
python3 papers/2026-phr-terminology/scripts/analyze.py --check
```

This needs Python 3.9 or later and nothing else. It recomputes every number in the paper, and every row of
its tables, from the published data and compares them with the files the paper is built from.

## Corrections and questions

Open an [issue](https://github.com/Ottno-Labs/research/issues). If you find an error in a paper
or its data, say which file and which case; every judgment is listed case by case so that it can
be challenged.

Please don't post personal health information in an issue.

## Licences

| What | Licence |
|---|---|
| Scripts | [Apache-2.0](LICENSE) |
| Papers, supplements, protocols, results and website text | [CC BY 4.0](LICENSE-CC-BY-4.0) |
| The studies' own data | [CC BY 4.0](LICENSE-CC-BY-4.0), except files derived from a database whose licence must be kept |
| Data files derived from the MIMIC-III Clinical Database Demo | [Open Database License v1.0](ThirdPartyLicenses/ODbL-1.0.txt); each paper's `data/README.md` lists them |

The data include content from LOINC, SNOMED CT and other sources under their own terms; see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The Ottno name and logo are trademarks; see
[TRADEMARKS.md](TRADEMARKS.md).

This material contains content from LOINC (http://loinc.org). LOINC is copyright © Regenstrief
Institute, Inc. and the Logical Observation Identifiers Names and Codes (LOINC) Committee and is
available at no cost under the license at http://loinc.org/license. LOINC® is a registered United
States trademark of Regenstrief Institute, Inc.

Nothing in this repository is medical advice.
