#!/usr/bin/env python3
"""Download Ensembl 116 chromosome 1/2 data and build the teaching dataset."""
import csv
import argparse
import gzip
import hashlib
import json
import re
import os
import sys
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = ("starter", "solution")
RAW = None
SOURCE = ROOT / "database" / "source"
BASE = "https://ftp.ensembl.org/pub/release-116"
FILES = {
    "chr1.fa.gz": f"{BASE}/fasta/homo_sapiens/dna/Homo_sapiens.GRCh38.dna.chromosome.1.fa.gz",
    "chr2.fa.gz": f"{BASE}/fasta/homo_sapiens/dna/Homo_sapiens.GRCh38.dna.chromosome.2.fa.gz",
    "Homo_sapiens.GRCh38.116.gtf.gz": f"{BASE}/gtf/homo_sapiens/Homo_sapiens.GRCh38.116.gtf.gz",
}
EXPECTED_SIZE = {"chr1.fa.gz": 69273468, "chr2.fa.gz": 72794281, "Homo_sapiens.GRCh38.116.gtf.gz": 141121632}
ATTR = re.compile(r'(\S+) "((?:[^"\\]|\\.)*)";')

def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

def download():
    RAW.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        dest = RAW / name
        valid = False
        if dest.exists() and dest.stat().st_size == EXPECTED_SIZE[name]:
            try:
                with gzip.open(dest, "rb") as stream:
                    stream.read(1)
                valid = True
            except (OSError, EOFError):
                valid = False
        if not valid:
            print(f"Downloading {name}")
            temp = dest.with_suffix(dest.suffix + ".part")
            temp.unlink(missing_ok=True)
            urllib.request.urlretrieve(url, temp)
            if temp.stat().st_size != EXPECTED_SIZE[name]:
                raise ValueError(f"Unexpected size for {name}: {temp.stat().st_size}")
            with gzip.open(temp, "rb") as stream:
                while stream.read(4 * 1024 * 1024):
                    pass
            os.replace(temp, dest)
        print(f"{name}\t{dest.stat().st_size}\t{sha256(dest)}")

def fasta_lengths():
    lengths = {}
    for chrom in ("1", "2"):
        path = RAW / f"chr{chrom}.fa.gz"
        length = 0
        header = None
        with gzip.open(path, "rt", encoding="ascii") as stream:
            for line in stream:
                if line.startswith(">"):
                    if header is not None:
                        raise ValueError(f"Expected one FASTA record in {path.name}")
                    header = line[1:].strip()
                else:
                    seq = line.strip()
                    if seq and not re.fullmatch(r"[ACGTNacgtn]+", seq):
                        raise ValueError(f"Unexpected sequence character in {path.name}")
                    length += len(seq)
        if not header or length <= 0:
            raise ValueError(f"Empty or malformed FASTA: {path}")
        if f"chromosome:GRCh38:{chrom}:" not in header:
            raise ValueError(f"FASTA header does not identify chromosome {chrom}: {header}")
        lengths[chrom] = {"length": length, "header": header}
    return lengths

def parse_gtf(lengths):
    seen, rows = set(), []
    malformed = 0
    with gzip.open(RAW / "Homo_sapiens.GRCh38.116.gtf.gz", "rt", encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip() or line.startswith("#"):
                continue
            fields = line.rstrip("\n").split("\t")
            if len(fields) != 9:
                raise ValueError(f"Malformed GTF record at line {line_no}: expected 9 fields")
            seqname, _source, feature, start, end, _score, strand, _frame, attrs_text = fields
            if seqname not in lengths:
                continue
            if feature != "gene":
                continue
            attrs = dict(ATTR.findall(attrs_text))
            gid = attrs.get("gene_id")
            if not gid:
                raise ValueError(f"Missing gene_id at GTF line {line_no}")
            if gid in seen:
                raise ValueError(f"Duplicate gene_id {gid}")
            try:
                start, end = int(start), int(end)
            except ValueError as exc:
                raise ValueError(f"Invalid coordinates at GTF line {line_no}") from exc
            if start < 1 or end < start or end > lengths[seqname]["length"]:
                raise ValueError(f"Out-of-range coordinates for {gid} at line {line_no}")
            if strand not in ("+", "-"):
                raise ValueError(f"Invalid strand {strand!r} for {gid}")
            name = attrs.get("gene_name") or None
            biotype = attrs.get("gene_biotype") or attrs.get("gene_type") or None
            seen.add(gid)
            rows.append((len(rows) + 1, gid, name, 1, seqname, start, end, strand, biotype))
    rows.sort(key=lambda row: (int(row[4]), row[5], row[6], row[1]))
    rows = [(i, *row[1:]) for i, row in enumerate(rows, 1)]
    return rows, {"malformed_lines_skipped": malformed, "duplicate_gene_ids": 0}

def main():
    global RAW
    if sys.version_info < (3, 10):
        raise SystemExit("Python 3.10 or newer is required")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, help="read existing source files from this directory without copying them")
    args = parser.parse_args()
    RAW = args.raw_dir.resolve() if args.raw_dir else ROOT / "database" / "source" / "raw"
    SOURCE.mkdir(parents=True, exist_ok=True)
    download()
    lengths = fasta_lengths()
    rows, quality = parse_gtf(lengths)
    if not rows:
        raise SystemExit("No genes parsed")
    tsv = SOURCE / "genes.tsv"
    with tsv.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["gene_id_int_pk", "gene_id", "gene_name", "species_id", "chrom", "start", "end", "strand", "biotype"])
        w.writerows(rows)
    sql = ROOT / "database" / "seed.sql"
    with sql.open("w", encoding="utf-8", newline="\n") as f:
        f.write("USE bioinfo_database_demo;\n")
        f.write("INSERT INTO chrom_table (species_id,chrom,length) VALUES\n")
        f.write(",\n".join(f"(1,'{c}',{v['length']})" for c, v in lengths.items()) + ";\n")
        f.write("INSERT INTO gene_table (gene_id_int_pk,gene_id,gene_name,species_id,chrom,`start`,`end`,strand,biotype) VALUES\n")
        def sql_values(row):
            numeric = {0, 3, 5, 6}
            return ",".join("NULL" if value is None else str(value) if i in numeric else "'" + str(value).replace("\\", "\\\\").replace("'", "\\'") + "'" for i, value in enumerate(row))
        for offset in range(0, len(rows), 500):
            chunk = rows[offset:offset + 500]
            f.write(",\n".join("(" + sql_values(row) + ")" for row in chunk) + ";\n")
            if offset + 500 < len(rows):
                f.write("INSERT INTO gene_table (gene_id_int_pk,gene_id,gene_name,species_id,chrom,`start`,`end`,strand,biotype) VALUES\n")
    counts = Counter(row[4] for row in rows)
    # Choose a reproducible real gene ID substring that has enough matches
    # for a second page on chromosome 1; all expectations come from this TSV.
    candidates = Counter()
    chr1_candidates = Counter()
    for row in rows:
        for field in (row[1], row[2] or ""):
            low = field.lower()
            for width in range(4, min(12, len(low)) + 1):
                term = low[:width]
                candidates[term] += 1
                if row[4] == "1":
                    chr1_candidates[term] += 1
    eligible = [term for term, n in candidates.items() if n >= 11 and chr1_candidates[term] >= 11]
    if not eligible:
        eligible = [row[1][:8].lower() for row in rows[:1]]
    term = max(eligible, key=lambda t: (len(t), candidates[t], t))
    term_matches = [r for r in rows if term in (r[1] + " " + (r[2] or "")).lower()]
    combined = [r for r in term_matches if r[4] == "1"]
    literal_percent = sum("%" in r[1] or "%" in (r[2] or "") for r in rows)
    literal_underscore = sum("_" in r[1] or "_" in (r[2] or "") for r in rows)
    manifest = {
        "source": "Ensembl FTP release 116; Homo sapiens GRCh38; GTF gene features limited to seqnames 1 and 2",
        "assembly_label": "GRCh38.p14", "ensembl_release": 116, "species_id": 1,
        "coordinates": "GTF 1-based inclusive; FASTA length streamed from compressed sequence",
        "fasta": lengths, "gene_count": len(rows), "chromosome_gene_counts": dict(counts),
        "gene_id_unique": len({r[1] for r in rows}) == len(rows), "quality_checks": quality,
        "raw_files": [{"name": name, "url": url, "size_bytes": (RAW/name).stat().st_size, "sha256": sha256(RAW/name)} for name,url in FILES.items()],
        "generated_files": {"genes.tsv": {"rows": len(rows), "sha256": sha256(tsv)}, "seed.sql": {"sha256": sha256(sql)}}
    }
    manifest["parser_script"] = {"name": "scripts/build-ensembl-demo.py", "sha256": sha256(Path(__file__).resolve())}
    manifest["keyword_examples"] = {"case_insensitive_hit": term, "matches": len(term_matches), "chromosome_1_matches": len(combined), "no_hit": "NO_SUCH_ENSEMBL_GENE_987654", "literal_percent_matches": literal_percent, "literal_underscore_matches": literal_underscore}
    (SOURCE / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    demo_meta = {"species_id": 1, "species": "Homo sapiens", "assembly": "GRCh38.p14", "ensembl_release": 116, "gene_count": len(rows), "chromosome_counts": dict(counts), "data_type": "Ensembl release 116 gene annotation"}
    frontends = [ROOT / edition / "frontend" for edition in EDITIONS if (ROOT / edition / "frontend").is_dir()]
    if not frontends and (ROOT / "frontend").is_dir():
        frontends = [ROOT / "frontend"]
    for frontend in frontends:
        meta_path = frontend / "src" / "assets" / "json" / "demoMeta.json"
        meta_path.write_text(json.dumps(demo_meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    base_expected = {
        "chromosomeCounts": dict(counts), "total": len(rows), "pageSize": 10,
        "emptyChromosome": "2", "emptyPage": (counts["2"] // 10) + 2,
        "sampleGenePk": rows[0][0]
    }
    solution_expected = dict(base_expected)
    solution_expected.update({
        "keyword": term, "keywordMatches": len(term_matches),
        "unmatchedKeyword": "NO_SUCH_ENSEMBL_GENE_987654",
        "wildcardPercentMatches": literal_percent,
        "wildcardUnderscoreMatches": literal_underscore,
        "combinedKeyword": term, "combinedChromosome": "1", "combinedMatches": len(combined)
    })
    cases = {"editions": {"starter": {"expected": base_expected}, "solution": {"expected": solution_expected}}}
    (ROOT / "database" / "acceptance-cases.json").write_text(json.dumps(cases, indent=2) + "\n", encoding="utf-8")
    verify_sql = ROOT / "database" / "verify.sql"
    verify_sql.write_text(
        "USE bioinfo_database_demo;\n"
        + "SELECT COUNT(*) AS observed_chromosomes,2 AS expected_chromosomes,SUM((chrom='1' AND length=" + str(lengths['1']['length']) + ") OR (chrom='2' AND length=" + str(lengths['2']['length']) + ")) AS matching_fasta_lengths,IF(COUNT(*)=2 AND SUM((chrom='1' AND length=" + str(lengths['1']['length']) + ") OR (chrom='2' AND length=" + str(lengths['2']['length']) + "))=2,'PASS','FAIL') AS fasta_check FROM chrom_table WHERE species_id=1;\n"
        + "SELECT c.chrom,c.length AS observed_length,CASE c.chrom WHEN '1' THEN " + str(lengths['1']['length']) + " WHEN '2' THEN " + str(lengths['2']['length']) + " END AS fasta_expected_length,IF(c.length=CASE c.chrom WHEN '1' THEN " + str(lengths['1']['length']) + " WHEN '2' THEN " + str(lengths['2']['length']) + " END,'PASS','FAIL') AS length_check FROM chrom_table c WHERE c.species_id=1 ORDER BY c.chrom;\n"
        + f"SELECT COUNT(*) AS observed_total,{len(rows)} AS expected_total,SUM(chrom='1') AS observed_chr1,{counts['1']} AS expected_chr1,SUM(chrom='2') AS observed_chr2,{counts['2']} AS expected_chr2,IF(COUNT(*)={len(rows)} AND SUM(chrom='1')={counts['1']} AND SUM(chrom='2')={counts['2']},'PASS','FAIL') AS gene_count_check FROM gene_table WHERE species_id=1;\n"
        + "SELECT SUM(species_id<>1) AS wrong_species,IF(COUNT(*)>0 AND COALESCE(SUM(species_id<>1),0)=0,'PASS','FAIL') AS species_check FROM gene_table;\n"
        + "SELECT COUNT(*)-COUNT(DISTINCT gene_id) AS duplicate_gene_id_rows,IF(COUNT(*)=COUNT(DISTINCT gene_id),'PASS','FAIL') AS unique_id_check FROM gene_table;\n"
        + "SELECT COUNT(*) AS orphan_genes,IF(COUNT(*)=0,'PASS','FAIL') AS orphan_check FROM gene_table g LEFT JOIN chrom_table c ON c.species_id=g.species_id AND c.chrom=g.chrom WHERE c.chrom IS NULL;\n"
        + "SELECT COUNT(*) AS invalid_coordinates,IF(COUNT(*)=0,'PASS','FAIL') AS coordinate_check FROM gene_table g JOIN chrom_table c ON c.species_id=g.species_id AND c.chrom=g.chrom WHERE g.`start`<1 OR g.`end`<g.`start` OR g.`end`>c.length;\n"
        + "SELECT COUNT(*) AS invalid_strands,IF(COUNT(*)=0,'PASS','FAIL') AS strand_check FROM gene_table WHERE strand NOT IN ('+','-') OR strand IS NULL;\n"
        + "SELECT gene_id,COUNT(*) AS copies FROM gene_table GROUP BY gene_id HAVING COUNT(*)>1;\n",
        encoding="utf-8", newline="\n")
    data_source = (
        "# 教学数据来源与处理\n\n"
        "本目录由 starter 与 solution 共用；以下路径均相对仓库根目录。\n\n"
        "本数据集来自 Ensembl FTP release 116 的 Homo sapiens GRCh38 注释，参考版本标记为 GRCh38.p14。仅保留染色体 1、2 的 GTF `gene` feature；不包含转录本、外显子或其他染色体。\n\n"
        "Ensembl 官方文件地址：\n\n"
        + "\n".join(f"- [{name}]({url})" for name,url in FILES.items())
        + "\n\n参阅 [Ensembl FTP data access](https://useast.ensembl.org/info/data/ftp/index.html)、[Ensembl disclaimer and data use](https://useast.ensembl.org/info/about/legal/disclaimer.html) 与 [Ensembl publications](https://useast.ensembl.org/info/about/publications.html)，按其政策注明来源并引用 release。\n\n"
        f"- 记录：{len(rows)} 条唯一 gene_id；chr1 {counts['1']} 条、chr2 {counts['2']} 条。\n"
        f"- 染色体长度由对应 FASTA.gz 流式计数：chr1 {lengths['1']['length']:,} bp，chr2 {lengths['2']['length']:,} bp。GTF 坐标保留为 1-based 闭区间。\n"
        "- 染色体映射：GTF seqname `1`、`2` 对应 `chrom_table.chrom` 的 `1`、`2`；species_id 固定为 1（Homo sapiens）。\n"
        f"- `genes.tsv` SHA-256：`{sha256(tsv)}`；行数包含表头 {len(rows)+1}。编码 UTF-8，无 BOM。\n"
        "- 原始文件位于 `database/source/raw/`（已加入忽略规则，不进入源码包），由 `scripts/build-ensembl-demo.py` 下载、校验 gzip、解析并生成 TSV、SQL 与清单。SHA-256：\n"
        + "\n".join(f"  - `{name}` `{sha256(RAW/name)}` ({(RAW/name).stat().st_size:,} bytes)" for name in FILES)
        + "\n\n导入 `schema.sql` 后手工运行 `seed.sql`。seed 使用普通 INSERT，不清空现有表；重复导入会触发主键冲突。只有在确认目标为本机教学库并按说明操作时，才由用户手动使用 `reset-demo.sql`。`verify.sql` 输出 FASTA 长度、数量、重复 ID、关联、坐标和链方向检查及 PASS/FAIL；本项目不自动连接 MySQL。\n"
    )
    (ROOT / "database" / "DATA_SOURCE.md").write_text(data_source, encoding="utf-8", newline="\n")
    print(json.dumps({"gene_count": len(rows), "chromosome_gene_counts": dict(counts), "fasta_lengths": {k:v['length'] for k,v in lengths.items()}, "keyword_expectations": manifest.get("keyword_examples")}, indent=2))

if __name__ == "__main__":
    main()
