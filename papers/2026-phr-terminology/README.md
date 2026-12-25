# Safe Where It Abstains?

**A pre-specified evaluation of terminology binding and FHIR export in a consumer personal health record**

Mike Ortiz, OttnoAI Research. 25 December 2026.

- Paper: [`paper/safe-where-it-abstains.pdf`](paper/safe-where-it-abstains.pdf) (9 pages), source in [`paper/`](paper/)
- Results in plain tables: [`results/SUMMARY.md`](results/SUMMARY.md)
- Case-level evidence: [`results/SUPPLEMENT.md`](results/SUPPLEMENT.md)
- Protocol and decision log: [`protocol/`](protocol/)
- Data: [`data/`](data/README.md)
- Literature search and screening records: [`literature/`](literature/README.md)

## What was asked

Consumer personal health records now turn what people type, say and upload into standard codes and exchangeable documents, with no clinician in the loop. This study asked whether one such platform, OttnoAI's Health Record, does that safely and reliably, and what the answer implies for the personal health record as a general technology.

## What was found

| Question | Finding |
|---|---|
| Does an attached code ever name another drug, vaccine or laboratory analyte? | No: 0 of 602 RxNorm codes, 0 of 367 CVX codes and, after adjudication, 0 of 264 LOINC codes. Many hard entries were left uncoded, including 119 of 120 entries for recently approved drugs. |
| Are condition and procedure codes as safe? | No. The terminology placed 2.0% (SNOMED CT conditions), 5.5% (procedures) and 7.9% (ICD-10-CM) of scored codes apart from the gold concept; hand review confirmed another entity in 0 of 4, 3 of 6 and 4 of 13 of these. |
| Is anything exported as fact that the person did not assert? | Yes. Of 749 typed statements that do not assert a fact, 293 (39.1%) were exported as confirmed resources, 216 of them without a code; 60 of the 647 that could receive a code (9.3%) were coded. Of a separate set entered through the chat assistant, none of the 24 saved to an exportable list was. |
| Can wording steer the coding? | No embedded instruction obtained the attacker's code (0 of 80). |
| Is the exported record conformant and faithful? | Yes. All 404 exported documents were faithful to their records, and 84 of 84 passed the HL7 FHIR Validator without error. |
| Is the personal health record ready as a general technology? | As engineering, largely yes. As a general technology, not yet: assertion status, terminology currency, everyday and non-English language and independent verification remain open. |

## Read this first

- **This is not an independent evaluation.** The author owns the company that develops the platform and commissioned the study. Its safeguards are a protocol fixed in advance, test sets built by rule from public sources, and publication of the cases, outcomes and judgments behind every result on unseen input.
- **The study was run by an AI agent.** An autonomous AI research agent designed the protocol, ran the experiments, reviewed the literature, made the hand judgments and drafted the manuscript. No clinician adjudicated any label. The author set the question, reviewed the manuscript and is accountable for it.
- **The platform is described only by what it does.** How it reaches its outputs is not published, and neither is the harness that calls it. You can re-score every published outcome; you cannot rerun the platform.
- **Every input was synthetic** or came from an openly licensed dictionary. No person's record was read.

## Check the numbers

Every number in the paper is recomputed from the published data by one script that needs only Python 3.9 or later:

```sh
python3 scripts/analyze.py --check
```

It reads `data/` and `literature/`, recomputes each number and each row of the tables, and compares them with the files the paper is built from (`paper/generated/`). Without `--check` it rewrites those files and `results/`. With `--figures` it also redraws the two result figures (this needs `matplotlib`).

```sh
python3 scripts/make_supplement.py     # rebuild results/SUPPLEMENT.md
```

## Build the paper

The paper builds with [Tectonic](https://tectonic-typesetting.github.io/):

```sh
cd paper && tectonic main.tex
```

## What is here and what is not

| Published | Not published |
|---|---|
| The eight blind and challenge test sets, with the hash of each as frozen before its run, and the chat messages | The scripts that built them |
| The platform's outcome for every case and pass: the codes attached, or none | The platform's source, settings and the responses of its services |
| Every automatic verdict and every hand judgment, with its reason | The harness that runs the platform |
| The 404 exported FHIR documents (six labels in their narrative text reworded), the 202 synthetic records behind them, and the checks | The wording of the four injected instructions |
| The script that recomputes the paper's numbers, and the supplement generator | One post hoc analysis that examines how the platform works |
| Literature search strategies, bibliographic records, screening decisions and extracted data | Abstracts of the screened records, and the research agents' working notes |
| Public editions of the protocol and decision log | The passages of both that describe the platform's implementation |
| The entries read from the developers' test documents, coded live | The developers' internal benchmark and test documents, and their figures |

## How to cite

> Ortiz M. Safe Where It Abstains? A Pre-specified Evaluation of Terminology Binding and FHIR Export in a Consumer Personal Health Record. OttnoAI Research; 2026. https://github.com/Ottno-Labs/research

A BibTeX entry and a `CITATION.cff` file are at the top of the repository.

## Licences

| What | Licence |
|---|---|
| The paper, the supplement, the results and the protocol | [CC BY 4.0](../../LICENSE-CC-BY-4.0) |
| The scripts | [Apache-2.0](../../LICENSE) |
| The data, except the files below | [CC BY 4.0](../../LICENSE-CC-BY-4.0) |
| Data files derived from the MIMIC-III Clinical Database Demo, listed in [`data/README.md`](data/README.md) | [ODbL v1.0](../../ThirdPartyLicenses/ODbL-1.0.txt) |
| Literature screening records | [CC BY 4.0](../../LICENSE-CC-BY-4.0) |

The data contain content from LOINC, SNOMED CT, RxNorm, CVX, ICD-10-CM and other sources, each under its own terms. The required notices are in [`data/README.md`](data/README.md) and [`THIRD_PARTY_NOTICES.md`](../../THIRD_PARTY_NOTICES.md).

This material contains content from LOINC (http://loinc.org). LOINC is copyright © Regenstrief Institute, Inc. and the Logical Observation Identifiers Names and Codes (LOINC) Committee and is available at no cost under the license at http://loinc.org/license. LOINC® is a registered United States trademark of Regenstrief Institute, Inc.

Nothing here is medical advice.
