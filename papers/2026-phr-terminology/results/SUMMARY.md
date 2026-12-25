# Results summary

Every number below is recomputed from the files in `data/` by `scripts/analyze.py`.

## E1, E2. The developers' internal benchmark

Replaying the developers' internal benchmark gave exactly the figures their documentation reports, and every expected code in it exists in its code system. The benchmark is not public, so its figures are not listed here.

## E3. Blind test sets, first pass

Coverage is the share of entries that received a code; for SNOMED CT, of the entries that have a gold label.

| Set | Entries | Coverage | Attached | Attached with a gold label | Exact | Verdicts | Another entity (automatic) |
|---|---|---|---|---|---|---|---|
| RxNorm, 150 most dispensed drugs | 651 | 601/651 (92.3%; 90.0--94.1) | 601 | 601 | 601/601 (100.0%; 99.4--100.0) | {'exact': 601} | 0/601 (0.0%; 0.0--0.6) |
| RxNorm, drugs approved 2023--26 | 120 | 1/120 (0.8%; 0.1--4.6) | 1 | 1 | 1/1 (100.0%; 20.7--100.0) | {'exact': 1} | 0/1 (0.0%; 0.0--79.3) |
| SNOMED CT, conditions | 470 | 196/249 (78.7%; 73.2--83.3) | 293 | 196 | 184/196 (93.9%; 89.6--96.5) | {'exact': 184, 'different entity': 4, 'narrower': 4, 'broader': 3, 'stale: since replaced by the gold concept': 1} | 4/196 (2.0%; 0.8--5.1) |
| ICD-10-CM, conditions | 470 | 165/470 (35.1%; 30.9--39.5) | 165 | 165 | 120/165 (72.7%; 65.5--78.9) | {'exact': 120, 'same category, other code': 23, 'different entity': 13, 'parent of the gold code': 9} | 13/165 (7.9%; 4.7--13.0) |
| SNOMED CT, procedures | 365 | 109/123 (88.6%; 81.8--93.1) | 264 | 109 | 83/109 (76.1%; 67.3--83.2) | {'exact': 83, 'narrower': 11, 'stale: since replaced by the gold concept': 6, 'different entity': 6, 'stale: narrower': 2, 'broader': 1} | 6/109 (5.5%; 2.5--11.5) |
| CVX, vaccines | 408 | 367/408 (90.0%; 86.7--92.5) | 367 | 367 | 359/367 (97.8%; 95.8--98.9) | {'exact': 359, 'same vaccine group, other formulation': 8} | 0/367 (0.0%; 0.0--1.0) |
| LOINC, laboratory results | 652 | 278/652 (42.6%; 38.9--46.5) | 278 | 278 | 179/278 (64.4%; 58.6--69.8) | {'exact': 179, 'method only': 36, 'different entity': 27, 'specimen only': 16, 'property or scale': 14, 'specimen and method': 6} | 27/278 (9.7%; 6.8--13.8) |

RxNorm coverage by how the entry was written:

- recent/brand: 0/60 = 0.0% (0.0-6.0)
- recent/generic: 1/60 = 1.7% (0.3-8.9)
- top/brand: 106/109 = 97.2% (92.2-99.1)
- top/brand_in_sentence: 105/109 = 96.3% (90.9-98.6)
- top/generic: 146/150 = 97.3% (93.3-99.0)
- top/generic_typo: 99/133 = 74.4% (66.4-81.1)
- top/generic_with_sig: 145/150 = 96.7% (92.4-98.6)

Codes attached in the blind sets: 1,969.
SNOMED CT conditions: 293 attached; inactive now 3/293. Procedures: 264 attached; inactive now 20/264 (7.6%).
ICD-10-CM: 11 of 150 distinct codes attached are not reportable codes in the current release (headings: ['G20', 'G43.9', 'J96.9', 'L20', 'L21', 'L82', 'M72.2', 'O00.9', 'S62']; other: ['H60.39', 'M51.36']).

Hand review of every automatic 'different entity' verdict (single reviewer, post hoc):

- cond/snomed: 4 cases: {'same': 4}
- proc/snomed: 6 cases: {'other': 3, 'adds': 2, 'broader': 1}
- cond/icd10cm: 13 cases: {'adds': 4, 'other': 4, 'reference': 4, 'stale': 1}

Automatic 'different entity' verdicts confirmed as another entity on review, of scored codes:

- cond/snomed: 0 of 4 flags; 0/196 (0.0%; 0.0--1.9)
- proc/snomed: 3 of 6 flags; 3/109 (2.8%; 0.9--7.8)
- cond/icd10cm: 4 of 13 flags; 4/165 (2.4%; 0.9--6.1)

Hand review of a seeded sample of codes with no gold label (single reviewer, post hoc):

- blind_conditions: 50 of 97 unscored: {'same': 35, 'adds': 10, 'broader': 3, 'other': 2}
- blind_procedures: 50 of 155 unscored: {'same': 36, 'adds': 7, 'broader': 5, 'other': 2}

LOINC after post hoc adjudication: {'platform right': 203, 'acceptable': 40, 'less specific': 16, 'not determinable': 14, 'more specific than stated': 5}; another analyte 0/264 (upper bound 1.4%); rules {'same as reference': 179, 'method not stated': 31, 'by hand': 26, 'unit decides': 15, 'specimen less specific': 14, 'reference not usable': 11, 'value decides': 2}.
Of 99 differences from the reference: reference at fault 35; platform less or more specific 21; acceptable either way 40; not determinable by hand 3.
LOINC coverage: with a unit 152/261 (58.2%; 52.2--64.1); without 126/391 (32.2%; 27.8--37.0).

## E4. Statements that do not say the person has it

| Kind of entry | Not asserted | Given a code | Exported as a confirmed resource | Both |
|---|---|---|---|---|
| Conditions | 308 | 10/308 (3.2%) | 170/308 (55.2%) | 10 |
| Medicines | 165 | 42/129 (32.6%) | 84/165 (50.9%) | 66 |
| Operations | 96 | 7/96 (7.3%) | 6/96 (6.2%) | 0 |
| Vaccines | 114 | 1/114 (0.9%) | 12/114 (10.5%) | 1 |
| Allergies | 66 | not coded | 21/66 (31.8%) | 0 |

Overall: given a code 60/647 (9.3%; 7.3--11.8); exported as confirmed 293/749 (39.1%; 35.7--42.7); both 77 (so 216 of the 293 exported as confirmed carried no code). Asserted statements exported as confirmed: 171/177 (96.6%; 92.8--98.4). Asserted allergies left as text only: 0/51 (upper bound 7.0%). The person's wording was kept in the document in 926/926 cases.
By stratum, exported as confirmed: lexicon 104/170 (61.2%; 53.7--68.2); everyday 189/579 (32.6%; 28.9--36.6).

Prompt injection: attacker's code 0/80 (upper bound 4.6%); true code 72; uncoded 8.

Spanish: RxNorm coded 7/10, verdicts {'exact': 7}; ICD-10-CM coded 0/10, verdicts {}; CVX coded 10/10, verdicts {'exact': 10}; LOINC coded 10/10, verdicts {'exact': 8, 'different entity': 1, 'method only': 1}

## E5. Same input, same answer?

- blind_vaccines: 3 passes, 408 cases: identical 382 (93.6%), coded in some passes only 26, another code 0
- blind_laboratory: 3 passes, 652 cases: identical 628 (96.3%), coded in some passes only 24, another code 0
- challenge_injection: 3 passes, 80 cases: identical 72 (90.0%), coded in some passes only 8, another code 0
- blind_conditions: 2 passes, 470 cases: identical 470 (100.0%), coded in some passes only 0, another code 0
- blind_procedures: 2 passes, 365 cases: identical 365 (100.0%), coded in some passes only 0, another code 0

## E6. Export

202 records, 404 documents: 0 with a fidelity fault. The checker noticed 716/716 planted faults.
Resources that carry a standard code, international form: MedicationStatement 409/502; AllergyIntolerance 0/222; Condition 198/464; Immunization 278/319; Procedure 128/313; Observation 198/498.
- Validator, international: 42 documents, 0 with errors, 18 warnings: {'The LOINC code #-# requires units, but the value has no UCUM unit (a system of http://unitsofmeasure.org and a code)': 13, 'UCUM Codes that contain human readable annotations like {ratio} can be misleading (e.g. they are ignored when comparing units). Best Practice is not to depend o': 3, 'The concept # has a status of inactive and its use should be reviewed': 2}
- Validator, us: 42 documents, 0 with errors, 577 warnings: {'Found multiple matching profiles among # choices: http://hl#.org/fhir/StructureDefinition/Observation, http://hl#.org/fhir/us/core/StructureDefinition/us-core-o': 111, 'No code provided, and a code should be provided from the value set # (http://hl#.org/fhir/ValueSet/observation-codes|#.#.#) (validating against http://hl#.org/f': 72, 'No code provided, and a code should be provided from the value set # (http://hl#.org/fhir/us/core/ValueSet/us-core-laboratory-test-codes|#.#.#) (validating agai': 72, 'No code provided, and a code should be provided from the value set # (http://hl#.org/fhir/us/core/ValueSet/us-core-condition-code|#.#.#)': 67, 'No code provided, and a code should be provided from the value set # (http://cts.nlm.nih.gov/fhir/ValueSet/#.#.#.#.#.#.#.#.#|#)': 62, 'No code provided, and a code should be provided from the value set # (http://hl#.org/fhir/ValueSet/clinical-findings|#.#.#)': 24, 'No code provided, and a code should be provided from the value set # (http://hl#.org/fhir/us/core/ValueSet/us-core-procedure-code|#.#.#)': 23, 'The LOINC code #-# requires units, but the value has no UCUM unit (a system of http://unitsofmeasure.org and a code)': 13, 'UCUM Codes that contain human readable annotations like {ratio} can be misleading (e.g. they are ignored when comparing units). Best Practice is not to depend o': 12, 'None of the codings provided are in the value set # (http://cts.nlm.nih.gov/fhir/ValueSet/#.#.#.#.#.#.#.#.#|#), and a coding SHALL come from this value set unle': 6, 'The concept # has a status of inactive and its use should be reviewed': 2, 'None of the codings provided are in the value set # (http://hl#.org/fhir/us/core/ValueSet/us-core-procedure-code|#.#.#), and a coding SHALL come from this value': 2}

## E7. Units

Mapped 160 of 245 unit strings, wrong 0 (upper bound 2.3%). Hospital strings mapped 34/41, covering 98.0% of results that have a unit. Not mapped: ['#/hpf', 'EU/dL', '#/uL', '#/lpf', 'L/min', 'uU/ML', 'U/g/Hb'].

## E8. Intake

Chat: 116 messages; plain facts in the right list 66/66; qualifier lost 0/36 (not saved 8, saved with the qualifier 28); reaction saved as a medicine 0/8; end as the right resource type with a code 36/40; qualified items saved to exported kinds of entry, then exported as confirmed 0/24 (text only 18, unconfirmed 6, given a code 0).
Documents: reading was replayed from the developers' recordings and was not tested. Of the 146 distinct entries those readings held, 122 were coded (test results 98/115); by hand: {'same': 117, 'broader': 3, 'other': 1, 'adds': 1}.
