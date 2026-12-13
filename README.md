# HANING 甲骨文资料库 · Haning Oracle Archive & MCP

> **愿景 / Vision**：用 AI 探索古老文明——知来处，方见未来。  
> *Exploring ancient civilizations with AI — understanding where we came from to illuminate what lies ahead.*
>
> **发起与维护 / Initiated & Maintained by**：[Haning](https://haning.me/)（非营利公益项目 / Non-commercial public-interest project）  
> **在线公益站 / Live Web Archive**：<https://oracle.haning.me/>  
> **免安装远程只读 MCP / Remote Read-Only MCP**：`https://oracle.haning.me/mcp`  
> **公开发行版本 / Release**：`v0.1.0`（构建号 / Build `9fa1685fea68` · Python ≥ 3.10 纯标准库 / stdlib-only）

> **许可说明 / Licensing Note**：本仓库源码采用 **Apache-2.0**；所含公开数据与代表性标准子字形分别适用上游 **CC BY 4.0**（OBIMD、SEOBI）与 **Apache-2.0**（《说文解字检索数据》），详见 [DATA_LICENSE.md](https://github.com/Oxforce/haning-oracle-mcp/blob/main/DATA_LICENSE.md)。  
> *Code in this repository is licensed under **Apache-2.0**; included open datasets and representative standard sub-character glyphs remain under their respective upstream licenses (**CC BY 4.0** for OBIMD and SEOBI; **Apache-2.0** for Shuowen). See [DATA_LICENSE.md](https://github.com/Oxforce/haning-oracle-mcp/blob/main/DATA_LICENSE.md).*

---

## 简介 / Overview

**中文**：开放子集共 10,077 片（按片号推断《合集》9,913 片、《花东》164 片），17,150 条卜辞句，3,943 个主字头中有 1,730 个在本子集片上有出现记录。本子集只覆盖已著录甲骨的一部分，未收拓片原图与释读结论。 本仓库提供完全透明、版权清零的开放甲骨文辞例检索底座：包含免安装远程只读 MCP 端点、可离线运行的单文件 SQLite 清洁数据库（59.54 MiB，随 Release 单独附带）、10 项结构化只读检索工具（字头、卜辞、整片坐标、平行对贞、同位邻字、《说文》、SEOBI 主题/人物与规范引文）、3 份可脚本复现的证据卡，以及面向 AI 辅助古文字研究的零泄漏检索基准与负结果报告。

**English**: An open, rights-audited Shang Oracle Bone Inscriptions (OBI) retrieval corpus and Model Context Protocol (MCP) server initiated by **Haning**. This public subset spans **10,077** bone/shell pieces (9,913 *Heji* and 164 *Huadong* inferred from piece IDs), **17,150** divination inscription sentences, **3,943** main characters (1,730 attested on-piece with 2,719 representative standard sub-character glyphs), **6,407** SEOBI thematic tags, **6,260** entity mentions, and **9,833** *Shuowen Jiezi* entries. Original plate scans, published hand-copies, restricted corpora, and decipherment conclusions are strictly excluded.

---

## 方式一：免安装直连远程只读 MCP / Option 1: Zero-Install Remote Read-Only MCP

无须下载 59.54 MiB 数据库，在支持 Streamable HTTP 的 MCP 客户端（Claude Desktop / Cursor / Codex / Antigravity）中直接加入以下配置即可使用（10 项清洁层只读工具 + 1 项只读许可资源 `obi://sources-and-rights`）：

*Connect directly from any Streamable HTTP MCP client without downloading the database:*

```json
{
  "mcpServers": {
    "haning-oracle-mcp": {
      "type": "http",
      "url": "https://oracle.haning.me/mcp"
    }
  }
}
```

远程端点严禁接触任何受限源，内置单 IP 每分钟 30 次、每日 500 次（北京时间 0 点重置）限流；批量高频研究请使用下方离线安装方式。

---

## 方式二：本机离线安装与整库校验 / Option 2: Local Offline Setup (Python ≥ 3.10)

> macOS 系统自带 `/usr/bin/python3`（3.9）不满足版本要求，Homebrew Python 3.12+ 默认启用 PEP 668 保护。推荐使用 `uv tool install` 或 `pipx install`。

1. **下载发行数据库附件并校验 SHA-256 / Download & Verify the SQLite Release Asset**（Git 仓库本身不含 `.sqlite` 文件）：

```sh
cd release_assets
curl -LO https://github.com/Oxforce/haning-oracle-mcp/releases/download/v0.1.0/obi_public_clean.sqlite
shasum -a 256 -c SHA256SUMS.txt        # Linux: sha256sum -c SHA256SUMS.txt
cd ..
```

2. **安装本机 MCP 命令并核验数据库 / Install CLI & Verify Integrity**：

```sh
uv tool install .                      # 或 / or: pipx install .
haning-oracle-mcp --download-help      # 亦保留命令别名 obi-open-mcp
haning-oracle-mcp --db "$PWD/release_assets/obi_public_clean.sqlite" --verify-db --verify-sha256 9fa1685fea6884af2be78fe6bf005ab36040dd5aad211bf672694d4ffb294c43
haning-oracle-mcp --db "$PWD/release_assets/obi_public_clean.sqlite" --print-client-config
```

将 `--print-client-config` 输出的绝对路径配置写入 Claude Desktop / Cursor 即可（stdio 命令由客户端拉起，在终端直接运行会进入等待输入状态，属正常行为）。

---

## 快速核验样例：H11907 / Quick Verification (`H11907`)

直接访问在线站点 <https://oracle.haning.me/piece/H11907> 或打开本地 `site/index.html`，点击“演示：H11907 正反对贞候选（其雨 ↔ 不其雨）”。两句的 SEOBI 正向主题均为 `rain`，第二句新增“不”（字位号 `70039`）。

通过 MCP 依次调用：
- `describe_schema`（版本、规模与规则口径）
- `parallel_clauses`（`{"piece_id":"H11907","kind":"A1"}`）
- `search_themes_and_entities`（`{"theme":"rain","negation_breakdown":true}`）
- `format_citation`（`{"sentence_id":"H11907#0"}`）

所有工具均通过 `platform_status_boundary` 显式返回平台状态码及其学术边界（`is_scholarly_consensus: false`）。数据许可与加工细则见 [DATA_LICENSE.md](https://github.com/Oxforce/haning-oracle-mcp/blob/main/DATA_LICENSE.md)，覆盖范围与规则抽检分母见 [DATA_CARD.md](https://github.com/Oxforce/haning-oracle-mcp/blob/main/DATA_CARD.md)。

---

## 仓库结构、证据卡与公开基准 / Repository Layout, Evidence Packs & Benchmark

- **`src/obi_open_mcp/`**：纯标准库只读 MCP 服务端与命令行工具（10 工具 + 1 资源）。
- **`site/`**：离线静态演示站（零后端依赖，可直接部署至 GitHub Pages / Cloudflare Pages）。
- **`release_assets/`**：校验清单 `SHA256SUMS.txt` 与 `manifest.json`（59.54 MiB `obi_public_clean.sqlite` 随 GitHub Releases 单独提供）。
- **`examples/evidence_packs/`**：3 份无结论公开证据卡（`ftj0qy2f7b` 雨、`hftl4m18q0` 王、`5i4ba39u9k` 平台标未释结构样板），下载数据库后可逐条脚本复现：
```sh
python3 -B examples/review_evidence.py examples/evidence_packs/5i4ba39u9k.json
python3 -B examples/review_evidence.py examples/evidence_packs/ftj0qy2f7b.json --render
python3 -B examples/review_evidence.py examples/evidence_packs/hftl4m18q0.json --json
```
- **`benchmarks/`**：[公开检索基准与 M3b 负结果技术报告](https://github.com/Oxforce/haning-oracle-mcp/blob/main/benchmarks/BENCHMARK_AND_M3B_REPORT.md) 与 [561 主头 / 1,237 子码纯公开切分](https://github.com/Oxforce/haning-oracle-mcp/blob/main/benchmarks/route1_public_splits.json)。
- **Zenodo 独立存档 / Archival**：软件源码（Apache-2.0）与数据库附件（CC BY 4.0）将分两条 Zenodo 记录独立存档并分别标注许可，取得 DOI 后回填至 `CITATION.cff`。

---

## 反馈、勘误与权利撤下 / Feedback, Errata & 48h Takedown

- 提交数据勘误 / Report Data Errata：[数据勘误表单](https://github.com/Oxforce/haning-oracle-mcp/issues/new?template=errata_report.yml)
- 提交查证反馈 / Query Feedback：[试用查证反馈表单](https://github.com/Oxforce/haning-oracle-mcp/issues/new?template=query_feedback.yml)
- 安全与 48 小时权利撤下通道 / Security & 48h Takedown：`f@haning.me`（见 [SECURITY.md](https://github.com/Oxforce/haning-oracle-mcp/blob/main/SECURITY.md)）
