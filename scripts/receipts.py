#!/usr/bin/env python3
"""Zero-dependency public receipts re-checker for JOVS.

Re-checks generated public artifacts and every article SHA256SUMS.txt from
local files only. Prints explicit cryptographic non-claims.
"""

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARTICLE_IDS = [f"jovs-2026-{n:04d}" for n in range(1, 11)]
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
SUMS_LINE = re.compile(r"^([0-9a-fA-F]{64})\s+\*?(.+)$")


class ReceiptError(Exception):
    pass


def canonical_json(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ReceiptError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_json(path, label):
    if path.is_symlink() or not path.is_file():
        raise ReceiptError(f"{label} missing or not a regular file: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=no_duplicate_keys)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ReceiptError(f"{label} parse error: {exc}") from exc


def entry_hash(entry):
    body = dict(entry)
    body.pop("entry_sha256", None)
    return sha256_bytes(canonical_json(body).encode("utf-8"))


def parse_sums(article_id):
    sums_path = ROOT / "docs" / "articles" / article_id / "SHA256SUMS.txt"
    if sums_path.is_symlink() or not sums_path.is_file():
        raise ReceiptError(f"missing SHA256SUMS.txt for {article_id}")
    raw = sums_path.read_bytes()
    entries = []
    for line in raw.decode("utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = SUMS_LINE.match(line)
        if not match:
            raise ReceiptError(f"malformed SHA256SUMS line in {article_id}: {line!r}")
        entries.append((match.group(1).lower(), match.group(2).strip()))
    if not entries:
        raise ReceiptError(f"empty SHA256SUMS.txt for {article_id}")
    return sums_path, raw, entries


def verify_article_sums():
    manifests = 0
    entries_total = 0
    for article_id in ARTICLE_IDS:
        sums_path, raw, entries = parse_sums(article_id)
        manifests += 1
        article_dir = sums_path.parent
        for declared, relpath in entries:
            target = article_dir / relpath
            if target.is_symlink() or not target.is_file():
                raise ReceiptError(f"{article_id}: missing or non-regular file {relpath}")
            actual = sha256_file(target)
            if actual != declared:
                raise ReceiptError(
                    f"{article_id}: SHA-256 mismatch for {relpath}: expected {declared}, got {actual}"
                )
            entries_total += 1
    if manifests != 10:
        raise ReceiptError(f"expected 10 SHA256SUMS.txt manifests, found {manifests}")
    return manifests, entries_total


def verify_live_index():
    base = ROOT / "docs" / "live"
    index = load_json(base / "index.json", "live/index.json")
    if index.get("schema") != "jovs-live-index-v1":
        raise ReceiptError("live/index.json schema mismatch")
    if index.get("never_deleted") is not True:
        raise ReceiptError("live/index.json must declare never_deleted=true")
    rows = index.get("rows")
    if not isinstance(rows, list):
        raise ReceiptError("live/index.json rows missing")
    if index.get("count") != len(rows):
        raise ReceiptError("live/index.json count mismatch")
    seen = []
    live = 0
    stale = 0
    for row in rows:
        if not isinstance(row, dict):
            raise ReceiptError("live/index.json row is not an object")
        aid = row.get("article_id")
        seen.append(aid)
        state = row.get("state")
        if state not in {"live", "stale"}:
            raise ReceiptError(f"live row {aid} has invalid state {state!r}")
        if state == "live":
            live += 1
        else:
            stale += 1
        filename = row.get("file")
        expected_file = f"article-{aid}.json"
        if filename != expected_file:
            raise ReceiptError(f"live row {aid} file name mismatch")
        row_path = base / filename
        if row_path.is_symlink() or not row_path.is_file():
            raise ReceiptError(f"live row file missing: {filename}")
        actual_row_sha = sha256_file(row_path)
        if row.get("row_sha256") != actual_row_sha:
            raise ReceiptError(f"live row {aid} row_sha256 mismatch")
        row_data = load_json(row_path, f"live/{filename}")
        if row_data.get("schema") != "jovs-live-article-v1":
            raise ReceiptError(f"live row {aid} schema mismatch")
        if row_data.get("article_id") != aid:
            raise ReceiptError(f"live row {aid} internal article_id mismatch")
        if row_data.get("status") != row.get("status"):
            raise ReceiptError(f"live row {aid} status mismatch")
        if row_data.get("state") != state or row_data.get("stale") is not (state == "stale"):
            raise ReceiptError(f"live row {aid} stale state mismatch")
        if row_data.get("never_deleted") is not True:
            raise ReceiptError(f"live row {aid} must declare never_deleted=true")
    if sorted(seen) != sorted(ARTICLE_IDS) or len(seen) != 10:
        raise ReceiptError(f"live/index.json must have exactly the 10 article rows, got {seen}")
    if index.get("live") != live or index.get("stale") != stale:
        raise ReceiptError("live/index.json live/stale counts mismatch")
    return len(rows), live, stale


def verify_beacon():
    beacon = load_json(ROOT / "docs" / "beacon.json", "beacon.json")
    if beacon.get("schema") != "jovs-beacon-v1":
        raise ReceiptError("beacon.json schema mismatch")
    if beacon.get("append_only") is not True:
        raise ReceiptError("beacon.json must declare append_only=true")
    entries = beacon.get("entries")
    if not isinstance(entries, list) or not entries:
        raise ReceiptError("beacon.json entries missing")
    if beacon.get("count") != len(entries):
        raise ReceiptError("beacon.json count mismatch")
    previous = None
    for index, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict):
            raise ReceiptError("beacon entry is not an object")
        if entry.get("seq") != index:
            raise ReceiptError(f"beacon entry sequence mismatch at {index}")
        if entry.get("prev") != previous:
            raise ReceiptError(f"beacon prev mismatch at {index}")
        claimed = entry.get("entry_sha256")
        if not isinstance(claimed, str) or not HEX64.fullmatch(claimed):
            raise ReceiptError(f"beacon entry hash invalid at {index}")
        if entry_hash(entry) != claimed:
            raise ReceiptError(f"beacon entry hash mismatch at {index}")
        state = entry.get("state")
        if not isinstance(state, dict) or entry.get("fingerprint") != sha256_bytes(canonical_json(state).encode("utf-8")):
            raise ReceiptError(f"beacon fingerprint mismatch at {index}")
        previous = claimed
    if beacon.get("head") != previous:
        raise ReceiptError("beacon head mismatch")
    return len(entries), previous


def verify_tree():
    tree = load_json(ROOT / "docs" / "tree.json", "tree.json")
    if tree.get("schema") != "jovs-lineage-tree-v1":
        raise ReceiptError("tree.json schema mismatch")
    nodes = tree.get("nodes")
    edges = tree.get("edges")
    if not isinstance(nodes, list) or not isinstance(edges, list):
        raise ReceiptError("tree.json nodes or edges missing")
    by_id = {}
    type_counts = {"volume": 0, "issue": 0, "article": 0, "review": 0}
    for node in nodes:
        if not isinstance(node, dict):
            raise ReceiptError("tree node is not an object")
        node_id = node.get("id")
        if not isinstance(node_id, str) or node_id in by_id:
            raise ReceiptError(f"duplicate or invalid tree node id: {node_id}")
        node_type = node.get("type")
        if node_type not in type_counts:
            raise ReceiptError(f"invalid tree node type: {node_type}")
        type_counts[node_type] += 1
        by_id[node_id] = node
    if type_counts != {"volume": 1, "issue": 1, "article": 10, "review": 10}:
        raise ReceiptError(f"tree node counts mismatch: {type_counts}")
    expected_edges = 0
    for node_id, node in by_id.items():
        parent = node.get("parent")
        if node.get("type") == "volume":
            if parent is not None:
                raise ReceiptError("volume node must be root")
            continue
        if parent not in by_id:
            raise ReceiptError(f"missing parent for {node_id}")
        expected_edges += 1
        if node.get("type") == "issue" and by_id[parent].get("type") != "volume":
            raise ReceiptError("issue parent must be volume")
        if node.get("type") == "article" and by_id[parent].get("type") != "issue":
            raise ReceiptError("article parent must be issue")
        if node.get("type") == "review" and by_id[parent].get("type") != "article":
            raise ReceiptError("review parent must be article")
    edge_pairs = []
    for edge in edges:
        if not isinstance(edge, dict):
            raise ReceiptError("tree edge is not an object")
        pair = (edge.get("from"), edge.get("to"))
        edge_pairs.append(pair)
        target = by_id.get(pair[1])
        if target is None or target.get("parent") != pair[0]:
            raise ReceiptError(f"tree edge mismatch: {pair}")
    if len(edges) != expected_edges or len(set(edge_pairs)) != len(edge_pairs):
        raise ReceiptError("tree edge count or duplicate mismatch")
    article_ids = sorted(
        node.get("article_id") for node in nodes if node.get("type") == "article"
    )
    if article_ids != ARTICLE_IDS:
        raise ReceiptError("tree article ids mismatch")
    counts = tree.get("counts")
    expected_counts = {
        "volume": 1,
        "issue": 1,
        "article": 10,
        "review": 10,
        "defect": 45,
        "nodes": 22,
        "edges": 21,
        "roots": 1,
        "orphan_edges": 0,
    }
    if counts != expected_counts:
        raise ReceiptError(f"tree counts mismatch: {counts}")
    return len(nodes), len(edges), type_counts


def verify_calibration():
    calibration = load_json(ROOT / "docs" / "api" / "v1" / "calibration.json", "calibration.json")
    if calibration.get("schema") != "jovs-reviewer-calibration-v1":
        raise ReceiptError("calibration.json schema mismatch")
    if calibration.get("ledger_type") != "calibration_only":
        raise ReceiptError("calibration.json must be calibration_only")
    if calibration.get("reviews_total") != 10:
        raise ReceiptError("calibration.json reviews_total is not 10")
    reviewer_model = calibration.get("reviewer_model")
    if not isinstance(reviewer_model, str) or "deepseek-flash" not in reviewer_model:
        raise ReceiptError("calibration.json reviewer_model is not deepseek-flash")
    articles = calibration.get("articles")
    defects = calibration.get("defects")
    if not isinstance(articles, list) or len(articles) != 10:
        raise ReceiptError("calibration.json must have 10 article rows")
    if not isinstance(defects, list):
        raise ReceiptError("calibration.json defects list missing")
    total = calibration.get("defects_flagged_total")
    if total != len(defects) or total != sum(int(a.get("defects_flagged", -1)) for a in articles):
        raise ReceiptError("calibration.json defect totals mismatch")
    by_severity = calibration.get("by_severity")
    by_category = calibration.get("by_category")
    if not isinstance(by_severity, dict) or sum(by_severity.values()) != total:
        raise ReceiptError("calibration.json severity totals mismatch")
    if not isinstance(by_category, dict) or sum(by_category.values()) != total:
        raise ReceiptError("calibration.json category totals mismatch")
    ci = calibration.get("confirmed_by_ci")
    human = calibration.get("confirmed_by_human")
    if not isinstance(ci, dict) or ci.get("status") != "awaiting_author_response" or ci.get("count") != 0:
        raise ReceiptError("calibration.json confirmed_by_ci must be awaiting_author_response with count 0")
    if not isinstance(human, dict) or human.get("status") != "awaiting_author_response" or human.get("count") != 0:
        raise ReceiptError("calibration.json confirmed_by_human must be awaiting_author_response with count 0")
    tree = load_json(ROOT / "docs" / "tree.json", "tree.json")
    review_nodes = {
        node.get("id"): node
        for node in tree.get("nodes", [])
        if isinstance(node, dict) and node.get("type") == "review"
    }
    allowed_statuses = {"FIXED_VERIFIED", "VERIFIED_PRESENT", "RECONCILED_IN_ADDENDUM"}
    for defect in defects:
        if defect.get("confirmed_by_ci") != "awaiting_author_response":
            raise ReceiptError("calibration defect confirmed_by_ci is not awaiting_author_response")
        if defect.get("confirmed_by_human") != "awaiting_author_response":
            raise ReceiptError("calibration defect confirmed_by_human is not awaiting_author_response")
        rid = defect.get("review_node_id")
        node = review_nodes.get(rid)
        if not isinstance(node, dict):
            raise ReceiptError(f"calibration defect review_node_id is not a real review node: {rid}")
        if node.get("article_id") != defect.get("article_id"):
            raise ReceiptError(f"calibration defect review node article mismatch: {rid}")
        if defect.get("reverification_status") not in allowed_statuses:
            raise ReceiptError(f"calibration defect reverification_status invalid: {defect.get('reverification_status')}")
        addendum = defect.get("addendum_file")
        if not isinstance(addendum, str) or not (ROOT / addendum).is_file():
            raise ReceiptError(f"calibration defect addendum missing: {addendum}")
    separation = calibration.get("scoring_separation")
    if not isinstance(separation, dict) or separation.get("self_scored") is not True or separation.get("outside_pass") != 0:
        raise ReceiptError("calibration.json scoring separation mismatch")
    if calibration.get("human_override", {}).get("events") != 0:
        raise ReceiptError("calibration.json human_override events must be 0 when none filed")
    return total, reviewer_model


def verify_reverification():
    ledger = load_json(ROOT / "docs" / "api" / "v1" / "reverification.json", "reverification.json")
    if ledger.get("schema") != "jovs-reverification-ledger-v1":
        raise ReceiptError("reverification.json schema mismatch")
    if ledger.get("append_only") is not True:
        raise ReceiptError("reverification.json must declare append_only=true")
    if ledger.get("original_review_records_mutated") is not False:
        raise ReceiptError("reverification.json must declare original_review_records_mutated=false")
    tree = load_json(ROOT / "docs" / "tree.json", "tree.json")
    review_nodes = {
        node.get("id"): node
        for node in tree.get("nodes", [])
        if isinstance(node, dict) and node.get("type") == "review"
    }
    articles = ledger.get("articles")
    if not isinstance(articles, list) or len(articles) != 10:
        raise ReceiptError("reverification.json must have 10 article entries")
    allowed_statuses = {"FIXED_VERIFIED", "VERIFIED_PRESENT", "RECONCILED_IN_ADDENDUM"}
    total = 0
    status_counts = {}
    for row in articles:
        if not isinstance(row, dict):
            raise ReceiptError("reverification article row is not an object")
        aid = row.get("article_id")
        rid = row.get("review_node_id")
        node = review_nodes.get(rid)
        if not isinstance(node, dict) or node.get("article_id") != aid:
            raise ReceiptError(f"reverification article {aid} review_node_id is not a real review node: {rid}")
        addendum = row.get("addendum_file")
        if not isinstance(addendum, str) or not (ROOT / addendum).is_file():
            raise ReceiptError(f"reverification article {aid} addendum missing: {addendum}")
        defects = row.get("defects")
        if not isinstance(defects, list):
            raise ReceiptError(f"reverification article {aid} defects missing")
        if len(defects) != row.get("defects_flagged"):
            raise ReceiptError(f"reverification article {aid} defect count mismatch")
        for defect in defects:
            if not isinstance(defect, dict):
                raise ReceiptError(f"reverification article {aid} defect is not an object")
            if defect.get("review_node_id") != rid:
                raise ReceiptError(f"reverification defect review_node_id mismatch for {aid}")
            if defect.get("original_review_record_mutated") is not False:
                raise ReceiptError(f"reverification defect mutated flag invalid for {aid}")
            status = defect.get("reverification_status")
            if status not in allowed_statuses:
                raise ReceiptError(f"reverification defect status invalid for {aid}: {status}")
            status_counts[status] = status_counts.get(status, 0) + 1
            total += 1
    if total != 45:
        raise ReceiptError(f"reverification.json expected 45 defects, found {total}")
    summary = ledger.get("summary")
    if not isinstance(summary, dict) or summary.get("defects_total") != total:
        raise ReceiptError("reverification.json summary defects_total mismatch")
    if summary.get("by_reverification_status") != dict(sorted(status_counts.items())):
        raise ReceiptError("reverification.json status summary mismatch")
    return len(articles), total


def recompute_issue_manifest():
    manifest_articles = []
    total_entries = 0
    for article_id in ARTICLE_IDS:
        sums_path, raw, entries = parse_sums(article_id)
        article_dir = sums_path.parent
        entry_rows = []
        for declared, relpath in entries:
            target = article_dir / relpath
            if target.is_symlink() or not target.is_file():
                raise ReceiptError(f"{article_id}: missing or non-regular file {relpath}")
            entry_rows.append(
                {
                    "path": relpath,
                    "bytes": target.stat().st_size,
                    "sha256": sha256_file(target),
                }
            )
        entry_rows.sort(key=lambda item: item["path"])
        total_entries += len(entry_rows)
        manifest_articles.append(
            {
                "id": article_id,
                "sha256sums_path": f"docs/articles/{article_id}/SHA256SUMS.txt",
                "sha256sums_bytes": len(raw),
                "sha256sums_sha256": sha256_bytes(raw),
                "entries": entry_rows,
            }
        )
    manifest = {
        "schema": "jovs-issue-sha256-v1",
        "volume": 1,
        "issue": 1,
        "article_count": 10,
        "articles": manifest_articles,
    }
    digest = sha256_bytes(canonical_json(manifest).encode("utf-8"))
    return manifest, digest, total_entries


def verify_release_chain():
    chain = load_json(ROOT / "docs" / "api" / "v1" / "release-chain.json", "release-chain.json")
    if chain.get("schema") != "jovs-release-chain-v1":
        raise ReceiptError("release-chain.json schema mismatch")
    if chain.get("append_only") is not True:
        raise ReceiptError("release-chain.json must declare append_only=true")
    entries = chain.get("entries")
    if not isinstance(entries, list) or not entries:
        raise ReceiptError("release-chain.json entries missing")
    if chain.get("count") != len(entries):
        raise ReceiptError("release-chain.json count mismatch")
    previous = None
    for index, entry in enumerate(entries, start=1):
        if not isinstance(entry, dict):
            raise ReceiptError("release-chain entry is not an object")
        if entry.get("seq") != index:
            raise ReceiptError(f"release-chain sequence mismatch at {index}")
        if entry.get("prev") != previous:
            raise ReceiptError(f"release-chain prev mismatch at {index}")
        claimed = entry.get("entry_sha256")
        if not isinstance(claimed, str) or not HEX64.fullmatch(claimed):
            raise ReceiptError(f"release-chain entry hash invalid at {index}")
        if entry_hash(entry) != claimed:
            raise ReceiptError(f"release-chain entry hash mismatch at {index}")
        previous = claimed
    if chain.get("head") != previous:
        raise ReceiptError("release-chain head mismatch")
    genesis = entries[0]
    if genesis.get("type") != "genesis" or genesis.get("tag") != "vol1-issue1":
        raise ReceiptError("release-chain genesis entry mismatch")
    manifest, digest, total_entries = recompute_issue_manifest()
    latest = entries[-1]
    if latest.get("manifest_schema") != manifest["schema"]:
        raise ReceiptError("release-chain manifest schema mismatch")
    if latest.get("manifest_sha256") != digest:
        raise ReceiptError("release-chain manifest_sha256 does not match current issue manifest")
    if latest.get("manifest_article_count") != 10:
        raise ReceiptError("release-chain manifest_article_count mismatch")
    if latest.get("manifest_file_count") != total_entries:
        raise ReceiptError("release-chain manifest_file_count mismatch")
    claimed_articles = latest.get("manifest_articles")
    if not isinstance(claimed_articles, list) or len(claimed_articles) != 10:
        raise ReceiptError("release-chain manifest_articles mismatch")
    for claimed_row, actual_row in zip(claimed_articles, manifest["articles"]):
        if claimed_row.get("id") != actual_row["id"]:
            raise ReceiptError("release-chain article id order mismatch")
        if claimed_row.get("sha256sums_sha256") != actual_row["sha256sums_sha256"]:
            raise ReceiptError(f"release-chain sha256sums digest mismatch for {actual_row['id']}")
        if claimed_row.get("sha256sums_bytes") != actual_row["sha256sums_bytes"]:
            raise ReceiptError(f"release-chain sha256sums bytes mismatch for {actual_row['id']}")
        if claimed_row.get("entry_count") != len(actual_row["entries"]):
            raise ReceiptError(f"release-chain entry count mismatch for {actual_row['id']}")
    return len(entries), digest, total_entries


def main():
    global ROOT
    if len(sys.argv) > 1:
        ROOT = Path(sys.argv[1]).resolve()
    print("JOVS public receipts re-check")
    print("=============================")
    print("Source: local files only under docs/ and docs/articles/ (no network, no secrets)")
    failures = []
    passed = 0
    try:
        manifests, entries = verify_article_sums()
        print(f"PASS: article SHA256SUMS manifests={manifests} entries_verified={entries}")
        passed += 1
    except ReceiptError as exc:
        failures.append(("article SHA256SUMS", str(exc)))
    try:
        rows, live, stale = verify_live_index()
        print(f"PASS: live/index.json rows={rows} live={live} stale={stale} never_deleted=true")
        passed += 1
    except ReceiptError as exc:
        failures.append(("live/index.json", str(exc)))
    try:
        count, head = verify_beacon()
        print(f"PASS: beacon.json entries={count} head={head[:16]}")
        passed += 1
    except ReceiptError as exc:
        failures.append(("beacon.json", str(exc)))
    try:
        nodes, edges, type_counts = verify_tree()
        print(
            f"PASS: tree.json nodes={nodes} edges={edges} "
            f"volume={type_counts['volume']} issue={type_counts['issue']} "
            f"article={type_counts['article']} review={type_counts['review']}"
        )
        passed += 1
    except ReceiptError as exc:
        failures.append(("tree.json", str(exc)))
    try:
        total, model = verify_calibration()
        print(
            f"PASS: calibration.json reviews=10 model={model} defects_flagged={total} "
            "confirmed_by_ci=awaiting_author_response confirmed_by_human=awaiting_author_response"
        )
        passed += 1
    except ReceiptError as exc:
        failures.append(("calibration.json", str(exc)))
    try:
        reverify_articles, reverify_defects = verify_reverification()
        print(
            f"PASS: reverification.json articles={reverify_articles} defects={reverify_defects} "
            "links_to_real_review_nodes=true original_review_records_mutated=false"
        )
        passed += 1
    except ReceiptError as exc:
        failures.append(("reverification.json", str(exc)))
    try:
        chain_count, digest, pinned_files = verify_release_chain()
        print(
            f"PASS: release-chain.json entries={chain_count} "
            f"genesis_manifest_sha256={digest} pinned_files={pinned_files} matches_current_issue_manifest=true"
        )
        passed += 1
    except ReceiptError as exc:
        failures.append(("release-chain.json", str(exc)))
    print(
        "CRYPTOGRAPHIC NON-CLAIMS: valid SHA-256 in same mutable repo != independent signer; "
        "AI review signatures != distinct human operators; "
        "public handles != real-world legal identity"
    )
    print(f"Checks passed: {passed}")
    print(f"Failures: {len(failures)}")
    for label, message in failures:
        print(f"  FAIL {label}: {message}")
    if failures:
        print("RESULT: FAIL")
        return 1
    print("RESULT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
