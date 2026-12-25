"""Search strategies for the systematic rapid review. One place, so the counts in the paper can be reproduced.

Date limits: 2015-01-01 to 2026-12-25 for the standards-era questions; 2022 onward for large language models.
PubMed syntax is used as written. Europe PMC is restricted to preprints (SRC:PPR) because its MEDLINE content
duplicates PubMed. arXiv is searched for computer-science work that MEDLINE does not index.
"""

SEARCH_DATE = "2026-12-25"

TERMINOLOGY = ('("SNOMED CT"[tiab] OR SNOMED[tiab] OR "Systematized Nomenclature of Medicine"[mh] OR LOINC[tiab] OR '
               '"Logical Observation Identifiers Names and Codes"[mh] OR RxNorm[tiab] OR "RxNorm"[mh] OR "ICD-10-CM"[tiab] OR '
               'CVX[tiab] OR UCUM[tiab] OR "Unified Medical Language System"[mh] OR UMLS[tiab])')

PUBMED = {
    # Q1. How accurately is free text mapped to standard terminologies by automated methods?
    "Q1_mapping_accuracy": (
        f'{TERMINOLOGY} AND (mapping[tiab] OR mapped[tiab] OR "natural language processing"[tiab] OR "entity linking"[tiab] OR "concept normalization"[tiab] OR '
        '"concept normalisation"[tiab] OR "entity normalization"[tiab] OR "automated coding"[tiab] OR "automatic coding"[tiab] OR '
        '"code assignment"[tiab] OR "terminology binding"[tiab] OR "terminology mapping"[tiab] OR "ontology mapping"[tiab]) AND '
        '(accuracy[tiab] OR precision[tiab] OR recall[tiab] OR "F1"[tiab] OR "F-measure"[tiab] OR "F-score"[tiab] OR '
        'validation[tiab] OR evaluat*[tiab]) AND ("2015/01/01"[dp] : "2026/12/25"[dp]) AND english[la]'),
    # Q2. Large language models for clinical coding and terminology tasks.
    "Q2_llm_coding": (
        '("large language model"[tiab] OR "large language models"[tiab] OR LLM[tiab] OR LLMs[tiab] OR GPT[tiab] OR ChatGPT[tiab] OR '
        '"generative artificial intelligence"[tiab] OR "generative AI"[tiab]) AND (SNOMED[tiab] OR LOINC[tiab] OR RxNorm[tiab] OR '
        '"ICD-10"[tiab] OR "clinical coding"[tiab] OR "medical coding"[tiab] OR "concept normalization"[tiab] OR '
        '"entity linking"[tiab] OR "terminology"[ti] OR "ontology"[ti] OR FHIR[tiab]) AND '
        '("2022/01/01"[dp] : "2026/12/25"[dp]) AND english[la]'),
    # Q3. Personal health records and patient-generated data: quality, safety, standards, interoperability.
    "Q3_phr_quality": (
        '("personal health record"[tiab] OR "personal health records"[tiab] OR "Health Records, Personal"[mh] OR '
        '"patient-generated health data"[tiab] OR "Patient Generated Health Data"[mh] OR "personal health informatics"[tiab] OR '
        '"patient-held record"[tiab] OR "patient-held records"[tiab] OR "patient-controlled health record"[tiab]) AND '
        '(interoperab*[tiab] OR FHIR[tiab] OR "data quality"[tiab] OR terminolog*[tiab] OR SNOMED[tiab] OR LOINC[tiab] OR '
        'RxNorm[tiab] OR "patient safety"[tiab] OR accuracy[tiab]) AND ("2015/01/01"[dp] : "2026/12/25"[dp]) AND english[la]'),
    # Q4. FHIR patient summaries: conformance, validation and semantic quality.
    "Q4_fhir_summary": (
        '("International Patient Summary"[tiab] OR "patient summary"[ti] OR "patient summaries"[ti] OR '
        '((FHIR[tiab] OR "Fast Healthcare Interoperability Resources"[tiab]) AND (conformance[tiab] OR validat*[tiab] OR '
        '"data quality"[tiab] OR "semantic interoperability"[tiab] OR "terminology binding"[tiab] OR "terminology services"[tiab]))) '
        'AND ("2015/01/01"[dp] : "2026/12/25"[dp]) AND english[la]'),
    # Q5. Assertion status (negation, uncertainty, experiencer) and patient-entered list accuracy.
    "Q5_assertion_and_patient_lists": (
        '(((negation[tiab] OR "assertion status"[tiab] OR "assertion classification"[tiab] OR "assertion detection"[tiab] OR '
        'NegEx[tiab]) AND (clinical[tiab] OR "health record"[tiab] OR "health records"[tiab]) AND '
        '(evaluat*[tiab] OR accuracy[tiab] OR performance[tiab])) OR '
        '(("patient-reported"[tiab] OR "patient-entered"[tiab] OR "patient-generated"[tiab] OR "self-reported"[ti]) AND '
        '("medication list"[tiab] OR "medication lists"[tiab] OR "allergy list"[tiab] OR "problem list"[tiab] OR '
        '"immunization history"[tiab]) AND (accuracy[tiab] OR agreement[tiab] OR concordance[tiab] OR validity[tiab]))) '
        'AND ("2015/01/01"[dp] : "2026/12/25"[dp]) AND english[la]'),
}

EUROPE_PMC = {
    "E1_preprints_llm_coding": (
        'SRC:PPR AND (TITLE_ABS:"large language model" OR TITLE_ABS:"large language models" OR TITLE_ABS:LLM OR TITLE_ABS:GPT) AND '
        '(TITLE_ABS:SNOMED OR TITLE_ABS:LOINC OR TITLE_ABS:RxNorm OR TITLE_ABS:"ICD-10" OR TITLE_ABS:"medical coding" OR '
        'TITLE_ABS:"clinical coding" OR TITLE_ABS:"entity linking" OR TITLE_ABS:"concept normalization" OR TITLE_ABS:FHIR) AND '
        'FIRST_PDATE:[2022-01-01 TO 2026-12-25]'),
    "E2_preprints_phr_fhir": (
        'SRC:PPR AND (TITLE_ABS:"personal health record" OR TITLE_ABS:"patient-generated health data" OR '
        'TITLE_ABS:"International Patient Summary" OR (TITLE_ABS:FHIR AND (TITLE_ABS:"data quality" OR TITLE_ABS:validation OR '
        'TITLE_ABS:terminology))) AND FIRST_PDATE:[2015-01-01 TO 2026-12-25]'),
}

ARXIV = {
    "A1_llm_medical_coding": (
        '(abs:"large language model" OR abs:"large language models" OR abs:LLM OR abs:GPT) AND '
        '(abs:SNOMED OR abs:LOINC OR abs:RxNorm OR abs:"ICD-10" OR abs:"medical coding" OR abs:"clinical coding" OR '
        'abs:"medical concept normalization" OR abs:"biomedical entity linking" OR abs:FHIR)'),
    "A2_entity_linking_terminology": (
        '(abs:"entity linking" OR abs:"concept normalization" OR abs:"entity normalization") AND '
        '(abs:SNOMED OR abs:LOINC OR abs:RxNorm OR abs:UMLS) AND (abs:clinical OR abs:biomedical OR abs:consumer OR abs:patient)'),
}
