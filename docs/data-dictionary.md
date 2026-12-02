# 数据字典

本页为两版共用；文中 `database/`、`verify.sql` 等路径相对仓库根目录，`backend/`、`frontend/` 路径相对版本目录。

数据库只有 `chrom_table` 和 `gene_table`，均为 MyISAM。`(species_id, chrom)` 是逻辑关联；MyISAM 不执行外键约束，导入后必须运行 `verify.sql`。

| 表.字段 | 类型 | 含义 |
|---|---|---|
| chrom_table.species_id | INT | 本教学数据集使用的物种编号，固定为 1（Homo sapiens） |
| chrom_table.chrom | VARCHAR(32) | Ensembl 染色体名，本版只导入字符串 `1`、`2`；UCSC 对应 `chr1`、`chr2` |
| chrom_table.length | BIGINT | 从 Ensembl GRCh38 染色体 FASTA 实际计数得到的长度 |
| gene_table.gene_id_int_pk | INT | 导入时按稳定顺序重排的内部主键，用于详情 URL 与排序；不是 Ensembl gene ID |
| gene_table.gene_id | VARCHAR(128) | GTF `gene_id`，通常为 `ENSG...`，与内部主键分开 |
| gene_table.gene_name | VARCHAR(128), NULL | GTF `gene_name`，来源无该字段时为 SQL NULL |
| gene_table.species_id | INT | 固定为 1，与 chrom_table 逻辑关联 |
| gene_table.chrom | VARCHAR(32) | GTF 第一列染色体名，与 chrom_table 关联 |
| gene_table.start/end | BIGINT | GTF 的 1-based 闭区间起止坐标 |
| gene_table.strand | CHAR(1) | Ensembl GTF 基因记录的 `+` 或 `-` |
| gene_table.biotype | VARCHAR(128), NULL | GTF 的基因 biotype 属性 |

接口的 `gene_count` 由 LEFT JOIN 实时计算，表示本版纳入的 chr1/chr2 gene 记录数，不是全人类基因组的总数。`gene_id_int_pk` 和 `gene_id` 不可互换。原始文件、过滤规则和校验和见 `database/DATA_SOURCE.md`。
