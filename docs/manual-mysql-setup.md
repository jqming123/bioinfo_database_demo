# 手动创建教学数据库与数据表

本指南从**打开 MySQL Shell** 开始，带你在自己的 MySQL 8.0 实例中手动创建 `bioinfo_demo` 账号、`bioinfo_database_demo` 数据库和两张空表。执行完本页后，表结构已就绪，但还没有导入基因数据；数据导入与内容校验见 [Ensembl 数据工作流](ensembl-workflow.md)。`starter` 与 `solution` 共用这一套数据库，只需建一次。

## 开始前

- 确认 **MySQL Server 8.0 已安装并正在运行**，且你知道本机 MySQL 管理员账号及密码。下文用 `root` 示意；如果管理员账号不是 `root`，改用实际账号。MySQL Server 是存放数据库的服务，MySQL Shell 是连接它的操作工具，两者不是同一个程序。
- 确认已安装 **MySQL Shell**。在本指南中，它的启动命令是 `mysqlsh`；不要把它与另一个命令行客户端 `mysql` 混淆。
- 准备一个**只在本机使用**的教学账号密码。下文的 `替换为你的本机密码` 是占位文本，执行前必须替换。不要把真实密码写入仓库、截图或课堂共享材料。
- 确认目标是本机 MySQL，而不是其他服务器。教学账号固定为 `'bioinfo_demo'@'127.0.0.1'`，后续连接时使用 `127.0.0.1`。
- 本文以默认经典协议端口 `3306` 为例；如果安装 MySQL Server 时改过端口，请在下文连接命令中使用实际端口。账号、数据库和 `chrom_table` 在 MySQL Shell 操作；`gene_table` 按第 6 步在 Navicat 操作。

每一步都先看 Shell 是否报告错误，再继续下一步。若账号或数据库已经存在，先核对现有对象和权限，不要把“已存在”当作本次新建成功。

## 1. 打开 MySQL Shell，连接管理员账号

**Windows：**按 `Win` 键，输入 `MySQL Shell`，点击搜索结果中的 MySQL Shell。也可以打开 PowerShell，输入：

```text
mysqlsh
```

**macOS / Linux：**打开“终端”，输入 `mysqlsh`。如果提示找不到命令，请先安装 MySQL Shell，或确认安装目录已加入 `PATH`；仅安装 MySQL Server 不一定会安装 Shell。

启动后可能看到 `MySQL JS >`：这是 Shell 的 JavaScript 模式。先输入下面这一行，按回车，切换到可以执行建库语句的 SQL 模式：

```text
\sql
```

接着连接本机 MySQL Server。这里 `root` 是管理员用户名，`127.0.0.1` 表示本机，`3306` 是服务端口；`--mysql` 明确使用经典 MySQL 协议。**只输入命令本身，不输入提示符。**

```text
\connect --mysql root@127.0.0.1:3306
```

Shell 提示输入密码时，输入**管理员密码**并按回车；输入时屏幕上不显示字符，这是正常的。连接成功后，输入：

```text
\status
```

检查输出中的连接用户、主机和端口。再执行第一条 SQL：

```sql
SELECT VERSION(), CURRENT_USER(), DATABASE();
```

看到一行查询结果就表示已经可以执行 SQL。此时 `DATABASE()` 显示 `NULL` 是正常的，因为还没有选中数据库。如果出现 `Access denied`，检查管理员账号、密码和连接方式；不要继续执行后面的建库语句。

记住：`\sql`、`\connect`、`\status` 是 **MySQL Shell 命令**，不加分号；`SELECT`、`CREATE`、`GRANT` 等是 **SQL 语句**，要以 `;` 结束。[MySQL Shell 启动说明](https://dev.mysql.com/doc/mysql-shell/8.0/en/mysql-shell-install-starting.html)和[连接说明](https://dev.mysql.com/doc/mysql-shell/8.0/en/mysql-shell-connections.html)可用于核对这些操作。

## 2. 创建教学账号

使用**管理员连接**执行：

```sql
CREATE USER 'bioinfo_demo'@'127.0.0.1'
  IDENTIFIED BY '替换为你的本机密码';
```

这里的 `bioinfo_demo` 是用户名，`127.0.0.1` 是允许该账号连接的主机。此时账号已创建，但尚未获得教学库权限。若出现“用户已存在”，先用管理员执行 `SHOW GRANTS FOR 'bioinfo_demo'@'127.0.0.1';` 核对账号，再决定是否需要修改已有账号；不要假定重新执行 `CREATE USER IF NOT EXISTS` 会更新旧密码。[MySQL CREATE USER 文档](https://dev.mysql.com/doc/refman/8.0/en/create-user.html)说明了已存在账号的处理方式。

## 3. 创建数据库

仍使用**管理员连接**执行：

```sql
CREATE DATABASE bioinfo_database_demo
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
```

检查库是否出现：

```sql
SHOW DATABASES LIKE 'bioinfo_database_demo';
```

预期返回一行 `bioinfo_database_demo`。若报“数据库已存在”，先确认这是不是你原有的教学库，不要直接覆盖或清空。

## 4. 授予教学库权限

仍使用**管理员连接**执行：

```sql
GRANT ALL PRIVILEGES ON bioinfo_database_demo.*
  TO 'bioinfo_demo'@'127.0.0.1';

SHOW GRANTS FOR 'bioinfo_demo'@'127.0.0.1';
```

检查输出中是否有针对 `bioinfo_database_demo`.* 的授权。这里的 `ALL PRIVILEGES` 限于这个数据库，不代表整个 MySQL 服务器的管理员权限。[MySQL GRANT 文档](https://dev.mysql.com/doc/refman/8.0/en/grant.html)说明了 `db_name.*` 的授权范围。使用 `CREATE USER` 和 `GRANT` 后无需额外执行 `FLUSH PRIVILEGES`；该命令主要用于直接修改授权系统表后的重新加载。[MySQL 权限生效说明](https://dev.mysql.com/doc/refman/8.0/en/privilege-changes.html)。

接下来在同一个 MySQL Shell 窗口中，改用教学账号连接。输入：

```text
\connect --mysql bioinfo_demo@127.0.0.1:3306
```

提示输入密码时，输入第 2 步为 **`bioinfo_demo` 设置的密码**，不是管理员密码。连接成功后执行：

```sql
USE bioinfo_database_demo;
SELECT CURRENT_USER(), DATABASE();
```

确认 `CURRENT_USER()` 是 `bioinfo_demo@127.0.0.1`，`DATABASE()` 是 `bioinfo_database_demo`。切换连接后，以下建表操作都由教学账号执行。

## 5. 创建 `chrom_table`

以下操作使用**教学账号的 MySQL Shell 连接**。第 4 步已经选中教学库，现在建立染色体表：

```sql
CREATE TABLE chrom_table (
  species_id INT NOT NULL,
  chrom VARCHAR(32) NOT NULL,
  length BIGINT NOT NULL,
  PRIMARY KEY (species_id, chrom)
) ENGINE = MyISAM
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci;
```

`species_id` 与 `chrom` 共同组成主键。本教学数据集稍后只会导入物种编号 `1` 的 1、2 号染色体；现在新表仍为空。

## 6. 在 Navicat 中连接教学数据库

接下来使用 Navicat 创建 `gene_table`。如果尚未安装 Navicat，请先安装 Navicat Premium 或 Navicat for MySQL；不同版本的按钮文字可能略有差异。

1. 打开 Navicat，在左上角选择“连接”→“MySQL”。
2. 在连接设置中填写：连接名可自定（例如 `bioinfo-demo-local`）；主机名/IP 地址填写 `127.0.0.1`；端口填写 `3306`；用户名填写 `bioinfo_demo`；密码填写第 2 步设置的教学账号密码。
3. 点击“测试连接”。显示连接成功后保存并双击该连接，展开连接下的数据库列表。
4. 找到并双击 `bioinfo_database_demo`，使其进入选中/打开状态。确认其下已存在第 5 步创建的 `chrom_table`。
5. 右键 `bioinfo_database_demo`，选择“新建查询”或“New Query”。检查查询窗口对应的连接是本机连接，且当前数据库为 `bioinfo_database_demo`。如果窗口没有选中数据库，在 SQL 编辑区先执行 `USE bioinfo_database_demo;`。

Navicat 的连接密码会保存在本机 Navicat 配置中。只在自己的电脑上选择保存密码；课堂公用电脑不要保存。

## 7. 在 Navicat 中创建 `gene_table`

在第 6 步打开的 Navicat 查询窗口中，确认已连接为 `bioinfo_demo` 并选择了 `bioinfo_database_demo`，执行下面整段 SQL。选中 SQL 后点击“运行”按钮，或按 Navicat 显示的运行快捷键：

```sql
CREATE TABLE gene_table (
  gene_id_int_pk INT NOT NULL,
  gene_id VARCHAR(128) NOT NULL,
  gene_name VARCHAR(128) NULL,
  species_id INT NOT NULL,
  chrom VARCHAR(32) NOT NULL,
  `start` BIGINT NOT NULL,
  `end` BIGINT NOT NULL,
  strand CHAR(1) NOT NULL,
  biotype VARCHAR(128) NULL,
  PRIMARY KEY (gene_id_int_pk),
  UNIQUE KEY uk_species_gene (species_id, gene_id),
  KEY idx_species_chrom_pk (species_id, chrom, gene_id_int_pk)
) ENGINE = MyISAM
  DEFAULT CHARSET = utf8mb4
  COLLATE = utf8mb4_unicode_ci;
```

`gene_id_int_pk` 是数据库内部主键，`gene_id` 是来源数据中的基因 ID。`(species_id, chrom)` 与 `chrom_table` 是**逻辑关联**；本项目使用的 MyISAM 不执行外键约束，导入数据后必须运行校验 SQL 检查关联和坐标。[字段说明](data-dictionary.md)列出了各列的含义。

运行成功后，Navicat 的对象树中刷新 `bioinfo_database_demo`，应能看到 `gene_table`。如果显示 `Access denied`，核对查询窗口是否使用教学账号，以及教学账号是否已获得该数据库的权限；不要改用管理员账号来掩盖权限问题。

## 8. 检查建表结果

继续在教学账号连接中执行：

```sql
SHOW TABLES;
SHOW CREATE TABLE chrom_table;
SHOW CREATE TABLE gene_table;

SELECT table_name, engine
FROM information_schema.tables
WHERE table_schema = 'bioinfo_database_demo'
  AND table_name IN ('chrom_table', 'gene_table')
ORDER BY table_name;

SELECT COUNT(*) AS chromosome_rows FROM chrom_table;
SELECT COUNT(*) AS gene_rows FROM gene_table;
```

下面逐条说明这些检查语句。它们只读取数据库信息，不会修改表或数据。

- `SHOW TABLES;`：列出**当前选中的数据库**里的表名。因为前面已执行 `USE bioinfo_database_demo;`，结果应至少包含 `chrom_table` 和 `gene_table`。如果提示没有选择数据库，先执行 `USE bioinfo_database_demo;`；如果结果缺表，检查对应的建表步骤是否执行成功。
- `SHOW CREATE TABLE chrom_table;`：显示 MySQL 当前保存的 `chrom_table` 建表定义。结果通常有 `Table` 和 `Create Table` 两列；后者是一段 `CREATE TABLE ...` 语句，可检查列类型、是否允许空值、主键、字符集以及 `ENGINE=MyISAM`。它展示的是数据库中的实际定义，不是教程中预期定义的副本。
- `SHOW CREATE TABLE gene_table;`：同样显示 `gene_table` 的实际定义。检查 `gene_id_int_pk` 是主键，`uk_species_gene` 是 `(species_id, gene_id)` 唯一索引，`idx_species_chrom_pk` 包含 `(species_id, chrom, gene_id_int_pk)`，并确认引擎为 `MyISAM`。若定义与教程不一致，说明表可能是以前创建的版本；不要直接删表重建，先确认是否已有要保留的数据。
- `SELECT table_name, engine FROM information_schema.tables ...`：从 MySQL 的系统目录 `information_schema.tables` 查询表的元信息。`table_name` 和 `engine` 分别表示表名和存储引擎。`WHERE table_schema = 'bioinfo_database_demo'` 把范围限制到教学数据库；`AND table_name IN (...)` 只保留这两张目标表；`ORDER BY table_name` 按表名排序，便于阅读。预期返回两行，分别是 `chrom_table / MyISAM` 和 `gene_table / MyISAM`。如果返回 0 行，先核对数据库名和表是否存在。
- `SELECT COUNT(*) AS chromosome_rows FROM chrom_table;`：统计 `chrom_table` 中的记录数。`COUNT(*)` 统计所有行；`AS chromosome_rows` 给结果列起一个便于理解的名字。此时表刚建好且未导入种子数据，所以预期为 `0`。
- `SELECT COUNT(*) AS gene_rows FROM gene_table;`：同样统计 `gene_table` 的行数，结果列名为 `gene_rows`。在导入 `seed.sql` 前也应为 `0`。

这些检查合起来确认了三个方面：两张表存在、结构和存储引擎符合教程、此时表中还没有数据。若库里原本还有其他表，`SHOW TABLES` 也会列出它们；这不一定是错误，重点核对目标两张表以及当前选中的数据库。

检查结束后，可以输入 `\quit` 退出 MySQL Shell；这个 Shell 命令不加分号。

## 下一步：配置后端和导入数据

按使用的版本，将 `starter/backend/config/application-local.example.yml` 或 `solution/backend/config/application-local.example.yml` 复制为同目录的 `application-local.yml`，把 `CHANGE_ME_LOCALLY` 改成第 2 步设置的本机密码。两个版本共用数据库，但各自启动时读取各自的配置文件；真实配置已被 Git 忽略。

此时**不要运行 `database/verify.sql` 判断数据质量**，因为两张表仍为空。后续只需导入一次仓库提供的 `database/seed.sql`，再执行 `database/verify.sql`；预期为前 8 个检查结果显示 `PASS`，最后一个重复 ID 查询返回空表。具体导入步骤见 [Ensembl 数据工作流](ensembl-workflow.md)。不要重复导入 `seed.sql`，也不要对已有数据执行本页的 `CREATE TABLE` 语句。

本页的逐条 SQL 与仓库中的 [schema.sql](../database/schema.sql) 和 [create-local-user.example.sql](../database/create-local-user.example.sql) 对应。已经按本页手动建好账号、库和表后，**无需再运行这两个建库脚本**。
