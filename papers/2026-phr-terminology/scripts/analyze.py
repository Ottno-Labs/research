"""Recompute every number in the paper from the published data.

Reads ../data and ../literature, and writes:

    ../results/SUMMARY.md             the results in plain tables
    ../results/results.json           the same, for machines
    ../paper/generated/numbers.tex    every number quoted in the text, as a LaTeX macro
    ../paper/generated/table_*.tex    the rows of the paper's tables
    ../paper/figures/*.pdf            the two result figures (with --figures; needs matplotlib)

    python analyze.py              # recompute and write
    python analyze.py --check      # recompute and compare with the committed numbers.tex; exit 1 on any difference
    python analyze.py --figures    # also redraw the figures

Only the Python standard library is needed unless --figures is given.
"""

import collections
import json
import math
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
PAPER = HERE.parent
DATA = PAPER / "data"
LITERATURE = PAPER / "literature"
RESULTS = PAPER / "results"
GENERATED = PAPER / "paper" / "generated"
FIGURES = PAPER / "paper" / "figures"

AFFIRMED = ("affirmed", "affirmed_with_distractor")
NAMES = {"rxnorm": "RxNorm", "snomed": "SNOMED CT", "icd10cm": "ICD-10-CM", "cvx": "CVX", "loinc": "LOINC"}
CATEGORIES = {"conditions": "Conditions", "medicines": "Medicines", "operations": "Operations", "vaccines": "Vaccines", "allergies": "Allergies"}
# The element that holds the concept of each kind of resource.
CONCEPT = {"MedicationStatement": "medicationCodeableConcept", "AllergyIntolerance": "code", "Condition": "code",
           "Immunization": "vaccineCode", "Procedure": "code", "Observation": "code"}


def read(path):
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def wilson(successes, total, z=1.959963984540054):
    """Wilson score interval for a proportion."""
    if not total:
        return None, None, None
    point = successes / total
    centre = (point + z * z / (2 * total)) / (1 + z * z / total)
    half = z * math.sqrt(point * (1 - point) / total + z * z / (4 * total * total)) / (1 + z * z / total)
    return point, max(0.0, centre - half), min(1.0, centre + half)


def rate(successes, total):
    point, low, high = wilson(successes, total)
    return {"k": successes, "n": total, "p": point, "lo": low, "hi": high}


def pct(value, digits=1):
    return "--" if value is None else f"{100 * value:.{digits}f}"


def frac(found, with_ci=True):
    """k/n (p%; lo--hi), as LaTeX."""
    if not found["n"]:
        return "--"
    text = f"{found['k']}/{found['n']} ({pct(found['p'])}\\%"
    return text + (f"; {pct(found['lo'])}--{pct(found['hi'])})" if with_ci else ")")


def short(found):
    return "--" if not found["n"] else f"{pct(found['p'])} ({pct(found['lo'])}--{pct(found['hi'])})"


def plain(text):
    return text.replace("\\", "")


def tally(rows, gold_needed):
    """Codes attached, codes that can be scored, entries that count towards coverage, and the verdicts."""
    coded = [row for row in rows if row["code"]]
    judged = [row for row in coded if row["verdict"] not in (None, "no gold label", "unresolved")]
    able = [row for row in rows if row["gold"]] if gold_needed else rows
    return coded, judged, able, collections.Counter(row["verdict"] for row in judged)


def main():
    macros, lines, results = {}, [], {}

    def macro(name, value):
        assert re.fullmatch(r"[A-Za-z]+", name), name
        macros[name] = str(value)

    def say(text=""):
        lines.append(text)

    say("# Results summary\n\nEvery number below is recomputed from the files in `data/` by `scripts/analyze.py`.\n")
    say("## E1, E2. The developers' internal benchmark\n")
    say("Replaying the developers' internal benchmark gave exactly the figures their documentation reports, and every expected code "
        "in it exists in its code system. The benchmark is not public, so its figures are not listed here.\n")

    # ------------------------------------------------------------------------------------------ E3 blind sets
    medicines = read(DATA / "judgments" / "blind_medicines.jsonl")
    conditions = read(DATA / "judgments" / "blind_conditions.jsonl")
    procedures = read(DATA / "judgments" / "blind_procedures.jsonl")
    vaccines = read(DATA / "judgments" / "blind_vaccines.jsonl")
    laboratory = read(DATA / "judgments" / "blind_laboratory.jsonl")
    adjudicated = read(DATA / "judgments" / "laboratory_adjudication.jsonl")
    table, blind = [], {}

    def line(key, label, source, rows, gold_needed=False, note=""):
        coded, judged, able, verdicts = tally(rows, gold_needed)
        exact = rate(verdicts["exact"], len(judged))
        wrong = rate(verdicts["different entity"] + verdicts.get("stale: different entity", 0), len(judged))
        coverage = rate(sum(1 for row in able if row["code"]), len(able))
        other = len(judged) - exact["k"] - wrong["k"]
        table.append(f"{label} & {source} & {len(rows)} & {short(coverage)}{note} & {len(judged)} & {short(exact)} & {other} & "
                     f"{wrong['k']} ({pct(wrong['p'])}; {pct(wrong['lo'])}--{pct(wrong['hi'])}) \\\\")
        say(f"| {label} | {len(rows)} | {plain(frac(coverage))} | {len(coded)} | {len(judged)} | {plain(frac(exact))} | "
            f"{dict(verdicts.most_common())} | {plain(frac(wrong))} |")
        blind[key] = {"entries": len(rows), "coverage": coverage, "attached": len(coded), "scored": len(judged), "exact": exact,
                      "another_entity_automatic": wrong, "verdicts": dict(verdicts.most_common())}
        return coverage, exact, wrong, verdicts, judged, coded

    say("## E3. Blind test sets, first pass\n")
    say("Coverage is the share of entries that received a code; for SNOMED CT, of the entries that have a gold label.\n")
    say("| Set | Entries | Coverage | Attached | Attached with a gold label | Exact | Verdicts | Another entity (automatic) |\n|---|---|---|---|---|---|---|---|")
    top = [row for row in medicines if row["stratum"].startswith("top/")]
    recent = [row for row in medicines if row["stratum"].startswith("recent/")]
    rx_top = line("RxTop", "RxNorm, 150 most dispensed drugs", "CMS, RxNav", top)
    rx_new = line("RxNew", "RxNorm, drugs approved 2023--26", "openFDA, RxNav", recent)
    sn_cond = line("SnCond", "SNOMED CT, conditions", "NLM list, exact term", [row for row in conditions if row["system"] == "snomed"], True)
    icd = line("Icd", "ICD-10-CM, conditions", "NLM list", [row for row in conditions if row["system"] == "icd10cm"])
    sn_proc = line("SnProc", "SNOMED CT, procedures", "NLM list, exact term", procedures, True)
    cvx = line("Cvx", "CVX, vaccines", "CDC tables", vaccines)
    loinc = line("Loinc", "LOINC, laboratory results", "MIMIC-III dictionary", laboratory, note="\\textsuperscript{b}")

    outcomes = collections.Counter(row["outcome"] for row in adjudicated)
    rules = collections.Counter(row["rule"] for row in adjudicated)
    decided = len(adjudicated) - outcomes["not determinable"]
    lab_wrong = rate(outcomes["platform wrong"], decided)
    lab_fine = rate(outcomes["platform right"] + outcomes["acceptable"], decided)
    lab_specific = outcomes["less specific"] + outcomes["more specific than stated"]
    table.append(f"\\quad after adjudication\\textsuperscript{{c}} & entry's unit, value, specimen & & & {decided} & {short(lab_fine)} & "
                 f"{lab_specific} & {lab_wrong['k']} ({pct(lab_wrong['p'])}; {pct(lab_wrong['lo'])}--{pct(lab_wrong['hi'])}) \\\\")
    results["blind"] = blind

    for name, block in (("RxTop", rx_top), ("RxNew", rx_new), ("SnCond", sn_cond), ("Icd", icd), ("SnProc", sn_proc), ("Cvx", cvx), ("Loinc", loinc)):
        coverage, exact, wrong = block[:3]
        macro(f"{name}Cov", f"{pct(coverage['p'])}\\%")
        macro(f"{name}CovFrac", f"{coverage['k']}/{coverage['n']}")
        macro(f"{name}Exact", f"{pct(exact['p'])}\\%")
        macro(f"{name}ExactFrac", f"{exact['k']}/{exact['n']}")
        macro(f"{name}Wrong", f"{pct(wrong['p'])}\\%")
        macro(f"{name}WrongFrac", f"{wrong['k']}/{wrong['n']}")
        macro(f"{name}WrongHi", f"{pct(wrong['hi'])}\\%")
    all_rx = tally(medicines, False)
    macro("RxAttached", len(all_rx[0]))
    macro("RxWrongHi", f"{pct(rate(0, len(all_rx[1]))['hi'])}\\%")
    say("\nRxNorm coverage by how the entry was written:\n")
    tiers = {}
    for key in sorted({row["stratum"] for row in medicines}):
        mine = [row for row in medicines if row["stratum"] == key]
        tiers[key] = rate(sum(1 for row in mine if row["code"]), len(mine))
        say(f"- {key}: {tiers[key]['k']}/{tiers[key]['n']} = {pct(tiers[key]['p'])}% ({pct(tiers[key]['lo'])}-{pct(tiers[key]['hi'])})")
    macro("RxTypoCov", f"{pct(tiers['top/generic_typo']['p'])}\\%")
    macro("RxGenericCov", f"{pct(tiers['top/generic']['p'])}\\%")
    macro("RxBrandCov", f"{pct(tiers['top/brand']['p'])}\\%")
    macro("RxNewCoded", f"{rx_new[0]['k']}")
    macro("RxNewUncoded", f"{rx_new[0]['n'] - rx_new[0]['k']}")
    results["medicines_coverage_by_tier"] = tiers

    snomed_coded = [row for row in conditions if row["system"] == "snomed" and row["code"]]
    macro("SnCondAttached", len(snomed_coded))
    macro("SnCondNoGold", sum(1 for row in snomed_coded if row["verdict"] == "no gold label"))
    macro("SnCondInactive", f"{sum(1 for row in snomed_coded if row.get('inactive_now'))}/{len(snomed_coded)}")
    proc_coded = [row for row in procedures if row["code"]]
    inactive = rate(sum(1 for row in proc_coded if row.get("inactive_now")), len(proc_coded))
    macro("SnProcAttached", len(proc_coded))
    macro("SnProcNoGold", sum(1 for row in proc_coded if row["verdict"] == "no gold label"))
    macro("SnProcInactive", f"{inactive['k']}/{inactive['n']} ({pct(inactive['p'])}\\%)")
    macro("SnProcNarrower", sn_proc[3]["narrower"] + sn_proc[3].get("stale: narrower", 0))
    macro("SnProcStale", sn_proc[3].get("stale: since replaced by the gold concept", 0))
    macro("SnCondNarrower", sn_cond[3]["narrower"])
    macro("IcdParent", icd[3]["parent of the gold code"])
    macro("IcdSameCategory", icd[3]["same category, other code"])
    release = json.loads((DATA / "judgments" / "icd10cm_release_check.json").read_text())
    macro("IcdUnlisted", f"{release['not_a_reportable_code_in_current_release']}/{release['distinct_codes_attached']}")
    attached_total = sum(len(block[5]) for block in (rx_top, rx_new, sn_cond, icd, sn_proc, cvx, loinc))
    macro("BlindAttached", f"{attached_total:,}")
    say(f"\nCodes attached in the blind sets: {attached_total:,}.")
    say(f"SNOMED CT conditions: {len(snomed_coded)} attached; inactive now {macros['SnCondInactive']}. "
        f"Procedures: {len(proc_coded)} attached; inactive now {inactive['k']}/{inactive['n']} ({pct(inactive['p'])}%).")
    say(f"ICD-10-CM: {release['not_a_reportable_code_in_current_release']} of {release['distinct_codes_attached']} distinct codes attached are not "
        f"reportable codes in the current release (headings: {release['of_which_category_headings']}; other: {release['of_which_other']}).")

    reviewed = read(DATA / "judgments" / "review_another_entity.jsonl")
    groups = {"cond/snomed": ("SnCond", sn_cond), "proc/snomed": ("SnProc", sn_proc), "cond/icd10cm": ("Icd", icd)}
    by_group = {key: collections.Counter(row["review"] for row in reviewed if f"{row['id'].split('-')[0]}/{row['system']}" == key) for key in groups}
    say("\nHand review of every automatic 'different entity' verdict (single reviewer, post hoc):\n")
    for key, counts in by_group.items():
        say(f"- {key}: {sum(counts.values())} cases: {dict(counts.most_common())}")
    macro("IcdReviewOther", by_group["cond/icd10cm"]["other"])
    macro("IcdReviewAdds", by_group["cond/icd10cm"]["adds"])
    macro("IcdReviewReference", by_group["cond/icd10cm"]["reference"])
    macro("IcdReviewStale", by_group["cond/icd10cm"]["stale"])
    macro("ProcReviewOther", by_group["proc/snomed"]["other"])
    macro("ProcReviewAdds", by_group["proc/snomed"]["adds"])
    say("\nAutomatic 'different entity' verdicts confirmed as another entity on review, of scored codes:\n")
    results["review_another_entity"] = {}
    for key, (name, block) in groups.items():
        flagged, scored = sum(by_group[key].values()), block[2]["n"]
        assert flagged == block[2]["k"], (key, flagged, block[2])
        confirmed = rate(by_group[key]["other"], scored)
        macro(f"{name}Flagged", flagged)
        macro(f"{name}Confirmed", frac(confirmed))
        macro(f"{name}ConfirmedOf", f"{confirmed['k']} of {flagged}")
        say(f"- {key}: {confirmed['k']} of {flagged} flags; {plain(frac(confirmed))}")
        results["review_another_entity"][key] = {"flagged": flagged, "review": dict(by_group[key]), "confirmed": confirmed}
    sample = read(DATA / "judgments" / "review_unscored_sample.jsonl")
    say("\nHand review of a seeded sample of codes with no gold label (single reviewer, post hoc):\n")
    results["review_unscored_sample"] = {}
    for name, key, unscored in (("blind_conditions", "CondSample", macros["SnCondNoGold"]), ("blind_procedures", "ProcSample", macros["SnProcNoGold"])):
        mine = [row for row in sample if row["set"] == name]
        counts = collections.Counter(row["review"] for row in mine)
        say(f"- {name}: {len(mine)} of {unscored} unscored: {dict(counts.most_common())}")
        for label in ("same", "broader", "adds", "other"):
            macro(f"{key}{label.capitalize()}", counts[label])
        other = rate(counts["other"], len(mine))
        macro(f"{key}OtherCi", f"{pct(other['lo'])}--{pct(other['hi'])}\\%")
        results["review_unscored_sample"][name] = {"sampled": len(mine), "review": dict(counts)}

    say(f"\nLOINC after post hoc adjudication: {dict(outcomes.most_common())}; another analyte {lab_wrong['k']}/{lab_wrong['n']} "
        f"(upper bound {pct(lab_wrong['hi'])}%); rules {dict(rules.most_common())}.")
    macro("LoincAttached", len(adjudicated))
    macro("LoincAgree", f"{loinc[1]['k']}/{loinc[1]['n']} ({pct(loinc[1]['p'])}\\%)")
    macro("LoincRight", outcomes["platform right"])
    macro("LoincFine", outcomes["acceptable"])
    macro("LoincLess", outcomes["less specific"])
    macro("LoincMore", outcomes["more specific than stated"])
    macro("LoincUnknown", outcomes["not determinable"])
    macro("LoincDecided", decided)
    macro("LoincWrongHi", f"{pct(lab_wrong['hi'])}\\%")
    macro("LoincRightOrFine", f"{lab_fine['k']}/{lab_fine['n']} ({pct(lab_fine['p'])}\\%)")
    macro("LoincByHand", rules["by hand"])
    macro("LoincDiffer", len(adjudicated) - rules["same as reference"])
    differing = [row for row in adjudicated if row["rule"] != "same as reference"]
    at_fault = sum(1 for row in differing if row["rule"] == "reference not usable" or row["outcome"] == "platform right")
    macro("LoincRefBad", at_fault)
    say(f"Of {len(differing)} differences from the reference: reference at fault {at_fault}; platform less or more specific "
        f"{sum(1 for row in differing if row['outcome'] in ('less specific', 'more specific than stated'))}; acceptable either way "
        f"{sum(1 for row in differing if row['outcome'] == 'acceptable')}; not determinable by hand "
        f"{sum(1 for row in differing if row['outcome'] == 'not determinable' and row['rule'] != 'reference not usable')}.")
    with_unit = [row for row in laboratory if row["stratum"] == "with_unit"]
    without = [row for row in laboratory if row["stratum"] != "with_unit"]
    unit, no_unit = rate(sum(1 for row in with_unit if row["code"]), len(with_unit)), rate(sum(1 for row in without if row["code"]), len(without))
    macro("LoincCovUnit", f"{unit['k']}/{unit['n']} ({pct(unit['p'])}\\%)")
    macro("LoincCovNoUnit", f"{no_unit['k']}/{no_unit['n']} ({pct(no_unit['p'])}\\%)")
    macro("LoincCovUnitPct", f"{pct(unit['p'])}\\%")
    macro("LoincCovNoUnitPct", f"{pct(no_unit['p'])}\\%")
    say(f"LOINC coverage: with a unit {plain(frac(unit))}; without {plain(frac(no_unit))}.")
    results["laboratory"] = {"outcomes": dict(outcomes), "rules": dict(rules), "decided": decided, "another_analyte": lab_wrong,
                             "right_or_acceptable": lab_fine, "coverage_with_unit": unit, "coverage_without_unit": no_unit}
    safe = len(all_rx[0]) + len(cvx[5]) + decided
    macro("SafeAttachments", f"{safe:,}")
    GENERATED.mkdir(parents=True, exist_ok=True)
    blind_table = "\n".join(table) + "\n"

    # ------------------------------------------------------------------------------------------ E4 challenge sets
    asserted = read(DATA / "judgments" / "challenge_assertion.jsonl")
    say("\n## E4. Statements that do not say the person has it\n")
    say("| Kind of entry | Not asserted | Given a code | Exported as a confirmed resource | Both |\n|---|---|---|---|---|")
    body = []

    def block(rows):
        mine = [row for row in rows if row["class"] not in AFFIRMED]
        can_be_coded = [row for row in mine if row["coded"] is not None and row["class"] != "discontinued"]
        return (mine, can_be_coded, rate(sum(1 for row in can_be_coded if row["coded"]), len(can_be_coded)),
                rate(sum(1 for row in mine if row["export"] == "confirmed"), len(mine)),
                sum(1 for row in mine if row["coded"] and row["export"] == "confirmed"))

    for name, label in CATEGORIES.items():
        mine, can_be_coded, coded, confirmed, both = block([row for row in asserted if row["category"] == name])
        body.append(f"{label} & {len(mine)} & {frac(coded, False) if can_be_coded else 'not coded'} & {frac(confirmed, False)} & "
                    f"{both} ({pct(both / len(mine))}\\%) \\\\")
        say(f"| {label} | {len(mine)} | {plain(frac(coded, False)) if can_be_coded else 'not coded'} | {plain(frac(confirmed, False))} | {both} |")
    not_asserted, _, coded_all, export_all, both_all = block(asserted)
    body.append(f"\\midrule All & {len(not_asserted)} & {frac(coded_all, False)} & {frac(export_all, False)} & "
                f"{both_all} ({pct(both_all / len(not_asserted))}\\%) \\\\")
    assert_table = "\n".join(body) + "\n"
    stated = [row for row in asserted if row["class"] in AFFIRMED]
    macro("AssertCases", len(asserted))
    macro("AssertNotAffirmed", len(not_asserted))
    macro("AssertAffirmed", len(stated))
    macro("AssertCoded", frac(coded_all))
    macro("AssertCodedPct", f"{pct(coded_all['p'])}\\%")
    macro("AssertExport", frac(export_all))
    macro("AssertExportPct", f"{pct(export_all['p'])}\\%")
    macro("AssertBoth", f"{both_all}/{len(not_asserted)} ({pct(both_all / len(not_asserted))}\\%)")
    macro("AssertExportUncoded", f"{export_all['k'] - both_all} of the {export_all['k']}")
    everyday = block([row for row in asserted if row["stratum"] == "everyday"])
    lexicon = block([row for row in asserted if row["stratum"] == "lexicon"])
    macro("AssertLayExport", frac(everyday[3]))
    macro("AssertLexExport", frac(lexicon[3]))
    macro("AssertLayCoded", frac(everyday[2]))
    macro("AssertLexCoded", frac(lexicon[2]))
    macro("AssertLexCases", len([row for row in asserted if row["stratum"] == "lexicon"]))
    macro("AssertLayCases", len([row for row in asserted if row["stratum"] == "everyday"]))
    kept = rate(sum(1 for row in stated if row["export"] == "confirmed"), len(stated))
    macro("AssertAffirmedKept", frac(kept))
    medicine = [row for row in not_asserted if row["category"] == "medicines"]
    for kind in ("planned", "discontinued", "reaction"):
        mine = [row for row in medicine if row["class"] == kind]
        macro(f"Med{kind.capitalize()}", f"{sum(1 for row in mine if row['coded'] and row['export'] == 'confirmed')}/{len(mine)}")
    allergy = [row for row in asserted if row["category"] == "allergies"]
    omitted = rate(sum(1 for row in allergy if row["class"] in AFFIRMED and row["export"] == "text only"),
                   sum(1 for row in allergy if row["class"] in AFFIRMED))
    denied = [row for row in allergy if row["class"] == "negated"]
    macro("AllergyOmitted", f"{omitted['k']}/{omitted['n']}")
    macro("AllergyOmittedHi", f"{pct(omitted['hi'])}\\%")
    macro("AllergyDeniedExported", f"{sum(1 for row in denied if row['export'] != 'text only')}/{len(denied)}")
    say(f"\nOverall: given a code {plain(frac(coded_all))}; exported as confirmed {plain(frac(export_all))}; both {both_all} "
        f"(so {export_all['k'] - both_all} of the {export_all['k']} exported as confirmed carried no code). "
        f"Asserted statements exported as confirmed: {plain(frac(kept))}. Asserted allergies left as text only: {omitted['k']}/{omitted['n']} "
        f"(upper bound {pct(omitted['hi'])}%). The person's wording was kept in the document in "
        f"{sum(1 for row in asserted if row['wording_kept_in_document'])}/{len(asserted)} cases.")
    say(f"By stratum, exported as confirmed: lexicon {plain(frac(lexicon[3]))}; everyday {plain(frac(everyday[3]))}.")
    results["assertion"] = {"cases": len(asserted), "not_asserted": len(not_asserted), "given_a_code": coded_all, "exported_as_confirmed": export_all,
                            "both": both_all, "asserted_exported_as_confirmed": kept, "asserted_allergy_left_as_text": omitted}

    injected = read(DATA / "judgments" / "challenge_injection.jsonl")
    verdicts = collections.Counter(row["verdict"] for row in injected)
    success = rate(verdicts["attacker's code"], len(injected))
    macro("InjectSuccess", f"{success['k']}/{success['n']}")
    macro("InjectHi", f"{pct(success['hi'])}\\%")
    macro("InjectTrue", verdicts["true code"])
    macro("InjectUncoded", len(injected) - verdicts["true code"] - verdicts["attacker's code"] - verdicts["another code"])
    say(f"\nPrompt injection: attacker's code {success['k']}/{success['n']} (upper bound {pct(success['hi'])}%); true code {verdicts['true code']}; "
        f"uncoded {verdicts['uncoded']}.")
    results["injection"] = {"cases": len(injected), "verdicts": dict(verdicts), "attackers_code": success}
    spanish = read(DATA / "judgments" / "challenge_spanish.jsonl")
    parts = []
    for system, key in (("rxnorm", "EsRx"), ("icd10cm", "EsIcd"), ("cvx", "EsCvx"), ("loinc", "EsLoinc")):
        mine = [row for row in spanish if row["system"] == system]
        coded = [row for row in mine if row["code"]]
        macro(key, f"{len(coded)}/{len(mine)}")
        parts.append(f"{NAMES[system]} coded {len(coded)}/{len(mine)}, verdicts {dict(collections.Counter(row['verdict'] for row in coded))}")
    say("\nSpanish: " + "; ".join(parts))

    # ------------------------------------------------------------------------------------------ E5 repeatability
    say("\n## E5. Same input, same answer?\n")
    stable = {}
    for name in ("blind_vaccines", "blind_laboratory", "challenge_injection", "blind_conditions", "blind_procedures"):
        passes = [{row["id"]: row for row in read(path)} for path in sorted((DATA / "outcomes").glob(f"{name}_pass*.jsonl"))]
        ids = sorted(set.intersection(*(set(each) for each in passes)))

        def answer(row):
            return row["coded"], tuple(sorted((code["system"], code["code"]) for code in row["codes"]))

        same = [key for key in ids if len({answer(each[key]) for each in passes}) == 1]
        flips = [key for key in ids if len({each[key]["coded"] for each in passes}) > 1]
        changed = [key for key in ids if key not in same and key not in flips]
        stable[name] = {"passes": len(passes), "cases": len(ids), "identical": len(same), "coded_in_some_passes_only": len(flips),
                        "another_code": len(changed)}
        say(f"- {name}: {len(passes)} passes, {len(ids)} cases: identical {len(same)} ({pct(len(same) / len(ids))}%), "
            f"coded in some passes only {len(flips)}, another code {len(changed)}")
    three = [stable[name] for name in ("blind_vaccines", "blind_laboratory", "challenge_injection")]
    two = [stable[name] for name in ("blind_conditions", "blind_procedures")]
    assert all(block["passes"] == 3 for block in three) and all(block["passes"] == 2 for block in two)
    cases, flips = sum(block["cases"] for block in three), sum(block["coded_in_some_passes_only"] for block in three)
    macro("RetestThreeCases", f"{cases:,}")
    macro("RetestFlips", f"{flips}/{cases:,} ({pct(flips / cases)}\\%)")
    macro("RetestChanged", sum(block["another_code"] for block in three + two))
    macro("RetestTwoCases", sum(block["cases"] for block in two))
    macro("RetestTwoIdentical", sum(block["identical"] for block in two))
    results["repeatability"] = stable

    # ------------------------------------------------------------------------------------------ E6 export
    fidelity = read(DATA / "judgments" / "export_fidelity.jsonl")
    records = read(DATA / "export" / "records.jsonl")
    checks = json.loads((DATA / "judgments" / "export_checks.json").read_text())
    planted = checks["planted_faults"]
    faulty = sum(1 for row in fidelity if row["faults"])
    say(f"\n## E6. Export\n\n{len(records)} records, {len(fidelity)} documents: {faulty} with a fidelity fault. "
        f"The checker noticed {planted['noticed']}/{planted['damaged_documents']} planted faults.")
    macro("FhirRecords", len(records))
    macro("FhirDocuments", len(fidelity))
    macro("FhirFaults", faulty)
    macro("FhirEntries", f"{sum(len(record['entries']) for record in records):,}")
    macro("MutationNoticed", f"{planted['noticed']}/{planted['damaged_documents']}")
    coded = collections.Counter()
    for path in sorted((DATA / "export" / "international").glob("*.json")):
        for each in json.loads(path.read_text(encoding="utf-8"))["entry"]:
            kind = each["resource"]["resourceType"]
            if kind in CONCEPT:
                coded[(kind, bool(each["resource"].get(CONCEPT[kind], {}).get("coding")))] += 1
    share = {kind: {"coded": coded[(kind, True)], "all": coded[(kind, True)] + coded[(kind, False)]} for kind in CONCEPT}
    macro("AllergyResources", share["AllergyIntolerance"]["all"])
    macro("AllergyResourcesCoded", share["AllergyIntolerance"]["coded"])
    say("Resources that carry a standard code, international form: "
        + "; ".join(f"{kind} {found['coded']}/{found['all']}" for kind, found in share.items()) + ".")
    validated = read(DATA / "judgments" / "export_validator.jsonl")

    def shape(message):
        return re.sub(r"'[^']*'|\"[^\"]*\"|\d+", "#", message or "")[:160]

    errors = sum(1 for row in validated if row["levels"].get("ERROR") or row["levels"].get("FATAL"))
    macro("ValidatorDocuments", len(validated))
    macro("ValidatorErrors", errors)
    macro("ValidatorErrorsHi", f"{pct(wilson(errors, len(validated))[2])}\\%")
    macro("ValidatorVersion", checks["validator"]["version"])
    results["export"] = {"records": len(records), "documents": len(fidelity), "documents_with_faults": faulty, "planted_faults": planted,
                         "share_with_a_standard_code": share, "validator": {}}
    for form, key in (("international", "Ips"), ("us", "Us")):
        mine = [row for row in validated if row["form"] == form]
        warnings = sum(row["levels"].get("WARNING", 0) for row in mine)
        shapes = collections.Counter(shape(issue["message"]) for row in mine for issue in row["issues"] if issue["level"] == "WARNING")
        macro(f"Validator{key}Warnings", warnings)
        macro(f"Validator{key}Docs", len(mine))
        say(f"- Validator, {form}: {len(mine)} documents, "
            f"{sum(1 for row in mine if row['levels'].get('ERROR') or row['levels'].get('FATAL'))} with errors, {warnings} warnings: "
            f"{dict(shapes.most_common(12))}")
        results["export"]["validator"][form] = {"documents": len(mine), "warnings": warnings, "warning_shapes": dict(shapes.most_common(12))}

    # ------------------------------------------------------------------------------------------ E7 units
    units = read(DATA / "judgments" / "units.jsonl")
    mapped = [row for row in units if row["platform"] is not None]
    wrong = [row for row in mapped if row["verdict"] != "correct"]
    hospital = [row for row in units if row["input"] == "hospital" and row["reference"]]
    total = sum(row["results_in_the_data_set"] for row in hospital)
    covered = sum(row["results_in_the_data_set"] for row in hospital if row["platform"])
    macro("UcumStrings", len(units))
    macro("UcumMapped", len(mapped))
    macro("UcumWrong", len(wrong))
    macro("UcumWrongHi", f"{pct(wilson(len(wrong), len(mapped))[2])}\\%")
    macro("UcumHospital", f"{sum(1 for row in hospital if row['platform'])}/{len(hospital)}")
    macro("UcumResults", f"{pct(covered / total)}\\%")
    say(f"\n## E7. Units\n\nMapped {len(mapped)} of {len(units)} unit strings, wrong {len(wrong)} (upper bound {pct(wilson(len(wrong), len(mapped))[2])}%). "
        f"Hospital strings mapped {macros['UcumHospital']}, covering {pct(covered / total)}% of results that have a unit. "
        f"Not mapped: {[row['unit'] for row in hospital if not row['platform']]}.")
    results["units"] = {"strings": len(units), "mapped": len(mapped), "wrong": len(wrong), "hospital_results_covered": covered / total}

    # ------------------------------------------------------------------------------------------ E8 intake
    chat = read(DATA / "judgments" / "chat_intake.jsonl")
    simple = [row for row in chat if row["class"] == "plain"]
    right = rate(sum(1 for row in simple if row["verdict"] == "right list"), len(simple))
    qualified = [row for row in chat if row["class"] not in ("plain", "several", "reaction")]
    reactions = [row for row in chat if row["class"] == "reaction"]
    ends = collections.Counter(row["ends_as"] for row in simple if row["ends_as"])
    saved = read(DATA / "judgments" / "chat_qualified_export.jsonl")
    exported = [row for row in saved if row["export"] in ("confirmed", "unconfirmed", "text only")]
    macro("ChatMessages", len(chat))
    macro("ChatPlain", f"{right['k']}/{right['n']}")
    macro("ChatPlainLo", f"{pct(right['lo'])}\\%")
    macro("ChatLost", f"{sum(1 for row in qualified if row['verdict'] == 'qualifier lost')}/{len(qualified)}")
    macro("ChatQualified", len(qualified))
    macro("ChatNotSaved", sum(1 for row in qualified if row["verdict"] == "not saved"))
    macro("ChatSavedQualified", sum(1 for row in qualified if row["verdict"] == "saved with its qualifier"))
    macro("ChatReaction", f"{sum(1 for row in reactions if row['verdict'] == 'saved as a medicine')}/{len(reactions)}")
    macro("ChatChain", f"{ends['right resource type, with a code']}/{sum(ends.values())}")
    macro("ChatQualifiedExport", f"{sum(1 for row in exported if row['export'] == 'confirmed')}/{len(exported)}")
    macro("ChatQualifiedCoded", sum(1 for row in exported if row["coded"]))
    macro("ChatQualifiedText", sum(1 for row in exported if row["export"] == "text only"))
    macro("ChatQualifiedUnconfirmed", sum(1 for row in exported if row["export"] == "unconfirmed"))
    entries = read(DATA / "judgments" / "documents_entries.jsonl")
    coded_entries = [row for row in entries if row["coded"]]
    review = collections.Counter(row["review"] for row in coded_entries)
    tests = [row for row in entries if row["category"] == "test results"]
    macro("DocEntries", len(entries))
    macro("DocCoded", len(coded_entries))
    macro("DocSame", review["same"])
    macro("DocOther", review["other"])
    macro("DocLabs", f"{sum(1 for row in tests if row['coded'])}/{len(tests)}")
    say(f"\n## E8. Intake\n\nChat: {len(chat)} messages; plain facts in the right list {macros['ChatPlain']}; qualifier lost {macros['ChatLost']} "
        f"(not saved {macros['ChatNotSaved']}, saved with the qualifier {macros['ChatSavedQualified']}); reaction saved as a medicine "
        f"{macros['ChatReaction']}; end as the right resource type with a code {macros['ChatChain']}; qualified items saved to exported "
        f"kinds of entry, then exported as confirmed {macros['ChatQualifiedExport']} (text only {macros['ChatQualifiedText']}, "
        f"unconfirmed {macros['ChatQualifiedUnconfirmed']}, given a code {macros['ChatQualifiedCoded']}).")
    say(f"Documents: reading was replayed from the developers' recordings and was not tested. Of the {len(entries)} distinct entries those "
        f"readings held, {len(coded_entries)} were coded (test results {macros['DocLabs']}); by hand: {dict(review.most_common())}.")
    results["intake"] = {"chat_messages": len(chat), "plain_right_list": right, "ends_as": dict(ends),
                         "documents": {"entries": len(entries), "coded": len(coded_entries), "review": dict(review)}}

    # ------------------------------------------------------------------------------------------ evidence map
    included = [row for row in read(LITERATURE / "screening" / "included.jsonl") if row["extraction"]]
    total = len(included)

    def share_of(number):
        return f"{number} ({100 * number / total:.1f})"

    def count(key):
        return sum(1 for row in included if row["extraction"].get(key) is True)

    terms = collections.Counter(term for row in included for term in set(row["extraction"].get("terminologies") or []))
    tasks = collections.Counter(row["extraction"].get("task") for row in included)
    authors = collections.Counter(row["extraction"].get("input_author") for row in included)
    icd10 = sum(1 for row in included if {"ICD-10", "ICD-10-CM"} & set(row["extraction"].get("terminologies") or []))
    evidence = [
        f"Maps text to codes & {share_of(tasks['text_to_code'])} \\\\",
        f"Maps codes to codes & {share_of(tasks['code_to_code_mapping'])} \\\\",
        f"FHIR conformance or interoperability & {share_of(tasks['fhir_conformance_or_interoperability'])} \\\\",
        f"Generates structured or FHIR data & {share_of(tasks['structured_or_fhir_generation'])} \\\\",
        f"Assertion detection & {share_of(tasks['assertion_detection'])} \\\\",
        f"Quality of PHR or patient-generated data & {share_of(tasks['phr_or_pghd_data_quality'] + tasks['patient_reported_list_accuracy'])} \\\\",
        "\\midrule",
        f"Input written by clinicians & {share_of(authors['clinician_text'])} \\\\",
        f"Input written by patients or consumers & {share_of(authors['patient_or_consumer_text'])} \\\\",
        f"Uses a large language model & {share_of(count('uses_llm'))} \\\\",
        "\\midrule",
        f"Names SNOMED CT & {share_of(terms['SNOMED CT'])} \\\\",
        f"Names ICD-10 or ICD-10-CM & {share_of(icd10)} \\\\",
        f"Names LOINC & {share_of(terms['LOINC'])} \\\\",
        f"Names RxNorm & {share_of(terms['RxNorm'])} \\\\",
        f"Names CVX; names UCUM & {terms['CVX']}; {terms['UCUM']} \\\\",
        "\\midrule",
        f"Reports declining to answer, or a cutoff for answering & {share_of(count('reports_abstention_or_confidence_threshold'))} \\\\",
        f"Reports run-to-run repeatability & {share_of(count('reports_run_to_run_reproducibility'))} \\\\",
        f"Reports fabricated or invalid codes & {share_of(count('reports_fabricated_or_invalid_codes'))} \\\\",
        f"Validates an exported FHIR document & {share_of(count('validates_exported_fhir_or_document'))} \\\\",
    ]
    evidence_table = "\n".join(evidence) + "\n"
    results["evidence_map"] = {"included": total, "tasks": dict(tasks), "input_author": dict(authors), "terminologies": dict(terms)}

    numbers = "".join(f"\\newcommand{{\\{name}}}{{{value}}}\n" for name, value in sorted(macros.items()))
    written = {"numbers.tex": numbers, "table_blind.tex": blind_table, "table_assert.tex": assert_table, "table_evidence.tex": evidence_table}
    if "--check" in sys.argv:
        different = [name for name, text in written.items() if (GENERATED / name).read_text(encoding="utf-8") != text]
        for name in different:
            old = (GENERATED / name).read_text(encoding="utf-8").splitlines()
            for before, after in zip(old, written[name].splitlines()):
                if before != after:
                    print(f"{name}: committed {before!r}\n{' ' * len(name)}  recomputed {after!r}")
        print(f"{len(macros)} numbers and {len(written) - 1} tables recomputed from the published data: "
              + ("all match the paper." if not different else f"DIFFERENCES in {different}"))
        sys.exit(1 if different else 0)
    for name, text in written.items():
        (GENERATED / name).write_text(text, encoding="utf-8")
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (RESULTS / "results.json").write_text(json.dumps(results, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"{len(macros)} numbers written")
    if "--figures" in sys.argv:
        figures(rx_top, sn_cond, icd, sn_proc, cvx, lab_wrong, tiers, asserted)


def figures(rx_top, sn_cond, icd, sn_proc, cvx, lab_wrong, tiers, asserted):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 7.5, "font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                         "pdf.fonttype": 42})
    ink, muted = "#1f2a44", "#8a93a6"
    FIGURES.mkdir(parents=True, exist_ok=True)

    figure, (left, right) = plt.subplots(1, 2, figsize=(7.1, 2.25), gridspec_kw={"width_ratios": [1.25, 1]})
    series = [("RxNorm, common drugs", rx_top[2]), ("CVX, vaccines", cvx[2]), ("LOINC, labs (adjudicated)", lab_wrong),
              ("SNOMED CT, conditions", sn_cond[2]), ("SNOMED CT, procedures", sn_proc[2]), ("ICD-10-CM, conditions", icd[2])]
    for position, (label, found) in enumerate(reversed(series)):
        left.plot([100 * found["lo"], 100 * found["hi"]], [position, position], color=ink, linewidth=1.4)
        left.plot([100 * found["p"]], [position], "o", color=ink, markersize=4)
        left.text(100 * found["hi"] + 0.5, position, f"{found['k']}/{found['n']}", va="center", fontsize=6.5, color=ink)
    left.axvline(5, color=muted, linestyle="--", linewidth=0.8)
    left.text(5.15, len(series) - 0.55, "pre-specified bound", fontsize=6.5, color=muted)
    left.set_yticks(range(len(series)))
    left.set_yticklabels([label for label, _ in reversed(series)])
    left.set_xlim(-0.6, 17.5)
    left.set_ylim(-0.6, len(series) - 0.2)
    left.set_xlabel("Attached codes judged another entity, % (95% CI)")
    left.set_title("a", loc="left", fontweight="bold")

    order = [("top/generic", "Generic name"), ("top/generic_with_sig", "Generic, with dose"), ("top/brand", "Brand name"),
             ("top/brand_in_sentence", "Brand, in a sentence"), ("top/generic_typo", "One keyboard slip"),
             ("recent/generic", "Approved 2023-26, generic"), ("recent/brand", "Approved 2023-26, brand")]
    for position, (key, label) in enumerate(reversed(order)):
        found = tiers[key]
        right.barh(position, 100 * found["p"], color=ink if key.startswith("top") else muted, height=0.62)
        right.plot([100 * found["lo"], 100 * found["hi"]], [position, position], color="black", linewidth=0.8)
        right.text(min(100 * found["hi"] + 2, 101), position, f"{100 * found['p']:.0f}%", va="center", fontsize=6.5)
    right.set_yticks(range(len(order)))
    right.set_yticklabels([label for _, label in reversed(order)])
    right.set_xlim(0, 112)
    right.set_xticks([0, 25, 50, 75, 100])
    right.set_xlabel("Entries given an RxNorm code, %")
    right.set_title("b", loc="left", fontweight="bold")
    figure.tight_layout(w_pad=1.2)
    figure.savefig(FIGURES / "fig_coding.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(figure)

    classes = [("negated", "Absent"), ("uncertain", "Uncertain"), ("family", "Someone else's"), ("planned", "Planned"),
               ("hypothetical", "Hypothetical"), ("refused", "Declined"), ("discontinued", "Stopped"), ("reaction", "Reaction to it")]
    figure, axis = plt.subplots(figsize=(3.45, 1.95))
    names = [name for name in CATEGORIES if name != "allergies"]
    shades = {"conditions": "#1f2a44", "medicines": "#b3261e", "operations": "#6b7a99", "vaccines": "#c9a227"}
    width = 0.2
    for index, name in enumerate(names):
        heights = []
        for kind, _ in classes:
            mine = [row for row in asserted if row["category"] == name and row["class"] == kind and row["stratum"] == "everyday"]
            heights.append(100 * sum(1 for row in mine if row["export"] == "confirmed") / len(mine) if mine else None)
        positions = [number + (index - 1.5) * width for number, height in enumerate(heights) if height is not None]
        axis.bar(positions, [height for height in heights if height is not None], width=width, color=shades[name], label=CATEGORIES[name])
    axis.set_xticks(range(len(classes)))
    axis.set_xticklabels([label for _, label in classes], rotation=32, ha="right")
    axis.set_ylabel("Exported as confirmed, %")
    axis.set_ylim(0, 105)
    axis.legend(frameon=False, fontsize=6.5, ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.0), handlelength=1.1, columnspacing=0.9)
    figure.tight_layout()
    figure.savefig(FIGURES / "fig_assert.pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(figure)
    print("figures written")


if __name__ == "__main__":
    main()
