# Ensembl 真实数据工作流

本页为两版共用；`database/`、`scripts/` 路径相对仓库根目录，`backend/`、`frontend/` 相对版本目录（`starter/` 或 `solution/`）。

本 Demo 使用 Ensembl release 116 的 Homo sapiens GRCh38 数据，只取染色体 1、2。`hg38` 是 UCSC 对 GRCh38 的命名；Ensembl 文件中的染色体名为 `1`、`2`。这份两染色体教学集不代表完整的人类基因组。

## 输入与生成

| 阶段 | 输入 | 操作 | 输出 |
|---|---|---|---|
| 下载 | Ensembl 的 chr1/chr2 FASTA.gz 和全基因组 GTF.gz | `python scripts/build-ensembl-demo.py` 下载到 `database/source/raw/`，检查压缩文件大小与 gzip 完整性 | 3 个原始压缩文件 |
| 解析 | 两条 FASTA 序列、GTF 中 seqname 为 `1` 或 `2` 的 `gene` 记录 | 流式计算染色体长度；校验 gene ID 唯一、坐标在染色体内、链方向为 `+`/`-`；按染色体与坐标排序 | `database/source/genes.tsv`、`database/source/manifest.json` |
| 导入准备 | 已验证的 TSV 与 FASTA 长度 | 生成普通 `INSERT` 语句，无自动清表 | `database/seed.sql`、`database/verify.sql`、`database/acceptance-cases.json`、`database/DATA_SOURCE.md` 和两版前端 `demoMeta.json` |
| 数据库验收 | 本机 MySQL 8 教学库 | 使用者手工执行 SQL，核对 `verify.sql` 的 `PASS` | 两张 MyISAM 表及验证记录 |
| 接口验收 | 已启动的后端与前端 | 使用者手工运行 `python scripts/verify-api.py --edition starter`（solution 改用 `--edition solution`），再在页面操作 | 染色体筛选、分页、详情结果 |

脚本要求 Python 3.10+，只使用标准库。首次运行需要网络；已有完整压缩文件时会复用。两版共用同一份 `database/`，只需在仓库根目录运行一次；如果原始文件在别处，可用 `python scripts/build-ensembl-demo.py --raw-dir <已有的raw目录>`。生成的 `database/` 进入 shared 共用材料包，原始压缩文件仅保留在工作区的 `database/source/raw/`；文件 URL、大小、SHA-256 和结果数量在 [DATA_SOURCE.md](../database/DATA_SOURCE.md) 与 [manifest.json](../database/source/manifest.json)。

## 手工导入与检查

如果希望从创建账号开始，逐条手动完成建库和建表，请先按 [手动创建教学数据库与数据表](manual-mysql-setup.md) 操作。完成空表后，再手工执行 `database/seed.sql`、`database/verify.sql`。也可以沿用现有的文件执行方式：先由管理员运行 `database/schema.sql`，再将密码占位符替换为本机密码并运行 `database/create-local-user.example.sql`，随后用教学账号导入 `seed.sql` 并运行 `verify.sql`。这两种建库方式选择一种即可。连接教学账号时显式使用 `-h 127.0.0.1`；管理员账号不一定是 `root`。不要对同一数据重复执行 `seed.sql`，MyISAM 不提供事务回滚。若需重置，由使用者检查目标库后手工运行 `reset-demo.sql`。

`verify.sql` 应核对染色体长度 248,956,422 和 242,193,529 bp，基因总数 12,795（chr1 7,108；chr2 5,687），且物种、gene ID 唯一性、染色体关联、坐标和链方向检查为 `PASS`。这些是已解析文件的静态预期；在 MySQL 中是否成立，只有导入后运行 SQL 才能确认。

后端启动后，使用者在仓库根目录运行 `python scripts/verify-api.py --edition starter`（solution 用 `--edition solution`）。脚本从 `database/acceptance-cases.json` 读取真实数据预期，检查染色体统计、连续两页无重复、超页为空、真实基因详情与 404；solution 还检查关键词与组合筛选。最后在开发页面和构建预览页面分别操作筛选、翻页及详情，并在浏览器 Network 核对 HTTP 响应。将结果记录到课程验收记录中。

完整课堂直接使用工作区已生成的数据，重建是可选的维护步骤。`--raw-dir` 指定的目录缺少有效原始文件时仍会下载到该目录。所有脚本参数见 [脚本说明](../scripts/README.md)。
