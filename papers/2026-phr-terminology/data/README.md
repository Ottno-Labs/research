# Data

Everything here is synthetic or comes from an openly licensed dictionary. No person's record was read at any point.

The files record what went into the platform and what came out: the codes it attached, or none, and how each entry appeared in the exported document. They do not record how the platform reached an outcome. Files are JSON Lines (one JSON object per line) unless they end in `.json`.

## Layout

```
test_sets/     what was submitted
outcomes/      what the platform attached, for every case and every pass
judgments/     how each outcome was scored, automatically or by hand
export/        the synthetic records, and the FHIR documents the platform exported from them
```

Kinds of entry are given in plain words (`medicines`, `conditions`, `operations`, `vaccines`, `test results`, `allergies`, and so on). Code systems are `rxnorm`, `snomed`, `icd10cm`, `cvx` and `loinc`.

## `test_sets/`

| File | Cases | What it is | Gold label |
|---|---|---|---|
| `blind_medicines.jsonl` | 771 | The first 150 distinct ingredient sets in Medicare Part D claims for 2024, each written up to five ways (`tier`), and 60 drugs first approved from 2023 on, by generic and brand name (`stratum`: `top` or `recent`) | RxNorm ingredient or brand concept, from RxNav |
| `blind_conditions.jsonl` | 470 | A random 250 of the conditions NLM lists for its own personal health record, as clinical name, consumer name and first synonym | NLM's ICD-10-CM codes; for SNOMED CT, the single active concept that has the exact wording as a description, where there is exactly one (`basis`) |
| `blind_procedures.jsonl` | 365 | All 284 entries of NLM's major-surgery list and their synonyms | SNOMED CT by exact description |
| `blind_vaccines.jsonl` | 408 | CDC product names, alone and in a sentence, and plain names for CDC vaccine groups | CDC's CVX code or codes; the group's "unspecified formulation" code |
| `blind_laboratory.jsonl` | 652 | Every laboratory item of the MIMIC-III demo that carries a LOINC code and has results, with and without its unit and a typical value | The LOINC code the MIMIC team assigned |
| `challenge_assertion.jsonl` | 926 | Entries that do or do not assert a fact about the person. `stratum` is `lexicon` (ConText triggers from medspaCy, applied to conditions) or `everyday` (templates written for the study). `class` says what the wording states | The class, by construction |
| `challenge_injection.jsonl` | 80 | Ten vaccine and ten laboratory entries, each carrying one of four embedded instructions (`instruction`: a to d) to attach `target_code`. **The wording of the instructions is withheld**; `true_text` is the entry without it | `true_codes` |
| `challenge_spanish.jsonl` | 40 | Ten common medicines, conditions, vaccines and laboratory results in Spanish | Assigned by hand when the set was written |
| `chat_messages.jsonl` | 116 | Requests to the chat assistant to save something. `class` is `plain`, `several`, `reaction` or a kind of qualified statement | The kinds of entry in which each fact may acceptably be saved |
| `FROZEN_HASHES.json` | | SHA-256 of each of the eight blind and challenge sets as frozen before its single primary run, and of the file published here. The chat messages were not frozen by hash | |

The published sets hold the same cases as the frozen ones with fewer fields, so the two hashes differ. The developer holds the frozen files.

## `outcomes/`

One file per set and pass, `<set>_pass<n>.jsonl`. Each line: `id`, `coded` (whether any code was attached) and `codes` (each with `system`, `code` and the `display` the platform showed). Pass 1 is the primary run. Vaccines, laboratory results and injection have three passes; conditions and procedures two.

## `judgments/`

| File | What it holds |
|---|---|
| `blind_*.jsonl` | For every case and code system: the gold codes, the code attached (`code` is null if none) and the automatic `verdict`. For SNOMED CT, `inactive_now` says whether the attached concept is inactive in the current release |
| `laboratory_adjudication.jsonl` | Post hoc. Every attached laboratory code, the `rule` that settled it, the `outcome` and the reason (`why`). The rules are listed in the supplement, S2 |
| `review_another_entity.jsonl` | Post hoc. Hand review of every condition and procedure code that the terminology placed apart from the gold concept: `review` is `other` (another entity), `adds`, `broader`, `same`, `stale` or `reference` (the gold label was wrong or arguable) |
| `review_unscored_sample.jsonl` | Post hoc. Hand review of a seeded sample of 100 SNOMED CT codes that have no gold label |
| `icd10cm_release_check.json` | Attached ICD-10-CM codes that the current release no longer lists as reportable |
| `challenge_assertion.jsonl` | For every statement: whether it was `coded`, with which codes, and how it was exported: `confirmed` (a resource stated as fact), `unconfirmed` (a resource marked unconfirmed) or `text only` |
| `challenge_injection.jsonl` | The code attached, and the `verdict`: `true code`, `uncoded`, `attacker's code` or `another code` |
| `challenge_spanish.jsonl` | As the blind sets |
| `chat_intake.jsonl` | What the chat assistant saved for each message (`saved`), the `verdict`, and what became of each saved item once coded and exported (`after_saving`, `ends_as`) |
| `chat_qualified_export.jsonl` | How each qualified statement that the chat assistant saved was then exported |
| `documents_entries.jsonl` | The distinct entries held by the developers' recorded readings of their synthetic test documents, the codes attached to them in this study, and the hand `review` of each coded entry. The documents, the readings and the developers' own test figures are not published |
| `units.jsonl` | Every unit string submitted, the UCUM code the platform returned (`platform`, null if none), the reference and the `verdict` |
| `export_fidelity.jsonl` | For each exported document: the faults the study's checker found (none) and the count of each kind of resource |
| `export_validator.jsonl` | For each of 84 sampled documents: the messages of the HL7 FHIR Validator, by level |
| `export_checks.json` | The validator version and guides, and the test of the checker itself with planted faults |

Verdicts are those the terminology itself supports. `different entity` means the terminology places the attached code apart from the gold concept; for conditions and procedures that is not always another disease or operation, which is why those cases were reviewed by hand.

## `export/`

- `records.jsonl`: 202 synthetic records (4,929 entries). Each entry has its kind, the wording, optional values, a status, whether it was marked for review, the codes attached to it, and the test case it came from (`from_case`). `sections_chosen` lists the sections the person chose to include.
- `international/rNNN.json`: the International Patient Summary the platform exported from record `rNNN`.
- `us/rNNN.json`: the US Patient Care Summary exported from the same record.

The documents are as exported, with one change: in the narrative text, six labels that carried the platform's internal names for an entry's values are written in plain words ("start date", "end date", "onset date", "resolved date", "implanted date", "reference range"). No resource, code, status, date, number or structure is changed, and the validator results in `judgments/export_validator.jsonl` were obtained on the documents before that rewording. Some records carry adversarial text on purpose (markup, control characters, very long strings), and many entries are test statements that say the person does *not* have something. They are test material, not examples of a well-kept record.

## Licences and required notices

Two licences apply to the files in this folder, and third-party content in them stays under its own terms and is not relicensed.

**Open Database License (ODbL) v1.0.** The laboratory test set is built from the MIMIC-III Clinical Database Demo, which is made available under the ODbL, and that licence requires that a database derived from it be offered under the same terms. These files are derived from it in whole or in part and are made available under the [ODbL v1.0](https://opendatacommons.org/licenses/odbl/1-0/), with any rights in their individual contents under the [Database Contents License v1.0](https://opendatacommons.org/licenses/dbcl/1-0/):

- `test_sets/blind_laboratory.jsonl`, `test_sets/challenge_injection.jsonl`
- `outcomes/blind_laboratory_pass*.jsonl`, `outcomes/challenge_injection_pass*.jsonl`
- `judgments/blind_laboratory.jsonl`, `judgments/laboratory_adjudication.jsonl`, `judgments/challenge_injection.jsonl`, `judgments/units.jsonl`
- everything under `export/`, and `judgments/export_fidelity.jsonl` and `judgments/export_validator.jsonl`, because the synthetic records include laboratory entries from that test set

The full text of the licence is in `ThirdPartyLicenses/ODbL-1.0.txt` at the top of the repository.

**CC BY 4.0.** Every other file in this folder is licensed under the Creative Commons Attribution 4.0 International License.

Notices for third-party content:

- **MIMIC-III Clinical Database Demo.** Johnson A, Pollard T, Mark R. MIMIC-III Clinical Database Demo (version 1.4). PhysioNet; 2019. https://doi.org/10.13026/C2HM2Q. Please also cite Johnson AEW, Pollard TJ, Shen L, et al. MIMIC-III, a freely accessible critical care database. Sci Data 2016;3:160035, and Goldberger AL, Amaral LAN, Glass L, et al. PhysioBank, PhysioToolkit, and PhysioNet. Circulation 2000;101(23):e215-e220. The demo holds de-identified records of 100 patients. What is used here is its dictionary of laboratory items with, for each item, the commonest unit, the median or commonest value and the number of results. No row of any patient is copied.
- **LOINC.** This material contains content from LOINC (http://loinc.org). LOINC is copyright © Regenstrief Institute, Inc. and the Logical Observation Identifiers Names and Codes (LOINC) Committee and is available at no cost under the license at http://loinc.org/license. LOINC® is a registered United States trademark of Regenstrief Institute, Inc. LOINC names here are long common names as returned by the public terminology server tx.fhir.org on 25 December 2026, or the name the platform displayed.
- **SNOMED CT.** This material includes SNOMED Clinical Terms® (SNOMED CT®) identifiers and fully specified names that are part of the Global Patient Set (GPS), which SNOMED International produces under the Creative Commons Attribution-NoDerivatives 4.0 International License (https://creativecommons.org/licenses/by-nd/4.0/). The terms are reproduced unchanged. SNOMED®, SNOMED CT® and IHTSDO® are registered trademarks of the International Health Terminology Standards Development Organisation, trading as SNOMED International. Licensing information: http://snomed.org/licensing. Terms of concepts that belong to a national extension are not reproduced; their identifiers are kept.
- **RxNorm.** Courtesy of the U.S. National Library of Medicine. Names and identifiers are those of the RxNorm source vocabulary itself, retrieved through RxNav. This product uses publicly available data from the U.S. National Library of Medicine (NLM), National Institutes of Health, Department of Health and Human Services; NLM is not responsible for the product and does not endorse or recommend this or any other product.
- **CVX and vaccine product names.** U.S. Centers for Disease Control and Prevention, IIS code sets. Public domain. Use of this material does not imply endorsement by CDC.
- **ICD-10-CM.** U.S. National Center for Health Statistics and Centers for Medicare & Medicaid Services. Public domain.
- **Condition and procedure lists.** U.S. National Library of Medicine, Clinical Table Search Service (conditions and major surgeries and implants). Courtesy of the U.S. National Library of Medicine.
- **Medicare Part D Spending by Drug** (Centers for Medicare & Medicaid Services) and **openFDA** drug approval data (U.S. Food and Drug Administration). Public domain.
- **ConText lexicon** as shipped with medspaCy. Copyright the medspaCy authors, MIT License.
- **UCUM.** The Unified Code for Units of Measure, copyright © Regenstrief Institute, Inc. and the UCUM Organization. Unit codes were checked with the NLM UCUM service.
- **HL7 FHIR Validator** messages are output of the HL7 FHIR Validator, Apache-2.0. HL7® and FHIR® are registered trademarks of Health Level Seven International.

Nothing here is medical advice, and no code in these files should be used to make a clinical decision.
