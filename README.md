# HANING 甲骨文资料库 · Haning Oracle Archive & MCP

[![Software DOI](https://img.shields.io/badge/Software_DOI-10.5281%2Fzenodo.25680534-007ec6.svg)](https://doi.org/10.5281/zenodo.25680534)
[![Dataset DOI](https://img.shields.io/badge/Dataset_DOI-10.5281%2Fzenodo.25680561-007ec6.svg)](https://doi.org/10.5281/zenodo.25680561)
[![Report DOI](https://img.shields.io/badge/Report_DOI-10.5281%2Fzenodo.25741105-007ec6.svg)](https://doi.org/10.5281/zenodo.25741105)
[![Preprint DOI](https://img.shields.io/badge/Preprint_DOI-10.5281%2Fzenodo.25871021-007ec6.svg)](https://doi.org/10.5281/zenodo.25871021)
[![OSF T0 Lock](https://img.shields.io/badge/OSF_T0-10.17605%2FOSF.IO%2FEP7FG-337ab7.svg)](https://doi.org/10.17605/OSF.IO/EP7FG)
[![OSF A3 Pre-Reg](https://img.shields.io/badge/OSF_A3-10.17605%2FOSF.IO%2FFB7YX-337ab7.svg)](https://doi.org/10.17605/OSF.IO/FB7YX)
[![OSF J38KT](https://img.shields.io/badge/OSF_118-10.17605%2FOSF.IO%2FJ38KT-337ab7.svg)](https://doi.org/10.17605/OSF.IO/J38KT)
[![MODEL-001](https://img.shields.io/badge/MODEL--001-v0.1.0-755300.svg)](https://huggingface.co/Oxforce/shang-siglip2-lora-open)
[![Visual search Space](https://img.shields.io/badge/Space-v0.2.0-755300.svg)](https://huggingface.co/spaces/Oxforce/shang-glyph-neighbors)

**用 AI 探索古老文明——知来处，方见未来。**<br>
*Exploring ancient civilizations with AI — understanding where we came from to illuminate what lies ahead.*

一个公开、可回查的晚商甲骨文辞例检索库，收录 10,077 片、17,150 条卜辞句、3,943 个字头。每条辞例都能按片号、句号和字位号回查。可以在网页上查，也可以让 AI 助手通过只读 MCP 直接查。

An open, traceable corpus of Late Shang oracle-bone inscriptions with 10,077 pieces, 17,150 divination sentences and 3,943 character entries. Trace each occurrence by its piece, sentence and glyph-position IDs. Browse the archive on the web or let your AI assistant query it through a read-only MCP server.

| 入口 · Access | 详情 · Details |
|---|---|
| 在线检索 · Web | <https://oracle.haning.me/> · [开放校读与核对清单 / Open Review Notes](https://oracle.haning.me/notes) |
| 卜辞对读 · Parallel inscriptions | [卜辞平行句与同位字比对 / Compare aligned passages](https://oracle.haning.me/parallel) |
| 双引擎查形 · Visual search | [Hugging Face Space v0.2.0](https://huggingface.co/spaces/Oxforce/shang-glyph-neighbors) · 1,479 个公开已知字头 / 1,479 known heads · Open-LoRA / Frozen + CSLS |
| 纯公开标准字形子集（Open-LoRA）· Adapter | [MODEL-001 v0.1.0](https://huggingface.co/Oxforce/shang-siglip2-lora-open) · `best.pt` · 4.5 MiB · CC BY 4.0 |
| 免安装远程 MCP · Remote MCP (read-only) | `https://oracle.haning.me/mcp` |
| 离线数据库 · Offline DB | [Release `v0.1.0`](https://github.com/Oxforce/haning-oracle-mcp/releases/tag/v0.1.0) · `obi_public_clean.sqlite` · 59.54 MiB · build `9fa1685fea68` |
| 公开基准 · Benchmark | [561 heads / 1,237 sub-codes](https://github.com/Oxforce/haning-oracle-mcp/blob/main/benchmarks/route1_public_splits.json) · [M3b 负结果 / Negative result](https://github.com/Oxforce/haning-oracle-mcp/blob/main/benchmarks/BENCHMARK_AND_M3B_REPORT.md) |
| 维护者 · Maintainers | [Haning](https://haning.me/), Zoe, Mercury · 非营利公益项目 / non-profit public-interest project |

`SW-001` 只提供公开清洁层的检索软件与只读 MCP，`DATA-001` 单独归档开放清洁数据。查形演示与权重在 Hugging Face 独立发布，均采用 CC BY 4.0。公开权重只用公开标准字形训练。查形结果仅供比对已知字形。

`SW-001` provides retrieval software and a read-only MCP server for the open corpus. `DATA-001` archives the clean data separately. Hugging Face hosts the CC BY 4.0 demo and adapter. The adapter was trained solely on openly licensed standard glyphs. The demo compares known glyphs.

> 本库不发布未识字的释读结论，不分发拓片原图和整片摹本。“已释 / 未释”均转述上游平台标注，不代表学界定论。
>
> This archive makes no decipherment claims for undeciphered graphs and distributes no original plate scans or whole-piece hand-copies. The “deciphered / undeciphered” labels come from the upstream platform and do not imply scholarly consensus.

## 简介 / Overview

本库对数据权利逐源核查。按片号推断，《合集》有 9,913 片，《花东》有 164 片。3,943 个字头中，1,730 个在这些甲骨上有出现记录。10 项只读工具可查字头、卜辞、整片坐标、平行辞例、同位邻字、《说文》、主题与实体，并生成引文。仓库还提供 3 份可复现的证据卡、按连通分量留出切分的公开检索基准和负结果报告。

We check rights source by source. Piece IDs indicate 9,913 *Heji* and 164 *Huadong* pieces. Of the 3,943 character entries, 1,730 occur on these pieces. Ten read-only Model Context Protocol (MCP) tools retrieve characters, inscriptions, coordinates, parallel clauses, same-slot neighbours, *Shuowen* entries, themes and entities, and generate citations. The repository includes three reproducible evidence cards, a public retrieval benchmark that holds out entire connected components, and a report on a negative result.

## 为什么做 / Why

甲骨文是汉字最早的成体系记录。这个资料库把已经公开授权的数据整理成可以逐条回查的形式，供研究者核对，也让 AI 助手在回答时有据可查。AI 在这里只负责检索和整理证据，不替学者下结论。

Oracle-bone inscriptions are the earliest systematic record of Chinese writing. This archive organises openly licensed data so researchers can verify each record and AI assistants can cite it. AI retrieves and organises evidence here. Scholars judge what that evidence means.

本项目由 Haning、Zoe、Mercury 共同维护。发起人 Haning 负责终审，担任统一对外联系与版权撤下窗口（`f@haning.me`）。三人利用业余时间维护，不收费、不投放广告。“非营利”说的是维护方式，不额外限制下文的许可。任何人都可以按各自许可使用代码和数据，包括商业用途，前提是遵守署名等条款（注意：OBIMD 在 Hugging Face 标示 CC BY 4.0，但其同期 GitHub README 另有仅限学术用途的说明；涉及商业复用前请先核对 [DATA_LICENSE.md](https://github.com/Oxforce/haning-oracle-mcp/blob/main/DATA_LICENSE.md)）。

Maintained by Haning, Zoe, and Mercury · Non-profit public-interest project

Haning founded the project, handles final review and serves as the contact for enquiries and takedown requests (`f@haning.me`). The three volunteers charge no fees and run no ads. “Non-profit” describes how the project is run and adds no restrictions to the licences below. Anyone may reuse the code and data, including commercially, subject to the attribution requirements and other terms of each applicable licence (note: OBIMD is marked CC BY 4.0 on Hugging Face while its GitHub README specifies academic use only; review [DATA_LICENSE.md](https://github.com/Oxforce/haning-oracle-mcp/blob/main/DATA_LICENSE.md) before commercial reuse).

## 方式一 · 免安装直连远程只读 MCP / Option 1 · Remote read-only MCP

无需下载数据库。远程服务通过 Streamable HTTP 提供 10 项只读工具和 1 项许可资源 `obi://sources-and-rights`。按客户端选择接入方式。

No database download is needed. The Streamable HTTP endpoint offers ten read-only tools and one licensing resource, `obi://sources-and-rights`. Choose the instructions for your client.

### Cursor 等支持 Streamable HTTP JSON 配置的客户端 / JSON configuration

以 Cursor 为例，将以下服务加入 `mcp.json` 的 `mcpServers`。保留已有服务。其他客户端请按各自的配置格式填写地址。

For Cursor, add the server below to `mcpServers` in `mcp.json` alongside any existing servers. Other clients may use a different configuration format.

```json
{
  "mcpServers": {
    "haning-oracle-mcp": {
      "url": "https://oracle.haning.me/mcp"
    }
  }
}
```

### Claude Code

在终端运行以下命令。Run this command in your terminal.

```sh
claude mcp add --transport http haning-oracle-mcp https://oracle.haning.me/mcp
```

### Claude Desktop

在设置的“连接器”中选择“添加自定义连接器”，填入 `https://oracle.haning.me/mcp`。部分版本的入口在“自定义 → 连接器”。团队账号可能需要管理员先启用。

In the Connectors settings (under Customize in some versions), select **Add custom connector** and enter `https://oracle.haning.me/mcp`. Team accounts may need an administrator to enable it first.

远程服务只查询公开数据。每个 IP 每分钟限 30 次、每日限 500 次且语料读行限 40 万行，全站 MCP 每日语料读行限 200 万行，北京时间零点重置。批量研究请使用下方离线方式。

The remote service queries only public data. Each IP is limited to 30 requests per minute, 500 requests per day, and 400,000 corpus rows read per day (2,000,000 rows/day globally across MCP), resetting at midnight Beijing time. Use the offline setup below for bulk research.

---

## 方式二 · 本机离线安装与整库校验 / Option 2 · Local offline setup (Python ≥ 3.10)

请在仓库根目录操作，使用 Python 3.10 或更高版本。如果 macOS 自带的 Python 版本过低，或当前环境受 PEP 668 管理，建议用 `uv` 或 `pipx` 隔离安装。运行时只依赖 Python 标准库。

Start in the root of a local checkout with Python 3.10 or later. Use `uv` or `pipx` for installation. The server runs using only the Python standard library.

1. **下载并校验同版数据库 / Download and verify the matching release asset**

仓库内附清单和校验文件，SQLite 数据库随 Release 单独提供。

The repository includes the manifest and checksums. Download the SQLite file from the matching release.

```sh
cd release_assets
curl -LO https://github.com/Oxforce/haning-oracle-mcp/releases/download/v0.1.0/obi_public_clean.sqlite
shasum -a 256 -c SHA256SUMS.txt        # Linux: sha256sum -c SHA256SUMS.txt
cd ..
```

2. **安装命令行工具并核验数据库 / Install the CLI and check database integrity**

```sh
uv tool install .                      # 或 / or: pipx install .
haning-oracle-mcp --download-help      # 亦保留命令别名 obi-open-mcp
haning-oracle-mcp --db "$PWD/release_assets/obi_public_clean.sqlite" --verify-db --verify-sha256 9fa1685fea6884af2be78fe6bf005ab36040dd5aad211bf672694d4ffb294c43
haning-oracle-mcp --db "$PWD/release_assets/obi_public_clean.sqlite" --print-client-config
```

从 `--print-client-config` 输出中选择 Claude Desktop 或 Cursor 对应的本机配置，保留绝对路径。客户端会启动 stdio 服务，在终端直接运行时它会等待输入。

Choose the local configuration for Claude Desktop or Cursor from the `--print-client-config` output and keep the absolute paths. The client starts the stdio server. Running it directly in a terminal leaves it waiting for input.

## 快速核验样例 / Quick verification · H11907

打开 [H11907](https://oracle.haning.me/piece/H11907)，或在本地 `site/index.html` 选择“演示：H11907 正反对贞候选（其雨 ↔ 不其雨）”。两句的 SEOBI 正向主题均为 `rain`，第二句新增“不”（字位号 `70039`）。

Open [piece H11907](https://oracle.haning.me/piece/H11907) online or select the H11907 demo in `site/index.html`. SEOBI tags both clauses with `rain`. The second clause adds the negation 不 at position `70039`.

通过 MCP 依次调用以下工具。Try these MCP calls in order.

- `describe_schema` · 版本、规模与规则 / version, coverage and rules
- `parallel_clauses` · `{"piece_id":"H11907","kind":"A1"}`
- `search_themes_and_entities` · `{"theme":"rain","negation_breakdown":true}`
- `format_citation` · `{"sentence_id":"H11907#0"}`

所有工具通过 `platform_status_boundary` 返回平台状态及其学术边界。Each tool explains how to interpret the platform labels in `platform_status_boundary`.

## 仓库结构、证据卡与公开基准 / Repository layout, evidence cards & benchmark

- `src/obi_open_mcp/` · 只读 MCP 服务端与命令行工具 / read-only MCP server and CLI
- `site/` · 离线静态演示站 / self-contained static demo
- `release_assets/` · 发行校验文件 / release checksums (`SHA256SUMS.txt`) and `manifest.json`
- `examples/evidence_packs/` · 3 份可复现的公开证据卡 / three reproducible evidence cards — `ftj0qy2f7b` 雨, `hftl4m18q0` 王, `5i4ba39u9k` 平台标未释 / labelled undeciphered upstream
- `benchmarks/` · [公开检索基准与 M3b 负结果 / Benchmark and M3b report](https://github.com/Oxforce/haning-oracle-mcp/blob/main/benchmarks/BENCHMARK_AND_M3B_REPORT.md) · [公开切分 / Public splits](https://github.com/Oxforce/haning-oracle-mcp/blob/main/benchmarks/route1_public_splits.json)

下载并校验数据库后，可逐条复现证据卡。After verifying the database, replay any of the three cards.

```sh
python3 -B examples/review_evidence.py examples/evidence_packs/5i4ba39u9k.json
python3 -B examples/review_evidence.py examples/evidence_packs/ftj0qy2f7b.json --render
python3 -B examples/review_evidence.py examples/evidence_packs/hftl4m18q0.json --json
```

## Zenodo 永久存档与规范引用 / Zenodo Permanent Archives & Citation

本项目已通过 CERN Zenodo 按许可边界手工分包完成永久归档并签发 DataCite DOI（ORCID: [0009-0008-6783-7311](https://orcid.org/0009-0008-6783-7311)）。四份 Zenodo 归档的 `SHA256SUMS` 均附个人 GPG 签名（`ed25519/7BB3E18B4B89CC07`，指纹 `E40F BDD7 D6B1 99AB 4CFD 5C14 7BB3 E18B 4B89 CC07`）及同包公钥 `haning-gpg-public.asc`。

This project maintains separate permanent archives on CERN Zenodo by licence boundary with DataCite DOIs (ORCID: [0009-0008-6783-7311](https://orcid.org/0009-0008-6783-7311)). All four Zenodo records include GPG-signed `SHA256SUMS.asc` manifests (`ed25519/7BB3E18B4B89CC07`, fingerprint `E40F BDD7 D6B1 99AB 4CFD 5C14 7BB3 E18B 4B89 CC07`) and `haning-gpg-public.asc`.

| 归档项 · Record | 版本 · Version | 许可 · Licence | 版本 DOI · Version DOI | 概念 DOI · Concept DOI |
|---|---|---|---|---|
| 开源软件与只读 MCP / Software (`SW-001`) | `v0.1.0` | Apache-2.0 | [10.5281/zenodo.25680534](https://doi.org/10.5281/zenodo.25680534) | [10.5281/zenodo.25680533](https://doi.org/10.5281/zenodo.25680533) |
| 开放清洁数据库 / Clean Corpus (`DATA-001`) | `v0.1.0` | CC BY 4.0 / Apache-2.0 | [10.5281/zenodo.25680561](https://doi.org/10.5281/zenodo.25680561) | [10.5281/zenodo.25680560](https://doi.org/10.5281/zenodo.25680560) |
| 技术报告与双复核包 / Report & Review Bundles (`PUB-001`) | `v1.1.0` | CC BY 4.0 | [10.5281/zenodo.25741105](https://doi.org/10.5281/zenodo.25741105)（初版 `v1.0.0`: [25680581](https://doi.org/10.5281/zenodo.25680581)） | [10.5281/zenodo.25680580](https://doi.org/10.5281/zenodo.25680580) |
| 视觉微调与单图检索预印本 / Glyph Retrieval Preprint (`PUB-002`) | `v1.0.0` | CC BY 4.0 | [10.5281/zenodo.25871021](https://doi.org/10.5281/zenodo.25871021) | [10.5281/zenodo.25871020](https://doi.org/10.5281/zenodo.25871020) |
| 事前哈希承诺时间锁 / T0 Hash Lock (OSF) | `T0` | CC BY 4.0 | [10.17605/OSF.IO/EP7FG](https://doi.org/10.17605/OSF.IO/EP7FG) | — |
| 独立开世界对照预注册 / A3 Open-World Pre-Reg (OSF) | `A3-v1` | CC BY 4.0 | [10.17605/OSF.IO/FB7YX](https://doi.org/10.17605/OSF.IO/FB7YX) | — |
| 118 字独立开世界对照预注册 / Paired Visual Test (OSF J38KT) | `2026-12-31` | CC BY 4.0 | [10.17605/OSF.IO/J38KT](https://doi.org/10.17605/OSF.IO/J38KT) | — |

引用软件或数据请注明版本与构建号（`v0.1.0`, build `9fa1685fea68`；GitHub Release `v0.1.0` 发布于 `2026-12-13`，Zenodo 永久归档与 `CITATION.cff` `date-released` 记为 DataCite DOI 签发日 `2026-12-27`），并按 [DATA_LICENSE.md](https://github.com/Oxforce/haning-oracle-mcp/blob/main/DATA_LICENSE.md) 署名上游来源；证据审查与协议请引用技术报告 `PUB-001 v1.1.0`，视觉检索与 118 字对照请引用预印本 `PUB-002 v1.0.0`。仓库右侧 **Cite this repository** 可获取 `CITATION.cff`。

**GB/T 7714-2015**

```text
Haning. 开放甲骨文辞例库与大模型辅助证据审查的含先验探针评测：数据、协议、预注册开世界对照与负结果（技术报告 v1.1）[R/OL]. Version 1.1.0. Zenodo, 2026-12-29[2026-12-29]. https://doi.org/10.5281/zenodo.25741105.

HANING. When Does Adaptation Help Oracle-Bone Glyph Retrieval? Evidence from Multiple Specimens and Single Drawings [EB/OL]. v1.0.0. Zenodo, 2027-01-01. https://doi.org/10.5281/zenodo.25871021.
```

**BibTeX**

```bibtex
@techreport{haning2026oracle_pub001,
  author = {Haning},
  title = {{An Open Oracle-Bone Inscription Corpus and a Leakage-Aware Evaluation of LLM-Assisted Evidence Review: Data, Protocol, Pre-Registered Open-World Control, and Negative Results (Technical Report v1.1)}},
  institution = {Independent Researcher},
  number = {PUB-001 v1.1.0},
  year = {2026},
  publisher = {Zenodo},
  version = {1.1.0},
  doi = {10.5281/zenodo.25741105},
  url = {https://doi.org/10.5281/zenodo.25741105},
  month = {12}
}

@misc{haning2027oracle_pub002,
  author = {Haning},
  title = {{When Does Adaptation Help Oracle-Bone Glyph Retrieval? Evidence from Multiple Specimens and Single Drawings}},
  publisher = {Zenodo},
  year = {2027},
  version = {1.0.0},
  note = {Preprint, PUB-002 v1.0.0},
  doi = {10.5281/zenodo.25871021},
  url = {https://doi.org/10.5281/zenodo.25871021}
}
```

## 致谢 / Acknowledgements

本库依托上游学者和开源维护者公开分享的成果。感谢以下数据作者、维护者和编著者。

We thank the scholars and open-source maintainers who made this archive possible.

- **[OBIMD · 甲骨文多模态数据集](https://huggingface.co/datasets/KLOBIP/OBIMD)** — Li Bang（李邦）、Luo Donghao、Liang Yujie 等，安阳师范学院甲骨文信息处理教育部重点实验室（KLOBIP）。本库的字头、字位顺序、标注坐标和 2,719 张标准子字图均来自 OBIMD。<br>
  Li Bang, Luo Donghao, Liang Yujie et al., Key Laboratory of Oracle Bone Inscriptions Information Processing (KLOBIP), Anyang Normal University, provided the character entries, reading order, coordinates and 2,719 standard glyph images. See [*Oracle Bone Inscriptions Multi-modal Dataset*, arXiv:2407.03900](https://arxiv.org/abs/2407.03900).
- **SEOBI v1.0.0** — CAI, JIAZE 提供句级转写、类组、6,407 条主题标注和 6,260 条实体提及。<br>
  CAI, JIAZE provided sentence transcriptions, period groups, 6,407 thematic annotations and 6,260 entity mentions ([doi:10.5281/zenodo.19382489](https://doi.org/10.5281/zenodo.19382489)).
- **《說文解字檢索數據》** — Shuowen.org 及 [shuowenjiezi/shuowen](https://github.com/shuowenjiezi/shuowen) 的维护者提供 9,833 条《说文》条目。<br>
  Shuowen.org and the maintainers of `shuowenjiezi/shuowen` shared 9,833 *Shuowen Jiezi* entries.
- **著录与前辈学者 / Catalogues and scholarship** — 片号体系沿用《甲骨文合集》（郭沫若主编，胡厚宣总编辑）和《殷墟花园庄东地甲骨》（中国社会科学院考古研究所编著）。感谢几代学者在著录、考释和数字化上的长期积累。<br>
  Piece numbers follow *Jiaguwen Heji* (Guo Moruo and Hu Houxuan) and *Yinxu Huayuanzhuang Dongdi Jiagu* (Institute of Archaeology, Chinese Academy of Social Sciences). We owe this record to generations of work in cataloguing, interpretation and digitisation.

> 致谢不代表上述作者或机构认可、参与或背书本项目。本库中的错误由维护团队负责，欢迎通过勘误表单指出。
>
> Acknowledgement does not imply endorsement by, or affiliation with, any of the above. The maintainers take responsibility for errors in this archive. Please report them via the errata form.

## 许可与边界 / Licensing & Boundaries

| 内容 · Content | 许可 · Licence | 使用时 · When reusing |
|---|---|---|
| 代码 / Code (`src/`, `tests/`, `examples/*.py`) | Apache-2.0 | 保留 LICENSE 与 NOTICE / Retain LICENSE and NOTICE |
| OBIMD 字头、字位、坐标、2,719 张标准子字图 / Character entries, positions, coordinates and standard glyphs | CC BY 4.0 | 署名 OBIMD 作者，附许可链接，注明改动 / Credit the authors, link the licence and indicate changes |
| SEOBI 句级转写、类组、主题、实体 / Transcriptions, period groups, themes and entities | CC BY 4.0 | 署名 SEOBI，附 DOI / Credit SEOBI and cite its DOI |
| 《说文》条目与索引 / Shuowen entries and indexes | Apache-2.0 | 保留上游版权声明 / Retain the upstream copyright notice |
| 本项目加工的数据（平行辞例、证据卡、基准切分） / Project-processed data (parallel clauses, evidence cards and benchmark splits) | CC BY 4.0 | 同时署名上游来源与本项目版本、构建号 / Credit the sources and cite the project version and build ID |

使用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 数据时，请附许可链接并注明改动。各来源的署名、版本与加工说明见 [DATA_LICENSE.md](https://github.com/Oxforce/haning-oracle-mcp/blob/main/DATA_LICENSE.md) 和 [NOTICE](https://github.com/Oxforce/haning-oracle-mcp/blob/main/NOTICE)。OBIMD 的 Hugging Face 数据卡与 GitHub 使用说明存在差异，详见数据许可记录。

For all CC BY 4.0 data, link to the licence and indicate changes. [DATA_LICENSE.md](https://github.com/Oxforce/haning-oracle-mcp/blob/main/DATA_LICENSE.md) explains the differences between OBIMD's Hugging Face data card and GitHub usage notes. Read the full texts of [CC BY 4.0](https://github.com/Oxforce/haning-oracle-mcp/blob/main/site/licenses/CC-BY-4.0.txt) and [Apache-2.0](https://github.com/Oxforce/haning-oracle-mcp/blob/main/LICENSE).

- **收录**上述授权数据，以及用标准子字图按坐标拼排的整片空间示意。示意图并非拓片或摹本。<br>
  **Included** are the licensed data above and layouts reconstructed from standard glyphs and coordinates.
- **不收录**拓片原图、整片摹本、受限或仅限自用的语料、视觉近邻，以及任何未识字的释读、读音或排序猜测。<br>
  **Excluded** are original plate scans, whole-piece hand-copies, restricted or private-use corpora, visual nearest neighbours, and any proposed reading, pronunciation or ranked guess for undeciphered graphs.

“已释 / 未释”均转述 OBIMD 标注，工具返回 `is_scholarly_consensus: false`。平行辞例是规则识别的候选，抽检分母见 [DATA_CARD.md](https://github.com/Oxforce/haning-oracle-mcp/blob/main/DATA_CARD.md)。

Tools relay OBIMD's labels with `is_scholarly_consensus: false`. Parallel clauses are rule-based candidates. The data card gives the sample sizes for the checks.

### 权利异议与撤下 / Rights Concerns & Takedown

请致信 `f@haning.me`。Haning 代表维护团队在 48 小时内回复，核实后下线本项目控制范围内的相关内容（站点、远程 MCP、Release 附件及后续版本）。Zenodo 永久归档不可静默删档；核实后将依开放科学规范发布更正新版本或在原记录提交公开撤回/限制说明。已被他人 fork、下载或由第三方存档的副本，本项目无法收回。请不要在公开 Issue 中上传第三方扫描图或拓片。

Email `f@haning.me`. Haning will reply on behalf of the maintenance team within 48 hours. Once the concern is verified, the team will remove the material from the website, remote MCP, release assets and future versions under the project's control. Permanent Zenodo records cannot be silently deleted; once verified, we will publish a corrected version or request a public withdrawal/restriction notice on Zenodo. The project cannot recall copies already forked, downloaded or archived by third parties. Please keep third-party scans, including original plate scans, out of public issues.

[数据勘误表单 / Errata form](https://github.com/Oxforce/haning-oracle-mcp/issues/new?template=errata_report.yml) · [试用查证反馈 / Query feedback](https://github.com/Oxforce/haning-oracle-mcp/issues/new?template=query_feedback.yml) · [安全问题 / Security](https://github.com/Oxforce/haning-oracle-mcp/blob/main/SECURITY.md)
