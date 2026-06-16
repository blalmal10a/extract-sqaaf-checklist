import argparse
import json
import re
import sys
from pathlib import Path

from docx import Document


LEVEL_MAP = {
    "abhilasha": "abhilasha",
    "pragati": "pragati",
    "jagriti": "jagriti",
    "prarambh": "abhilasha",
    "agragati": "pragati",
    "samridhi": "jagriti",
}

Q_HEADER_PATTERN = re.compile(
    r"^(Question|Assessment Question|Indicator|Assessment Criteria|Evaluation Question)$",
    re.IGNORECASE,
)


def normalize_level_name(name):
    name = name.strip().lower()
    name = re.sub(r"\s*\(level\s*\d+\)\s*$", "", name).strip()
    return LEVEL_MAP.get(name, name)


def is_subdomain_list(headers):
    if len(headers) != 3:
        return False
    h0, h1 = headers[0].lower().strip(), headers[1].lower().strip()
    return h0 in ("no.", "#", "no", "s.no", "s.no.") and "subdomain" in h1


def is_question(headers):
    if len(headers) not in (4, 5):
        return False
    h0 = headers[0].strip().lower().rstrip(".")
    return h0 in ("#", "no", "s.no", "sno") and bool(Q_HEADER_PATTERN.match(headers[1].strip()))


def parse_subdomain_table(table):
    out = []
    for row in list(table.rows)[1:]:
        cells = [c.text.strip() for c in row.cells]
        if len(cells) < 3:
            continue
        try:
            sl = int(cells[0].rstrip("."))
        except ValueError:
            continue
        out.append({"sl_no": sl, "name": cells[1], "description": cells[2]})
    return out


def parse_question_table(table):
    rows = list(table.rows)
    if len(rows) < 2:
        return []
    headers = [c.text.strip() for c in rows[0].cells]

    level_cols = {}
    for i, h in enumerate(headers):
        norm = normalize_level_name(h)
        if norm in LEVEL_MAP:
            level_cols[i] = LEVEL_MAP[norm]

    out = []
    for row in rows[1:]:
        cells = [c.text.strip() for c in row.cells]
        if len(cells) < 2:
            continue
        try:
            sl = int(cells[0].rstrip("."))
        except ValueError:
            continue
        entry = {"sl_no": sl, "question": cells[1]}
        for ci, key in level_cols.items():
            if ci < len(cells):
                entry[key] = cells[ci]
        out.append(entry)
    return out


def iter_body(doc):
    body = doc.element.body
    p_idx = 0
    t_idx = 0
    ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    for child in body:
        tag = child.tag
        if tag == f"{ns}p":
            yield ("paragraph", doc.paragraphs[p_idx])
            p_idx += 1
        elif tag == f"{ns}tbl":
            yield ("table", doc.tables[t_idx])
            t_idx += 1


def _parse_subdomain_heading(text):
    prefixes = r"(?:Sub-Domain|Detailed Assessment|Grading Rubric)"
    m = re.match(rf"^{prefixes}\s*:\s*(.*?)\s*$", text, re.IGNORECASE)
    if m:
        name = m.group(1).strip()
        name = re.sub(r"^Sub-Domain\s+\d+\s*", "", name, flags=re.IGNORECASE).strip()
        name = name.strip("()").strip()
        if name:
            return name
    return None


def extract(doc):
    domains = []
    domain_desc_parts = []
    in_subdomains = False
    subdomain_list = []
    curriculum_descs = []
    sub_idx = 0

    def open_domain(name):
        nonlocal domain_desc_parts, in_subdomains, subdomain_list, curriculum_descs, sub_idx
        domains.append({
            "name": name,
            "description": "",
            "sub_domains": [],
        })

    def close_domain():
        nonlocal domain_desc_parts, in_subdomains, subdomain_list, curriculum_descs, sub_idx
        if domains:
            domains[-1]["description"] = " ".join(domain_desc_parts).strip()
        domain_desc_parts = []
        in_subdomains = False
        subdomain_list = []
        curriculum_descs = []
        sub_idx = 0

    def rename_domain(name):
        nonlocal domain_desc_parts
        if domains:
            domains[-1]["name"] = name
        domain_desc_parts = []

    for kind, item in iter_body(doc):
        if kind == "paragraph":
            p = item
            text = p.text.strip()
            if not text:
                continue
            style = (p.style.name or "") if p.style else ""

            domain_match = re.match(r"^DOMAIN\s+\d+\s*:\s*(.+)$", text, re.IGNORECASE)
            if domain_match:
                name = domain_match.group(1).strip()
                if domains and not domains[-1]["description"] and not domains[-1]["sub_domains"]:
                    rename_domain(name)
                else:
                    close_domain()
                    open_domain(name)
                continue

            if style.lower() == "heading 1" and "CHECKLIST" not in text.upper():
                close_domain()
                open_domain(text)
                continue

            if text.upper() == "SUBDOMAINS":
                in_subdomains = True
                continue

            if in_subdomains:
                sub_h = _parse_subdomain_heading(text)
                if sub_h:
                    sub_idx += 1
                    desc = ""
                    if subdomain_list and sub_idx <= len(subdomain_list):
                        desc = subdomain_list[sub_idx - 1]["description"]
                    elif curriculum_descs and sub_idx <= len(curriculum_descs):
                        desc = curriculum_descs[sub_idx - 1]["description"]
                    if domains:
                        domains[-1]["sub_domains"].append({
                            "sl_no": sub_idx,
                            "name": sub_h,
                            "description": desc,
                            "questions": [],
                        })
                    continue

                if style.lower() == "normal" and not sub_idx and domains:
                    cd_match = re.match(r"^([^:]+):\s*(.*)", text)
                    if cd_match:
                        curriculum_descs.append({
                            "sl_no": len(curriculum_descs) + 1,
                            "name": cd_match.group(1).strip(),
                            "description": cd_match.group(2).strip(),
                        })
                        continue

            if style.lower() == "normal" and not in_subdomains and domains:
                domain_desc_parts.append(text)

        elif kind == "table":
            table = item
            rows = list(table.rows)
            if len(rows) < 2:
                continue
            headers = [c.text.strip() for c in rows[0].cells]

            if is_subdomain_list(headers):
                subdomain_list = parse_subdomain_table(table)
                continue

            if is_question(headers):
                questions = parse_question_table(table)
                if domains and domains[-1]["sub_domains"]:
                    domains[-1]["sub_domains"][-1]["questions"].extend(questions)
                elif domains:
                    domains[-1].setdefault("_extra_questions", []).extend(questions)
                continue

    close_domain()
    return domains


def link(domains):
    for domain in domains:
        extra = domain.pop("_extra_questions", [])
        if extra:
            if domain["sub_domains"]:
                domain["sub_domains"][-1]["questions"].extend(extra)
            else:
                domain["sub_domains"].append({
                    "sl_no": 1,
                    "name": domain["name"],
                    "description": "",
                    "questions": extra,
                })
    return domains


def build_output(domains):
    out = []
    for i, d in enumerate(domains):
        entry = {
            "name": d["name"],
            "sl_no": i + 1,
            "description": d["description"],
            "sub_domains": [],
        }
        for sd in d["sub_domains"]:
            entry["sub_domains"].append({
                "name": sd["name"],
                "sl_no": sd["sl_no"],
                "description": sd["description"],
                "questions": sd.get("questions", []),
            })
        out.append(entry)
    return out


def main():
    parser = argparse.ArgumentParser(
        description="Extract checklist data from .docx tables into structured JSON"
    )
    parser.add_argument("input", type=Path, help="Path to .docx file")
    parser.add_argument("-o", "--output", type=Path, help="Output JSON path (default: <input>.json)")
    args = parser.parse_args()

    if not args.input.suffix.lower() == ".docx" or not args.input.exists():
        print(f"Error: {args.input} is not a valid .docx file", file=sys.stderr)
        sys.exit(1)

    output_path = args.output or args.input.with_suffix(".json")

    try:
        doc = Document(str(args.input))
    except Exception as e:
        print(f"Error opening document: {e}", file=sys.stderr)
        sys.exit(1)

    domains = extract(doc)
    domains = link(domains)
    data = build_output(domains)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print(f"Extracted {len(data)} domains → {output_path}")


if __name__ == "__main__":
    main()
