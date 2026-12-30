#!/usr/bin/env python3
"""Offline integrity verification for a JOVS public tree.

Manifest trust comes from an independently pinned digest and revision passed on
the command line, never from this mutable repository's own say-so.

Schema: jovs-tree-sha256-v1
Required top-level keys: schema, repo, revision, git_tree, file_count, files
Each file entry has exact keys: path, bytes, sha256
"""

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path

HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
REPO = "staccDOTsol/jovs"
SCHEMA = "jovs-tree-sha256-v1"


def _no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate manifest key: {key}")
        result[key] = value
    return result


def _safe_relpath(name):
    if not isinstance(name, str) or not name:
        raise ValueError("unsafe file name")
    if name.startswith("/") or name.endswith("/") or "//" in name:
        raise ValueError(f"unsafe file path: {name!r}")
    if "\\" in name or "\x00" in name:
        raise ValueError(f"unsafe file path: {name!r}")
    parts = name.split("/")
    for part in parts:
        if part in {"", ".", "..", ".git"}:
            raise ValueError(f"unsafe file path segment: {name!r}")
    return parts


def _walk_regular_files(root):
    """Return (files, errors) without following symlinks anywhere under root."""
    files = {}
    errors = []
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("root must be a real directory, not a symlink")

    def visit(directory, prefix):
        with os.scandir(directory) as entries:
            for entry in sorted(entries, key=lambda e: e.name):
                rel = entry.name if not prefix else prefix + "/" + entry.name
                if not prefix and entry.name == ".git":
                    continue
                if entry.is_symlink():
                    errors.append(f"symlink not allowed: {rel}")
                    continue
                if entry.is_dir(follow_symlinks=False):
                    visit(Path(entry.path), rel)
                    continue
                if entry.is_file(follow_symlinks=False):
                    files[rel] = Path(entry.path)
                    continue
                errors.append(f"not a regular file: {rel}")

    visit(root, "")
    return files, errors


def check(root, manifest_file, expected_digest, expected_revision):
    if not isinstance(expected_digest, str) or not HEX64.fullmatch(expected_digest):
        raise ValueError("Expected manifest SHA-256 must be a lowercase full 64-hex digest")
    if not isinstance(expected_revision, str) or not HEX40.fullmatch(expected_revision):
        raise ValueError("Expected Git revision must be a lowercase full 40-hex digest")
    manifest_path = Path(manifest_file)
    if manifest_path.is_symlink() or not manifest_path.is_file():
        raise ValueError("manifest must be a regular file, not a symlink")
    raw = manifest_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_digest:
        raise ValueError("manifest SHA-256 mismatch")
    try:
        manifest = json.loads(raw.decode("utf-8"), object_pairs_hook=_no_duplicate_keys)
    except UnicodeDecodeError as exc:
        raise ValueError(f"manifest is not UTF-8: {exc}") from exc
    if not isinstance(manifest, dict) or set(manifest) != {
        "schema",
        "repo",
        "revision",
        "git_tree",
        "file_count",
        "files",
    }:
        raise ValueError("invalid manifest schema keys")
    if manifest["schema"] != SCHEMA or manifest["repo"] != REPO:
        raise ValueError("manifest schema or repository mismatch")
    if manifest["revision"] != expected_revision:
        raise ValueError("manifest revision mismatch")
    if not isinstance(manifest["git_tree"], str) or not HEX40.fullmatch(manifest["git_tree"]):
        raise ValueError("invalid Git tree identifier")
    entries = manifest["files"]
    if not isinstance(entries, list) or type(manifest["file_count"]) is not int or not entries:
        raise ValueError("invalid manifest file count")
    if len(entries) != manifest["file_count"]:
        raise ValueError("incorrect manifest file count")

    expected = {}
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"path", "bytes", "sha256"}:
            raise ValueError("invalid file entry keys")
        name, size, digest = entry["path"], entry["bytes"], entry["sha256"]
        _safe_relpath(name)
        if name in expected:
            raise ValueError(f"duplicate manifest path: {name}")
        if type(size) is not int or size < 0:
            raise ValueError(f"invalid byte length for {name}")
        if not isinstance(digest, str) or not HEX64.fullmatch(digest):
            raise ValueError(f"invalid SHA-256 digest for {name}")
        expected[name] = (size, digest)

    observed, errors = _walk_regular_files(root)
    missing = set(expected) - set(observed)
    unexpected = set(observed) - set(expected)
    errors.extend(f"missing {name}" for name in sorted(missing))
    errors.extend(f"unexpected {name}" for name in sorted(unexpected))

    for name in sorted(set(expected) & set(observed)):
        path = observed[name]
        size, digest = expected[name]
        hasher = hashlib.sha256()
        actual_size = 0
        with path.open("rb") as handle:
            for block in iter(lambda: handle.read(1024 * 1024), b""):
                actual_size += len(block)
                hasher.update(block)
        if actual_size != size:
            errors.append(f"byte mismatch: {name}")
        elif hasher.hexdigest() != digest:
            errors.append(f"SHA-256 mismatch: {name}")
    if errors:
        raise ValueError("; ".join(errors))
    return len(expected), sum(item[0] for item in expected.values())


def _canonical_json(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _expect_fail(label, function, needles=None):
    try:
        function()
    except (ValueError, OSError, TypeError) as exc:
        message = str(exc)
        if needles and not any(needle in message for needle in needles):
            raise AssertionError(f"self-test {label}: expected {needles}, got {message!r}") from exc
        return message
    raise AssertionError(f"self-test {label}: expected failure but check passed")


def self_test():
    checks_run = []
    revision = "a" * 40
    git_tree = "b" * 40
    with tempfile.TemporaryDirectory() as tmp_raw:
        tmp = Path(tmp_raw)
        root = tmp / "root"
        root.mkdir()
        (root / "nested").mkdir()
        (root / "alpha.txt").write_bytes(b"alpha\n")
        (root / "nested" / "beta.bin").write_bytes(b"beta-data")
        files = []
        for rel in ("alpha.txt", "nested/beta.bin"):
            target = root / rel
            files.append(
                {
                    "path": rel,
                    "bytes": target.stat().st_size,
                    "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
                }
            )
        manifest = {
            "schema": SCHEMA,
            "repo": REPO,
            "revision": revision,
            "git_tree": git_tree,
            "file_count": len(files),
            "files": files,
        }
        manifest_file = tmp / "manifest.json"
        raw = _canonical_json(manifest)
        manifest_file.write_bytes(raw)
        digest = hashlib.sha256(raw).hexdigest()
        count, size = check(root, manifest_file, digest, revision)
        assert count == 2 and size == 6 + 9
        checks_run.append("accept-good-manifest")

        _expect_fail(
            "wrong-expected-digest",
            lambda: check(root, manifest_file, "0" * 64, revision),
            ["manifest SHA-256 mismatch"],
        )
        checks_run.append("reject-wrong-expected-digest")
        _expect_fail(
            "wrong-expected-revision",
            lambda: check(root, manifest_file, digest, "c" * 40),
            ["manifest revision mismatch"],
        )
        checks_run.append("reject-wrong-revision")
        _expect_fail(
            "bad-expected-revision-format",
            lambda: check(root, manifest_file, digest, "A" * 40),
            ["lowercase full 40-hex"],
        )
        checks_run.append("reject-bad-revision-format")

        duplicate = tmp / "duplicate.json"
        duplicate.write_text(
            '{"schema":"jovs-tree-sha256-v1","schema":"jovs-tree-sha256-v1","repo":"'
            + REPO
            + '","revision":"'
            + revision
            + '","git_tree":"'
            + git_tree
            + '","file_count":1,"files":[]}',
            encoding="utf-8",
        )
        dup_digest = hashlib.sha256(duplicate.read_bytes()).hexdigest()
        _expect_fail(
            "duplicate-json-keys",
            lambda: check(root, duplicate, dup_digest, revision),
            ["duplicate manifest key"],
        )
        checks_run.append("reject-duplicate-json-keys")

        outside = tmp / "outside.txt"
        outside.write_bytes(b"alpha\n")
        link_root = tmp / "linkroot"
        link_root.mkdir()
        (link_root / "nested").mkdir()
        os.symlink(str(outside), str(link_root / "alpha.txt"))
        (link_root / "nested" / "beta.bin").write_bytes(b"beta-data")
        _expect_fail(
            "symlink",
            lambda: check(link_root, manifest_file, digest, revision),
            ["symlink not allowed"],
        )
        checks_run.append("reject-symlink")

        fifo_root = tmp / "fiforoot"
        fifo_root.mkdir()
        os.mkfifo(str(fifo_root / "alpha.txt"))
        (fifo_root / "nested").mkdir()
        (fifo_root / "nested" / "beta.bin").write_bytes(b"beta-data")
        _expect_fail(
            "non-regular",
            lambda: check(fifo_root, manifest_file, digest, revision),
            ["not a regular file"],
        )
        checks_run.append("reject-non-regular-file")

        missing_root = tmp / "missingroot"
        missing_root.mkdir()
        (missing_root / "nested").mkdir()
        (missing_root / "nested" / "beta.bin").write_bytes(b"beta-data")
        _expect_fail(
            "missing-file",
            lambda: check(missing_root, manifest_file, digest, revision),
            ["missing alpha.txt"],
        )
        checks_run.append("reject-missing-file")

        extra_root = tmp / "extraroot"
        extra_root.mkdir()
        (extra_root / "nested").mkdir()
        (extra_root / "alpha.txt").write_bytes(b"alpha\n")
        (extra_root / "nested" / "beta.bin").write_bytes(b"beta-data")
        (extra_root / "extra.txt").write_bytes(b"extra")
        _expect_fail(
            "extra-file",
            lambda: check(extra_root, manifest_file, digest, revision),
            ["unexpected extra.txt"],
        )
        checks_run.append("reject-extra-file")

        byte_root = tmp / "byteroot"
        byte_root.mkdir()
        (byte_root / "nested").mkdir()
        (byte_root / "alpha.txt").write_bytes(b"alpha-LONGER\n")
        (byte_root / "nested" / "beta.bin").write_bytes(b"beta-data")
        _expect_fail(
            "byte-mismatch",
            lambda: check(byte_root, manifest_file, digest, revision),
            ["byte mismatch: alpha.txt"],
        )
        checks_run.append("reject-byte-mismatch")

        sha_root = tmp / "sharoot"
        sha_root.mkdir()
        (sha_root / "nested").mkdir()
        (sha_root / "alpha.txt").write_bytes(b"alphb\n")
        (sha_root / "nested" / "beta.bin").write_bytes(b"beta-data")
        _expect_fail(
            "sha256-mismatch",
            lambda: check(sha_root, manifest_file, digest, revision),
            ["SHA-256 mismatch: alpha.txt"],
        )
        checks_run.append("reject-sha256-mismatch")

        unsafe_manifest = {
            "schema": SCHEMA,
            "repo": REPO,
            "revision": revision,
            "git_tree": git_tree,
            "file_count": 1,
            "files": [{"path": "../escape.txt", "bytes": 1, "sha256": "a" * 64}],
        }
        unsafe_file = tmp / "unsafe.json"
        unsafe_raw = _canonical_json(unsafe_manifest)
        unsafe_file.write_bytes(unsafe_raw)
        unsafe_digest = hashlib.sha256(unsafe_raw).hexdigest()
        _expect_fail(
            "unsafe-path",
            lambda: check(root, unsafe_file, unsafe_digest, revision),
            ["unsafe file path"],
        )
        checks_run.append("reject-unsafe-path")

        wrong_schema = dict(manifest)
        wrong_schema["schema"] = "wrong-schema"
        wrong_file = tmp / "wrong-schema.json"
        wrong_raw = _canonical_json(wrong_schema)
        wrong_file.write_bytes(wrong_raw)
        wrong_digest = hashlib.sha256(wrong_raw).hexdigest()
        _expect_fail(
            "wrong-schema",
            lambda: check(root, wrong_file, wrong_digest, revision),
            ["schema or repository mismatch"],
        )
        checks_run.append("reject-wrong-schema")
    return checks_run


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", nargs="?", type=Path, help="Exact public tree checkout; manifest must be outside it")
    parser.add_argument("manifest", nargs="?", type=Path)
    parser.add_argument("--expected-manifest-sha256")
    parser.add_argument("--expected-revision")
    parser.add_argument("--self-test", action="store_true", help="Run built-in verifier self-test")
    args = parser.parse_args()
    if args.self_test:
        try:
            names = self_test()
        except (AssertionError, OSError, ValueError) as exc:
            print(f"FAIL: self-test: {exc}", file=sys.stderr)
            return 1
        print(f"PASS: verify_public_manifest self-test {len(names)} checks: {', '.join(names)}")
        return 0
    if args.root is None or args.manifest is None:
        parser.error("root and manifest are required unless --self-test is used")
    if not args.expected_manifest_sha256 or not args.expected_revision:
        parser.error("--expected-manifest-sha256 and --expected-revision are required")
    try:
        count, total_size = check(
            args.root,
            args.manifest,
            args.expected_manifest_sha256,
            args.expected_revision,
        )
    except (OSError, ValueError, TypeError) as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    print(
        f"PASS: {count} files, {total_size} bytes match independently pinned manifest; "
        "no missing or extra files"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
