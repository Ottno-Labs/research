"""Build the paper's reference list from bibliographic records, not from memory.

Every journal article is fetched from PubMed by PMID; proceedings papers from Crossref by DOI; preprints from the
arXiv API; the data set from DataCite; Federal Register rules from the Federal Register API. Standards, regulations
and web pages are written out below and the script confirms that each address answers and carries the stated
wording. What was fetched is written to verification.json, and the BibTeX file to ../../paper/references.bib.

    python build_bib.py            # fetch, check, write
    python build_bib.py --offline  # rebuild the .bib from verification.json without network calls
"""

import datetime
import html
import json
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
BIB = HERE.parents[1] / "paper" / "references.bib"
LOG = HERE / "verification.json"
AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15"

# key -> PMID
PUBMED = {
    "tang2006": 16357345, "ammenwerth2021": 33634854, "ma2025": 41113505, "lyons2015": 26079457,
    "bell2020": 32515797, "blumenthal2018": 29950489, "chapman2001": 12123149, "harkema2009": 19435614,
    "wu2014": 25393544, "metzger2022": 35612235, "henry2020": 32968800, "davidson2025": 40657868,
    "kersloot2020": 33198814, "parr2018": 30137378, "mcdonald2023": 36343113, "stram2020": 31603714,
    "zayed2026": 41061385, "winnenburg2012": 23304374, "soroush2024": 42932751, "klang2024": 39484238,
    "mustafa2025": 39848078, "lee2025": 41632124, "yang2025": 41068092, "frei2026": 42175392,
    "damore2014": 24970839, "damore2026": 42372787, "sounderajah2025": 40954311, "gallifant2025": 39779929,
    "korevaar2019": 31890896, "tricco2018": 30178033, "johnson2016": 27219127, "eyre2021": 35308962,
}
# Notes printed after an entry.
NOTES = {
    "klang2024": "Preprint; published as NEJM AI 2025;2(10):AIcs2401161",
}
# key -> DOI, for proceedings and articles that PubMed does not index.
CROSSREF = {
    "basaldella2020": "10.18653/v1/2020.emnlp-main.253",
    "wilson1927": "10.1080/01621459.1927.10502953",
}
# key -> (arXiv number, authors as "Family Initials" where the API's author list needs cleaning, extra fields)
ARXIV = {
    "born2026": ("2611.18595", None, {
        "booktitle": "Proceedings of the 8th Workshop on Clinical Natural Language Processing (Clinical NLP) at LREC 2026",
        "doi": "10.63317/4zi4vcu7vz4v", "check_url": "https://doi.org/10.63317/4zi4vcu7vz4v",
        "check_phrase": "Profiling Hallucinations in Frontier LLMs for Entity Linking to Medical Ontologies"}),
}
DATACITE = {"mimicdemo": "10.13026/C2HM2Q"}
# key -> Federal Register document number
FEDERAL_REGISTER = {"onc2020": "2020-07419", "onc2026": "2026-21943"}
FEDERAL_AUTHOR = "{Office of the National Coordinator for Health Information Technology}"
# Standards, regulations and web pages: fields as they will print, plus an address and wording to confirm.
MANUAL = {
    "google2011": {
        "type": "misc", "author": "{Brown A} and {Weihl B}", "title": "An update on Google Health and Google PowerMeter",
        "howpublished": "Official Google Blog", "year": "2011", "month": "24 June",
        "url": "https://googleblog.blogspot.com/2011/06/update-on-google-health-and-google.html",
        "check_phrase": "Google Health"},
    "richwine2025": {
        "type": "techreport", "author": "{Richwine C}",
        "title": "Individuals' access and use of patient portals and smartphone health apps, 2024",
        "institution": "Office of the Assistant Secretary for Technology Policy", "number": "Data Brief 77", "year": "2025",
        "url": "https://healthit.gov/data/data-briefs/individuals-access-and-use-patient-portals-and-smartphone-health-apps-2024/",
        "check_phrase": "Smartphone Health Apps"},
    "ehds2025": {
        "type": "misc", "author": "{European Parliament and Council}",
        "title": "Regulation (EU) 2025/327 of 11 February 2025 on the European Health Data Space",
        "howpublished": "Official Journal of the European Union, L series", "month": "5 March", "year": "2025",
        "url": "http://publications.europa.eu/resource/celex/32025R0327",
        "check_phrase": "European Health Data Space"},
    "hl7ips": {
        "type": "misc", "author": "{HL7 International}",
        "title": "International Patient Summary Implementation Guide, version 2.0.1 (STU 2), FHIR R4",
        "year": "2026", "url": "https://hl7.org/fhir/uv/ips/", "check_phrase": "International Patient Summary Implementation Guide (v2.0.1: STU 2)"},
    "uspcs": {
        "type": "misc", "author": "{HL7 International}",
        "title": "US Patient Care Summary (US-PCS) Implementation Guide, version 1.0.0 (STU 1), FHIR R4",
        "year": "2026", "url": "http://hl7.org/fhir/us/pcs/1.0.0", "check_phrase": "US Patient Care Summary (US-PCS) Implementation Guide (v1.0.0: STU 1)"},
    "fhirvalidation": {
        "type": "misc", "author": "{HL7 International}", "title": "FHIR Release 4 (v4.0.1): Validating resources",
        "year": "2019", "url": "https://hl7.org/fhir/R4/validation.html",
        "check_phrase": "final arbiter is human inspection"},
    "uscdi": {
        "type": "misc", "author": "{Office of the National Coordinator for Health Information Technology}",
        "title": "United States Core Data for Interoperability (USCDI), version 7", "year": "2026",
        "url": "https://isp.healthit.gov/united-states-core-data-interoperability-uscdi",
        "check_phrase": "ONC published USCDI v7 on July 23, 2026"},
    "fda2022": {
        "type": "misc", "author": "{US Food and Drug Administration}",
        "title": "Policy for device software functions and mobile medical applications: guidance for industry and Food and Drug Administration staff",
        "year": "2022", "month": "28 September", "url": "https://www.fda.gov/media/80958/download",
        "check_url": "https://www.fda.gov/regulatory-information/search-fda-guidance-documents/policy-device-software-functions-and-mobile-medical-applications",
        "check_phrase": "Policy for Device Software Functions and Mobile Medical Applications"},
}
# Printing order does not matter (the style numbers by first citation).

ACCENTS = {"\u0300": "`", "\u0301": "'", "\u0302": "^", "\u0303": "~", "\u0308": '"', "\u030c": "v", "\u0327": "c", "\u030a": "r",
           "\u0304": "=", "\u0306": "u", "\u0307": ".", "\u0328": "k", "\u030b": "H"}
LETTERS = {"ø": r"{\o}", "Ø": r"{\O}", "ß": r"{\ss}", "æ": r"{\ae}", "Æ": r"{\AE}", "ł": r"{\l}", "Ł": r"{\L}", "ı": r"{\i}", "đ": "d",
           "–": "--", "—": "---", "‘": "`", "’": "'", "“": "``", "”": "''", "\u00a0": " ", "\u2009": " ", "\u202f": " ", "®": "", "™": "",
           "β": r"$\beta$", "α": r"$\alpha$", "κ": r"$\kappa$", "μ": r"$\mu$", "≥": r"$\geq$", "≤": r"$\leq$", "×": r"$\times$", "…": "..."}


def tex(text):
    """Plain text as LaTeX: accents as commands, specials escaped."""
    out = []
    for char in unicodedata.normalize("NFC", text):
        if char in LETTERS:
            out.append(LETTERS[char])
        elif ord(char) < 128:
            out.append({"&": r"\&", "%": r"\%", "_": r"\_", "#": r"\#", "$": r"\$"}.get(char, char))
        else:
            parts = unicodedata.normalize("NFD", char)
            if len(parts) == 2 and parts[1] in ACCENTS and ord(parts[0]) < 128:
                base = {"i": r"\i", "j": r"\j"}.get(parts[0], parts[0]) if ACCENTS[parts[1]] not in ("c", "k") else parts[0]
                out.append("{\\%s{%s}}" % (ACCENTS[parts[1]], base))
            else:
                raise ValueError(f"no LaTeX form for {char!r} in {text!r}")
    return "".join(out)


def get(url, accept="application/json"):
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": accept})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                return response.status, response.read().decode("utf-8", errors="replace")
        except Exception as error:  # noqa: BLE001 - the failure is recorded and reported
            last = error
            time.sleep(2 + 3 * attempt)
    return None, str(last)


def clean_title(title):
    title = html.unescape(re.sub(r"</?[a-zA-Z][^>]*>", "", title or "")).strip()
    return title[:-1] if title.endswith(".") and not title.endswith("...") else title


def initials(given):
    return "".join(part[0] for part in re.split(r"[\s.\-]+", given or "") if part)


def authors_field(names):
    """JAMA rule: up to six authors in full, otherwise the first three and 'et al.'."""
    shown = names if len(names) <= 6 else names[:3]
    field = " and ".join("{%s}" % tex(name) for name in shown)
    return field + (" and others" if len(names) > 6 else "")


def fetch_pubmed(found):
    ids = ",".join(str(pmid) for pmid in PUBMED.values())
    status, body = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + ids)
    result = json.loads(body)["result"] if status == 200 else {}
    for key, pmid in PUBMED.items():
        record = result.get(str(pmid))
        if not record or record.get("error"):
            found[key] = {"source": "PubMed", "pmid": pmid, "verified": False, "problem": "no PubMed record"}
            continue
        doi = next((item["value"] for item in record.get("articleids", []) if item["idtype"] == "doi"), "")
        found[key] = {
            "source": "PubMed", "pmid": pmid, "verified": True, "type": "article",
            "authors": [author["name"] for author in record.get("authors", [])],
            "title": clean_title(record.get("title")), "journal": record.get("source", ""),
            "year": (record.get("pubdate") or "")[:4], "volume": record.get("volume", ""), "issue": record.get("issue", ""),
            "pages": record.get("pages", ""), "doi": doi, "pubtype": record.get("pubtype", []),
        }


def fetch_crossref(found):
    for key, doi in CROSSREF.items():
        status, body = get("https://api.crossref.org/works/" + urllib.parse.quote(doi))
        if status != 200:
            found[key] = {"source": "Crossref", "doi": doi, "verified": False, "problem": body[:200]}
            continue
        message = json.loads(body)["message"]
        kind = "inproceedings" if message.get("type") == "proceedings-article" else "article"
        found[key] = {
            "source": "Crossref", "verified": True, "type": kind, "doi": doi,
            "authors": [f"{author.get('family', '')} {initials(author.get('given'))}".strip() for author in message.get("author", [])],
            "title": clean_title((message.get("title") or [""])[0]),
            "journal": (message.get("container-title") or [""])[0], "year": str(message["issued"]["date-parts"][0][0]),
            "volume": message.get("volume", ""), "issue": message.get("issue", ""), "pages": message.get("page", ""),
        }


def fetch_arxiv(found):
    status, body = get("https://export.arxiv.org/api/query?id_list=" + ",".join(number for number, _, _ in ARXIV.values()), accept="*/*")
    entries = {}
    if status == 200:
        for entry in re.findall(r"<entry>(.*?)</entry>", body, flags=re.S):
            number = re.search(r"<id>https?://arxiv.org/abs/([\d.]+)v\d+</id>", entry).group(1)
            entries[number] = entry
    for key, (number, authors, extra) in ARXIV.items():
        entry = entries.get(number)
        if not entry:
            found[key] = {"source": "arXiv", "arxiv": number, "verified": False, "problem": "no arXiv record"}
            continue
        names = re.findall(r"<name>(.*?)</name>", entry)
        listed = authors or [f"{name.split()[-1]} {initials(' '.join(name.split()[:-1]))}" for name in names]
        record = {
            "source": "arXiv", "verified": True, "type": "misc", "arxiv": number, "authors": listed, "authors_as_listed_by_arxiv": names,
            "title": clean_title(" ".join(html.unescape(re.search(r"<title>(.*?)</title>", entry, flags=re.S).group(1)).split())),
            "year": re.search(r"<published>(\d{4})", entry).group(1),
        }
        if authors:  # the cleaned list must be the family names arXiv gives, in order
            families = [name.split()[0] for name in authors]
            record["verified"] = all(any(family in name for name in names) for family in families)
        if extra.get("check_url"):
            status, page = get(extra["check_url"], accept="text/html,*/*")
            record["landing_page"] = {"url": extra["check_url"], "status": status, "phrase_found": bool(status == 200 and extra["check_phrase"] in html.unescape(page))}
            record["verified"] = record["verified"] and record["landing_page"]["phrase_found"]
            record.update({"type": "inproceedings", "booktitle": extra["booktitle"], "doi": extra["doi"]})
        found[key] = record


def fetch_datacite(found):
    for key, doi in DATACITE.items():
        status, body = get("https://api.datacite.org/dois/" + urllib.parse.quote(doi))
        if status != 200:
            found[key] = {"source": "DataCite", "doi": doi, "verified": False, "problem": body[:200]}
            continue
        fields = json.loads(body)["data"]["attributes"]
        names = [creator["name"] for creator in fields.get("creators", [])]
        found[key] = {
            "source": "DataCite", "verified": True, "type": "misc", "doi": doi,
            "authors": [f"{name.split(',')[0].strip()} {initials(name.split(',')[1])}" if "," in name else name for name in names],
            "title": fields["titles"][0]["title"], "year": str(fields.get("publicationYear")), "publisher": fields.get("publisher"),
            "version": fields.get("version"),
        }


def fetch_federal_register(found):
    for key, number in FEDERAL_REGISTER.items():
        status, body = get(f"https://www.federalregister.gov/api/v1/documents/{number}.json")
        if status != 200:
            found[key] = {"source": "Federal Register", "document": number, "verified": False, "problem": body[:200]}
            continue
        document = json.loads(body)
        found[key] = {
            "source": "Federal Register", "verified": True, "type": "misc", "document": number, "title": document["title"],
            "citation": document.get("citation"), "start_page": document.get("start_page"), "end_page": document.get("end_page"),
            "volume": document.get("volume"), "publication_date": document.get("publication_date"), "kind": document.get("type"),
            "url": document.get("html_url"), "agencies": [agency.get("name") for agency in document.get("agencies", [])],
        }


def check_manual(found):
    for key, fields in MANUAL.items():
        address = fields.get("check_url", fields["url"])
        status, page = get(address, accept="text/html,application/xhtml+xml,*/*")
        text = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", page)).split()) if status == 200 else ""
        found[key] = {"source": "address checked", "verified": bool(status == 200 and fields["check_phrase"].lower() in text.lower()),
                      "url": fields["url"], "checked_address": address, "status": status, "phrase": fields["check_phrase"],
                      "fields": {name: value for name, value in fields.items() if name not in ("check_phrase", "check_url")}}
        if address != fields["url"]:  # the printed address is a shorter one; it must answer too
            short_status, _ = get(fields["url"], accept="*/*")
            found[key]["printed_address_status"] = short_status
            found[key]["verified"] = found[key]["verified"] and short_status == 200
        if not found[key]["verified"]:
            found[key]["problem"] = f"status {status}; wording not confirmed"


def bibtex(key, record):
    def line(name, value):
        return f"  {name} = {{{value}}}," if value else None

    if record["source"] == "address checked":
        fields = dict(record["fields"])
        kind = fields.pop("type")
        fields["title"] = "{%s}" % tex(fields["title"])
        rows = [line(name, value) for name, value in fields.items()]
        return "@%s{%s,\n%s\n}" % (kind, key, "\n".join(row for row in rows if row))
    if record["source"] == "Federal Register":
        date = datetime.date.fromisoformat(record["publication_date"])
        rows = [line("author", FEDERAL_AUTHOR), line("title", "{%s; final rule}" % tex(record["title"])),
                line("howpublished", f"Federal Register {record['volume']}:{record['start_page']}--{record['end_page']}"),
                line("month", f"{date.day} {date:%B}"), line("year", str(date.year)),
                line("url", f"https://www.federalregister.gov/d/{record['document']}")]
        return "@misc{%s,\n%s\n}" % (key, "\n".join(row for row in rows if row))
    rows = [line("author", authors_field(record["authors"])), line("title", "{%s}" % tex(record["title"]))]
    if record["type"] == "article":
        rows += [line("journal", tex(record["journal"])), line("year", record["year"]), line("volume", record["volume"]),
                 line("number", record["issue"]), line("pages", record["pages"].replace("-", "--") if re.fullmatch(r"[\d\-]+", record["pages"] or "") else record["pages"])]
    elif record["type"] == "inproceedings":
        rows += [line("booktitle", tex(record.get("booktitle") or record["journal"])), line("year", record["year"]),
                 line("pages", (record.get("pages") or "").replace("-", "--"))]
    else:
        rows += [line("year", record["year"])]
        if record["source"] == "arXiv":
            rows.append(line("howpublished", f"arXiv:{record['arxiv']} [preprint]"))
        if record["source"] == "DataCite":
            rows += [line("howpublished", f"{record['publisher']}, version 1.4"), line("url", "https://doi.org/" + record["doi"])]
    notes = []
    if record.get("arxiv") and record["type"] == "inproceedings":
        notes.append(f"arXiv:{record['arxiv']}")
    if key in NOTES:
        notes.append(NOTES[key])
    rows += [line("doi", record.get("doi")), line("note", "; ".join(notes))]
    return "@%s{%s,\n%s\n}" % (record["type"], key, "\n".join(row for row in rows if row))


def main():
    if "--offline" in sys.argv:
        found = json.loads(LOG.read_text())["references"]
    else:
        found = {}
        fetch_pubmed(found)
        fetch_crossref(found)
        fetch_arxiv(found)
        fetch_datacite(found)
        fetch_federal_register(found)
        check_manual(found)
        LOG.write_text(json.dumps({"checked_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                                   "references": found}, indent=1, ensure_ascii=False), encoding="utf-8")
    failed = {key: record.get("problem") for key, record in found.items() if not record["verified"]}
    BIB.write_text("% Generated by literature/references/build_bib.py from bibliographic records. Do not edit by hand.\n\n"
                   + "\n\n".join(bibtex(key, record) for key, record in found.items() if record["verified"]) + "\n", encoding="utf-8")
    print(f"{len(found) - len(failed)} of {len(found)} references confirmed")
    for key, problem in failed.items():
        print("NOT CONFIRMED:", key, problem)


if __name__ == "__main__":
    main()
