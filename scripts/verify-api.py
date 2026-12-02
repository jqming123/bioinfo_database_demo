#!/usr/bin/env python3
"""Check the running backend against the real-data acceptance cases.

The database, browser and packaging checks remain manual. This script only
exercises HTTP endpoints. It works on Windows, macOS and Linux with Python 3.10+.
"""
import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "database" / "acceptance-cases.json"
EDITIONS = ("starter", "solution")
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def request(base_url, path):
    url = base_url.rstrip("/") + path
    try:
        with OPENER.open(url, timeout=20) as response:
            raw = response.read().decode("utf-8")
            return response.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            body = json.loads(raw) if raw else None
        except json.JSONDecodeError:
            body = None
        return exc.code, body
    except urllib.error.URLError:
        return 0, None


def check(name, passed, failures):
    if passed:
        print(f"[OK] {name}")
    else:
        print(f"[FAIL] {name}")
        failures[0] += 1


def gene_ids(body):
    return [row.get("gene_id_int_pk") for row in (body or {}).get("geneList", [])]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--edition", choices=EDITIONS, required=True)
    parser.add_argument("--base-url", default="http://127.0.0.1:8080/api")
    args = parser.parse_args()

    cases = json.loads(CASES.read_text(encoding="utf-8"))
    expected = cases["editions"][args.edition]["expected"]
    failures = [0]

    health_status, health = request(args.base_url, "/health/live")
    check(
        "A02 web liveness",
        health_status == 200 and (health or {}).get("application") == "bioinfo_database_demo",
        failures,
    )

    chrom_status, chrom = request(args.base_url, "/genome/chromosomes?species_id=1")
    counts = {}
    if chrom_status == 200 and isinstance(chrom, list):
        for item in chrom:
            counts[str(item.get("chrom"))] = int(item.get("gene_count"))
    check(
        "A03 chromosome counts",
        chrom_status == 200
        and len(counts) == 2
        and counts.get("1") == int(expected["chromosomeCounts"]["1"])
        and counts.get("2") == int(expected["chromosomeCounts"]["2"]),
        failures,
    )

    all_status, all_body = request(
        args.base_url, "/genome/genes/page?species_id=1&currentPage=1&pageSize=10"
    )
    check(
        "A04 all genes page",
        all_status == 200
        and (all_body or {}).get("totalNumber") == int(expected["total"])
        and len((all_body or {}).get("geneList", [])) == 10,
        failures,
    )

    chrom_one = int(expected["chromosomeCounts"]["1"])
    chrom_two = int(expected["chromosomeCounts"]["2"])
    first_status, first = request(
        args.base_url, "/genome/genes/page?species_id=1&chrom=1&currentPage=1&pageSize=10"
    )
    second_status, second = request(
        args.base_url, "/genome/genes/page?species_id=1&chrom=1&currentPage=2&pageSize=10"
    )
    ids1 = gene_ids(first)
    ids2 = gene_ids(second)
    second_expected = min(10, max(0, chrom_one - 10))
    check(
        "A05 stable chromosome pagination",
        first_status == 200
        and second_status == 200
        and (first or {}).get("totalNumber") == chrom_one
        and (second or {}).get("totalNumber") == chrom_one
        and len(ids1) == min(10, chrom_one)
        and len(ids2) == second_expected
        and not set(ids1) & set(ids2),
        failures,
    )

    past_status, past = request(
        args.base_url,
        f"/genome/genes/page?species_id=1&chrom=2&currentPage={int(expected['emptyPage'])}&pageSize=10",
    )
    check(
        "A06 out-of-range page",
        past_status == 200
        and (past or {}).get("totalNumber") == chrom_two
        and len((past or {}).get("geneList", [])) == 0,
        failures,
    )

    detail_status, detail = request(
        args.base_url, f"/genome/genes/{int(expected['sampleGenePk'])}"
    )
    missing_status, missing = request(args.base_url, "/genome/genes/999999")
    check(
        "A07 detail and 404",
        detail_status == 200
        and (detail or {}).get("gene_id_int_pk") == int(expected["sampleGenePk"])
        and missing_status == 404
        and (missing or {}).get("code") == "GENE_NOT_FOUND",
        failures,
    )

    invalid = (
        ("currentPage=0", "/genome/genes/page?currentPage=0"),
        ("pageSize=101", "/genome/genes/page?pageSize=101"),
        ("species_id=2", "/genome/chromosomes?species_id=2"),
        ("chrom=3", "/genome/genes/page?chrom=3"),
        ("currentPage=abc", "/genome/genes/page?currentPage=abc"),
        ("genePk=abc", "/genome/genes/abc"),
    )
    for label, path in invalid:
        status, body = request(args.base_url, path)
        check(
            f"A08-A09 {label}",
            status == 400 and (body or {}).get("code") == "INVALID_ARGUMENT",
            failures,
        )

    if args.edition == "solution":
        term = str(expected["keyword"])
        encoded = urllib.parse.quote(term, safe="")
        variants = (
            encoded,
            urllib.parse.quote(term.upper(), safe=""),
            f"%20{encoded}%20",
        )
        for variant in variants:
            status, body = request(
                args.base_url, f"/genome/genes/page?keyword={variant}&pageSize=10"
            )
            check(
                f"A10 keyword {variant}",
                status == 200 and (body or {}).get("totalNumber") == int(expected["keywordMatches"]),
                failures,
            )

        unmatched = urllib.parse.quote(str(expected["unmatchedKeyword"]), safe="")
        for variant, wanted in (("%25", int(expected["wildcardPercentMatches"])), (unmatched, 0)):
            status, body = request(
                args.base_url, f"/genome/genes/page?keyword={variant}"
            )
            check(
                f"A11 literal/no-match {variant}",
                status == 200 and (body or {}).get("totalNumber") == wanted,
                failures,
            )

        underscore_status, underscore = request(
            args.base_url, "/genome/genes/page?keyword=_"
        )
        check(
            "A11 literal underscore",
            underscore_status == 200
            and (underscore or {}).get("totalNumber") == int(expected["wildcardUnderscoreMatches"]),
            failures,
        )

        combined_term = urllib.parse.quote(str(expected["combinedKeyword"]), safe="")
        combined_status, combined = request(
            args.base_url,
            f"/genome/genes/page?chrom={expected['combinedChromosome']}"
            f"&keyword={combined_term}&currentPage=2&pageSize=10",
        )
        combined_page = min(10, max(0, int(expected["combinedMatches"]) - 10))
        check(
            "A12 combined filter page",
            combined_status == 200
            and (combined or {}).get("totalNumber") == int(expected["combinedMatches"])
            and len((combined or {}).get("geneList", [])) == combined_page,
            failures,
        )

    print(
        f"[INFO] Edition: {args.edition}. "
        "Database/browser/packaging checks remain manual. "
        f"Failures: {failures[0]}"
    )
    sys.exit(1 if failures[0] else 0)


if __name__ == "__main__":
    main()
