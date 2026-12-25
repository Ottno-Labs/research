# Literature search and screening records

The evidence map in the paper rests on these files. It is a rapid review: one day, English, titles and abstracts, with language models as the reviewers. It is reported after PRISMA-ScR, with the flow in the supplement (S1).

```
search/strategies.py         the search strings, as run on 25 December 2026
search/counts.json           hits and records retrieved per strategy
search/records.jsonl         the 2,016 records screened: identifiers, title, journal, year, authors
screening/*_prompt.txt       the instructions given to the model reviewers
screening/decisions_R1.jsonl first reviewer's decision on every record
screening/decisions_R2.jsonl second reviewer's decision on every record
screening/decisions_R3_adjudication.jsonl   third reviewer's decision on the 236 disagreements
screening/prisma.json        the flow counts
screening/agreement.json     agreement between the first two reviewers
screening/extraction.jsonl   data extracted from each included abstract into a fixed schema
screening/included.jsonl     the 975 included records with their extracted data
evidence_map/                the map as tables, by theme
references/build_bib.py      fetches every cited reference from its bibliographic record
references/verification.json what came back, reference by reference
```

## How it was done

Two model reviewers screened every title and abstract independently with a fixed prompt (agreement 88.3%, Cohen's kappa 0.77), and a third settled the 236 disagreements. The first reviewer was Claude Haiku 5.5; the second and third were Claude Sonnet 5.6, which also extracted the data. Extracted fields are a model's reading of an abstract. A hand check of 30 records found no error in the two flags the paper uses most.

Research agents then read the included records by theme, with targeted searches for foundational sources. Their working notes are not published. Every reference the paper cites was fetched again from its bibliographic record by `references/build_bib.py`, and the reference list was generated from what came back.

## What is not here

Abstracts are not redistributed. Each record carries its PubMed identifier, DOI or arXiv number, from which the abstract can be retrieved.

## Licence

The screening decisions, extracted data and evidence map are licensed under CC BY 4.0. Titles, journal names and author lists are bibliographic facts from PubMed (U.S. National Library of Medicine), Europe PMC and arXiv.
