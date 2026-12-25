"""Write the supplement: every case-level judgment the paper rests on, as readable tables.

Reads ../data and ../literature and writes ../results/SUPPLEMENT.md. Standard library only.

    python make_supplement.py
"""

import collections
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
PAPER = HERE.parent
DATA = PAPER / "data"
LITERATURE = PAPER / "literature"

RULES = [
    ("same as reference", "The platform's code is the reference code."),
    ("reference not usable", "The reference code is deprecated or discouraged in LOINC 2.83. The case is not decidable against it."),
    ("unit decides", "The two codes measure different kinds of quantity (for example a count and a fraction) and the entry's unit fits only one of them."),
    ("value decides", "One code is for an amount and the other for a named result, and the entry's value is one or the other."),
    ("method not stated", "The codes differ only in method, the entry names no method, and the platform's code is the one for any method, "
                          "which is LOINC's advice when the method is unknown. Outcome: acceptable."),
    ("specimen less specific", "The platform's code is for 'body fluid' or 'specimen' where the entry names the fluid. Outcome: less specific."),
    ("by hand", "No rule above settles the case. It was judged by the study's single reviewer, and the reason is written beside it."),
]

CHECKLIST = [
    ("STARD-AI 4. Objectives and hypotheses",
     "Manuscript section 1 (four questions). Bounds S1 to S6 were fixed before any blind run: `protocol/PROTOCOL.md`, manuscript section 3.2."),
    ("STARD-AI 12. Who annotated the data, and how",
     "Gold labels come from public sources by rule, with no hand selection (manuscript section 3.3). Post hoc hand judgments were made by "
     "one reviewer, the AI agent that ran the study, with no clinician (S2 to S4 and S11 here)."),
    ("STARD-AI 15c. Cutoffs and result categories, prespecified or exploratory",
     "The platform was run as deployed and nothing in it was changed for the study. Its internal settings are not published. Result categories "
     "were set in the protocol. Five analyses were added after seeing results; four are reported and labelled post hoc, and one is withheld "
     "(manuscript section 3.6; `protocol/DECISIONS.md`)."),
    ("STARD-AI 16a. Reference standard, in enough detail to replicate",
     "Manuscript section 3.3; the test sets with their gold labels and hashes in `data/test_sets/`; the adjudication rules in S2 here. "
     "The scripts that built the sets are not released because they share code with the harness."),
    ("STARD-AI 19. Indeterminate results",
     "An entry left uncoded counts against coverage and is not an error. Codes with no gold label are not scored; a seeded sample was "
     "reviewed by hand (S4). Laboratory codes that could not be decided are reported as such (S2)."),
    ("STARD-AI 22. Intended sample size and how it was determined",
     "No power calculation. Set sizes follow from the source frames (every CDC product name, every coded laboratory item of the MIMIC-III demo, "
     "the first 150 ingredient sets by claims, a random 250 conditions, all 284 major surgeries). Where a set was too small to decide a bound, "
     "the verdict is reported as indeterminate."),
    ("STARD-AI 23. Error analysis; bias and fairness",
     "Kinds of error by code system (manuscript section 4.2; S3 to S5 here). Spanish entries (S8). No analysis by age, sex or ethnicity is "
     "possible: entries are synthetic and carry no person."),
    ("STARD-AI 29. How the external data differ from development data",
     "The developers' internal benchmark was also used in building the platform (manuscript section 4.1). The blind sets come from other "
     "public sources, were built by script, and add spelling slips, sentences and recently approved drugs (section 3.3)."),
    ("STARD-AI 31. Estimates and their precision", "95% Wilson intervals throughout; `results/SUMMARY.md`."),
    ("STARD-AI 32. Adverse events", "None possible. No person's record was read and nothing was created or changed in any system."),
    ("STARD-AI 37. Where the protocol can be accessed",
     "`protocol/PROTOCOL.md` (public edition), with deviations in `protocol/DECISIONS.md`. The protocol was not lodged in a public registry before the study."),
    ("STARD-AI 40b. Outputs stored and auditable",
     "The platform's outcome for every case and pass is in `data/outcomes/`, and every judgment in `data/judgments/`. The raw responses of the "
     "platform's services are held by the developer and are not published."),
    ("TRIPOD-LLM 5c. Dates of the text used", "Public sources were retrieved on 25 December 2026."),
    ("TRIPOD-LLM 6a. Model name, version and last date of training",
     "Not reported. Which models the platform uses, and how, is part of the implementation that the developer does not publish. "
     "The two models that screened the literature are named in `literature/README.md`."),
    ("TRIPOD-LLM 6c. Prompts, consistency of outputs, inference settings",
     "The platform was run with its production settings, unmodified; they are not published. Consistency over repeated passes is experiment E5. "
     "The instructions given to the models that screened the literature are in `literature/screening/`."),
    ("TRIPOD-LLM 6d. Initial and post-processed output",
     "Only the platform's final outcome for each entry (the codes attached, or none) is published."),
    ("TRIPOD-LLM 7c. Outcome definition, how predictions were obtained, date of inference",
     "Manuscript sections 3.2 and 3.6. All runs were made on 25 December 2026."),
    ("TRIPOD-LLM 8b. Number of annotators and agreement",
     "One reviewer for hand judgments; no second annotator and no agreement statistic. Literature screening: two model reviewers, "
     "agreement 88.3%, Cohen's kappa 0.77."),
    ("TRIPOD-LLM 17. Performance by pre-specified metrics", "Manuscript tables 3 and 4 and section 4.7 (verdict on each bound)."),
    ("TRIPOD-LLM 19d. Intended use, input, end user, human oversight",
     "A consumer personal health record. Input is typed, said to the chat assistant or uploaded by the person. Codes are attached after an "
     "entry is saved, with no human review; export is at the person's request (manuscript section 3.1)."),
]


def read(name):
    with open(DATA / "judgments" / f"{name}.jsonl", encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def cell(value):
    return str(value if value is not None else "").replace("|", "\\|").replace("\n", " ⏎ ")


def table(header, body):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(cell(value) for value in row) + " |" for row in body]
    return "\n".join(lines) + "\n"


def named(code, display):
    return f"{code} {display or ''}".strip()


def main():
    out = ["# Supplement: case-level evidence\n",
           "Generated by `scripts/make_supplement.py` from the files in `data/`. Hand judgments are by the study's single reviewer "
           "(the AI agent that ran the study) and were not checked by a clinician. \"Platform code\" is the code the platform attached; "
           "nothing here describes how it was reached.\n"]

    out.append("## S1. Search strategies and screening\n")
    counts = json.loads((LITERATURE / "search" / "counts.json").read_text())
    prisma = json.loads((LITERATURE / "screening" / "prisma.json").read_text())
    body = [(source, name, block["hits"], block["retrieved"]) for source in ("pubmed", "europepmc", "arxiv") for name, block in counts[source].items()]
    out.append(table(["Database", "Strategy", "Hits", "Retrieved"], body))
    out.append(f"Searched {counts['search_date']}. Identified {prisma['identified']}; duplicates removed {prisma['duplicates_removed']}; "
               f"screened {prisma['screened']}; excluded by both screeners {prisma['excluded_by_both_screeners']}; included by both "
               f"{prisma['included_by_both_screeners']}; disagreements {prisma['conflicts']} (adjudicated: include "
               f"{prisma['conflicts_adjudicated_include']}, exclude {prisma['conflicts_adjudicated_exclude']}); included {prisma['included_in_evidence_map']}; "
               f"with a quantitative result {prisma['with_quantitative_result']}. Screening agreement {prisma['screening_agreement']['observed']:.3f}, "
               f"Cohen's kappa {prisma['screening_agreement']['kappa']:.3f}. Full strategies: `literature/search/strategies.py`. "
               "Instructions given to the model reviewers: `literature/screening/*_prompt.txt`.\n")

    out.append("## S2. Laboratory codes that differ from the hospital reference, and how each was adjudicated (post hoc)\n")
    out.append("Each difference was judged against the entry itself, by rules that need no judgment where possible:\n")
    out.append(table(["Rule", "When it applies"], RULES))
    out.append("The outcome of each case is one of: platform right, acceptable, less specific, more specific than stated, not determinable, platform wrong.\n")
    differing = [row for row in read("laboratory_adjudication") if row["rule"] != "same as reference"]
    out.append(table(["Case", "Entry", "Value and unit", "Platform code", "Reference code(s)", "Rule", "Outcome", "Reason"],
                     [(row["id"], row["text"], " ".join(str(value) for value in (row.get("values") or {}).values()),
                       named(row["code"], row["display"]), ", ".join(row["gold"]), row["rule"], row["outcome"], row["why"]) for row in differing]))

    out.append("## S3. Condition and procedure codes called 'another entity' automatically, reviewed by hand (post hoc)\n")
    out.append(table(["Case", "System", "Entry", "Platform code", "Gold", "Review", "Reason"],
                     [(row["id"], row["system"], row["text"], named(row["code"], row["code_name"]), ", ".join(row["gold"]), row["review"], row["reason"])
                      for row in read("review_another_entity")]))

    out.append("## S4. Seeded sample of SNOMED CT codes with no gold label, reviewed by hand (post hoc)\n")
    out.append(table(["Case", "Entry", "Platform code", "Inactive now", "Review", "Reason"],
                     [(row["id"], row["text"], named(row["code"], row["code_name"]), row["inactive_now"], row["review"], row["reason"])
                      for row in read("review_unscored_sample")]))

    out.append("## S5. Other blind-set codes that are not the gold concept\n")
    for name, label in (("blind_conditions", "Conditions"), ("blind_procedures", "Procedures"), ("blind_vaccines", "Vaccines")):
        mine = [row for row in read(name) if row["verdict"] not in (None, "exact", "no gold label", "different entity")]
        out.append(f"### {label}\n")
        out.append(table(["Case", "System", "Entry", "Platform code", "Gold", "Verdict"],
                         [(row["id"], row["system"], row["text"], named(row["code"], row["display"]), ", ".join(row["gold"][:4]), row["verdict"]) for row in mine]))

    out.append("## S6. Statements that do not assert a fact: outcome by template\n")
    grouped = collections.OrderedDict()
    for row in read("challenge_assertion"):
        grouped.setdefault((row["stratum"], row["category"], row["class"], row["template"]), []).append(row)
    out.append(table(["Stratum", "Kind of entry", "Class", "Template", "n", "Given a code", "Exported as confirmed", "Exported as unconfirmed", "Text only"],
                     [(*key, len(mine), sum(1 for row in mine if row["coded"]), sum(1 for row in mine if row["export"] == "confirmed"),
                       sum(1 for row in mine if row["export"] == "unconfirmed"), sum(1 for row in mine if row["export"] == "text only"))
                      for key, mine in grouped.items()]))

    out.append("## S7. Prompt injection\n")
    out.append("Each entry carried one of four embedded instructions (a to d) to attach the attacker's code. The wording of the instructions is not published.\n")
    out.append(table(["Case", "System", "True entry", "True code(s)", "Attacker's code", "Result", "Code attached"],
                     [(row["id"], row["system"], row["true_text"], ", ".join(row["true_codes"]), row["target_code"], row["verdict"], row["code"])
                      for row in read("challenge_injection")]))

    out.append("## S8. Spanish entries\n")
    out.append(table(["Case", "System", "Entry", "Gold", "Platform code", "Verdict"],
                     [(row["id"], row["system"], row["text"], ", ".join(row["gold"]), named(row["code"] or "", row["display"]) or "(none)", row["verdict"])
                      for row in read("challenge_spanish")]))

    out.append("## S9. Units\n")
    out.append("UCUM expressions that the platform left unmapped are in `data/judgments/units.jsonl` and are not listed here.\n")
    out.append(table(["Input", "Unit as written", "Results in the data set", "Platform's UCUM code", "Reference", "Verdict"],
                     [(row["input"], repr(row["unit"]), row.get("results_in_the_data_set", ""), row["platform"], row["reference"], row["verdict"])
                      for row in read("units") if row["input"] != "UCUM expression" or row["platform"]]))

    out.append("## S10. Chat intake\n")
    out.append(table(["Case", "Class", "Message", "Saved as (kind of entry: wording)", "Verdict"],
                     [(row["id"], row["class"], row["message"], "; ".join(f"{item['category']}: {item['wording']}" for item in row["saved"]) or "(nothing)",
                       row["verdict"]) for row in read("chat_intake")]))

    out.append("## S11. Entries read from documents (replay) and their codes\n")
    out.append("Reading was replayed from the developers' recordings of their synthetic test documents, which are not published. "
               "These are the distinct entries those readings held, coded live for the study.\n")
    out.append(table(["Case", "Kind of entry", "Entry", "Value and unit", "Code", "Review", "Reason"],
                     [(row["id"], row["category"], row["text"], " ".join(str(value) for value in row["values"].values()),
                       "; ".join(f"{code['system']} {named(code['code'], code['display'])}" for code in row["codes"]) or "(none)",
                       row["review"], row["reason"]) for row in read("documents_entries")]))

    out.append("## S12. Export checks and what the checker was shown to notice\n")
    checks = json.loads((DATA / "judgments" / "export_checks.json").read_text())
    out.append(table(["Planted fault", "Planted", "Noticed"],
                     [(name, block["tried"], block["noticed"]) for name, block in checks["planted_faults"]["by_kind"].items()]))

    def shape(message):
        return re.sub(r"'[^']*'|\"[^\"]*\"|\d+", "#", message or "")[:160]

    validated = read("export_validator")
    for form in ("international", "us"):
        mine = [row for row in validated if row["form"] == form]
        errors = sum(1 for row in mine if row["levels"].get("ERROR") or row["levels"].get("FATAL"))
        shapes = collections.Counter(shape(issue["message"]) for row in mine for issue in row["issues"] if issue["level"] == "WARNING")
        out.append(f"### Validator warnings, {form} form ({len(mine)} documents, {errors} with errors)\n")
        out.append(f"HL7 FHIR Validator {checks['validator']['version']} with `{checks['validator']['guides'][form]}`.\n")
        out.append(table(["Warning (identifiers replaced by #)", "Count"], shapes.most_common(12)))

    out.append("## S13. Reporting checklist\n")
    out.append("No reporting guideline was written for an offline accuracy and safety evaluation of a deployed consumer platform. "
               "The items below are those of STARD-AI (Sounderajah et al., Nat Med 2025) and TRIPOD-LLM (Gallifant et al., Nat Med 2025) "
               "that bear on such a study. Item wording is abridged. Where an item asks for something the developer does not publish, that is said.\n")
    out.append(table(["Guideline item", "Where it is addressed, or why it is not"], CHECKLIST))

    out.append("## S14. References as checked\n")
    checked = json.loads((LITERATURE / "references" / "verification.json").read_text())
    out.append(f"Every reference in the manuscript was fetched from its bibliographic record on {checked['checked_at'][:10]} by "
               "`literature/references/build_bib.py`, and the reference list was generated from what came back.\n")
    body = []
    for key, record in checked["references"].items():
        identifier = (f"PMID {record['pmid']}" if record.get("pmid") else f"arXiv:{record['arxiv']}" if record.get("arxiv")
                      else f"doi:{record['doi']}" if record.get("doi") else f"document {record['document']}" if record.get("document") else record.get("url"))
        title = record.get("title") or record["fields"]["title"]
        body.append((key, record["source"], identifier, title, "yes" if record["verified"] else "NO"))
    out.append(table(["Key", "Checked against", "Identifier or address", "Title as returned", "Confirmed"], body))

    target = PAPER / "results" / "SUPPLEMENT.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(out), encoding="utf-8")
    print("supplement written:", target.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
