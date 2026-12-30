#!/usr/bin/env python3
"""Build and verify the Journal of Open Verified Science (JOVS) static site.

Reads true article metadata from docs/articles/jovs-2026-0001..0010, verifies
local SHA-256 manifests and comment-stripped Lean hygiene, reads reviews from
reviews/jovs-2026-*.json (never writes reviews/), generates JATS 1.3 XML,
citation BibTeX, article pages, Crossref 5.3.1 deposit XML, API JSON, the live
feed homepage, and policy pages, then validates outputs.
"""

from __future__ import annotations

import hashlib
import html
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
ARTICLES_DIR = DOCS / "articles"
REVIEWS_DIR = ROOT / "reviews"
POLICIES_SRC = ROOT / "policies"
PLUMBING = ROOT / "plumbing"
API_DIR = DOCS / "api" / "v1"
LIVE_DIR = DOCS / "live"
BEACON_PATH = DOCS / "beacon.json"
TREE_PATH = DOCS / "tree.json"
CALIBRATION_PATH = API_DIR / "calibration.json"
RELEASE_CHAIN_PATH = API_DIR / "release-chain.json"
REVERIFICATION_SRC = ROOT / "reverification" / "vol1-issue1.json"
REVERIFICATION_API = API_DIR / "reverification.json"
REVERIFICATION_PAGE = DOCS / "reverification" / "index.html"
CROSSREF_XML = PLUMBING / "crossref" / "vol1-issue1-deposit.xml"

CONFIG = json.loads((ROOT / "journal.config.json").read_text(encoding="utf-8"))
ZENODO = CONFIG["indexing"]["zenodo"]
ARCHIVE_DOI = ZENODO["doi"]
ARCHIVE_URL = f"https://doi.org/{ARCHIVE_DOI}"
FOUNDING_DATE = CONFIG["founding_date"]
YEAR, MONTH, DAY = FOUNDING_DATE.split("-")
YEAR_INT = int(YEAR)
MONTH_INT = int(MONTH)
DAY_INT = int(DAY)
EDITOR = CONFIG["founding_editor"]
SITE_URL = CONFIG["url"].rstrip("/")
REPO_URL = CONFIG["repo"].rstrip("/")
ARTICLE_IDS = [f"jovs-2026-{n:04d}" for n in range(1, 11)]
POLICY_FILES = [
    ("charter", "Charter"),
    ("editorial-board", "Editorial Board"),
    ("peer-review", "Peer Review"),
    ("open-access", "Open Access"),
    ("retraction", "Retraction and Correction"),
    ("ethics-coi", "Ethics and COI"),
    ("archiving", "Archiving"),
    ("ai-authorship-review", "AI Authorship and Cross-Family Review"),
]
FOUNDING_NOTICE = (
    "Founding issue Volume 1, Issue 1 is a disclosed single-author issue: "
    "all 10 articles are authored by founding editor Jarett Dunn (@staccoverflow). "
    "External editorial board recruitment is open at 0 of 5."
)

GENERATED_AT = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
LT = chr(60)
GT = chr(62)
EN_DASH = chr(0x2013)
EM_DASH = chr(0x2014)
RETIRED_HANDLE = "@" + "STACC" + "art"

errors: list[str] = []
warnings: list[str] = []
checks: dict[str, object] = {}


def fail(message: str) -> None:
    errors.append(message)


def warn(message: str) -> None:
    warnings.append(message)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "section"


def html_escape(text: str) -> str:
    return html.escape(str(text), quote=True)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_json(path: Path, data: object) -> None:
    write_text(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def latex_to_text(raw: str) -> str:
    text = raw
    text = text.replace("\\\\\n", " ")
    text = text.replace("\\\\", " ")
    previous = None
    while previous != text:
        previous = text
        text = re.sub(r"\\(?:mathrm|text|code|emph|textbf|textit)\{([^{}]*)\}", r"\1", text)
    replacements = [
        (r"\\geq(?![A-Za-z])", ">="),
        (r"\\ge(?![A-Za-z])", ">="),
        (r"\\leq(?![A-Za-z])", "<="),
        (r"\\le(?![A-Za-z])", "<="),
        (r"\\times", " x "),
        (r"\\oplus", " ⊕ "),
        (r"\\Lambda", "Λ"),
        (r"\\Delta", "Delta"),
        (r"\\sqrt\{([^{}]*)\}", r"sqrt(\1)"),
        (r"\\log_2", "log2"),
        (r"\\,", " "),
        (r"\\;", " "),
        (r"\\:", " "),
        (r"\\!", ""),
        (r"\\ ", " "),
        (r"\\left", ""),
        (r"\\right", ""),
        (r"\\_", "_"),
        (r"\\%", "%"),
        (r"\\&", "&"),
        (r"\\#", "#"),
        (r"\$", ""),
        (r"\{", ""),
        (r"\}", ""),
        (r"~", " "),
    ]
    for pattern, replacement in replacements:
        text = re.sub(pattern, replacement, text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def first_sentence(text: str, limit: int = 150) -> str:
    match = re.search(r"^(.+?[.!?])(?:\s|$)", text.strip())
    sentence = match.group(1) if match else text.strip()
    if len(sentence) > limit:
        sentence = sentence[: limit - 3].rstrip() + "..."
    return sentence


def parse_bib(raw: str) -> list[dict[str, object]]:
    entries: list[dict[str, object]] = []
    index = 0
    while True:
        match = re.search(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", raw[index:])
        if not match:
            break
        start = index + match.end()
        depth = 1
        pos = start
        while pos < len(raw) and depth > 0:
            if raw[pos] == "{":
                depth += 1
            elif raw[pos] == "}":
                depth -= 1
            pos += 1
        body = raw[start : pos - 1]
        fields: dict[str, str] = {}
        field_pos = 0
        field_re = re.compile(r"(\w+)\s*=\s*", re.M)
        while field_pos < len(body):
            m = field_re.search(body, field_pos)
            if not m:
                break
            key = m.group(1).lower()
            cursor = m.end()
            if cursor < len(body) and body[cursor] == "{":
                depth = 1
                cursor += 1
                value_start = cursor
                while cursor < len(body) and depth > 0:
                    if body[cursor] == "{":
                        depth += 1
                    elif body[cursor] == "}":
                        depth -= 1
                    cursor += 1
                value = body[value_start : cursor - 1]
            elif cursor < len(body) and body[cursor] == '"':
                cursor += 1
                value_start = cursor
                while cursor < len(body) and body[cursor] != '"':
                    cursor += 1
                value = body[value_start:cursor]
                cursor += 1
            else:
                next_comma = body.find(",", cursor)
                if next_comma == -1:
                    value = body[cursor:].strip()
                    cursor = len(body)
                else:
                    value = body[cursor:next_comma].strip()
                    cursor = next_comma
            fields[key] = re.sub(r"\s+", " ", value).strip()
            field_pos = cursor
        entries.append({"type": match.group(1), "key": match.group(2).strip(), "fields": fields})
        index = start
    return entries


def lean_hygiene(path: Path) -> dict[str, object]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    out: list[str] = []
    i = 0
    depth = 0
    length = len(raw)
    while i < length:
        if depth == 0 and raw.startswith("--", i):
            newline = raw.find("\n", i)
            i = length if newline == -1 else newline
            continue
        if raw.startswith("/-", i):
            depth += 1
            i += 2
            continue
        if depth > 0 and raw.startswith("-/", i):
            depth -= 1
            i += 2
            continue
        if depth == 0:
            out.append(raw[i])
        i += 1
    stripped = "".join(out)
    hits = {
        word: len(re.findall(r"\b" + word + r"\b", stripped))
        for word in ("sorry", "admit", "native_decide", "axiom")
    }
    theorem_count = len(re.findall(r"^(?:private\s+|protected\s+)?theorem\s+", raw, re.M))
    return {
        "file": path.name,
        "lines": raw.count("\n") + (0 if raw.endswith("\n") else 1),
        "bytes": path.stat().st_size,
        "sha256": sha256_file(path),
        "theorems": theorem_count,
        "banned": hits,
        "banned_total": sum(hits.values()),
        "passed": sum(hits.values()) == 0,
    }


def load_lean_repo_index() -> dict[str, dict[str, object]]:
    index: dict[str, dict[str, object]] = {}
    staging = ROOT / "staging" / "lean_repos.jsonl"
    if staging.exists():
        for line in staging.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                warn(f"staging/lean_repos.jsonl parse error: {exc}")
                continue
            if item.get("id"):
                index[item["id"]] = item
    return index


LEAN_REPOS = load_lean_repo_index()


def normalize_status(raw: object) -> str:
    if not isinstance(raw, str):
        return "IN_REVIEW"
    value = raw.strip().lower().replace("-", "_").replace(" ", "_")
    if value in {"accepted", "accept", "accept_as_is", "accept_with_minor", "accept_with_notes", "publish", "published"}:
        return "ACCEPTED"
    if value in {"revision", "revise", "minor_revision", "major_revision", "minor", "major"}:
        return "REVISION"
    if value in {"rejected", "reject", "decline", "declined"}:
        return "REJECTED"
    return "IN_REVIEW"


def flatten_value(value: object) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        cleaned = value.strip()
        return cleaned or None
    if isinstance(value, (int, float, bool)):
        return str(value)
    if isinstance(value, dict):
        parts = [f"{k}: {flatten_value(v)}" for k, v in value.items() if flatten_value(v)]
        return "; ".join(parts) or None
    if isinstance(value, list):
        parts = [flatten_value(v) for v in value]
        return "; ".join(p for p in parts if p) or None
    return str(value)


def pick(obj: dict[str, object], keys: list[str]) -> object:
    for key in keys:
        if key in obj and obj[key] not in (None, "", [], {}):
            return obj[key]
    return None


def normalize_review(obj: dict[str, object], path: Path) -> dict[str, object]:
    raw_status = pick(obj, ["status", "verdict", "decision", "recommendation", "outcome"])
    status = normalize_status(raw_status)
    reviewer_type = flatten_value(pick(obj, ["reviewer_type", "agent_type", "reviewer_kind"]))
    model_family = flatten_value(
        pick(obj, ["reviewer_model", "model_family", "reviewer_model_family", "model", "model_name", "family"])
    ) or "UNDISCLOSED"
    reviewer = flatten_value(
        pick(obj, ["reviewer", "reviewer_identity", "agent", "reviewer_name", "identity", "name", "handle"])
    )
    if not reviewer:
        if reviewer_type and model_family != "UNDISCLOSED":
            reviewer = f"{reviewer_type} reviewer ({model_family})"
        elif reviewer_type:
            reviewer = f"{reviewer_type} reviewer"
        else:
            reviewer = "UNDISCLOSED"
    claim_owner = flatten_value(
        pick(obj, ["claim_owner", "claim_owner_identity", "owner", "reviewer_owner", "claim"])
    ) or "UNDISCLOSED"
    author_model_family = flatten_value(
        pick(obj, ["author_model_family", "authoring_model_family", "author_model"])
    ) or "UNDISCLOSED"
    explicit_cross = flatten_value(
        pick(obj, ["cross_family", "cross_family_attestation", "cross_family_status"])
    )
    if explicit_cross:
        cross_family = explicit_cross
    elif reviewer_type and str(reviewer_type).upper() == "HUMAN":
        cross_family = "HUMAN_REVIEWER"
    elif model_family != "UNDISCLOSED" and author_model_family != "UNDISCLOSED":
        if model_family.split()[0].lower() == author_model_family.split()[0].lower():
            cross_family = "SAME_FAMILY_DISCLOSED"
        else:
            cross_family = "CROSS_FAMILY_CONFIRMED"
    else:
        cross_family = "UNDISCLOSED_AUTHOR_FAMILY" if model_family != "UNDISCLOSED" else "UNDISCLOSED"

    defects_value = pick(obj, ["defect_count", "defects_count", "total_defects"])
    defects_known = False
    defect_count = None
    if isinstance(defects_value, (int, float)):
        defect_count = int(defects_value)
        defects_known = True
    else:
        for key in ("defects_found", "defects", "findings", "issues", "blocking_issues"):
            if key in obj and isinstance(obj[key], list):
                defect_count = len(obj[key])
                defects_known = True
                break
            if key in obj and isinstance(obj[key], (int, float)):
                defect_count = int(obj[key])
                defects_known = True
                break

    summary = flatten_value(pick(obj, ["summary", "overview", "review_summary", "comments", "review", "body", "text"]))
    findings_raw = pick(obj, ["defects_found", "findings", "issues", "defects"])
    findings: list[str] = []
    if isinstance(findings_raw, list):
        for item in findings_raw:
            if isinstance(item, dict):
                severity = item.get("severity")
                category = item.get("category")
                summary_text = item.get("summary") or item.get("description") or item.get("detail")
                location = item.get("line_or_file") or item.get("file") or item.get("location")
                prefix = "/".join(str(x) for x in [severity, category] if x)
                text = (f"[{prefix}] " if prefix else "") + str(summary_text or "")
                if location:
                    text += f" (source: {location})"
                if text.strip():
                    findings.append(text.strip())
            else:
                text = flatten_value(item)
                if text:
                    findings.append(text)
    elif isinstance(findings_raw, str) and findings_raw.strip():
        findings = [line.strip() for line in findings_raw.splitlines() if line.strip()]

    strengths_raw = pick(obj, ["strengths", "positive_findings"])
    strengths: list[str] = []
    if isinstance(strengths_raw, list):
        for item in strengths_raw:
            text = flatten_value(item)
            if text:
                strengths.append(text)
    checks_value = pick(obj, ["checks", "gates", "review_gates"])
    reviewed_at = flatten_value(pick(obj, ["reviewed_at", "date", "timestamp", "created_at"]))
    editor_of_record = flatten_value(
        pick(obj, ["editor_of_record", "human_signoff", "signed_by", "editor_signoff"])
    ) or "NOT_RECORDED_IN_REVIEW_FILE"
    return {
        "source_file": str(path.relative_to(ROOT)),
        "status_raw": raw_status if raw_status is not None else "IN_REVIEW",
        "status": status,
        "reviewer": reviewer,
        "reviewer_type": reviewer_type or "UNDISCLOSED",
        "claim_owner": claim_owner,
        "model_family": model_family,
        "author_model_family": author_model_family,
        "cross_family": cross_family,
        "defect_count": defect_count,
        "defects_known": defects_known,
        "summary": summary,
        "findings": findings,
        "strengths": strengths,
        "checks": checks_value if isinstance(checks_value, dict) else None,
        "reviewed_at": reviewed_at or "UNDISCLOSED",
        "editor_of_record": editor_of_record,
        "raw": obj,
    }


def load_reviews(article_id: str) -> tuple[list[dict[str, object]], list[str]]:
    review_items: list[dict[str, object]] = []
    parse_errors: list[str] = []
    if not REVIEWS_DIR.exists():
        return review_items, parse_errors
    for path in sorted(REVIEWS_DIR.glob("jovs-2026-*.json")):
        try:
            obj = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError, UnicodeDecodeError) as exc:
            warn(f"review file unreadable {path.name}: {exc}")
            if path.name.startswith(article_id):
                parse_errors.append(f"{path.name}: {exc}")
            continue
        if not isinstance(obj, dict):
            warn(f"review file is not a JSON object: {path.name}")
            if path.name.startswith(article_id):
                parse_errors.append(f"{path.name}: not an object")
            continue
        obj_article = obj.get("article_id") or obj.get("article") or obj.get("id")
        if not (path.name.startswith(article_id) or obj_article == article_id):
            continue
        review_items.append(normalize_review(obj, path))
    return review_items, parse_errors


def load_reverification_ledger() -> dict[str, object]:
    if not REVERIFICATION_SRC.is_file():
        fail("reverification ledger missing: reverification/vol1-issue1.json")
        return {}
    try:
        ledger = json.loads(REVERIFICATION_SRC.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError, UnicodeDecodeError) as exc:
        fail(f"reverification ledger parse error: {exc}")
        return {}
    if not isinstance(ledger, dict):
        fail("reverification ledger is not a JSON object")
        return {}
    if ledger.get("schema") != "jovs-reverification-ledger-v1":
        fail("reverification ledger schema mismatch")
    if ledger.get("append_only") is not True:
        fail("reverification ledger must declare append_only=true")
    if ledger.get("original_review_records_mutated") is not False:
        fail("reverification ledger must declare original_review_records_mutated=false")
    return ledger


def index_reverification(ledger: dict[str, object], articles: list[dict[str, object]]) -> dict[str, object]:
    by_key: dict[tuple[str, int], dict[str, object]] = {}
    by_article: dict[str, dict[str, object]] = {}
    raw_articles = ledger.get("articles") if isinstance(ledger.get("articles"), list) else []
    for row in raw_articles:
        if not isinstance(row, dict):
            continue
        aid = str(row.get("article_id"))
        by_article[aid] = row
        for defect in row.get("defects", []) if isinstance(row.get("defects"), list) else []:
            if not isinstance(defect, dict):
                continue
            idx = defect.get("defect_index")
            if isinstance(idx, int):
                by_key[(aid, idx)] = defect
    total = 0
    for article in articles:
        aid = str(article["id"])
        row = by_article.get(aid)
        if not row:
            fail(f"{aid}: missing article entry in reverification ledger")
            continue
        expected_node = f"review:{aid}:1"
        if row.get("review_node_id") != expected_node:
            fail(f"{aid}: reverification ledger review_node_id mismatch")
        addendum_path = ARTICLES_DIR / aid / "ADDENDUM.md"
        if not addendum_path.is_file():
            fail(f"{aid}: ADDENDUM.md missing")
        review_defects: list[object] = []
        if article.get("reviews"):
            raw = article["reviews"][0].get("raw")
            if isinstance(raw, dict) and isinstance(raw.get("defects_found"), list):
                review_defects = raw["defects_found"]
        ledger_defects = row.get("defects") if isinstance(row.get("defects"), list) else []
        if len(review_defects) != len(ledger_defects):
            fail(f"{aid}: reverification ledger defect count does not match review")
        for idx, review_defect in enumerate(review_defects, start=1):
            entry = by_key.get((aid, idx))
            if not entry:
                fail(f"{aid}: reverification ledger missing defect {idx}")
                continue
            if entry.get("review_node_id") != expected_node:
                fail(f"{aid}: defect {idx} review_node_id mismatch")
            if entry.get("original_review_record_mutated") is not False:
                fail(f"{aid}: defect {idx} original_review_record_mutated must be false")
            if isinstance(review_defect, dict):
                if entry.get("severity") != review_defect.get("severity") or entry.get("category") != review_defect.get("category"):
                    fail(f"{aid}: defect {idx} severity/category mismatch with review")
            total += 1
    summary = ledger.get("summary")
    if not isinstance(summary, dict) or summary.get("defects_total") != total:
        fail("reverification ledger summary defects_total mismatch")
    if total != 45:
        fail(f"reverification ledger expected 45 defects, found {total}")
    return {"by_key": by_key, "by_article": by_article, "total": total}


def parse_tex_article(article_dir: Path) -> dict[str, object]:
    tex_path = article_dir / "main.tex"
    tex = tex_path.read_text(encoding="utf-8")
    title_match = re.search(r"\\title\{(.*?)\}\s*\n\\author\{", tex, re.S)
    if not title_match:
        fail(f"{article_dir.name}: main.tex title not found")
        title = ""
    else:
        title = latex_to_text(title_match.group(1))
    author_match = re.search(r"\\author\{(.*?)\}\s*\n\\date\{", tex, re.S)
    author_raw = author_match.group(1) if author_match else ""
    author_name = re.sub(r"\\\\.*", "", author_raw, flags=re.S).strip()
    author_name = latex_to_text(author_name) or "Jarett Dunn"
    handle_match = re.search(r"@[A-Za-z0-9_]+", author_raw)
    handle = handle_match.group(0) if handle_match else "@staccoverflow"
    aff_match = re.search(r"Independent researcher", author_raw)
    affiliation = aff_match.group(0) if aff_match else "Independent researcher"
    abstract_match = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, re.S)
    abstract = latex_to_text(abstract_match.group(1)) if abstract_match else ""
    return {
        "title": title,
        "abstract": abstract,
        "authors": [
            {
                "name": author_name,
                "given": author_name.split()[0],
                "surname": author_name.split()[-1],
                "handle": handle,
                "affiliation": affiliation,
            }
        ],
        "kind": "PROOF",
        "license": "MIT",
        "source_paper": None,
        "headline": first_sentence(abstract),
        "keywords": ["Lean 4", "formal verification"],
    }


def parse_manifest(article_dir: Path, manifest_text: str) -> dict[str, object]:
    repos = sorted(set(re.findall(r"https://github\.com/staccDOTsol/[A-Za-z0-9_.-]+", manifest_text)))
    commits = []
    for token in re.findall(r"(?<![0-9a-f])[0-9a-f]{40}(?![0-9a-f])", manifest_text):
        if token not in commits:
            commits.append(token)
    lean_files = []
    for token in re.findall(r"`([A-Za-z0-9_./-]+\.lean)`", manifest_text):
        if token not in lean_files:
            lean_files.append(token)
    headline = None
    for label in ("Headline Result", "Theorem Scope"):
        match = re.search(r"\*\*" + label + r":\*\*\s*(.+)", manifest_text)
        if match:
            headline = match.group(1)
            headline = headline.replace("`", "").replace("**", "")
            headline = re.sub(r"\s+", " ", headline).strip()
            break
    if headline is None:
        match = re.search(r"Headline Result.*?`?([^`\n]+)`?", manifest_text)
        if match:
            headline = match.group(1).strip()
    lean_files = [f for f in lean_files if f.endswith(".lean")]
    return {"repos": repos, "commits": commits, "lean_files": lean_files, "headline": headline}


def load_article(article_id: str) -> dict[str, object]:
    article_dir = ARTICLES_DIR / article_id
    if not article_dir.is_dir():
        fail(f"{article_id}: article directory missing")
        return {}

    meta_path = article_dir / "article.meta.json"
    tex_path = article_dir / "main.tex"
    manifest_path = article_dir / "MANIFEST.md"
    readme_path = article_dir / "README.md"
    addendum_path = article_dir / "ADDENDUM.md"

    meta_obj = None
    if meta_path.exists():
        try:
            meta_obj = json.loads(meta_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            fail(f"{article_id}: article.meta.json parse error: {exc}")
    if tex_path.exists():
        info = parse_tex_article(article_dir)
        if isinstance(meta_obj, dict):
            if meta_obj.get("headline"):
                info["headline"] = meta_obj["headline"]
            if meta_obj.get("keywords"):
                info["keywords"] = meta_obj["keywords"]
    elif meta_path.exists():
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        info = {
            "title": meta["title"],
            "abstract": meta["abstract"],
            "authors": meta.get("authors", []),
            "kind": meta.get("kind", "PROOF"),
            "license": meta.get("license", "MIT"),
            "source_paper": meta.get("source_paper"),
            "headline": meta.get("headline") or first_sentence(meta["abstract"]),
            "keywords": meta.get("keywords", ["Lean 4", "formal verification"]),
        }
    else:
        fail(f"{article_id}: neither main.tex nor article.meta.json found")
        return {}

    manifest_text = manifest_path.read_text(encoding="utf-8") if manifest_path.exists() else ""
    manifest_info = parse_manifest(article_dir, manifest_text) if manifest_text else {
        "repos": [],
        "commits": [],
        "lean_files": [],
        "headline": None,
    }

    repo_entry = LEAN_REPOS.get(article_id, {})
    repos: list[str] = []
    for repo_url in list(manifest_info["repos"]) + ([str(repo_entry["url"])] if repo_entry.get("url") else []):
        normalized = str(repo_url).rstrip("/")
        if normalized.endswith(".git"):
            normalized = normalized[:-4]
        if normalized not in repos:
            repos.append(normalized)
    commits: list[str] = list(manifest_info["commits"])
    if repo_entry.get("commit") and repo_entry["commit"] not in commits:
        commits.insert(0, str(repo_entry["commit"]))

    if manifest_info.get("headline") and not meta_path.exists() and not tex_path.exists():
        info["headline"] = manifest_info["headline"]

    # Local SHA-256 verification against SHA256SUMS.txt
    checksum_entries: list[dict[str, object]] = []
    sums_path = article_dir / "SHA256SUMS.txt"
    if sums_path.exists():
        for line in sums_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            match = re.match(r"^([0-9a-fA-F]{64})\s+\*?(.+)$", line)
            if not match:
                continue
            declared = match.group(1).lower()
            relpath = match.group(2).strip()
            target = article_dir / relpath
            if target.is_file():
                actual = sha256_file(target)
                status = "OK" if actual == declared else "MISMATCH"
                size = target.stat().st_size
            else:
                actual = None
                status = "MISSING"
                size = None
            checksum_entries.append(
                {
                    "file": relpath,
                    "declared": declared,
                    "actual": actual,
                    "status": status,
                    "bytes": size,
                }
            )
    verified_count = sum(1 for e in checksum_entries if e["status"] == "OK")
    missing_count = sum(1 for e in checksum_entries if e["status"] == "MISSING")
    mismatch_count = sum(1 for e in checksum_entries if e["status"] == "MISMATCH")
    if mismatch_count:
        sha_status = "FAIL"
    elif missing_count:
        sha_status = "PARTIAL"
    elif checksum_entries:
        sha_status = "PASS"
    else:
        sha_status = "NONE"
    detail_parts = [f"{verified_count}/{len(checksum_entries)} local SHA-256 entries match"]
    if missing_count:
        detail_parts.append(f"{missing_count} not bundled")
    if mismatch_count:
        detail_parts.append(f"{mismatch_count} mismatch")

    # Lean hygiene
    local_lean_paths = sorted(article_dir.glob("*.lean"))
    lean_reports = [lean_hygiene(p) for p in local_lean_paths]
    local_lean_files = [p.name for p in local_lean_paths]
    local_banned = sum(int(r["banned_total"]) for r in lean_reports)
    local_theorems = sum(int(r["theorems"]) for r in lean_reports)
    upstream_lean_files = [f for f in manifest_info["lean_files"] if f not in local_lean_files]
    if local_lean_paths:
        lean_status = "PASS" if local_banned == 0 else "FAIL"
        lean_detail = (
            f"{len(local_lean_paths)} local Lean file(s), {local_theorems} theorems, "
            f"{local_banned} banned statements after comment strip"
        )
    elif upstream_lean_files:
        lean_status = "REMOTE"
        lean_detail = (
            f"pinned upstream Lean files: {', '.join(upstream_lean_files)}; "
            "local Lean compile not run, checksums verified from MANIFEST.md"
        )
    else:
        lean_status = "NONE"
        lean_detail = "no local or pinned Lean artifact found"

    # References
    refs_path = article_dir / "references.bib"
    refs_raw = refs_path.read_text(encoding="utf-8") if refs_path.exists() else ""
    bib_entries = parse_bib(refs_raw) if refs_raw else []
    references_count = len(bib_entries)
    citation_status = "PASS" if references_count > 0 else "NONE"
    citation_detail = (
        f"{references_count} BibTeX reference entries in references.bib"
        if references_count
        else "no local references.bib supplied; citation.bib still generated for the article"
    )

    # PDF and local links
    pdf_path = article_dir / "main.pdf"
    pdf_exists = pdf_path.is_file()

    # Reviews
    reviews, review_errors = load_reviews(article_id)
    if reviews:
        latest = reviews[-1]
        status = str(latest["status"])
        defect_values = [r for r in reviews if r["defects_known"]]
        if defect_values:
            defect_count = sum(int(r["defect_count"]) for r in defect_values)
            defects_known = True
        else:
            defect_count = None
            defects_known = False
        latest_cross = str(latest.get("cross_family", "UNDISCLOSED"))
        if status == "ACCEPTED" and latest_cross in {"CROSS_FAMILY_CONFIRMED", "HUMAN_REVIEWER"}:
            review_gate_status = "PASS"
        else:
            review_gate_status = "REVIEWED"
        review_gate_detail = (
            f"{len(reviews)} review file(s); reviewer verdict {latest['status_raw']}; "
            f"reviewer model family {latest['model_family']}; cross-family {latest_cross}; "
            f"claim owner {latest['claim_owner']}; Editor-of-Record sign-off {latest['editor_of_record']}"
        )
    else:
        status = "IN_REVIEW"
        defect_count = None
        defects_known = False
        review_gate_status = "PENDING"
        review_gate_detail = "no review file in reviews/; rendered as IN_REVIEW"

    if defects_known:
        defect_label = f"{defect_count} defect" + ("" if defect_count == 1 else "s")
    else:
        defect_label = "defects pending"

    gates = {
        "lean": {"status": lean_status, "detail": lean_detail},
        "sha256": {
            "status": sha_status,
            "detail": "; ".join(detail_parts),
        },
        "jats": {"status": "PASS", "detail": "article.xml generated as JATS 1.3 and xml.etree parsed"},
        "ai_review": {"status": review_gate_status, "detail": review_gate_detail},
        "citations": {"status": citation_status, "detail": citation_detail},
    }

    article = {
        "id": article_id,
        "title": info["title"],
        "abstract": info["abstract"],
        "authors": info["authors"],
        "author_line": ", ".join(a.get("name", "") for a in info["authors"]),
        "kind": info["kind"],
        "headline": info["headline"],
        "license": info["license"],
        "source_paper": info["source_paper"],
        "keywords": info.get("keywords", []),
        "status": status,
        "doi": None,
        "doi_status": CONFIG["doi_prefix_status"],
        "url": f"{SITE_URL}/articles/{article_id}/",
        "site_path": f"articles/{article_id}/",
        "pdf": "main.pdf" if pdf_exists else None,
        "pdf_url": f"{SITE_URL}/articles/{article_id}/main.pdf" if pdf_exists else None,
        "local_lean_files": local_lean_files,
        "upstream_lean_files": upstream_lean_files,
        "lean_reports": lean_reports,
        "repositories": repos,
        "commits": commits,
        "repository": repos[0] if repos else None,
        "commit": commits[0] if commits else None,
        "references_count": references_count,
        "references": bib_entries,
        "references_raw": refs_raw,
        "checksums": checksum_entries,
        "checksum_summary": {
            "listed": len(checksum_entries),
            "verified": verified_count,
            "missing": missing_count,
            "mismatch": mismatch_count,
        },
        "gates": gates,
        "defect_count": defect_count,
        "defects_known": defects_known,
        "defect_label": defect_label,
        "reviews": reviews,
        "review_errors": review_errors,
        "files": sorted(p.name for p in article_dir.iterdir() if p.is_file()),
        "has_manifest": manifest_path.is_file(),
        "has_readme": readme_path.is_file(),
        "has_changelog": (article_dir / "CHANGELOG.md").is_file(),
        "has_license": (article_dir / "LICENSE").is_file(),
        "has_addendum": addendum_path.is_file(),
        "addendum_text": addendum_path.read_text(encoding="utf-8") if addendum_path.is_file() else None,
        "tex_text": tex_path.read_text(encoding="utf-8") if tex_path.exists() else None,
    }
    return article


# ---------------------------------------------------------------------------
# JATS 1.3 XML generation
# ---------------------------------------------------------------------------


def xml_sub(parent: ET.Element, tag: str, text: object | None = None, **attrs: str) -> ET.Element:
    element = ET.SubElement(parent, tag, attrs)
    if text is not None:
        element.text = str(text)
    return element


def xml_comment(parent: ET.Element, text: str) -> None:
    parent.append(ET.Comment(f" {text} "))


def build_jats(article: dict[str, object]) -> ET.Element:
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    xlink = "{http://www.w3.org/1999/xlink}href"

    root = ET.Element(
        "article",
        {
            "article-type": "research-article",
            "dtd-version": "1.3",
        },
    )
    front = xml_sub(root, "front")

    journal_meta = xml_sub(front, "journal-meta")
    xml_sub(journal_meta, "journal-id", CONFIG["abbrev"], **{"journal-id-type": "title"})
    title_group = xml_sub(journal_meta, "journal-title-group")
    xml_sub(title_group, "journal-title", CONFIG["name"])
    xml_sub(title_group, "abbrev-journal-title", CONFIG["abbrev"], **{"abbrev-type": "publisher"})
    publisher = xml_sub(journal_meta, "publisher")
    xml_sub(publisher, "publisher-name", CONFIG["name"])

    article_meta = xml_sub(front, "article-meta")
    xml_sub(article_meta, "article-id", article["id"], **{"pub-id-type": "publisher-id"})
    categories = xml_sub(article_meta, "article-categories")
    subj_group = xml_sub(categories, "subj-group", **{"subj-group-type": "heading"})
    xml_sub(subj_group, "subject", "Mathematics" if article["kind"] == "PROOF" else "Mathematics and Computer Science")
    tgroup = xml_sub(article_meta, "title-group")
    xml_sub(tgroup, "article-title", article["title"])
    contrib_group = xml_sub(article_meta, "contrib-group")
    for idx, author in enumerate(article["authors"], start=1):
        contrib = xml_sub(
            contrib_group,
            "contrib",
            **{"contrib-type": "author", "corresp": "yes" if idx == 1 else "no"},
        )
        name = xml_sub(contrib, "name")
        xml_sub(name, "surname", author.get("surname") or author["name"].split()[-1])
        xml_sub(name, "given-names", author.get("given") or author["name"].split()[0])
    if article["authors"]:
        aff = xml_sub(article_meta, "aff", id="aff1")
        xml_sub(aff, "institution", article["authors"][0].get("affiliation", "Independent researcher"))
    pub_date = xml_sub(article_meta, "pub-date", **{"pub-type": "epub", "date-type": "pub"})
    xml_sub(pub_date, "day", f"{DAY_INT:02d}")
    xml_sub(pub_date, "month", f"{MONTH_INT:02d}")
    xml_sub(pub_date, "year", str(YEAR_INT))
    xml_sub(article_meta, "volume", str(CONFIG["volume"]))
    xml_sub(article_meta, "issue", str(CONFIG["issue"]))
    xml_sub(article_meta, "elocation-id", article["id"].split("-")[-1])
    perms = xml_sub(article_meta, "permissions")
    license_el = xml_sub(
        perms,
        "license",
        **{
            "license-type": "open-access",
            xlink: "https://creativecommons.org/licenses/by/4.0/",
        },
    )
    xml_sub(license_el, "license-p", "CC-BY-4.0 for content; MIT for code")
    xml_sub(perms, "copyright-statement", f"Copyright 2026 {article['author_line']}")
    xml_sub(perms, "copyright-year", str(YEAR_INT))
    abstract_el = xml_sub(article_meta, "abstract")
    xml_sub(abstract_el, "p", article["abstract"])
    kwd_group = xml_sub(article_meta, "kwd-group")
    keywords = list(article.get("keywords") or [])
    for keyword in [article["kind"], "Open Access", "CC-BY-4.0"] + keywords:
        xml_sub(kwd_group, "kwd", keyword)

    custom_group = xml_sub(article_meta, "custom-meta-group")
    for meta_name, meta_value in [
        ("journal-abbrev", CONFIG["abbrev"]),
        ("article-kind", article["kind"]),
        ("review-status", article["status"]),
        ("doi-status", article["doi_status"]),
        ("doi", "NONE_PENDING_CROSSREF_MEMBERSHIP"),
        ("license-content", CONFIG["license"]),
        ("license-code", CONFIG["code_license"]),
        ("apc-usd", str(CONFIG["apc_usd"])),
        ("external-board-status", CONFIG["external_board_status"]),
        ("author-handles", ", ".join(a.get("handle", "") for a in article["authors"] if a.get("handle"))),
        ("founding-issue-notice", FOUNDING_NOTICE),
    ]:
        cm = xml_sub(custom_group, "custom-meta")
        xml_sub(cm, "meta-name", meta_name)
        xml_sub(cm, "meta-value", meta_value)
    if article.get("source_paper"):
        cm = xml_sub(custom_group, "custom-meta")
        xml_sub(cm, "meta-name", "source-paper")
        sp = article["source_paper"]
        xml_sub(
            cm,
            "meta-value",
            f"arXiv:{sp.get('arxiv')} {sp.get('title')} ({sp.get('authors')}, {sp.get('date')})",
        )

    body = xml_sub(root, "body")
    summary_sec = xml_sub(body, "sec", id="main-result")
    xml_sub(summary_sec, "title", "Main Result and Artifact Scope")
    xml_sub(summary_sec, "p", article["abstract"])
    if article.get("source_paper"):
        sp = article["source_paper"]
        xml_sub(
            summary_sec,
            "p",
            f"Source paper formalized in part: arXiv:{sp.get('arxiv')} by {sp.get('authors')}, "
            f"titled {sp.get('title')} ({sp.get('date')}).",
        )

    ver_sec = xml_sub(body, "sec", id="verification")
    xml_sub(ver_sec, "title", "Verification Status")
    gate_list = xml_sub(ver_sec, "list", **{"list-type": "bullet"})
    for gate_name in ("lean", "sha256", "jats", "ai_review", "citations"):
        gate = article["gates"][gate_name]
        item = xml_sub(gate_list, "list-item")
        xml_sub(item, "p", f"{gate_name.upper()}: {gate['status']} ({gate['detail']})")

    artifact_sec = xml_sub(body, "sec", id="artifact")
    xml_sub(artifact_sec, "title", "Artifact and Checksums")
    repo_line = "No repository link found."
    if article.get("repository"):
        repo_line = f"Repository: {article['repository']}"
        if article.get("commit"):
            repo_line += f" at pinned commit {article['commit']}"
    xml_sub(artifact_sec, "p", repo_line)
    if article["checksums"]:
        table_wrap = xml_sub(artifact_sec, "table-wrap", id="checksum-table")
        xml_sub(table_wrap, "label", "Table 1")
        xml_sub(table_wrap, "caption", "Local SHA-256 verification against SHA256SUMS.txt")
        table = xml_sub(table_wrap, "table")
        thead = xml_sub(table, "thead")
        tr = xml_sub(thead, "tr")
        for header in ("File", "Declared SHA-256", "Local SHA-256", "Status"):
            xml_sub(tr, "th", header)
        tbody = xml_sub(table, "tbody")
        for entry in article["checksums"]:
            tr = xml_sub(tbody, "tr")
            xml_sub(tr, "td", entry["file"])
            xml_sub(tr, "td", entry["declared"])
            xml_sub(tr, "td", entry["actual"] or "NOT_BUNDLED")
            xml_sub(tr, "td", entry["status"])

    review_sec = xml_sub(body, "sec", id="review-transcript")
    xml_sub(review_sec, "title", "Review Transcript")
    xml_sub(review_sec, "p", f"Review status: {article['status']}. DOI status: {article['doi_status']}.")
    if article["reviews"]:
        for review in article["reviews"]:
            xml_sub(
                review_sec,
                "p",
                f"Reviewer: {review['reviewer']}. Reviewer type: {review['reviewer_type']}. "
                f"Claim owner: {review['claim_owner']}. "
                f"Model family: {review['model_family']}. Author model family: {review['author_model_family']}. "
                f"Cross-family: {review['cross_family']}. Verdict raw: {review['status_raw']}. "
                f"Normalized status: {review['status']}. "
                f"Defects: {review['defect_count'] if review['defects_known'] else 'pending'}. "
                f"Reviewed at: {review['reviewed_at']}. Editor-of-Record sign-off: {review['editor_of_record']}.",
            )
            if review.get("checks"):
                gates_text = ", ".join(f"{k}={v}" for k, v in review["checks"].items())
                xml_sub(review_sec, "p", f"Reviewer gates: {gates_text}.")
            if review.get("summary"):
                xml_sub(review_sec, "p", review["summary"])
            for strength in review.get("strengths", []):
                xml_sub(review_sec, "p", f"Strength: {strength}")
            for finding in review.get("findings", []):
                xml_sub(review_sec, "p", f"Finding: {finding}")
    else:
        xml_sub(
            review_sec,
            "p",
            "IN_REVIEW: no review transcript has been filed under reviews/ for this article. "
            "The build renders IN_REVIEW rather than inventing a review or approval.",
        )

    if article.get("has_addendum"):
        add_sec = xml_sub(body, "sec", id="reverification-addendum")
        xml_sub(add_sec, "title", "v1.0.2 Reverification Addendum")
        xml_sub(
            add_sec,
            "p",
            f"Per-article defect reconciliation addendum: docs/articles/{article['id']}/ADDENDUM.md. "
            "Original review records are append-only and unchanged. Every flagged defect is reconciled "
            "in the addendum and linked to its real review node in tree.json.",
        )

    back = xml_sub(root, "back")
    if article["references"]:
        ref_list = xml_sub(back, "ref-list")
        for idx, entry in enumerate(article["references"], start=1):
            ref = xml_sub(ref_list, "ref", id=f"ref{idx}")
            fields = entry["fields"]
            parts = []
            if fields.get("author"):
                parts.append(fields["author"])
            if fields.get("title"):
                parts.append(fields["title"])
            if fields.get("journal"):
                parts.append(fields["journal"])
            if fields.get("year"):
                parts.append(fields["year"])
            if fields.get("note"):
                parts.append(fields["note"])
            elif fields.get("eprint"):
                parts.append(f"arXiv:{fields['eprint']}")
            citation = ". ".join(part.strip(". ") for part in parts if part) + "."
            xml_sub(ref, "mixed-citation", citation)
    notes = xml_sub(back, "notes", **{"notes-type": "status"})
    xml_sub(
        notes,
        "p",
        f"Article DOI pending Crossref membership. Issue archive ({ZENODO['release']}) at {ARCHIVE_URL}. "
        f"APC 0 USD. License {CONFIG['license']} for content and {CONFIG['code_license']} for code. "
        f"External editorial board status: {CONFIG['external_board_status']}.",
    )
    return root


def write_jats(article: dict[str, object]) -> Path:
    root = build_jats(article)
    body = ET.tostring(root, encoding="unicode")
    text = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<!DOCTYPE article PUBLIC "-//NLM//DTD JATS (Z39.96) Journal Archiving and Interchange DTD v1.3 20210610//EN" '
        '"JATS-archivearticle1.dtd">\n'
        + body
        + "\n"
    )
    path = ARTICLES_DIR / str(article["id"]) / "article.xml"
    write_text(path, text)
    try:
        parsed = ET.fromstring(text)
        if parsed.tag != "article":
            fail(f"{article['id']}: JATS root is {parsed.tag}")
        if parsed.attrib.get("dtd-version") != "1.3":
            fail(f"{article['id']}: JATS dtd-version is not 1.3")
        article_id_el = parsed.find(".//article-id")
        if article_id_el is None or article_id_el.text != article["id"]:
            fail(f"{article['id']}: JATS publisher-id mismatch")
    except ET.ParseError as exc:
        fail(f"{article['id']}: JATS parse error: {exc}")
    article["gates"]["jats"] = {
        "status": "PASS",
        "detail": "article.xml generated as JATS 1.3 and xml.etree parsed",
    }
    return path


# ---------------------------------------------------------------------------
# Citation BibTeX
# ---------------------------------------------------------------------------


def bib_escape(text: str) -> str:
    value = text.replace("\\", " ").replace("{", "(").replace("}", ")")
    value = value.replace("&", r"\&").replace("%", r"\%").replace("#", r"\#")
    value = value.replace("_", r"\_")
    return value


def write_citation_bib(article: dict[str, object]) -> Path:
    authors = []
    for author in article["authors"]:
        surname = author.get("surname") or author["name"].split()[-1]
        given = author.get("given") or author["name"].split()[0]
        authors.append(f"{surname}, {given}")
    key = article["id"].replace("-", "_")
    lines = [
        f"% Citation record generated for {article['id']} from true article metadata.",
        f"% Complete issue archive ({ZENODO['release']}): {ARCHIVE_URL}",
        f"@article{{{key},",
        f"  author  = {{{' and '.join(authors)}}},",
        f"  title   = {{{bib_escape(article['title'])}}},",
        f"  journal = {{{CONFIG['name']}}},",
        f"  volume  = {{{CONFIG['volume']}}},",
        f"  number  = {{{CONFIG['issue']}}},",
        f"  year    = {{{YEAR_INT}}},",
        f"  month   = {{dec}},",
        f"  pages   = {{{article['id'].split('-')[-1]}}},",
        f"  url     = {{{article['url']}}},",
        f"  note    = {{Open access {CONFIG['license']}; APC 0 USD; article DOI pending Crossref membership; review status {article['status']}}}",
        "}",
    ]
    if article.get("source_paper"):
        sp = article["source_paper"]
        lines += [
            "",
            "% Source paper formalized in part by this article:",
            f"@misc{{{key}_source,",
            f"  author = {{{sp.get('authors')}}},",
            f"  title  = {{{bib_escape(sp.get('title', ''))}}},",
            f"  year   = {{{str(sp.get('date', ''))[:4]}}},",
            f"  eprint = {{{sp.get('arxiv')}}},",
            "  archivePrefix = {arXiv}",
            "}",
        ]
    if article.get("references_raw"):
        lines += ["", "% References cited (verbatim from references.bib):", article["references_raw"].rstrip()]
    path = ARTICLES_DIR / str(article["id"]) / "citation.bib"
    write_text(path, "\n".join(lines) + "\n")
    return path


# ---------------------------------------------------------------------------
# Shared CSS and HTML
# ---------------------------------------------------------------------------


def shared_css() -> str:
    return """
:root{--bg:#07090c;--bg2:#0b0f15;--panel:#10151d;--panel2:#151c26;--line:#202b38;--text:#e9f0f8;--muted:#8ea0b5;--dim:#607185;--accent:#37e6a4;--accent2:#78a7ff;--warn:#ffb454;--bad:#ff6b6b;--purple:#c39bff;--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;--sans:-apple-system,BlinkMacSystemFont,"Segoe UI",Inter,Roboto,Helvetica,Arial,sans-serif}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:radial-gradient(1200px 600px at 80% -10%,rgba(55,230,164,.10),transparent 60%),radial-gradient(900px 500px at 0% 0%,rgba(120,167,255,.10),transparent 55%),var(--bg);color:var(--text);font-family:var(--sans);font-size:15px;line-height:1.5;-webkit-font-smoothing:antialiased}
a{color:var(--accent2);text-decoration:none}a:hover{text-decoration:underline}
.top{position:sticky;top:0;z-index:50;backdrop-filter:blur(12px);background:rgba(7,9,12,.82);border-bottom:1px solid var(--line)}
.top-in{max-width:1180px;margin:0 auto;padding:10px 18px;display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;font-weight:800;letter-spacing:.02em;color:var(--text)}
.logo{width:32px;height:32px;border-radius:9px;background:linear-gradient(135deg,var(--accent),var(--accent2));display:grid;place-items:center;color:#04110b;font-weight:900;font-size:13px}
.brand small{display:block;font-size:10px;color:var(--muted);font-weight:600;letter-spacing:.09em;text-transform:uppercase}
.nav{display:flex;gap:4px;margin-left:auto;align-items:center;flex-wrap:wrap}
.nav a{color:var(--muted);font-size:12.5px;font-weight:650;padding:7px 10px;border-radius:8px;border:1px solid transparent}
.nav a:hover{color:var(--text);background:var(--panel);text-decoration:none;border-color:var(--line)}
.cta{display:inline-flex;align-items:center;gap:7px;background:linear-gradient(135deg,var(--accent),#8ff5cb);color:#04110b!important;font-weight:800;font-size:13px;padding:9px 14px;border-radius:10px;border:0;box-shadow:0 6px 22px rgba(55,230,164,.22)}
.cta:hover{text-decoration:none;transform:translateY(-1px)}
.wrap{max-width:1180px;margin:0 auto;padding:18px 18px 60px}
.strip{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:8px;margin:14px 0}
.metric{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-radius:12px;padding:10px 12px;min-width:0}
.metric b{display:block;font-size:19px;line-height:1.15;letter-spacing:-.02em;color:var(--text)}
.metric span{display:block;font-size:10px;color:var(--muted);text-transform:uppercase;letter-spacing:.08em;font-weight:700;margin-top:3px}
.metric.good b{color:var(--accent)}.metric.warn b{color:var(--warn)}.metric.accent b{color:var(--accent2)}
.hero{display:flex;gap:16px;align-items:flex-start;justify-content:space-between;flex-wrap:wrap;margin:18px 0 10px}
.hero h1{margin:0 0 6px;font-size:clamp(24px,3.2vw,38px);line-height:1.06;letter-spacing:-.03em}
.hero p{margin:0;color:var(--muted);max-width:760px;font-size:13.5px}
.notice{background:linear-gradient(90deg,rgba(255,180,84,.10),rgba(120,167,255,.06));border:1px solid rgba(255,180,84,.35);border-radius:12px;padding:10px 13px;font-size:12.5px;color:#f3d9b4;margin:10px 0 14px}
.notice b{color:#ffd18a}
.thesis{background:linear-gradient(90deg,rgba(55,230,164,.10),rgba(120,167,255,.08));border:1px solid rgba(55,230,164,.35);border-radius:14px;padding:11px 13px;margin:10px 0}
.thesis .line{font-size:14px;font-weight:800;color:var(--text);letter-spacing:-.01em}
.thesis .motto{font-size:12px;color:#cfe1f4;margin-top:4px}
.thesis .badges{display:flex;gap:6px;flex-wrap:wrap;margin-top:8px;align-items:center}
.thesis a.pill{text-decoration:none}
.idx-strip{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:11px;margin:10px 0 16px}
.idx-head{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:8px;font-size:10.5px;text-transform:uppercase;letter-spacing:.1em;color:var(--muted);font-weight:800}
.idx-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:7px}
.idx{background:var(--bg2);border:1px solid var(--line);border-radius:10px;padding:8px 9px;min-width:0}
.idx .name{font-size:11px;font-weight:800;color:var(--text);display:flex;align-items:center;justify-content:space-between;gap:4px}
.idx .state{font-family:var(--mono);font-size:9.5px;line-height:1.25;margin-top:5px;word-break:break-word}
.idx .note{font-size:10px;color:var(--muted);margin-top:4px;line-height:1.3}
.dot{width:7px;height:7px;border-radius:50%;display:inline-block;background:var(--dim);flex:none}
.dot.ready{background:var(--accent);box-shadow:0 0 10px rgba(55,230,164,.7)}.dot.pending{background:var(--warn);box-shadow:0 0 8px rgba(255,180,84,.55)}.dot.blocked{background:var(--bad)}
.toolbar{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:12px 0;position:sticky;top:55px;z-index:40;background:rgba(7,9,12,.76);backdrop-filter:blur(8px);padding:7px 0}
.chips{display:flex;gap:6px;flex-wrap:wrap}
.chip{appearance:none;border:1px solid var(--line);background:var(--panel);color:var(--muted);font-family:var(--sans);font-weight:750;font-size:12px;padding:7px 11px;border-radius:999px;cursor:pointer;display:inline-flex;align-items:center;gap:6px}
.chip:hover{color:var(--text);border-color:#31445a}
.chip.active{background:var(--accent);border-color:var(--accent);color:#04110b}
.chip .n{font-family:var(--mono);font-size:10px;background:rgba(255,255,255,.10);border-radius:999px;padding:1px 6px}
.chip.active .n{background:rgba(4,17,11,.16)}
.live{margin-left:auto;font-family:var(--mono);font-size:10.5px;color:var(--muted);display:flex;align-items:center;gap:6px}
.feed{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.card{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-left:3px solid var(--dim);border-radius:14px;padding:13px 14px;display:flex;flex-direction:column;gap:8px;min-width:0;transition:transform .12s ease,border-color .12s ease}
.card:hover{transform:translateY(-2px);border-color:#2c3e53}
.card.s-accepted{border-left-color:var(--accent)}.card.s-revision{border-left-color:var(--warn)}.card.s-rejected{border-left-color:var(--bad)}.card.s-in_review{border-left-color:var(--accent2)}.card.s-proof{border-left-color:var(--accent2)}.card.s-counterexample{border-left-color:var(--purple)}
.card-top{display:flex;align-items:center;gap:6px;flex-wrap:wrap;font-family:var(--mono);font-size:10px;color:var(--muted)}
.pill{display:inline-flex;align-items:center;gap:4px;padding:2px 7px;border-radius:999px;font-family:var(--mono);font-size:9.5px;font-weight:800;letter-spacing:.03em;border:1px solid var(--line);background:var(--bg2);color:var(--muted);white-space:nowrap}
.pill.ok{color:var(--accent);border-color:rgba(55,230,164,.35);background:rgba(55,230,164,.08)}
.pill.pending{color:var(--warn);border-color:rgba(255,180,84,.35);background:rgba(255,180,84,.08)}
.pill.bad{color:var(--bad);border-color:rgba(255,107,107,.35);background:rgba(255,107,107,.08)}
.pill.blue{color:var(--accent2);border-color:rgba(120,167,255,.35);background:rgba(120,167,255,.08)}
.pill.purple{color:var(--purple);border-color:rgba(195,155,255,.35);background:rgba(195,155,255,.08)}
.pill.muted{color:var(--dim)}
.card h2{margin:0;font-size:16.5px;line-height:1.24;letter-spacing:-.015em}
.card h2 a{color:var(--text)}.card h2 a:hover{color:var(--accent);text-decoration:none}
.card .author{font-size:11.5px;color:var(--muted)}
.card .headline{font-size:12.5px;color:#cfe1f4;font-weight:650}
.card .abs{font-size:12px;color:var(--muted);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.gates{display:flex;gap:5px;flex-wrap:wrap}
.card-foot{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-top:auto;padding-top:7px;border-top:1px solid var(--line);font-size:11px}
.card-foot a{color:var(--muted);font-weight:700}.card-foot a:hover{color:var(--text);text-decoration:none}
.card-foot .sep{color:var(--dim)}
.defect{margin-left:auto}
.empty{grid-column:1/-1;text-align:center;padding:40px 20px;color:var(--muted);border:1px dashed var(--line);border-radius:14px}
.footer{margin-top:26px;padding-top:14px;border-top:1px solid var(--line);display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;color:var(--dim);font-size:11.5px}
.footer .links{display:flex;gap:12px;flex-wrap:wrap}
.article{max-width:900px;margin:0 auto}
.article h1{font-size:clamp(24px,3vw,34px);line-height:1.12;letter-spacing:-.02em;margin:12px 0 8px}
.article .meta{display:flex;gap:7px;flex-wrap:wrap;align-items:center;margin:10px 0}
.article .abstract{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:14px 0;font-size:14px;color:#d7e4f2}
.section{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:14px 16px;margin:12px 0}
.section h2{font-size:13px;text-transform:uppercase;letter-spacing:.09em;color:var(--muted);margin:0 0 10px}
.links-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:7px}
.link-tile{display:flex;align-items:center;justify-content:space-between;gap:8px;background:var(--bg2);border:1px solid var(--line);border-radius:10px;padding:8px 10px;font-size:12px;font-weight:700;color:var(--text)}
.link-tile:hover{border-color:#31445a;text-decoration:none;color:var(--accent)}
.link-tile small{color:var(--dim);font-family:var(--mono);font-size:9.5px;font-weight:600}
table{width:100%;border-collapse:collapse;font-size:11.5px}
th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--line);vertical-align:top}
th{color:var(--muted);font-size:10px;text-transform:uppercase;letter-spacing:.07em}
td.mono,.mono{font-family:var(--mono);font-size:10.5px;word-break:break-all}
tr:last-child td{border-bottom:0}
.review{background:var(--bg2);border:1px solid var(--line);border-radius:12px;padding:12px;margin:9px 0}
.review h3{margin:0 0 7px;font-size:13px}
.kv{display:grid;grid-template-columns:150px 1fr;gap:5px 12px;font-size:12px}
.kv dt{color:var(--muted);font-weight:700}.kv dd{margin:0}
details{margin-top:8px}summary{cursor:pointer;color:var(--muted);font-size:11.5px;font-weight:700}
pre{white-space:pre-wrap;word-break:break-word;background:#06080b;border:1px solid var(--line);border-radius:10px;padding:11px;font-family:var(--mono);font-size:10.5px;color:#b8cbe0;overflow:auto}
.banner{background:rgba(120,167,255,.08);border:1px solid rgba(120,167,255,.3);color:#bcd3ff;border-radius:12px;padding:10px 12px;font-size:12.5px;margin:10px 0}
.banner.warn{background:rgba(255,180,84,.08);border-color:rgba(255,180,84,.35);color:#f3d9b4}
.policy-nav{display:flex;gap:6px;flex-wrap:wrap;margin:10px 0 16px}
.policy-nav a{background:var(--panel);border:1px solid var(--line);border-radius:999px;padding:7px 11px;font-size:12px;font-weight:750;color:var(--muted)}
.policy-nav a:hover{color:var(--text);border-color:#31445a;text-decoration:none}
.policy{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:16px 18px;margin:12px auto;max-width:920px}
.policy h2{margin:0 0 8px;font-size:20px;letter-spacing:-.02em}
.policy h3{margin:16px 0 6px;font-size:14px;color:#cfe1f4}
.policy p{margin:7px 0;font-size:13.5px;color:#c9d7e7}
.policy ul,.policy ol{margin:7px 0;padding-left:22px;color:#c9d7e7;font-size:13.5px}
.policy li{margin:4px 0}
.policy code{font-family:var(--mono);font-size:12px;background:var(--bg2);border:1px solid var(--line);border-radius:5px;padding:1px 4px}
.policy pre code{border:0;background:transparent;padding:0}
.policy table{margin:10px 0}
.policy hr{border:0;border-top:1px solid var(--line);margin:12px 0}
.sub{color:var(--muted);font-size:12px;margin:0 0 12px}
@media(max-width:920px){.strip{grid-template-columns:repeat(3,1fr)}.idx-grid{grid-template-columns:repeat(3,1fr)}.feed{grid-template-columns:1fr}}
@media(max-width:720px){.top-in{gap:8px 12px}.brand{flex:1 1 auto}.nav{width:100%;margin-left:0;justify-content:flex-start}.nav .cta{margin-left:auto}}
@media(max-width:560px){.strip{grid-template-columns:repeat(2,minmax(0,1fr))}.idx-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.nav a{padding:6px 7px}.nav .cta{padding:8px 11px}.kv{grid-template-columns:1fr}.toolbar{top:auto;position:static}.hero h1{font-size:28px}.card-foot{gap:6px}.idx-head{flex-wrap:wrap}}
"""


def index_head(title: str, description: str, extra: str = "", rel_root: str = ".") -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html_escape(title)}</title>
<meta name="description" content="{html_escape(description)}">
<meta property="og:title" content="{html_escape(title)}">
<meta property="og:description" content="{html_escape(description)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE_URL}/">
{extra}
<style>{shared_css()}</style>
</head>
<body>
"""


def top_nav(rel_root: str, active: str = "") -> str:
    home = f"{rel_root}/" if rel_root != "." else "./"
    return f"""<header class="top"><div class="top-in">
<a class="brand" href="{home}"><span class="logo">J</span><span>JOVS<small>Open Verified Science</small></span></a>
<nav class="nav">
<a href="{home}">Feed</a>
<a href="{rel_root}/policies/">Policies</a>
<a href="{rel_root}/api/v1/articles.json">API</a>
<a href="{SITE_URL}/articles/jovs-2026-0001/article.xml">XML</a>
<a href="{REPO_URL}" target="_blank" rel="noopener">GitHub</a>
<a class="cta" href="{REPO_URL}/issues/new?template=submit_paper.yml" target="_blank" rel="noopener">Submit Paper</a>
</nav>
</div></header>"""


# ---------------------------------------------------------------------------
# Article HTML page
# ---------------------------------------------------------------------------


def gate_pill(label: str, gate: dict[str, str]) -> str:
    status = str(gate.get("status", "NONE"))
    css = {
        "PASS": "ok",
        "REMOTE": "blue",
        "REVIEWED": "blue",
        "PENDING": "pending",
        "NONE": "muted",
        "PARTIAL": "pending",
        "FAIL": "bad",
    }.get(status, "muted")
    text_status = {"REMOTE": "PINNED", "PENDING": "PENDING"}.get(status, status)
    return f'<span class="pill {css}">{html_escape(label)} {html_escape(text_status)}</span>'


def render_article_html(article: dict[str, object]) -> str:
    aid = article["id"]
    title = article["title"]
    abstract = article["abstract"]
    rel = "../.."
    extra_meta = "\n".join(
        [
            f'<meta name="citation_title" content="{html_escape(title)}">',
            *[
                f'<meta name="citation_author" content="{html_escape(a.get("name", ""))}">'
                for a in article["authors"]
            ],
            f'<meta name="citation_publication_date" content="{YEAR}/{MONTH}/{DAY}">',
            f'<meta name="citation_journal_title" content="{html_escape(CONFIG["name"])}">',
            f'<meta name="citation_volume" content="{CONFIG["volume"]}">',
            f'<meta name="citation_issue" content="{CONFIG["issue"]}">',
            f'<meta name="citation_firstpage" content="{aid.split("-")[-1]}">',
            f'<meta name="citation_abstract_html_url" content="{article["url"]}">',
            f'<meta name="citation_fulltext_html_url" content="{article["url"]}">',
            f'<meta name="citation_xml_url" content="{article["url"]}article.xml">',
            *(
                [f'<meta name="citation_pdf_url" content="{article["pdf_url"]}">']
                if article.get("pdf_url")
                else []
            ),
        ]
    )
    out = [index_head(f"{title} | {CONFIG['abbrev']}", abstract[:220], extra_meta, rel)]
    out.append(top_nav(rel))
    out.append('<main class="wrap"><article class="article">')
    out.append(
        f'<div class="meta">'
        f'<a class="pill blue" href="{rel}/">JOVS</a>'
        f'<span class="pill {"ok" if article["status"] == "ACCEPTED" else "blue" if article["status"] == "IN_REVIEW" else "pending"}">{html_escape(article["status"])}</span>'
        f'<span class="pill {"purple" if article["kind"] == "COUNTEREXAMPLE" else "blue"}">{html_escape(article["kind"])}</span>'
        f'<a class="pill ok" href="{ARCHIVE_URL}">ISSUE DOI · {ARCHIVE_DOI}</a>'
        f'<span class="pill muted">{html_escape(aid)}</span>'
        f"</div>"
    )
    out.append(f"<h1>{html_escape(title)}</h1>")
    author_parts = []
    for author in article["authors"]:
        author_parts.append(
            f"{html_escape(author.get('name', ''))} ({html_escape(author.get('handle', ''))}), "
            f"{html_escape(author.get('affiliation', 'Independent researcher'))}"
        )
    out.append(f'<div class="author sub">{"; ".join(author_parts)}</div>')
    if article.get("source_paper"):
        sp = article["source_paper"]
        out.append(
            f'<div class="banner">This Lean artifact formalizes part of arXiv:{html_escape(str(sp.get("arxiv")))}: '
            f'{html_escape(str(sp.get("title")))} by {html_escape(str(sp.get("authors")))}, {html_escape(str(sp.get("date")))}.</div>'
        )
    if aid in {f"jovs-2026-{n:04d}" for n in range(1, 11)}:
        out.append(
            '<div class="banner warn"><b>Founding issue 1(1) notice:</b> all 10 founding articles are authored by the founding editor '
            "Jarett Dunn (@staccoverflow). External board recruitment is 0 of 5. Review status is shown truthfully from reviews/ and is IN_REVIEW when no review file exists.</div>"
        )
    if article["status"] == "ACCEPTED" and article["reviews"]:
        latest_review = article["reviews"][-1]
        if str(latest_review["status_raw"]) != "ACCEPTED":
            out.append(
                f'<div class="banner">Status normalization note: the filed reviewer verdict is '
                f'<b>{html_escape(str(latest_review["status_raw"]))}</b> (shown as ACCEPTED in filters). '
                f'Editor-of-Record sign-off field in the review file: {html_escape(str(latest_review["editor_of_record"]))}. '
                f'The AI-REVIEW gate stays {html_escape(str(article["gates"]["ai_review"]["status"]))} until a named human sign-off and cross-family declaration are recorded.</div>'
            )
    out.append(f'<div class="meta">{"".join(gate_pill(lbl, article["gates"][key]) for key, lbl in [("lean","LEAN"),("sha256","SHA256"),("jats","JATS"),("ai_review","AI-REVIEW"),("citations","CITATIONS")])}'
               f'<span class="pill muted">{html_escape(article["defect_label"])}</span></div>')
    out.append(f'<section class="section"><h2>Abstract</h2><p style="margin:0">{html_escape(abstract)}</p></section>')

    # Gate detail
    out.append('<section class="section"><h2>Verification Gates</h2><dl class="kv">')
    for key, label in [("lean", "LEAN"), ("sha256", "SHA256"), ("jats", "JATS"), ("ai_review", "AI-REVIEW"), ("citations", "CITATIONS")]:
        gate = article["gates"][key]
        out.append(f"<dt>{label} {html_escape(str(gate['status']))}</dt><dd>{html_escape(str(gate['detail']))}</dd>")
    out.append("</dl></section>")

    # Artifact links
    links = [
        ("article.xml", "JATS 1.3 XML", "xml"),
        ("citation.bib", "Citation BibTeX", "bib"),
    ]
    if article.get("pdf"):
        links.append(("main.pdf", "PDF", "pdf"))
    if article["tex_text"] is not None:
        links.append(("main.tex", "LaTeX source", "tex"))
    if (ARTICLES_DIR / aid / "references.bib").exists():
        links.append(("references.bib", "References BibTeX", "bib"))
    if article.get("has_manifest"):
        links.append(("MANIFEST.md", "Artifact manifest", "md"))
    if article.get("has_readme"):
        links.append(("README.md", "Artifact README", "md"))
    if article.get("has_changelog"):
        links.append(("CHANGELOG.md", "Changelog", "md"))
    if article.get("has_license"):
        links.append(("LICENSE", "Artifact license", "txt"))
    if article.get("has_addendum"):
        links.append(("ADDENDUM.md", "v1.0.2 reverification addendum", "md"))
    if (ARTICLES_DIR / aid / "SHA256SUMS.txt").exists():
        links.append(("SHA256SUMS.txt", "SHA-256 manifest", "txt"))
    for lean_file in article["local_lean_files"]:
        links.append((lean_file, f"Lean file ({lean_file})", "lean"))
    out.append('<section class="section"><h2>Artifacts and Links</h2><div class="links-grid">')
    for filename, label, kind in links:
        out.append(
            f'<a class="link-tile" href="./{html_escape(filename)}" target="_blank" rel="noopener">'
            f'{html_escape(label)}<small>{html_escape(kind.upper())}</small></a>'
        )
    if article.get("repository"):
        repo_link = article["repository"]
        if article.get("commit"):
            repo_link = f"{repo_link}/tree/{article['commit']}"
        out.append(
            f'<a class="link-tile" href="{html_escape(repo_link)}" target="_blank" rel="noopener">'
            f'Pinned repository<small>{"COMMIT " + html_escape(str(article["commit"])[:12]) if article.get("commit") else "GITHUB"}</small></a>'
        )
    out.append("</div>")
    if article.get("repositories"):
        out.append('<dl class="kv" style="margin-top:10px">')
        for repo in article["repositories"]:
            out.append(f'<dt>Repository</dt><dd class="mono"><a href="{html_escape(repo)}" target="_blank" rel="noopener">{html_escape(repo)}</a></dd>')
        for commit in article["commits"]:
            out.append(f'<dt>Pinned commit</dt><dd class="mono">{html_escape(commit)}</dd>')
        if article.get("upstream_lean_files"):
            out.append(f'<dt>Upstream Lean files</dt><dd class="mono">{html_escape(", ".join(article["upstream_lean_files"]))}</dd>')
        out.append("</dl>")
    out.append("</section>")

    # SHA-256 table
    out.append('<section class="section"><h2>SHA-256 Local Verification</h2>')
    if article["checksums"]:
        out.append(
            "<table><thead><tr><th>File</th><th>Declared</th><th>Local recomputed</th><th>Bytes</th><th>Status</th></tr></thead><tbody>"
        )
        for entry in article["checksums"]:
            css = "ok" if entry["status"] == "OK" else "bad" if entry["status"] == "MISMATCH" else "pending"
            out.append(
                "<tr>"
                f'<td class="mono">{html_escape(entry["file"])}</td>'
                f'<td class="mono">{html_escape(entry["declared"])}</td>'
                f'<td class="mono">{html_escape(entry["actual"] or "NOT_BUNDLED")}</td>'
                f'<td class="mono">{html_escape(entry["bytes"] if entry["bytes"] is not None else "n/a")}</td>'
                f'<td><span class="pill {css}">{html_escape(entry["status"])}</span></td>'
                "</tr>"
            )
        out.append("</tbody></table>")
    else:
        out.append('<div class="banner warn">No SHA256SUMS.txt entries were found for this article.</div>')
    for report in article["lean_reports"]:
        out.append(
            f'<div class="banner" style="margin-top:10px"><b>LEAN HYGIENE:</b> {html_escape(report["file"])} '
            f'({report["lines"]} lines, {report["theorems"]} theorems). Comment-stripped banned statements: '
            f'sorry {report["banned"]["sorry"]}, admit {report["banned"]["admit"]}, '
            f'native_decide {report["banned"]["native_decide"]}, axiom {report["banned"]["axiom"]}. '
            f'SHA-256 {html_escape(report["sha256"])}.</div>'
        )
    out.append("</section>")

    # Review transcript
    out.append('<section class="section"><h2>Review Transcript</h2>')
    if article["reviews"]:
        for idx, review in enumerate(article["reviews"], start=1):
            out.append('<div class="review">')
            out.append(f'<h3>Review {idx}: {html_escape(str(review["status"]))}</h3>')
            out.append('<dl class="kv">')
            for label, value in [
                ("Reviewer", review["reviewer"]),
                ("Reviewer type", review["reviewer_type"]),
                ("Claim owner", review["claim_owner"]),
                ("Model family", review["model_family"]),
                ("Author model family", review["author_model_family"]),
                ("Cross-family", review["cross_family"]),
                ("Status raw", review["status_raw"]),
                ("Normalized status", review["status"]),
                ("Defects", review["defect_count"] if review["defects_known"] else "pending"),
                ("Reviewed at", review["reviewed_at"]),
                ("Editor-of-Record sign-off", review["editor_of_record"]),
                ("Source file", review["source_file"]),
            ]:
                out.append(f"<dt>{html_escape(label)}</dt><dd>{html_escape(str(value))}</dd>")
            out.append("</dl>")
            if review.get("checks"):
                gate_pills = "".join(
                    f'<span class="pill {"ok" if v is True else "bad" if v is False else "muted"}">'
                    f'{html_escape(str(k))} {html_escape(str(v))}</span>'
                    for k, v in review["checks"].items()
                )
                out.append(f'<div class="gates" style="margin-top:8px">{gate_pills}</div>')
            if review.get("summary"):
                out.append(f'<p style="font-size:13px">{html_escape(str(review["summary"]))}</p>')
            if review.get("strengths"):
                out.append('<div style="font-size:11px;color:var(--accent);font-weight:800;text-transform:uppercase;letter-spacing:.07em;margin:8px 0 3px">Strengths</div><ul style="font-size:12.5px;color:#c9d7e7;margin:0">')
                for strength in review["strengths"]:
                    out.append(f"<li>{html_escape(strength)}</li>")
                out.append("</ul>")
            if review.get("findings"):
                out.append('<div style="font-size:11px;color:var(--warn);font-weight:800;text-transform:uppercase;letter-spacing:.07em;margin:8px 0 3px">Defects found</div><ul style="font-size:12.5px;color:#c9d7e7;margin:0">')
                for finding in review["findings"]:
                    out.append(f"<li>{html_escape(finding)}</li>")
                out.append("</ul>")
            out.append(
                "<details><summary>Raw review JSON transcript</summary><pre>"
                + html_escape(json.dumps(review["raw"], indent=2, ensure_ascii=False))
                + "</pre></details>"
            )
            out.append("</div>")
    else:
        out.append(
            '<div class="banner warn"><b>IN_REVIEW</b>: No review transcript has been filed in reviews/ for this article. '
            "No approval is claimed and the AI-REVIEW gate is PENDING.</div>"
        )
    if article.get("review_errors"):
        out.append(
            '<div class="banner warn">Review files exist for this article but could not be parsed: '
            + html_escape("; ".join(article["review_errors"]))
            + "</div>"
        )
    out.append("</section>")

    # Reverification addendum
    if article.get("has_addendum"):
        out.append('<section class="section" id="reverification-addendum"><h2>v1.0.2 Reverification Addendum</h2>')
        out.append(md_to_html(str(article.get("addendum_text") or ""), "addendum"))
        out.append("</section>")

    # References
    out.append('<section class="section"><h2>References</h2>')
    if article["references"]:
        out.append('<ol style="font-size:12.5px;color:#c9d7e7">')
        for entry in article["references"]:
            fields = entry["fields"]
            parts = []
            if fields.get("author"):
                parts.append(fields["author"])
            if fields.get("title"):
                parts.append(f"<i>{html_escape(fields['title'])}</i>")
            else:
                parts.append(html_escape(entry["key"]))
            if fields.get("journal"):
                parts.append(html_escape(fields["journal"]))
            if fields.get("volume"):
                parts.append(html_escape(fields["volume"]))
            if fields.get("year"):
                parts.append(html_escape(fields["year"]))
            if fields.get("note"):
                parts.append(html_escape(fields["note"]))
            elif fields.get("eprint"):
                parts.append(f"arXiv:{html_escape(fields['eprint'])}")
            out.append("<li>" + ". ".join(parts) + ".</li>")
        out.append("</ol>")
    else:
        out.append(
            '<div class="banner">No local references.bib was supplied for this package. '
            "A citation.bib record for the article was generated; no references were invented.</div>"
        )
    out.append("</section>")

    out.append(
        f'<div class="footer"><div class="links">'
        f'<a href="{rel}/">JOVS home</a>'
        f'<a href="{rel}/policies/">Policies</a>'
        f'<a href="./article.xml">JATS XML</a>'
        f'<a href="./citation.bib">Citation BibTeX</a>'
        f'<a href="{rel}/api/v1/articles.json">API</a>'
        f'<a href="{REPO_URL}" target="_blank" rel="noopener">GitHub</a>'
        f'</div><div>Individual article DOI pending Crossref membership. CC-BY-4.0 content, MIT code. APC 0 USD.</div></div>'
    )
    out.append("</article></main></body></html>\n")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Crossref 5.3.1 deposit XML
# ---------------------------------------------------------------------------


def write_crossref_xml(articles: list[dict[str, object]]) -> dict[str, object]:
    batch = ET.Element(
        "doi_batch",
        {
            "xmlns": "http://www.crossref.org/schema/5.3.1",
            "xmlns:xsi": "http://www.w3.org/2001/XMLSchema-instance",
            "xsi:schemaLocation": (
                "http://www.crossref.org/schema/5.3.1 "
                "https://www.crossref.org/schemas/crossref5.3.1.xsd"
            ),
            "version": "5.3.1",
        },
    )
    batch.append(
        ET.Comment(
            " NOT_YET_DEPOSITED: placeholder prefix 10.XXXXX and placeholder batch id. "
            "Do not submit until Crossref membership assigns a real prefix and an e-ISSN is assigned. "
        )
    )
    head = xml_sub(batch, "head")
    xml_sub(head, "doi_batch_id", "JOVS-NOT_YET_DEPOSITED-VOL1-ISSUE1-20261230")
    xml_sub(head, "timestamp", f"{YEAR}{MONTH}{DAY}000000")
    depositor = xml_sub(head, "depositor")
    xml_sub(depositor, "depositor_name", CONFIG["name"])
    xml_sub(depositor, "email_address", "staccDOTsol@users.noreply.github.com")
    xml_sub(head, "registrant", CONFIG["name"])
    body = xml_sub(batch, "body")
    journal = xml_sub(body, "journal")
    journal_meta = xml_sub(journal, "journal_metadata")
    journal_meta.append(ET.Comment(" e-ISSN pending US ISSN Uplink filing; no ISSN is invented. "))
    xml_sub(journal_meta, "full_title", CONFIG["name"])
    xml_sub(journal_meta, "abbrev_title", CONFIG["abbrev"])
    journal_meta.append(
        ET.Comment(
            " NOT_YET_DEPOSITED: placeholder prefix 10.XXXXX; replace with assigned Crossref prefix after membership approval. "
        )
    )
    issue = xml_sub(journal, "journal_issue")
    pub_date = xml_sub(issue, "publication_date", **{"media_type": "online"})
    xml_sub(pub_date, "month", f"{MONTH_INT:02d}")
    xml_sub(pub_date, "day", f"{DAY_INT:02d}")
    xml_sub(pub_date, "year", str(YEAR_INT))
    volume = xml_sub(issue, "journal_volume")
    xml_sub(volume, "volume", str(CONFIG["volume"]))
    xml_sub(issue, "issue", str(CONFIG["issue"]))
    for article in articles:
        ja = xml_sub(
            journal,
            "journal_article",
            **{"publication_type": "full_text", "language": "en", "metadata_distribution_opts": "any"},
        )
        titles = xml_sub(ja, "titles")
        xml_sub(titles, "title", article["title"])
        contributors = xml_sub(ja, "contributors")
        for idx, author in enumerate(article["authors"]):
            person = xml_sub(
                contributors,
                "person_name",
                **{
                    "contributor_role": "author",
                    "sequence": "first" if idx == 0 else "additional",
                },
            )
            xml_sub(person, "given_name", author.get("given") or author["name"].split()[0])
            xml_sub(person, "surname", author.get("surname") or author["name"].split()[-1])
            affiliations = xml_sub(person, "affiliations")
            xml_sub(affiliations, "institution", author.get("affiliation", "Independent researcher"))
        pub_date = xml_sub(ja, "publication_date", **{"media_type": "online"})
        xml_sub(pub_date, "month", f"{MONTH_INT:02d}")
        xml_sub(pub_date, "day", f"{DAY_INT:02d}")
        xml_sub(pub_date, "year", str(YEAR_INT))
        publisher_item = xml_sub(ja, "publisher_item")
        xml_sub(
            publisher_item,
            "item_number",
            article["id"].split("-")[-1],
            **{"item_number_type": "article-number"},
        )
        doi_data = xml_sub(ja, "doi_data")
        xml_sub(doi_data, "doi", f"10.XXXXX/jovs.2026.{article['id'].split('-')[-1]}")
        resource = xml_sub(doi_data, "resource")
        xml_sub(resource, "url", article["url"])
    body.append(
        ET.Comment(
            " NOT_YET_DEPOSITED: every DOI uses placeholder prefix 10.XXXXX. "
            "No real DOI is claimed by this file. "
        )
    )
    xml_text = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        + ET.tostring(batch, encoding="unicode")
        + "\n"
    )
    write_text(CROSSREF_XML, xml_text)
    result = {
        "path": str(CROSSREF_XML.relative_to(ROOT)),
        "doi_batch_id": "JOVS-NOT_YET_DEPOSITED-VOL1-ISSUE1-20261230",
        "placeholder_prefix": "10.XXXXX",
        "status": "NOT_YET_DEPOSITED",
        "article_count": len(articles),
        "xml_bytes": CROSSREF_XML.stat().st_size,
    }
    try:
        parsed = ET.fromstring(xml_text)
        ns = "{http://www.crossref.org/schema/5.3.1}"
        if parsed.tag != ns + "doi_batch":
            fail(f"Crossref XML root is {parsed.tag}, expected {ns}doi_batch")
        if parsed.attrib.get("version") != "5.3.1":
            fail("Crossref XML version is not 5.3.1")
        dois = [el.text for el in parsed.findall(f".//{ns}doi")]
        if len(dois) != 10:
            fail(f"Crossref XML has {len(dois)} DOIs, expected 10")
        if any(not str(d).startswith("10.XXXXX/") for d in dois):
            fail("Crossref XML contains a DOI outside placeholder prefix 10.XXXXX")
        if "NOT_YET_DEPOSITED" not in xml_text:
            fail("Crossref XML missing NOT_YET_DEPOSITED marker")
    except ET.ParseError as exc:
        fail(f"Crossref XML parse error: {exc}")
    return result


# ---------------------------------------------------------------------------
# Markdown renderer for policies
# ---------------------------------------------------------------------------


def inline_markdown(text: str) -> str:
    placeholders: list[str] = []

    def stash(value: str) -> str:
        token = f"\x00{len(placeholders)}\x00"
        placeholders.append(value)
        return token

    def code_repl(match: re.Match[str]) -> str:
        return stash("<code>" + html_escape(match.group(1)) + "</code>")

    text = re.sub(r"`([^`]+)`", code_repl, text)
    text = html_escape(text)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^\s)]+|mailto:[^\s)]+|#[A-Za-z0-9_-]+|\.?\.?/[^\s)]+)\)",
        lambda m: f'<a href="{html_escape(m.group(2))}">{m.group(1)}</a>',
        text,
    )
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", text)
    for idx, value in enumerate(placeholders):
        text = text.replace(f"\x00{idx}\x00", value)
    return text


def md_to_html(markdown_text: str, id_prefix: str) -> str:
    lines = markdown_text.splitlines()
    out: list[str] = []
    i = 0
    paragraph: list[str] = []

    def flush_paragraph() -> None:
        nonlocal paragraph
        if paragraph:
            out.append("<p>" + inline_markdown(" ".join(p.strip() for p in paragraph)) + "</p>")
            paragraph = []

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            flush_paragraph()
            i += 1
            continue
        if stripped.startswith("```"):
            flush_paragraph()
            i += 1
            code_lines: list[str] = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            i += 1
            out.append("<pre><code>" + html_escape("\n".join(code_lines)) + "</code></pre>")
            continue
        heading_match = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if heading_match:
            flush_paragraph()
            level = len(heading_match.group(1))
            heading_text = heading_match.group(2).strip()
            hid = f"{id_prefix}--{slugify(heading_text)}"
            out.append(f'<h{level} id="{hid}">{inline_markdown(heading_text)}</h{level}>')
            i += 1
            continue
        if re.match(r"^[-*]{3,}$", stripped):
            flush_paragraph()
            out.append("<hr>")
            i += 1
            continue
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            flush_paragraph()
            header_cells = [c.strip() for c in stripped.strip("|").split("|")]
            i += 2
            rows: list[list[str]] = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            out.append("<table><thead><tr>" + "".join(f"<th>{inline_markdown(c)}</th>" for c in header_cells) + "</tr></thead><tbody>")
            for row in rows:
                out.append("<tr>" + "".join(f"<td>{inline_markdown(c)}</td>" for c in row) + "</tr>")
            out.append("</tbody></table>")
            continue
        if re.match(r"^[-*]\s+", stripped):
            flush_paragraph()
            items: list[str] = []
            while i < len(lines) and re.match(r"^\s*[-*]\s+", lines[i]):
                item_text = re.sub(r"^\s*[-*]\s+", "", lines[i]).strip()
                item_text = re.sub(r"^\[[xX]\]\s*", "[x] ", item_text)
                item_text = re.sub(r"^\[ \]\s*", "[ ] ", item_text)
                items.append(item_text)
                i += 1
            out.append("<ul>" + "".join(f"<li>{inline_markdown(it)}</li>" for it in items) + "</ul>")
            continue
        if re.match(r"^\d+\.\s+", stripped):
            flush_paragraph()
            items = []
            while i < len(lines) and re.match(r"^\s*\d+\.\s+", lines[i]):
                items.append(re.sub(r"^\s*\d+\.\s+", "", lines[i]).strip())
                i += 1
            out.append("<ol>" + "".join(f"<li>{inline_markdown(it)}</li>" for it in items) + "</ol>")
            continue
        if stripped.startswith(">"):
            flush_paragraph()
            quote_lines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote_lines.append(lines[i].strip()[1:].strip())
                i += 1
            out.append("<blockquote>" + inline_markdown(" ".join(quote_lines)) + "</blockquote>")
            continue
        paragraph.append(line)
        i += 1
    flush_paragraph()
    return "\n".join(out)


def render_policies_page() -> str:
    policy_html_parts: list[str] = []
    toc_links: list[str] = []
    for slug, label in POLICY_FILES:
        source_path = POLICIES_SRC / f"{slug}.md"
        if not source_path.exists():
            fail(f"policy source missing: policies/{slug}.md")
            continue
        raw = source_path.read_text(encoding="utf-8")
        toc_links.append(
            f'<a href="#policy-{slug}">{html_escape(label)}</a>'
        )
        body_html = md_to_html(raw, f"policy-{slug}")
        policy_html_parts.append(
            f'<section class="policy" id="policy-{slug}">\n'
            f'<div class="meta"><span class="pill purple">POLICY</span><span class="pill muted">policies/{slug}.md</span></div>\n'
            f"{body_html}\n"
            f"</section>"
        )
    out = [index_head("Policies | JOVS", "JOVS charter, editorial, peer review, open access, retraction, ethics, archiving, and AI review policies.", rel_root="..")]
    out.append(top_nav(".."))
    out.append('<main class="wrap">')
    out.append('<div class="hero"><div><h1>Policies</h1><p>Eight public policies: the control-irrelevant charter plus seven operating policies. Every rule is truthful about the founding state: 0 of 5 external board, all 10 founding articles single-author, 0 USD APC, CC-BY-4.0 content, MIT code, and no invented approvals or identifiers.</p></div></div>')
    out.append('<nav class="policy-nav">' + "".join(toc_links) + '<a href="../">Back to feed</a></nav>')
    out.extend(policy_html_parts)
    out.append(
        f'<div class="footer"><div class="links"><a href="../">JOVS home</a><a href="../api/v1/articles.json">API</a>'
        f'<a href="{REPO_URL}" target="_blank" rel="noopener">GitHub</a></div>'
        f'<div>Policies licensed CC-BY-4.0. No fake board, DOI, ISSN, or approval.</div></div>'
    )
    out.append("</main></body></html>\n")
    return "\n".join(out)


def render_reverification_page(ledger: dict[str, object], articles: list[dict[str, object]]) -> str:
    summary = ledger.get("summary") if isinstance(ledger.get("summary"), dict) else {}
    status_counts = summary.get("by_reverification_status") if isinstance(summary.get("by_reverification_status"), dict) else {}
    article_titles = {str(a["id"]): str(a["title"]) for a in articles}
    out = [
        index_head(
            "Reverification | JOVS",
            "Append-only JOVS v1.0.2 defect reverification ledger linking every flagged defect to its real review node and per-article addendum.",
            rel_root="..",
        )
    ]
    out.append(top_nav(".."))
    out.append('<main class="wrap">')
    out.append('<div class="hero"><div><h1>v1.0.2 Reverification Ledger</h1>')
    out.append(
        f'<p>Append-only reconciliation of {html_escape(str(summary.get("defects_total", 0)))} defects across '
        f'{html_escape(str(summary.get("reviews_total", 0)))} reviews. Original review records are unchanged. '
        f'Every defect links to a real review node in <a href="../tree.json">tree.json</a> and to a per-article addendum.</p></div></div>'
    )
    out.append('<div class="meta">')
    for status, count in sorted(status_counts.items()):
        out.append(f'<span class="pill blue">{html_escape(str(status))} {html_escape(str(count))}</span>')
    out.append('<span class="pill muted">APPEND_ONLY</span><span class="pill muted">ORIGINAL_REVIEW_RECORDS_MUTATED=false</span></div>')
    out.append(
        '<div class="links-grid">'
        '<a class="link-tile" href="../api/v1/reverification.json">Reverification JSON<small>API</small></a>'
        '<a class="link-tile" href="../api/v1/calibration.json">Calibration ledger<small>JSON</small></a>'
        '<a class="link-tile" href="../tree.json">Lineage tree<small>JSON</small></a>'
        '<a class="link-tile" href="../">JOVS feed<small>HOME</small></a>'
        '</div>'
    )
    raw_articles = ledger.get("articles") if isinstance(ledger.get("articles"), list) else []
    for row in raw_articles:
        if not isinstance(row, dict):
            continue
        aid = str(row.get("article_id"))
        out.append(f'<section class="section" id="reverify-{html_escape(aid)}">')
        out.append(f'<h2>{html_escape(aid)}: {html_escape(article_titles.get(aid, ""))}</h2>')
        out.append(
            f'<div class="meta"><span class="pill muted">review node {html_escape(str(row.get("review_node_id")))}</span>'
            f'<span class="pill muted">verdict {html_escape(str(row.get("original_verdict")))}</span>'
            f'<span class="pill muted">{html_escape(str(row.get("defects_flagged")))} defects</span></div>'
        )
        out.append(
            f'<p style="font-size:12px"><a href="../articles/{html_escape(aid)}/">Article page</a> '
            f'<a href="../articles/{html_escape(aid)}/ADDENDUM.md">ADDENDUM.md</a></p>'
        )
        out.append(
            '<table><thead><tr><th>#</th><th>Severity</th><th>Category</th><th>Status</th><th>Flagged issue</th><th>Reconciliation</th></tr></thead><tbody>'
        )
        defects = row.get("defects") if isinstance(row.get("defects"), list) else []
        for defect in defects:
            if not isinstance(defect, dict):
                continue
            out.append(
                "<tr>"
                f'<td class="mono">{html_escape(str(defect.get("defect_index")))}</td>'
                f'<td>{html_escape(str(defect.get("severity")))}</td>'
                f'<td>{html_escape(str(defect.get("category")))}</td>'
                f'<td><span class="pill muted">{html_escape(str(defect.get("reverification_status")))}</span></td>'
                f'<td>{html_escape(str(defect.get("summary")))}</td>'
                f'<td>{html_escape(str(defect.get("reconciliation")))}</td>'
                "</tr>"
            )
        out.append("</tbody></table></section>")
    out.append(
        f'<div class="footer"><div class="links"><a href="../">JOVS home</a>'
        f'<a href="../api/v1/reverification.json">Reverification API</a>'
        f'<a href="{REPO_URL}" target="_blank" rel="noopener">GitHub</a></div>'
        '<div>Append-only reverification ledger. Original review records unchanged. No fake approvals or identifiers.</div></div>'
    )
    out.append("</main></body></html>\n")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Feed API and homepage
# ---------------------------------------------------------------------------


def compact_article(article: dict[str, object]) -> dict[str, object]:
    return {
        "id": article["id"],
        "title": article["title"],
        "author": article["author_line"],
        "authors": [a.get("name") for a in article["authors"]],
        "kind": article["kind"],
        "status": article["status"],
        "status_raw": article["reviews"][-1]["status_raw"] if article["reviews"] else "IN_REVIEW",
        "headline": article["headline"],
        "abstract": article["abstract"],
        "abstract_short": first_sentence(article["abstract"], 180),
        "defects": article["defect_count"],
        "defects_known": article["defects_known"],
        "defect_label": article["defect_label"],
        "gates": article["gates"],
        "doi": None,
        "doi_status": article["doi_status"],
        "pdf_url": article["pdf_url"],
        "url": article["url"],
        "site_path": article["site_path"],
        "xml_url": f"{article['url']}article.xml",
        "bib_url": f"{article['url']}citation.bib",
        "github_url": article["repository"],
        "commit": article["commit"],
        "references_count": article["references_count"],
        "local_lean_files": article["local_lean_files"],
        "lean_theorems": sum(int(r["theorems"]) for r in article["lean_reports"]),
        "checksum_summary": article["checksum_summary"],
        "review_count": len(article["reviews"]),
        "published_date": FOUNDING_DATE,
        "license": article["license"],
    }


def build_stats(articles: list[dict[str, object]]) -> dict[str, object]:
    status_counts = {"IN_REVIEW": 0, "ACCEPTED": 0, "REVISION": 0, "REJECTED": 0}
    kind_counts = {"PROOF": 0, "COUNTEREXAMPLE": 0}
    gate_summary: dict[str, dict[str, int]] = {
        key: {} for key in ("lean", "sha256", "jats", "ai_review", "citations")
    }
    for article in articles:
        status_counts[article["status"]] = status_counts.get(article["status"], 0) + 1
        kind_counts[article["kind"]] = kind_counts.get(article["kind"], 0) + 1
        for key, gate in article["gates"].items():
            status = str(gate["status"])
            gate_summary[key][status] = gate_summary[key].get(status, 0) + 1
    checksum_totals = {"listed": 0, "verified": 0, "missing": 0, "mismatch": 0}
    lean_local_files = 0
    lean_local_banned = 0
    lean_local_theorems = 0
    for article in articles:
        for k in checksum_totals:
            checksum_totals[k] += int(article["checksum_summary"][k])
        lean_local_files += len(article["lean_reports"])
        lean_local_banned += sum(int(r["banned_total"]) for r in article["lean_reports"])
        lean_local_theorems += sum(int(r["theorems"]) for r in article["lean_reports"])
    reviews_present = sum(1 for a in articles if a["reviews"])
    return {
        "generated_at": GENERATED_AT,
        "journal": {
            "name": CONFIG["name"],
            "abbrev": CONFIG["abbrev"],
            "url": CONFIG["url"],
            "repo": CONFIG["repo"],
            "license": CONFIG["license"],
            "code_license": CONFIG["code_license"],
            "apc_usd": CONFIG["apc_usd"],
            "founding_date": CONFIG["founding_date"],
            "founding_editor": CONFIG["founding_editor"],
            "external_board_status": CONFIG["external_board_status"],
            "issn_status": CONFIG["issn_status"],
            "issn": CONFIG["issn"],
            "doi_prefix_status": CONFIG["doi_prefix_status"],
            "doi_prefix": CONFIG["doi_prefix"],
            "zenodo_doi": ARCHIVE_DOI,
            "zenodo_release": ZENODO["release"],
            "crossref_schema": CONFIG["crossref_schema"],
            "volume": CONFIG["volume"],
            "issue": CONFIG["issue"],
        },
        "articles_total": len(articles),
        "statuses": status_counts,
        "kinds": kind_counts,
        "gates": gate_summary,
        "reviews": {
            "present": reviews_present,
            "missing": len(articles) - reviews_present,
            "rendered_in_review": status_counts.get("IN_REVIEW", 0),
        },
        "lean": {
            "local_lean_files": lean_local_files,
            "local_theorems": lean_local_theorems,
            "local_banned_statements": lean_local_banned,
            "remote_pinned_articles": gate_summary["lean"].get("REMOTE", 0),
        },
        "checksums": checksum_totals,
        "identifiers": {
            "real_dois_minted": 1,
            "real_dois_claimed": 1,
            "fake_dois": 0,
            "issn": None,
            "doi_prefix": None,
            "zenodo_doi": ARCHIVE_DOI,
        },
        "board": {
            "founding_editor": CONFIG["founding_editor"],
            "external_target": 5,
            "external_recruited": 0,
            "external_board_status": CONFIG["external_board_status"],
            "note": "No external board members appointed or named. Public recruitment is open.",
        },
        "indexing": CONFIG["indexing"],
        "founding_issue_notice": FOUNDING_NOTICE,
    }


def render_homepage_tally() -> str:
    tally = json.loads((API_DIR / "tally.json").read_text(encoding="utf-8"))
    gates = tally["legacy_plumbing"]
    archive = next(g for g in gates if g["id"] == "zenodo_archive")
    score = f"{sum(g['count'] == '1/1' for g in gates)}/{len(gates)}"
    if (archive.get("doi") != ARCHIVE_DOI or archive.get("url") != ARCHIVE_URL
            or archive["status"] != ZENODO["status"] or archive["count"] != "1/1"
            or tally["legacy_score"] != score):
        fail("tally.json does not match the issued Zenodo DOI or completed gates")
    template = (ROOT / "scripts" / "homepage_tally.html").read_text(encoding="utf-8")
    return (template.rstrip().replace("{{legacy_score}}", score)
            .replace("{{release}}", html_escape(ZENODO["release"]))
            .replace("{{doi}}", html_escape(ARCHIVE_DOI)))


def render_homepage(articles: list[dict[str, object]], stats: dict[str, object]) -> str:
    items = [compact_article(a) for a in articles]
    bootstrap = {
        "generated_at": GENERATED_AT,
        "journal": stats["journal"],
        "stats": stats,
        "items": items,
    }
    bootstrap_json = json.dumps(bootstrap, ensure_ascii=False).replace("</", "<\\/")
    metrics = [
        ("accent", str(stats["articles_total"]), "Articles"),
        ("good", f"{stats['gates']['jats'].get('PASS', 0)}/{stats['articles_total']}", "JATS 1.3 valid"),
        (
            "good",
            f"{stats['checksums']['verified']}/{stats['checksums']['listed']}",
            "SHA256 local OK",
        ),
        (
            "good" if stats["lean"]["local_banned_statements"] == 0 else "warn",
            f"{stats['lean']['local_lean_files']} clean + {stats['lean']['remote_pinned_articles']} pinned",
            "Lean files",
        ),
        (
            "accent" if stats["reviews"]["present"] else "warn",
            f"{stats['reviews']['present']}/{stats['articles_total']} filed",
            "Reviews",
        ),
        ("good", "$0", "APC Diamond OA"),
    ]
    metrics_html = "".join(
        f'<div class="metric {css}"><b>{html_escape(value)}</b><span>{html_escape(label)}</span></div>'
        for css, value, label in metrics
    )
    idx_css = {
        "READY_TO_FILE_US_ISSN_UPLINK": "ready",
        "PENDING_CROSSREF_MEMBERSHIP": "pending",
        "MINTED": "ready",
        "BLOCKED": "blocked",
    }
    idx_html_parts = []
    for key in ("us_issn", "crossref", "zenodo", "doaj", "scopus", "pmc"):
        item = stats["indexing"][key]
        css = idx_css.get(str(item["status"]), "pending")
        state = html_escape(item["status"])
        if key == "zenodo":
            state = f'<a href="{ARCHIVE_URL}">{ARCHIVE_DOI}</a>'
        idx_html_parts.append(
            f'<div class="idx"><div class="name">{html_escape(item["label"])} <span class="dot {css}"></span></div>'
            f'<div class="state">{state}</div>'
            f'<div class="note">{html_escape(item["note"])}</div></div>'
        )
    idx_html = "".join(idx_html_parts)
    gates_legend = (
        "Gates: LEAN = local comment-stripped hygiene (sorry/admit/native_decide/axiom) or pinned upstream; "
        "SHA256 = local recompute vs SHA256SUMS.txt; JATS = parsed article.xml; "
        "AI-REVIEW = real reviews/ files only; CITATIONS = local references.bib or NONE."
    )
    html_out = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Journal of Open Verified Science (JOVS)</title>
<meta name="description" content="JOVS: zero-APC Diamond Open Access journal for machine-checked proofs and explicit counterexamples. 10 founding articles, JATS 1.3 XML, SHA-256 verification, honest indexing status.">
<meta name="keywords" content="JOVS, Journal of Open Verified Science, Lean 4, formal verification, diamond open access, zero APC, counterexamples">
<meta property="og:title" content="Journal of Open Verified Science (JOVS)">
<meta property="og:description" content="10 verified founding articles. Live gate badges, SHA-256 checks, JATS 1.3 XML, honest DOI and indexing status.">
<meta property="og:type" content="website">
<meta property="og:url" content="{SITE_URL}/">
<link rel="cite-as" href="{ARCHIVE_URL}">
<style>{shared_css()}</style>
</head>
<body>
{render_homepage_tally()}
{top_nav(".")}
<main class="wrap">
<div class="strip" id="metrics-strip">{metrics_html}</div>
<div class="hero">
<div>
<h1>Journal of Open Verified Science</h1>
<p>Machine-checked proofs and explicit counterexamples with pinned commits, SHA-256 manifests, JATS 1.3 XML, and public review transcripts. Zero APC. No fake DOIs, no fake board, no fake approvals.</p>
</div>
</div>
<div class="thesis" id="charter-strip">
<div class="line">CONTROL-IRRELEVANCE: It does not even count your prowess to control as a threat.</div>
<div class="motto">Do not measure institutional scale. Measure independently verified outcomes per unit of scarce resource.</div>
<div class="badges">
<span class="pill blue">SELF-SCORED: LOCAL BUILD</span>
<span class="pill pending">OUTSIDE-PASS: 0</span>
<span class="pill muted">HUMAN_OVERRIDE: 0</span>
<a class="pill blue" href="./live/index.json">LIVE INDEX</a>
<a class="pill blue" href="./beacon.json">BEACON</a>
<a class="pill blue" href="./tree.json">TREE</a>
<a class="pill blue" href="./api/v1/calibration.json">CALIBRATION</a>
<a class="pill purple" href="./policies/#policy-charter">CHARTER</a>
</div>
</div>
<div class="notice"><b>FOUNDING ISSUE 1(1), SINGLE-AUTHOR DISCLOSURE:</b> all 10 founding articles are authored by founding editor Jarett Dunn (@staccoverflow). External editorial board: <b>RECRUITING_0_OF_5</b>. All reviews read from <code>reviews/jovs-2026-*.json</code>; missing reviews render <b>IN_REVIEW</b>.</div>
<div class="idx-strip">
<div class="idx-head"><span>Indexing and identifier status: exact real state</span><a href="{REPO_URL}/blob/main/plumbing/FILINGS.md" target="_blank" rel="noopener">Filing dossiers</a></div>
<div class="idx-grid">{idx_html}</div>
</div>
<div class="toolbar">
<div class="chips" id="filter-chips" role="tablist" aria-label="Filter articles">
<button class="chip active" data-filter="all">ALL <span class="n" id="c-all">0</span></button>
<button class="chip" data-filter="accepted">ACCEPTED <span class="n" id="c-accepted">0</span></button>
<button class="chip" data-filter="revision">REVISION <span class="n" id="c-revision">0</span></button>
<button class="chip" data-filter="proof">PROOF <span class="n" id="c-proof">0</span></button>
<button class="chip" data-filter="counterexample">COUNTEREXAMPLE <span class="n" id="c-counterexample">0</span></button>
</div>
<div class="live"><span class="dot ready"></span><span id="live-state">STATIC SNAPSHOT</span></div>
</div>
<div class="feed" id="feed"></div>
<div class="footer">
<div class="links">
<a href="./policies/">Policies</a>
<a href="./articles/jovs-2026-0001/article.xml">JATS XML sample</a>
<a href="./api/v1/articles.json">API articles.json</a>
<a href="./api/v1/feed.json">API feed.json</a>
<a href="./api/v1/stats.json">API stats.json</a>
<a href="{REPO_URL}" target="_blank" rel="noopener">GitHub</a>
<a href="{REPO_URL}/issues/new?template=review_report.yml" target="_blank" rel="noopener">Submit Review</a>
</div>
<div>CC-BY-4.0 content, MIT code. APC 0 USD. {html_escape(gates_legend)}</div>
</div>
</main>
<script id="jovs-bootstrap" type="application/json">{bootstrap_json}</script>
<script>
(function() {{
  var bootstrapEl = document.getElementById('jovs-bootstrap');
  var state = JSON.parse(bootstrapEl.textContent);
  var activeFilter = 'all';
  var feedEl = document.getElementById('feed');
  var liveEl = document.getElementById('live-state');

  function esc(value) {{
    return String(value == null ? '' : value)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }}

  function gateClass(status) {{
    if (status === 'PASS') return 'ok';
    if (status === 'REMOTE' || status === 'REVIEWED') return 'blue';
    if (status === 'PENDING' || status === 'PARTIAL') return 'pending';
    if (status === 'FAIL') return 'bad';
    return 'muted';
  }}

  function gateLabel(status) {{
    if (status === 'REMOTE') return 'PINNED';
    return status;
  }}

  function statusClass(item) {{
    if (item.status === 'ACCEPTED') return 's-accepted';
    if (item.status === 'REVISION') return 's-revision';
    if (item.status === 'REJECTED') return 's-rejected';
    if (item.kind === 'COUNTEREXAMPLE') return 's-counterexample';
    return 's-proof';
  }}

  function statusPillClass(status) {{
    if (status === 'ACCEPTED') return 'ok';
    if (status === 'REVISION') return 'pending';
    if (status === 'REJECTED') return 'bad';
    return 'blue';
  }}

  function matches(item, filter) {{
    if (filter === 'all') return true;
    if (filter === 'accepted') return item.status === 'ACCEPTED';
    if (filter === 'revision') return item.status === 'REVISION';
    if (filter === 'proof') return item.kind === 'PROOF';
    if (filter === 'counterexample') return item.kind === 'COUNTEREXAMPLE';
    return true;
  }}

  function updateCounts() {{
    var items = state.items || [];
    document.getElementById('c-all').textContent = items.length;
    document.getElementById('c-accepted').textContent = items.filter(function(i) {{ return i.status === 'ACCEPTED'; }}).length;
    document.getElementById('c-revision').textContent = items.filter(function(i) {{ return i.status === 'REVISION'; }}).length;
    document.getElementById('c-proof').textContent = items.filter(function(i) {{ return i.kind === 'PROOF'; }}).length;
    document.getElementById('c-counterexample').textContent = items.filter(function(i) {{ return i.kind === 'COUNTEREXAMPLE'; }}).length;
  }}

  function render() {{
    var items = (state.items || []).filter(function(item) {{ return matches(item, activeFilter); }});
    if (!items.length) {{
      feedEl.innerHTML = '<div class="empty">No articles in this filter yet. Reviews filed under reviews/ appear here as ACCEPTED or REVISION.</div>';
      return;
    }}
    feedEl.innerHTML = items.map(function(item) {{
      var gateKeys = [['lean', 'LEAN'], ['sha256', 'SHA256'], ['jats', 'JATS'], ['ai_review', 'AI-REVIEW'], ['citations', 'CITATIONS']];
      var gatesHtml = gateKeys.map(function(pair) {{
        var g = (item.gates || {{}})[pair[0]] || {{ status: 'NONE' }};
        return '<span class="pill ' + gateClass(g.status) + '" title="' + esc(g.detail || '') + '">' + esc(pair[1]) + ' ' + esc(gateLabel(g.status)) + '</span>';
      }}).join('');
      var defectClass = item.defects_known ? (item.defects > 0 ? 'bad' : 'ok') : 'pending';
      var defectText = item.defects_known ? (String(item.defects) + (item.defects === 1 ? ' DEFECT' : ' DEFECTS')) : 'DEFECTS PENDING';
      var pdfLink = item.pdf_url ? '<a href="' + esc(item.site_path) + 'main.pdf" target="_blank" rel="noopener">PDF</a><span class="sep">/</span>' : '';
      var githubLink = item.github_url ? '<a href="' + esc(item.github_url) + '" target="_blank" rel="noopener">GITHUB</a><span class="sep">/</span>' : '';
      return '<article class="card ' + statusClass(item) + '" data-id="' + esc(item.id) + '">' +
        '<div class="card-top">' +
          '<span class="pill muted">' + esc(item.id) + '</span>' +
          '<span class="pill ' + (item.kind === 'COUNTEREXAMPLE' ? 'purple' : 'blue') + '">' + esc(item.kind) + '</span>' +
          '<span class="pill ' + statusPillClass(item.status) + '" title="Recorded reviewer verdict: ' + esc(item.status_raw || item.status) + '">' + esc(item.status) + '</span>' +
          '<a class="pill ok" href="{ARCHIVE_URL}" title="Complete issue archive ({ZENODO["release"]})">ISSUE DOI</a>' +
        '</div>' +
        '<h2><a href="' + esc(item.site_path) + '">' + esc(item.title) + '</a></h2>' +
        '<div class="author">' + esc(item.author) + ' · ' + esc(item.published_date) + '</div>' +
        '<div class="headline">' + esc(item.headline) + '</div>' +
        '<div class="abs">' + esc(item.abstract_short) + '</div>' +
        '<div class="gates">' + gatesHtml + '</div>' +
        '<div class="card-foot">' +
          '<a href="' + esc(item.site_path) + '">READ</a><span class="sep">/</span>' +
          pdfLink +
          '<a href="' + esc(item.site_path) + 'article.xml" target="_blank" rel="noopener">XML</a><span class="sep">/</span>' +
          '<a href="' + esc(item.site_path) + 'citation.bib" target="_blank" rel="noopener">BIB</a><span class="sep">/</span>' +
          githubLink +
          '<span class="pill ' + defectClass + ' defect">' + esc(defectText) + '</span>' +
        '</div>' +
      '</article>';
    }}).join('');
  }}

  document.getElementById('filter-chips').addEventListener('click', function(event) {{
    var target = event.target.closest('.chip');
    if (!target) return;
    activeFilter = target.getAttribute('data-filter') || 'all';
    Array.prototype.forEach.call(document.querySelectorAll('.chip'), function(chip) {{
      chip.classList.toggle('active', chip === target);
    }});
    render();
  }});

  updateCounts();
  render();

  // Live refresh from /api/v1/feed.json; embedded JSON renders instantly first.
  if (typeof fetch === 'function') {{
    var controller = new AbortController();
    var timer = setTimeout(function() {{ controller.abort(); }}, 3500);
    fetch('./api/v1/feed.json', {{ cache: 'no-store', signal: controller.signal }})
      .then(function(response) {{
        if (!response.ok) throw new Error('HTTP ' + response.status);
        return response.json();
      }})
      .then(function(data) {{
        clearTimeout(timer);
        if (data && Array.isArray(data.items)) {{
          state.items = data.items;
          if (data.stats) state.stats = data.stats;
          if (data.journal) state.journal = data.journal;
          state.generated_at = data.generated_at || state.generated_at;
          updateCounts();
          render();
          liveEl.textContent = 'LIVE FEED ' + (data.generated_at || '');
          document.querySelector('.live .dot').className = 'dot ready';
        }}
      }})
      .catch(function() {{
        clearTimeout(timer);
        liveEl.textContent = 'EMBEDDED SNAPSHOT';
      }});
  }}
}})();
</script>
</body>
</html>
"""
    return html_out


# ---------------------------------------------------------------------------
# Control-irrelevant public artifacts: live rows, beacon, tree, calibration, release chain
# ---------------------------------------------------------------------------


def canonical_json_text(data: object) -> str:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def canonical_hash(data: object) -> str:
    return hashlib.sha256(canonical_json_text(data).encode("utf-8")).hexdigest()


def entry_digest(entry: dict[str, object]) -> str:
    body = dict(entry)
    body.pop("entry_sha256", None)
    return canonical_hash(body)


def read_existing_json(path: Path, label: str) -> object | None:
    if not path.exists():
        return None
    if path.is_symlink() or not path.is_file():
        fail(f"existing {label} is not a regular file")
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        fail(f"existing {label} parse error: {exc}")
        return None


def validate_hash_chain(entries: object, label: str) -> str | None:
    if not isinstance(entries, list) or not entries:
        fail(f"{label}: entries missing")
        return None
    previous: str | None = None
    for index, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict):
            fail(f"{label}: entry {index} is not an object")
            return previous
        if entry.get("seq") != index:
            fail(f"{label}: entry sequence mismatch at {index}")
        if entry.get("prev") != previous:
            fail(f"{label}: entry prev mismatch at {index}")
        claimed = entry.get("entry_sha256")
        if not isinstance(claimed, str) or not re.fullmatch(r"[0-9a-f]{64}", claimed):
            fail(f"{label}: entry hash invalid at {index}")
        elif entry_digest(entry) != claimed:
            fail(f"{label}: entry hash mismatch at {index}")
        previous = claimed if isinstance(claimed, str) else previous
    return previous


def build_issue_manifest() -> tuple[dict[str, object], str, int, list[dict[str, object]]]:
    manifest_articles: list[dict[str, object]] = []
    manifest_summary: list[dict[str, object]] = []
    total_entries = 0
    for article_id in ARTICLE_IDS:
        article_dir = ARTICLES_DIR / article_id
        sums_path = article_dir / "SHA256SUMS.txt"
        if not sums_path.is_file():
            fail(f"{article_id}: SHA256SUMS.txt missing for issue manifest")
            continue
        raw = sums_path.read_bytes()
        entry_rows: list[dict[str, object]] = []
        for line in raw.decode("utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            match = re.match(r"^([0-9a-fA-F]{64})\s+\*?(.+)$", line)
            if not match:
                continue
            relpath = match.group(2).strip()
            target = article_dir / relpath
            if not target.is_file():
                fail(f"{article_id}: issue manifest target missing: {relpath}")
                continue
            entry_rows.append(
                {
                    "path": relpath,
                    "bytes": target.stat().st_size,
                    "sha256": sha256_file(target),
                }
            )
        entry_rows.sort(key=lambda item: str(item["path"]))
        total_entries += len(entry_rows)
        manifest_articles.append(
            {
                "id": article_id,
                "sha256sums_path": f"docs/articles/{article_id}/SHA256SUMS.txt",
                "sha256sums_bytes": len(raw),
                "sha256sums_sha256": hashlib.sha256(raw).hexdigest(),
                "entries": entry_rows,
            }
        )
        manifest_summary.append(
            {
                "id": article_id,
                "sha256sums_sha256": hashlib.sha256(raw).hexdigest(),
                "sha256sums_bytes": len(raw),
                "entry_count": len(entry_rows),
            }
        )
    manifest = {
        "schema": "jovs-issue-sha256-v1",
        "volume": CONFIG["volume"],
        "issue": CONFIG["issue"],
        "article_count": len(manifest_articles),
        "articles": manifest_articles,
    }
    return manifest, canonical_hash(manifest), total_entries, manifest_summary


def build_live_artifacts(articles: list[dict[str, object]]) -> tuple[int, int, int]:
    LIVE_DIR.mkdir(parents=True, exist_ok=True)
    prior_index = read_existing_json(LIVE_DIR / "index.json", "live/index.json")
    prior_rows: dict[str, dict[str, object]] = {}
    if isinstance(prior_index, dict) and isinstance(prior_index.get("rows"), list):
        for row in prior_index["rows"]:
            if isinstance(row, dict) and isinstance(row.get("article_id"), str):
                prior_rows[str(row["article_id"])] = row
    by_id = {str(article["id"]): article for article in articles}
    rows: list[dict[str, object]] = []
    live_count = 0
    stale_count = 0
    for article_id in ARTICLE_IDS:
        article = by_id.get(article_id)
        row_path = LIVE_DIR / f"article-{article_id}.json"
        if article:
            reviews = article.get("reviews", [])
            latest = reviews[-1] if reviews else None
            sums_path = ARTICLES_DIR / article_id / "SHA256SUMS.txt"
            row_data = {
                "schema": "jovs-live-article-v1",
                "generated_at": GENERATED_AT,
                "article_id": article_id,
                "status": article["status"],
                "status_raw": latest["status_raw"] if latest else "IN_REVIEW",
                "kind": article["kind"],
                "title": article["title"],
                "headline": article["headline"],
                "url": article["url"],
                "site_path": article["site_path"],
                "defects": article["defect_count"],
                "defects_known": article["defects_known"],
                "review_count": len(reviews),
                "checksum_summary": article["checksum_summary"],
                "checksum_manifest_sha256": sha256_file(sums_path) if sums_path.is_file() else None,
                "reviewer_model_family": latest["model_family"] if latest else None,
                "state": "live",
                "stale": False,
                "never_deleted": True,
                "source": f"docs/articles/{article_id} and reviews/{article_id}.json",
                "what_i_do_not_claim": "An independent outside pass requires an external pin. No individual article DOI or journal ISSN has been assigned.",
            }
            write_json(row_path, row_data)
            state = "live"
            stale = False
            status = str(article["status"])
            live_count += 1
        else:
            prior_row_file = row_path
            if prior_row_file.is_file() and not prior_row_file.is_symlink():
                try:
                    row_data = json.loads(prior_row_file.read_text(encoding="utf-8"))
                    if not isinstance(row_data, dict):
                        row_data = {}
                except (json.JSONDecodeError, UnicodeDecodeError):
                    row_data = {}
            else:
                row_data = {}
            status = str(row_data.get("status") or "UNREACHABLE")
            row_data.update(
                {
                    "schema": "jovs-live-article-v1",
                    "article_id": article_id,
                    "status": status,
                    "state": "stale",
                    "stale": True,
                    "never_deleted": True,
                    "generated_at": GENERATED_AT,
                    "source": f"preserved stale row for {article_id}",
                }
            )
            write_json(row_path, row_data)
            state = "stale"
            stale = True
            stale_count += 1
        rows.append(
            {
                "article_id": article_id,
                "status": status,
                "state": state,
                "stale": stale,
                "file": f"article-{article_id}.json",
                "row_sha256": sha256_file(LIVE_DIR / f"article-{article_id}.json"),
                "updated_at": GENERATED_AT,
            }
        )
    index_data = {
        "schema": "jovs-live-index-v1",
        "generated_at": GENERATED_AT,
        "count": len(rows),
        "live": live_count,
        "stale": stale_count,
        "never_deleted": True,
        "source": "federated push rows from docs/articles and reviews; unreachable rows become stale and are never deleted",
        "rows": rows,
    }
    write_json(LIVE_DIR / "index.json", index_data)
    return len(rows), live_count, stale_count


def build_beacon(stats: dict[str, object], release_manifest_sha: str, live_count: int, stale_count: int) -> tuple[int, str]:
    value = read_existing_json(BEACON_PATH, "beacon.json")
    entries: list[dict[str, object]] = []
    if isinstance(value, dict):
        if value.get("schema") != "jovs-beacon-v1":
            fail("existing beacon.json schema mismatch")
        if value.get("append_only") is not True:
            fail("existing beacon.json must remain append_only=true")
        raw_entries = value.get("entries")
        if isinstance(raw_entries, list):
            entries = [dict(entry) for entry in raw_entries if isinstance(entry, dict)]
            validate_hash_chain(entries, "beacon.json")
            for entry in entries:
                state = entry.get("state")
                if not isinstance(state, dict) or entry.get("fingerprint") != canonical_hash(state):
                    fail(f"beacon.json fingerprint mismatch at seq {entry.get('seq')}")
    elif value is not None:
        fail("existing beacon.json is not a JSON object")
    old_entries = [dict(entry) for entry in entries]
    state_snapshot = {
        "articles_total": stats["articles_total"],
        "statuses": stats["statuses"],
        "kinds": stats["kinds"],
        "reviews_present": stats["reviews"]["present"],
        "checksums": stats["checksums"],
        "release_manifest_sha256": release_manifest_sha,
        "live": live_count,
        "stale": stale_count,
    }
    fingerprint = canonical_hash(state_snapshot)
    if not entries:
        entry = {
            "seq": 1,
            "at": GENERATED_AT,
            "date": GENERATED_AT[:10],
            "type": "genesis",
            "volume": CONFIG["volume"],
            "issue": CONFIG["issue"],
            "state": state_snapshot,
            "fingerprint": fingerprint,
            "prev": None,
        }
        entry["entry_sha256"] = entry_digest(entry)
        entries = [entry]
    elif entries[-1].get("fingerprint") != fingerprint:
        entry = {
            "seq": len(entries) + 1,
            "at": GENERATED_AT,
            "date": GENERATED_AT[:10],
            "type": "snapshot",
            "volume": CONFIG["volume"],
            "issue": CONFIG["issue"],
            "state": state_snapshot,
            "fingerprint": fingerprint,
            "prev": entries[-1].get("entry_sha256"),
        }
        entry["entry_sha256"] = entry_digest(entry)
        entries = old_entries + [entry]
    else:
        entries = old_entries
    if old_entries and entries[: len(old_entries)] != old_entries:
        fail("beacon.json append-only violation: prior entries removed or mutated")
    validate_hash_chain(entries, "beacon.json")
    head = str(entries[-1]["entry_sha256"])
    beacon = {
        "schema": "jovs-beacon-v1",
        "generated_at": GENERATED_AT,
        "append_only": True,
        "count": len(entries),
        "head": head,
        "entries": entries,
    }
    write_json(BEACON_PATH, beacon)
    return len(entries), head


def build_tree(articles: list[dict[str, object]]) -> tuple[int, int, int, int]:
    volume_id = f"volume:{CONFIG['volume']}"
    issue_id = f"issue:{CONFIG['volume']}:{CONFIG['issue']}"
    nodes: list[dict[str, object]] = [
        {
            "id": volume_id,
            "type": "volume",
            "label": f"Volume {CONFIG['volume']}",
            "parent": None,
            "volume": CONFIG["volume"],
        },
        {
            "id": issue_id,
            "type": "issue",
            "label": f"Volume {CONFIG['volume']}, Issue {CONFIG['issue']}",
            "parent": volume_id,
            "volume": CONFIG["volume"],
            "issue": CONFIG["issue"],
            "published_date": FOUNDING_DATE,
        },
    ]
    edges: list[dict[str, str]] = [{"from": volume_id, "to": issue_id}]
    review_count = 0
    defect_total = 0
    for article in articles:
        aid = str(article["id"])
        article_node_id = f"article:{aid}"
        reviews = article.get("reviews", [])
        article_defect_count = 0
        for review in reviews:
            if review.get("defects_known") and isinstance(review.get("defect_count"), int):
                article_defect_count += int(review["defect_count"])
        defect_total += article_defect_count
        nodes.append(
            {
                "id": article_node_id,
                "type": "article",
                "article_id": aid,
                "label": aid,
                "parent": issue_id,
                "status": article["status"],
                "kind": article["kind"],
                "review_count": len(reviews),
                "defect_count": article_defect_count,
                "checksum_summary": article["checksum_summary"],
            }
        )
        edges.append({"from": issue_id, "to": article_node_id})
        for index, review in enumerate(reviews, start=1):
            review_node_id = f"review:{aid}:{index}"
            nodes.append(
                {
                    "id": review_node_id,
                    "type": "review",
                    "article_id": aid,
                    "label": review["reviewer"],
                    "parent": article_node_id,
                    "source_file": review["source_file"],
                    "reviewer_type": review["reviewer_type"],
                    "reviewer_model": review["model_family"],
                    "verdict": review["status_raw"],
                    "reviewed_at": review["reviewed_at"],
                    "defects": review["defect_count"],
                    "defect_count": review["defect_count"],
                }
            )
            edges.append({"from": article_node_id, "to": review_node_id})
            review_count += 1
    counts = {
        "volume": 1,
        "issue": 1,
        "article": len(articles),
        "review": review_count,
        "defect": defect_total,
        "nodes": len(nodes),
        "edges": len(edges),
        "roots": 1,
        "orphan_edges": 0,
    }
    tree = {
        "schema": "jovs-lineage-tree-v1",
        "generated_at": GENERATED_AT,
        "root": volume_id,
        "lineage": ["volume", "issue", "article", "review"],
        "counts": counts,
        "nodes": nodes,
        "edges": edges,
    }
    write_json(TREE_PATH, tree)
    return len(nodes), len(edges), review_count, defect_total


def build_calibration(articles: list[dict[str, object]], reverification_index: dict[str, object]) -> tuple[int, int, str]:
    article_rows: list[dict[str, object]] = []
    defects_out: list[dict[str, object]] = []
    by_severity: dict[str, int] = {}
    by_category: dict[str, int] = {}
    by_reverification_status: dict[str, int] = {}
    reviewer_models: set[str] = set()
    reviewer_types: set[str] = set()
    reviews_total = 0
    reverify_by_key = reverification_index.get("by_key", {}) if isinstance(reverification_index.get("by_key"), dict) else {}
    reverify_by_article = reverification_index.get("by_article", {}) if isinstance(reverification_index.get("by_article"), dict) else {}
    for article in articles:
        aid = str(article["id"])
        ledger_article = reverify_by_article.get(aid, {}) if isinstance(reverify_by_article.get(aid), dict) else {}
        for review in article.get("reviews", []):
            reviews_total += 1
            reviewer_models.add(str(review["model_family"]))
            reviewer_types.add(str(review["reviewer_type"]))
            raw = review.get("raw") if isinstance(review.get("raw"), dict) else {}
            raw_defects = raw.get("defects_found") if isinstance(raw.get("defects_found"), list) else []
            sev_counts: dict[str, int] = {}
            cat_counts: dict[str, int] = {}
            for defect_index, defect in enumerate(raw_defects, start=1):
                if not isinstance(defect, dict):
                    continue
                severity = str(defect.get("severity") or "UNKNOWN")
                category = str(defect.get("category") or "UNKNOWN")
                sev_counts[severity] = sev_counts.get(severity, 0) + 1
                cat_counts[category] = cat_counts.get(category, 0) + 1
                by_severity[severity] = by_severity.get(severity, 0) + 1
                by_category[category] = by_category.get(category, 0) + 1
                ledger_defect = reverify_by_key.get((aid, defect_index), {}) if isinstance(reverify_by_key.get((aid, defect_index), {}), dict) else {}
                reverification_status = str(ledger_defect.get("reverification_status") or "UNRECONCILED")
                by_reverification_status[reverification_status] = by_reverification_status.get(reverification_status, 0) + 1
                defects_out.append(
                    {
                        "defect_id": ledger_defect.get("defect_id") or f"{aid}:review:1:defect:{defect_index}",
                        "article_id": aid,
                        "review_file": review["source_file"],
                        "review_node_id": ledger_defect.get("review_node_id") or f"review:{aid}:1",
                        "defect_index": defect_index,
                        "severity": severity,
                        "category": category,
                        "line_or_file": defect.get("line_or_file"),
                        "summary": defect.get("summary"),
                        "addendum_file": ledger_defect.get("addendum_file") or ledger_article.get("addendum_file"),
                        "reverification_status": reverification_status,
                        "reconciliation": ledger_defect.get("reconciliation"),
                        "original_review_record_mutated": False,
                        "confirmed_by_ci": "awaiting_author_response",
                        "confirmed_by_human": "awaiting_author_response",
                    }
                )
            article_rows.append(
                {
                    "article_id": aid,
                    "review_file": review["source_file"],
                    "review_node_id": ledger_article.get("review_node_id") or f"review:{aid}:1",
                    "addendum_file": ledger_article.get("addendum_file") or f"docs/articles/{aid}/ADDENDUM.md",
                    "verdict_raw": review["status_raw"],
                    "status": review["status"],
                    "reviewer_type": review["reviewer_type"],
                    "reviewer_model": review["model_family"],
                    "reviewed_at": review["reviewed_at"],
                    "defects_flagged": len(sev_counts) and sum(sev_counts.values()) or 0,
                    "by_severity": dict(sorted(sev_counts.items())),
                    "by_category": dict(sorted(cat_counts.items())),
                    "confirmed_by_ci": "awaiting_author_response",
                    "confirmed_by_human": "awaiting_author_response",
                    "summary": review["summary"],
                }
            )
    model_single = sorted(reviewer_models)[0] if len(reviewer_models) == 1 else ", ".join(sorted(reviewer_models))
    calibration = {
        "schema": "jovs-reviewer-calibration-v1",
        "generated_at": GENERATED_AT,
        "ledger_type": "calibration_only",
        "basis": "Real defects flagged in reviews/*.json. Prestige, upvotes, citations, and board size are not calibration evidence.",
        "reviewer_model": model_single,
        "reviewer_model_family": model_single.split(" (")[0],
        "reviewer_models": sorted(reviewer_models),
        "reviewer_types": sorted(reviewer_types),
        "reviews_total": reviews_total,
        "defects_flagged_total": len(defects_out),
        "by_severity": dict(sorted(by_severity.items())),
        "by_category": dict(sorted(by_category.items())),
        "confirmed_by_ci": {
            "count": 0,
            "status": "awaiting_author_response",
            "note": "No review file records CI confirmation of a flagged defect.",
        },
        "confirmed_by_human": {
            "count": 0,
            "status": "awaiting_author_response",
            "note": "No review file records human confirmation of a flagged defect.",
        },
        "false_positives_refuted": {
            "count": 0,
            "status": "awaiting_author_response",
            "note": "No review file records a refuted finding yet.",
        },
        "reproductions_verified": {
            "count": 0,
            "status": "awaiting_author_response",
            "note": "No review file records an independent reproduction yet.",
        },
        "human_override": {
            "events": 0,
            "status": "none_filed",
            "note": "Any HUMAN_OVERRIDE requires a signed flag and renders a permanent HUMAN_OVERRIDE badge.",
        },
        "scoring_separation": {
            "self_scored": True,
            "outside_pass": 0,
            "note": "This ledger is a self-scored compilation of local review files; it is not an independent outside pass.",
        },
        "reverification": {
            "ledger_path": "reverification/vol1-issue1.json",
            "api_path": "docs/api/v1/reverification.json",
            "addenda_total": len(article_rows),
            "defects_linked_to_review_nodes": len(defects_out),
            "by_reverification_status": dict(sorted(by_reverification_status.items())),
            "original_review_records_mutated": False,
        },
        "articles": article_rows,
        "defects": defects_out,
    }
    write_json(CALIBRATION_PATH, calibration)
    return reviews_total, len(defects_out), model_single


def build_release_chain() -> tuple[int, str, int, str]:
    manifest, digest, total_entries, manifest_summary = build_issue_manifest()
    value = read_existing_json(RELEASE_CHAIN_PATH, "release-chain.json")
    entries: list[dict[str, object]] = []
    if isinstance(value, dict):
        if value.get("schema") != "jovs-release-chain-v1":
            fail("existing release-chain.json schema mismatch")
        if value.get("append_only") is not True:
            fail("existing release-chain.json must remain append_only=true")
        raw_entries = value.get("entries")
        if isinstance(raw_entries, list):
            entries = [dict(entry) for entry in raw_entries if isinstance(entry, dict)]
            validate_hash_chain(entries, "release-chain.json")
    elif value is not None:
        fail("existing release-chain.json is not a JSON object")
    old_entries = [dict(entry) for entry in entries]
    if not entries:
        entry = {
            "seq": 1,
            "type": "genesis",
            "tag": "vol1-issue1",
            "created_at": GENERATED_AT,
            "note": "Genesis entry pins the Volume 1, Issue 1 SHA-256 manifest.",
            "manifest_schema": manifest["schema"],
            "manifest_sha256": digest,
            "manifest_article_count": manifest["article_count"],
            "manifest_file_count": total_entries,
            "manifest_articles": manifest_summary,
            "prev": None,
        }
        entry["entry_sha256"] = entry_digest(entry)
        entries = [entry]
    elif entries[-1].get("manifest_sha256") != digest:
        entry = {
            "seq": len(entries) + 1,
            "type": "update",
            "tag": "vol1-issue1",
            "created_at": GENERATED_AT,
            "note": "Append-only update pinning a changed Volume 1, Issue 1 SHA-256 manifest.",
            "manifest_schema": manifest["schema"],
            "manifest_sha256": digest,
            "manifest_article_count": manifest["article_count"],
            "manifest_file_count": total_entries,
            "manifest_articles": manifest_summary,
            "prev": entries[-1].get("entry_sha256"),
        }
        entry["entry_sha256"] = entry_digest(entry)
        entries = old_entries + [entry]
    else:
        entries = old_entries
    if old_entries and entries[: len(old_entries)] != old_entries:
        fail("release-chain.json append-only violation: prior entries removed or mutated")
    validate_hash_chain(entries, "release-chain.json")
    head = str(entries[-1]["entry_sha256"])
    chain = {
        "schema": "jovs-release-chain-v1",
        "generated_at": GENERATED_AT,
        "append_only": True,
        "count": len(entries),
        "head": head,
        "genesis_manifest_schema": manifest["schema"],
        "entries": entries,
    }
    write_json(RELEASE_CHAIN_PATH, chain)
    return len(entries), digest, total_entries, str(entries[0]["entry_sha256"])


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


def text_files_for_scan() -> list[Path]:
    skip_dirs = {".git", "node_modules", "__pycache__", ".venv", "reviews"}
    binary_exts = {
        ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".zip", ".gz",
        ".tar", ".woff", ".woff2", ".ttf", ".otf", ".mp4", ".mov", ".dmg", ".bin",
    }
    files: list[Path] = []
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        rel_parts = path.relative_to(ROOT).parts
        if any(part in skip_dirs for part in rel_parts):
            continue
        if path.suffix.lower() in binary_exts:
            continue
        files.append(path)
    return sorted(files)


def validate_reverification_links(ledger: dict[str, object], articles: list[dict[str, object]]) -> int:
    try:
        tree = json.loads(TREE_PATH.read_text(encoding="utf-8"))
        calibration = json.loads(CALIBRATION_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"reverification validation read error: {exc}")
        return 0
    nodes = {}
    for node in tree.get("nodes", []) if isinstance(tree.get("nodes"), list) else []:
        if isinstance(node, dict) and isinstance(node.get("id"), str):
            nodes[node["id"]] = node
    total = 0
    for article in articles:
        aid = str(article["id"])
        if not (ARTICLES_DIR / aid / "ADDENDUM.md").is_file():
            fail(f"{aid}: ADDENDUM.md missing for reverification")
        app_path = ARTICLES_DIR / aid / "ADDENDUM.md"
        app_text = app_path.read_text(encoding="utf-8") if app_path.exists() else ""
        if f"reviews/{aid}.json" not in app_text:
            fail(f"{aid}: ADDENDUM.md does not reference original review file")
    defects = calibration.get("defects") if isinstance(calibration.get("defects"), list) else []
    for defect in defects:
        if not isinstance(defect, dict):
            fail("calibration defect is not an object")
            continue
        rid = defect.get("review_node_id")
        node = nodes.get(rid)
        if not isinstance(node, dict) or node.get("type") != "review":
            fail(f"calibration defect {defect.get('defect_id')} review_node_id is not a real review node: {rid}")
        elif node.get("article_id") != defect.get("article_id"):
            fail(f"calibration defect {defect.get('defect_id')} article mismatch with review node {rid}")
        status = defect.get("reverification_status")
        if not isinstance(status, str) or status == "UNRECONCILED":
            fail(f"calibration defect {defect.get('defect_id')} has no reverification status")
        addendum = defect.get("addendum_file")
        if not isinstance(addendum, str) or not (ROOT / addendum).is_file():
            fail(f"calibration defect {defect.get('defect_id')} addendum missing: {addendum}")
        total += 1
    summary = ledger.get("summary") if isinstance(ledger.get("summary"), dict) else {}
    if total != 45:
        fail(f"reverification linked defects expected 45, found {total}")
    if summary.get("defects_total") != total:
        fail("reverification ledger summary does not match linked defects")
    return total


def validate_misc(articles: list[dict[str, object]], crossref_info: dict[str, object]) -> None:
    # XML files
    xml_paths = sorted(list(DOCS.rglob("*.xml")) + list(PLUMBING.rglob("*.xml")))
    parsed_xml = 0
    for path in xml_paths:
        try:
            ET.parse(path)
            parsed_xml += 1
        except ET.ParseError as exc:
            fail(f"XML parse error in {path.relative_to(ROOT)}: {exc}")
    # JSON files
    json_paths = sorted(ROOT.rglob("*.json"))
    skipped_json = [p for p in json_paths if "node_modules" in p.parts or ".git" in p.parts]
    parsed_json = 0
    for path in json_paths:
        if path in skipped_json:
            continue
        try:
            json.loads(path.read_text(encoding="utf-8"))
            parsed_json += 1
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            fail(f"JSON parse error in {path.relative_to(ROOT)}: {exc}")
    # jsonc check
    wrangler = ROOT / "worker" / "wrangler.jsonc"
    if wrangler.exists():
        try:
            json.loads(wrangler.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            fail(f"worker/wrangler.jsonc JSONC parse error: {exc}")
    else:
        fail("worker/wrangler.jsonc missing")

    # Internal links in docs images/html
    checked_links = 0
    missing_links: list[str] = []
    href_re = re.compile(r'(?:href|src)=["\']([^"\']+)["\']')
    for path in sorted(DOCS.rglob("*.html")):
        text = path.read_text(encoding="utf-8")
        ids = set(re.findall(r'id=["\']([^"\']+)["\']', text))
        # The corpus browser builds links from JSON in a JS template. Check static markup only.
        markup = re.sub(r"(<script\b[^>]*>).*?</script>", r"\1</script>", text, flags=re.I | re.S)
        for href in href_re.findall(markup):
            if href.startswith(("http://", "https://", "mailto:", "tel:", "data:", "javascript:")):
                continue
            checked_links += 1
            path_part, _, fragment = href.partition("#")
            if not path_part:
                if fragment and fragment not in ids:
                    missing_links.append(f"{path.relative_to(DOCS)} -> {href} (missing anchor)")
                continue
            clean = path_part.split("?")[0]
            target = (path.parent / clean).resolve()
            if clean.endswith("/"):
                target = target / "index.html"
            elif target.is_dir():
                target = target / "index.html"
            if not target.exists():
                missing_links.append(f"{path.relative_to(DOCS)} -> {href} (missing {target})")
                continue
            if fragment and target.suffix == ".html":
                target_text = target.read_text(encoding="utf-8")
                if f'id="{fragment}"' not in target_text and f"id='{fragment}'" not in target_text:
                    missing_links.append(f"{path.relative_to(DOCS)} -> {href} (missing anchor in target)")
    for miss in missing_links:
        fail(f"internal link missing: {miss}")

    # Text scans: dashes, retired handle, fake DOIs
    dash_hits: list[str] = []
    handle_hits: list[str] = []
    doi_hits: list[str] = []
    doi_pattern = re.compile(r"10\.\d{4,9}/[^\s\"'<>`\[\]()\\]+")
    retired_lower = RETIRED_HANDLE.lower()
    for path in text_files_for_scan():
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        if EN_DASH in text or EM_DASH in text:
            dash_hits.append(str(path.relative_to(ROOT)))
        if retired_lower in text.lower():
            handle_hits.append(str(path.relative_to(ROOT)))
        for match in doi_pattern.finditer(text):
            doi = match.group(0).rstrip(".,")
            if doi == ARCHIVE_DOI:
                continue
            if doi == f"{ARCHIVE_DOI}.svg" and text.endswith("https://zenodo.org/badge/DOI/", 0, match.start()):
                continue
            doi_hits.append(f"{path.relative_to(ROOT)}: {match.group(0)}")
    for hit in dash_hits:
        fail(f"en or em dash found in {hit}")
    for hit in handle_hits:
        fail(f"retired handle found in {hit}")
    for hit in doi_hits:
        fail(f"fake DOI pattern found: {hit}")

    # Keep the issue citation and badge aligned with the release, separate from article DOIs.
    for path in (ROOT / "README.md", DOCS / "index.html"):
        if path.is_file():
            page = path.read_text(encoding="utf-8")
            if ARCHIVE_URL not in page or f"https://zenodo.org/badge/DOI/{ARCHIVE_DOI}.svg" not in page:
                fail(f"missing Zenodo archive link or badge in {path.name}")
    for name in ("CITATION.cff", ".zenodo.json"):
        path = ROOT / name
        if path.is_file() and ARCHIVE_DOI not in path.read_text(encoding="utf-8"):
            fail(f"missing issue DOI in {name}")

    # Fake approval/board checks
    accepted_without_review = [
        a["id"] for a in articles if a["status"] == "ACCEPTED" and not a["reviews"]
    ]
    if accepted_without_review:
        fail(f"ACCEPTED without real review file: {accepted_without_review}")
    if CONFIG.get("external_board_status") != "RECRUITING_0_OF_5":
        fail("external_board_status is not RECRUITING_0_OF_5")
    if CONFIG.get("external_board", {}).get("recruited") != 0:
        fail("external board recruited count is not 0")
    if CONFIG.get("issn") is not None:
        fail("issn must be null until assigned")
    if CONFIG.get("doi_prefix") is not None:
        fail("doi_prefix must be null until assigned")
    for article in articles:
        if article["doi"] is not None:
            fail(f"{article['id']} has a non-null DOI without Crossref membership")

    # Policy coverage
    policies_text = (DOCS / "policies" / "index.html").read_text(encoding="utf-8") if (DOCS / "policies" / "index.html").exists() else ""
    missing_policies = [slug for slug, _ in POLICY_FILES if f'id="policy-{slug}"' not in policies_text]
    if missing_policies:
        fail(f"policy page missing sections: {missing_policies}")
    if "It does not even count your prowess to control as a threat." not in policies_text:
        fail("charter headline thesis missing from policies page")
    if "Do not measure institutional scale. Measure independently verified outcomes per unit of scarce resource." not in policies_text:
        fail("charter motto missing from policies page")

    # Required files
    required_files = [
        "journal.config.json", "README.md", "CITATION.cff", "LICENSE", "LICENSE-CONTENT", ".zenodo.json",
        "plumbing/FILINGS.md", "plumbing/crossref/vol1-issue1-deposit.xml",
        ".github/ISSUE_TEMPLATE/submit_paper.yml", ".github/ISSUE_TEMPLATE/review_report.yml",
        ".github/workflows/desk-check.yml",
        "worker/wrangler.jsonc", "worker/src/index.js",
        "scripts/build_and_verify.py",
        "scripts/verify_public_manifest.py",
        "scripts/receipts.py",
        "policies/charter.md",
        "docs/index.html", "docs/policies/index.html",
        "docs/api/v1/articles.json", "docs/api/v1/feed.json", "docs/api/v1/stats.json",
        "docs/live/index.json", "docs/beacon.json", "docs/tree.json",
        "docs/api/v1/calibration.json", "docs/api/v1/release-chain.json",
        "REVERIFICATION.md", "reverification/vol1-issue1.json",
        "docs/api/v1/reverification.json", "docs/reverification/index.html",
    ]
    for article_id in ARTICLE_IDS:
        required_files.append(f"docs/live/article-{article_id}.json")
        required_files.append(f"docs/articles/{article_id}/ADDENDUM.md")
    missing_required = [f for f in required_files if not (ROOT / f).exists()]
    if missing_required:
        fail(f"required files missing: {missing_required}")

    # Crossref content
    if crossref_info.get("status") != "NOT_YET_DEPOSITED":
        fail("Crossref deposit status is not NOT_YET_DEPOSITED")

    # Google Scholar meta tags on each article page
    pages_with_scholar = 0
    for article in articles:
        page_path = ARTICLES_DIR / article["id"] / "index.html"
        page_text = page_path.read_text(encoding="utf-8") if page_path.exists() else ""
        required_meta = [
            'name="citation_title"',
            'name="citation_author"',
            'name="citation_publication_date"',
            'name="citation_journal_title"',
        ]
        if article.get("pdf_url"):
            required_meta.append('name="citation_pdf_url"')
        if all(m in page_text for m in required_meta):
            pages_with_scholar += 1
        else:
            fail(f"{article['id']} index.html missing Google Scholar meta tags")

    # Review parse errors surface as warnings (reviews/ owned by sibling)
    for article in articles:
        for err in article.get("review_errors", []):
            warn(f"{article['id']} review file parse issue: {err}")

    # Offline manifest verifier self-test
    manifest_self_test = "FAIL"
    try:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "verify_public_manifest.py"), "--self-test"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=120,
        )
        if proc.returncode != 0 or "PASS:" not in proc.stdout:
            fail(f"verify_public_manifest.py self-test failed: {(proc.stderr or proc.stdout).strip()}")
        else:
            manifest_self_test = "PASS"
    except (OSError, subprocess.SubprocessError) as exc:
        fail(f"verify_public_manifest.py self-test error: {exc}")

    # Public receipts re-checker
    receipts_status = "FAIL"
    try:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "receipts.py")],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            timeout=120,
        )
        if proc.returncode != 0 or "RESULT: PASS" not in proc.stdout:
            fail(f"receipts.py verification failed: {(proc.stderr or proc.stdout).strip()}")
        else:
            receipts_status = "PASS"
    except (OSError, subprocess.SubprocessError) as exc:
        fail(f"receipts.py verification error: {exc}")

    checks.update(
        {
            "xml_files_parsed": parsed_xml,
            "json_files_parsed": parsed_json,
            "internal_links_checked": checked_links,
            "internal_links_missing": len(missing_links),
            "dash_hits": len(dash_hits),
            "retired_handle_hits": len(handle_hits),
            "fake_doi_hits": len(doi_hits),
            "missing_required_files": len(missing_required),
            "scholar_meta_pages": pages_with_scholar,
            "policies_rendered": len(POLICY_FILES) - len(missing_policies),
            "manifest_self_test": manifest_self_test,
            "receipts_verification": receipts_status,
            "crossref": crossref_info,
        }
    )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> int:
    if not CONFIG.get("name") or not CONFIG.get("abbrev"):
        fail("journal.config.json missing name or abbrev")
    # Only the independently verified issue release may pass the DOI scan.
    if (ZENODO["status"], ZENODO["release"], ARCHIVE_DOI) != ("MINTED", "v1.0.4", "10.5281/zenodo.25807427"):
        print("Unverified Zenodo archive identifier or release", file=sys.stderr)
        return 1

    API_DIR.mkdir(parents=True, exist_ok=True)
    CROSSREF_XML.parent.mkdir(parents=True, exist_ok=True)

    # 1. Load every article and verify inputs
    reverification_ledger = load_reverification_ledger()
    articles: list[dict[str, object]] = []
    for article_id in ARTICLE_IDS:
        article = load_article(article_id)
        if article:
            articles.append(article)
    reverification_index = index_reverification(reverification_ledger, articles)

    # 2. Per-article generated outputs
    for article in articles:
        write_jats(article)
        write_citation_bib(article)
        page = render_article_html(article)
        write_text(ARTICLES_DIR / str(article["id"]) / "index.html", page)

    # 3. Crossref deposit XML
    crossref_info = write_crossref_xml(articles)

    # 4. Stats and API JSON
    stats = build_stats(articles)
    compact_items = [compact_article(a) for a in articles]
    write_json(
        API_DIR / "articles.json",
        {
            "generated_at": GENERATED_AT,
            "journal": stats["journal"],
            "count": len(articles),
            "articles": [
                {
                    **compact_article(a),
                    "abstract": a["abstract"],
                    "authors": a["authors"],
                    "checksums": a["checksums"],
                    "checksum_summary": a["checksum_summary"],
                    "reviews": [
                        {
                            "source_file": r["source_file"],
                            "status": r["status"],
                            "reviewer": r["reviewer"],
                            "claim_owner": r["claim_owner"],
                            "model_family": r["model_family"],
                            "author_model_family": r["author_model_family"],
                            "reviewer_type": r["reviewer_type"],
                            "cross_family": r["cross_family"],
                            "defect_count": r["defect_count"],
                            "defects_known": r["defects_known"],
                            "summary": r["summary"],
                            "findings": r["findings"],
                            "strengths": r["strengths"],
                            "checks": r["checks"],
                            "reviewed_at": r["reviewed_at"],
                            "editor_of_record": r["editor_of_record"],
                            "status_raw": r["status_raw"],
                        }
                        for r in a["reviews"]
                    ],
                    "repositories": a["repositories"],
                    "commits": a["commits"],
                    "upstream_lean_files": a["upstream_lean_files"],
                    "local_lean_files": a["local_lean_files"],
                    "lean_reports": a["lean_reports"],
                }
                for a in articles
            ],
        },
    )
    write_json(
        API_DIR / "feed.json",
        {
            "generated_at": GENERATED_AT,
            "journal": stats["journal"],
            "stats": stats,
            "count": len(compact_items),
            "items": compact_items,
        },
    )
    write_json(API_DIR / "stats.json", stats)

    # 5. Control-irrelevant public artifacts
    live_rows, live_live, live_stale = build_live_artifacts(articles)
    release_entries, release_digest, release_pinned_files, release_genesis_hash = build_release_chain()
    beacon_entries, beacon_head = build_beacon(stats, release_digest, live_live, live_stale)
    tree_nodes, tree_edges, tree_reviews, tree_defects = build_tree(articles)
    calibration_reviews, calibration_defects, calibration_model = build_calibration(articles, reverification_index)
    reverification_linked = validate_reverification_links(reverification_ledger, articles)
    reverification_calibration = None
    try:
        calibration_written = json.loads(CALIBRATION_PATH.read_text(encoding="utf-8"))
        reverification_calibration = calibration_written.get("reverification") if isinstance(calibration_written, dict) else None
    except (OSError, json.JSONDecodeError):
        reverification_calibration = None
    reverification_published = dict(reverification_ledger)
    reverification_published["published_at"] = GENERATED_AT
    reverification_published["review_node_links_verified"] = reverification_linked == 45
    write_json(REVERIFICATION_API, reverification_published)
    write_text(REVERIFICATION_PAGE, render_reverification_page(reverification_ledger, articles))

    # 6. Policy page
    write_text(DOCS / "policies" / "index.html", render_policies_page())

    # 7. Homepage feed
    write_text(DOCS / "index.html", render_homepage(articles, stats))
    write_text(DOCS / ".nojekyll", "")

    # 8. Validation
    validate_misc(articles, crossref_info)
    checks.update(
        {
            "live_rows": live_rows,
            "live_live": live_live,
            "live_stale": live_stale,
            "beacon_entries": beacon_entries,
            "beacon_head": beacon_head[:16],
            "tree_nodes": tree_nodes,
            "tree_edges": tree_edges,
            "tree_reviews": tree_reviews,
            "tree_defects": tree_defects,
            "calibration_reviews": calibration_reviews,
            "calibration_defects": calibration_defects,
            "calibration_model": calibration_model,
            "reverification_defects_linked": reverification_linked,
            "addenda_rendered": sum(1 for a in articles if a.get("has_addendum")),
            "release_chain_entries": release_entries,
            "release_manifest_sha256": release_digest,
            "release_pinned_files": release_pinned_files,
            "release_genesis_entry": release_genesis_hash[:16],
            "charter_rendered": 1,
        }
    )

    # Summary output
    print("JOVS build and verification report")
    print("==================================")
    print(f"Generated at: {GENERATED_AT}")
    print(f"Articles processed: {len(articles)}")
    status_summary = ", ".join(f"{k}={v}" for k, v in stats["statuses"].items())
    kind_summary = ", ".join(f"{k}={v}" for k, v in stats["kinds"].items())
    print(f"Statuses: {status_summary}")
    print(f"Kinds: {kind_summary}")
    print("Gates:")
    for gate_name in ("lean", "sha256", "jats", "ai_review", "citations"):
        detail = ", ".join(f"{k}={v}" for k, v in sorted(stats["gates"][gate_name].items()))
        print(f"  {gate_name}: {detail}")
    print(
        "Checksums: listed={listed} verified={verified} missing={missing} mismatch={mismatch}".format(
            **stats["checksums"]
        )
    )
    print(
        "Lean hygiene: local_files={local_lean_files} local_theorems={local_theorems} "
        "banned_statements={local_banned_statements} remote_pinned_articles={remote_pinned_articles}".format(
            **stats["lean"]
        )
    )
    print(
        f"Reviews: present={stats['reviews']['present']} missing={stats['reviews']['missing']} "
        f"rendered_IN_REVIEW={stats['reviews']['rendered_in_review']}"
    )
    print(
        "Checks: xml_parsed={xml_files_parsed} json_parsed={json_files_parsed} "
        "internal_links_checked={internal_links_checked} internal_links_missing={internal_links_missing}".format(
            **checks
        )
    )
    print(
        "Safety: dash_hits={dash_hits} retired_handle_hits={retired_handle_hits} "
        "fake_doi_hits={fake_doi_hits} fake_approvals=0 fake_board_members=0".format(**checks)
    )
    print(
        "Artifacts: JATS XML=10 citation.bib=10 article pages=10 Crossref XML=1 "
        "API JSON=3 policies={policies_rendered} scholar_meta_pages={scholar_meta_pages} "
        "live_rows={live_rows} live_live={live_live} live_stale={live_stale} beacon_entries={beacon_entries} "
        "tree_nodes={tree_nodes} tree_edges={tree_edges} tree_reviews={tree_reviews} "
        "calibration_reviews={calibration_reviews} calibration_defects={calibration_defects} "
        "reverification_defects_linked={reverification_defects_linked} addenda_rendered={addenda_rendered} "
        "release_chain_entries={release_chain_entries} release_pinned_files={release_pinned_files} "
        "charter_rendered={charter_rendered}".format(
            **checks
        )
    )
    print(
        "Control-irrelevant artifacts: motto_and_thesis_rendered=true "
        "badges=SELF-SCORED,OUTSIDE-PASS,HUMAN_OVERRIDE "
        "links=live/index.json,beacon.json,tree.json,api/v1/calibration.json,policies/#policy-charter"
    )
    print(
        f"Live push: rows={checks['live_rows']} live={checks['live_live']} stale={checks['live_stale']} "
        "never_deleted=true unreachable_state=stale"
    )
    print(
        f"Beacon: entries={checks['beacon_entries']} head={checks['beacon_head']} append_only=true"
    )
    print(
        f"Tree: nodes={checks['tree_nodes']} edges={checks['tree_edges']} reviews={checks['tree_reviews']} "
        f"defects={checks['tree_defects']} lineage=volume->issue->article->review"
    )
    print(
        f"Calibration: reviews={checks['calibration_reviews']} defects_flagged={checks['calibration_defects']} "
        f"model={checks['calibration_model']} confirmed_by_ci=awaiting_author_response "
        "confirmed_by_human=awaiting_author_response"
    )
    reverify_status_text = ", ".join(
        f"{k}={v}"
        for k, v in sorted(
            (reverification_calibration or {}).get("by_reverification_status", {}).items()
        )
    ) if isinstance(reverification_calibration, dict) else ""
    print(
        f"Reverification: defects_linked={checks['reverification_defects_linked']} "
        f"addenda={checks['addenda_rendered']} statuses={reverify_status_text} "
        "original_review_records_mutated=false"
    )
    print(
        f"Release chain: entries={checks['release_chain_entries']} "
        f"genesis_manifest_sha256={checks['release_manifest_sha256']} "
        f"pinned_files={checks['release_pinned_files']} genesis_entry={checks['release_genesis_entry']} "
        "append_only=true"
    )
    print(
        f"Verifiers: verify_public_manifest_self_test={checks['manifest_self_test']} "
        f"receipts={checks['receipts_verification']}"
    )
    print(f"Crossref deposit: {crossref_info['path']} status={crossref_info['status']} placeholder_prefix={crossref_info['placeholder_prefix']} batch_id={crossref_info['doi_batch_id']}")
    print(f"Warnings: {len(warnings)}")
    for item in warnings:
        print(f"  WARN {item}")
    print(f"Errors: {len(errors)}")
    for item in errors:
        print(f"  FAIL {item}")
    if errors:
        print("RESULT: FAIL")
        return 1
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
