# 教学数据来源与处理

本目录由 starter 与 solution 共用；以下路径均相对仓库根目录。

本数据集来自 Ensembl FTP release 116 的 Homo sapiens GRCh38 注释，参考版本标记为 GRCh38.p14。仅保留染色体 1、2 的 GTF `gene` feature；不包含转录本、外显子或其他染色体。

Ensembl 官方文件地址：

- [chr1.fa.gz](https://ftp.ensembl.org/pub/release-116/fasta/homo_sapiens/dna/Homo_sapiens.GRCh38.dna.chromosome.1.fa.gz)
- [chr2.fa.gz](https://ftp.ensembl.org/pub/release-116/fasta/homo_sapiens/dna/Homo_sapiens.GRCh38.dna.chromosome.2.fa.gz)
- [Homo_sapiens.GRCh38.116.gtf.gz](https://ftp.ensembl.org/pub/release-116/gtf/homo_sapiens/Homo_sapiens.GRCh38.116.gtf.gz)

参阅 [Ensembl FTP data access](https://useast.ensembl.org/info/data/ftp/index.html)、[Ensembl disclaimer and data use](https://useast.ensembl.org/info/about/legal/disclaimer.html) 与 [Ensembl publications](https://useast.ensembl.org/info/about/publications.html)，按其政策注明来源并引用 release。

- 记录：12795 条唯一 gene_id；chr1 7108 条、chr2 5687 条。
- 染色体长度由对应 FASTA.gz 流式计数：chr1 248,956,422 bp，chr2 242,193,529 bp。GTF 坐标保留为 1-based 闭区间。
- 染色体映射：GTF seqname `1`、`2` 对应 `chrom_table.chrom` 的 `1`、`2`；species_id 固定为 1（Homo sapiens）。
- `genes.tsv` SHA-256：`acd082b87ed518145a711470250e36ed16d7c5a3e83ae8311c7ccea856d7482e`；行数包含表头 12796。编码 UTF-8，无 BOM。
- 原始文件位于 `database/source/raw/`（已加入忽略规则，不进入源码包），由 `scripts/build-ensembl-demo.py` 下载、校验 gzip、解析并生成 TSV、SQL 与清单。SHA-256：
  - `chr1.fa.gz` `05d4d42ed292962055afb9774a1a29a691d7b285fd85dbf9069c050a273e0d3c` (69,273,468 bytes)
  - `chr2.fa.gz` `c101aee8b217f7032d97b45b10c9a6472287375c629c0917f43d764166b774fa` (72,794,281 bytes)
  - `Homo_sapiens.GRCh38.116.gtf.gz` `ed992f0eac7197d9627bda618f8f831ba355c95bd5d0796af785387d462828b6` (141,121,632 bytes)

导入 `schema.sql` 后手工运行 `seed.sql`。seed 使用普通 INSERT，不清空现有表；重复导入会触发主键冲突。只有在确认目标为本机教学库并按说明操作时，才由用户手动使用 `reset-demo.sql`。`verify.sql` 输出 FASTA 长度、数量、重复 ID、关联、坐标和链方向检查及 PASS/FAIL；本项目不自动连接 MySQL。
