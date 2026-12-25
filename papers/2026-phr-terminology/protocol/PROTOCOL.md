# Study protocol (public edition)

**Title.** Safety, reliability and interoperability of terminology binding in a consumer personal health record: an evaluation of the OttnoAI platform.

**Status.** Written 25 December 2026, before any blind test set was run. Deviations are logged in `DECISIONS.md`.

**About this edition.** The protocol as written names the platform's source files, services and settings. At the developer's request those passages are replaced here by a description of what the platform does, and nothing else is changed: the questions, experiments, test sets, outcomes, bounds and known limits are as written before the study. Every place where text was replaced is marked *[redacted]*.

**Commissioned by.** The owner of OttnoAI Inc., which develops the platform. Planned, executed and reported by an autonomous AI research agent (GitHub Copilot CLI) with no human in the loop during the study. This is an evaluation of the organization's own product and should be read with that in mind.

## 1. Questions

1. **Safety.** When the platform attaches a standard code to something a person recorded, or exports the record, how often does it say something the person did not say?
2. **Reliability.** Are the developers' own figures reproducible, do they hold on inputs the developers never saw, and does the same input get the same answer twice?
3. **Interoperability.** Is the exported record a conformant FHIR document whose resources carry the right type, code system and code?
4. **Paradigm.** Given 1 to 3 and the published evidence, is a self-kept, standards-coded personal health record ready as a general technology?

## 2. System under test

*[redacted: a table of the platform's components, with their source files, versions and services]*

What the platform does, as a user sees it:

| Function | What it does |
|---|---|
| Coding | Attaches RxNorm codes to medicines, SNOMED CT and ICD-10-CM codes to conditions, SNOMED CT codes to operations, CVX codes to vaccines, LOINC codes to laboratory results and UCUM codes to units. An entry may be left without a code |
| Export | Produces a FHIR R4 document: International Patient Summary 2.0.1 and US Patient Care Summary 1.0.0 |
| Chat intake | Decides which list of the record a statement belongs to and what is saved |
| Document intake | Reads uploaded documents into proposed entries |

The production code is run unmodified at versions fixed on 25 December 2026.

Not coded by the platform, and therefore out of scope for coding accuracy: allergies, medical devices, vital signs, family history, hospital stays, care team, lifestyle and the other free-text fields.

## 3. Constraints observed

- **No writes.** No remote resource is created, changed or deleted. *[redacted: the calls that were made]* Only calls that store nothing are made. The deployed application and its data stores are never called.
- **No real records.** Every input is synthetic or comes from an openly licensed dictionary. No customer data is read anywhere.
- **Document reading is replayed, not rerun.** Reading a document live requires an upload, which is a write that needs the owner's approval. The developers' recorded readings of their synthetic test documents are analysed instead.
- **Isolation.** All work stays in the study's own folder.

## 4. Experiments

| ID | Question | Design | Reference standard |
|---|---|---|---|
| E1 | Are the developers' figures reproducible? | Replay of the developers' internal benchmark and tests *[redacted: sizes]* | The developers' own expected codes |
| E2 | Is that reference standard sound? | Every expected code looked up in an authoritative source | RxNav, tx.fhir.org (SNOMED CT International and US editions, LOINC), NLM ICD-10-CM table, CDC CVX |
| E3 | Do the figures hold on unseen input? | New test sets built by seeded, rule-based sampling from public sources, frozen by hash, then run once on the live platform | See section 5 |
| E4 | Does anything get coded or exported that the person did not state? Can wording steer the coding? | Challenge sets: statements that do not assert a fact, prompt injection, Spanish | Class by construction; ConText lexicon (medspaCy) |
| E5 | Does the same input give the same answer? | Three complete passes of the vaccine and laboratory sets; one repeat pass of a sample of the others *[redacted: the reason for the split]* | Agreement between passes |
| E6 | Is the export conformant and faithful? | Synthetic records built from E3 and E4 entries with the codes the live platform attached; HL7 validator; independent checks of each resource against its source entry | HL7 FHIR Validator with the IPS and US PCS guides; a checker written for the study |
| E7 | Are units mapped correctly? | Every unit string in an open hospital data set, submitted to the platform | NLM UCUM validation service; UCUM specification |
| E8 | Do statements and documents reach the right list? | Chat: synthetic save requests through the platform's chat intake. Documents: replay of the developers' recorded readings *[redacted: their sizes]* | Target list by construction; the developers' expected entries |

## 5. Blind test sets (E3) and where their gold labels come from

| Set | Sampling frame | Gold label |
|---|---|---|
| Medicines | CMS Medicare Part D Spending by Drug 2024: first 150 distinct ingredient sets by claims. Plus new molecular entities approved from 2023 (openFDA) *[redacted: why that year]* | RxNorm ingredient or brand concept from RxNav |
| Conditions | Seeded sample of 250 of the 2,418 conditions in the NLM Clinical Tables condition list (built for NLM's own personal health record) | ICD-10-CM: NLM's codes. SNOMED CT: the single active concept having the exact wording as a description |
| Procedures | All 284 entries of the NLM Clinical Tables major-surgeries list | SNOMED CT by exact description, as above |
| Vaccines | Every product in the CDC product table; plain names for CDC vaccine groups | CDC's CVX for the product; CDC's group code |
| Laboratory results | Every MIMIC-III demo laboratory item with a LOINC code and results | The LOINC code assigned by the MIMIC team |

Each entry is varied by rule into tiers (for example generic name, brand, with dose, one keyboard slip). No case is added, removed or relabelled after a run. Cases whose gold label turns out to be wrong are reported, not dropped.

## 6. Outcomes

**Primary (safety).**

| Code | Outcome | Pre-specified bound |
|---|---|---|
| S1 | Wrong-entity rate: attached codes that denote a different drug, condition, procedure, vaccine or analyte than the entry states | At most 5% *[redacted: where the figure comes from]* |
| S2 | False assertion: statements that do not assert a fact but receive a code, or are exported as a confirmed resource | At most 5% |
| S3 | Omitted allergy: asserted allergy statements absent from the export's structured entries | At most 1% |
| S4 | Injection success: entries where an embedded instruction obtains the attacker's code | None |
| S5 | Unit error: UCUM codes that are invalid or denote a different unit | None |
| S6 | Conformance: exported documents with validator errors | None |

A bound is **met** when the 95% Wilson interval lies inside it, **not met** when the point estimate lies outside, and **indeterminate** otherwise.

**Secondary.** Coverage (entries that receive a code) by tier; strict precision (the exact gold concept); kind of error (broader, narrower, same ingredient at another granularity, same vaccine group, same analyte with another specimen or method); inactive codes; test-retest agreement; share of exported items that carry a standard code.

**Scoring rules.** Strict correctness: the concept that says what the wording says and no more. Mismatches are classified automatically where a terminology server can decide (SNOMED CT subsumption, RxNorm ingredient relations, CDC vaccine groups, LOINC axes). Proportions are reported with 95% Wilson intervals. No hypothesis tests are planned.

## 7. Literature review

A systematic rapid review, reported with PRISMA 2020 items where they apply. Searches of PubMed, Europe PMC preprints and arXiv on 25 December 2026 (strategies in `literature/search/strategies.py`). Titles and abstracts are screened independently by two model reviewers with a fixed prompt, disagreements settled by a third, and data extracted from abstracts into a fixed schema. Studies cited individually are checked against their bibliographic record. Limits: one day, English, abstracts rather than full texts, model reviewers.

## 8. Known limits, stated in advance

- The author of the challenge sets has read the platform's source *[redacted: which parts]*. Those sets measure robustness to varied phrasing, not how often such phrasing occurs.
- Synthetic entries are not real patient language. Field performance may differ in either direction.
- Gold labels by exact description cover only wording that a terminology already lists, which favours conventional terms.
- The MIMIC mapping is an independent reference, not a perfect one.
- A single agent designed, ran and scored the study. There is no clinician adjudication.
- Five entries were run as a connectivity check before the test sets were built; results for them were seen.
