# 数据许可与加工记录 / Data licences and modifications

维护者 / Maintainers · Haning, Zoe, Mercury

代码采用 Apache-2.0。数据库按来源分别授权，引用时请为实际使用的来源署名。软件源码（Apache-2.0）与数据库附件（CC BY 4.0：OBIMD、SEOBI 与本项目加工部分；Apache-2.0：《说文》部分）已于 Zenodo 分别永久存档：软件源码 [SW-001 · doi:10.5281/zenodo.25680534](https://doi.org/10.5281/zenodo.25680534)，开放清洁数据库 [DATA-001 · doi:10.5281/zenodo.25680561](https://doi.org/10.5281/zenodo.25680561)。

The source code uses Apache-2.0. The database combines CC BY 4.0 (OBIMD, SEOBI, and project-processed derivatives) and Apache-2.0 (Shuowen). Credit the sources you use. Separate permanent Zenodo records are published for the software ([SW-001 · doi:10.5281/zenodo.25680534](https://doi.org/10.5281/zenodo.25680534)) and the database ([DATA-001 · doi:10.5281/zenodo.25680561](https://doi.org/10.5281/zenodo.25680561)).

许可全文 / Full texts · [CC BY 4.0](site/licenses/CC-BY-4.0.txt) · [Apache-2.0](site/licenses/Apache-2.0.txt) · [NOTICE](NOTICE)

## OBIMD · CC-BY-4.0

Li Bang、Luo Donghao、Liang Yujie 等，Oracle Bone Inscriptions Multi-modal Dataset（OBIMD），https://huggingface.co/datasets/KLOBIP/OBIMD ，CC BY 4.0（https://creativecommons.org/licenses/by/4.0/）。本项目选取字头、辞例与标准子字图，依标注坐标合成版式。

上游版本 / Upstream version · `4820d2f11a8f45f3347591fdcd5f6466706b0dce`

本项目依据 Hugging Face [KLOBIP/OBIMD](https://huggingface.co/datasets/KLOBIP/OBIMD) 所标的 CC BY 4.0 取用（取数日期 2026-11-28，上游 `LICENSE` 存档 SHA-256 `e576994f883eb8533005f1547f8805cb66e778784b2f05402b097c4a3bcc7312`）。同期上游 GitHub README 另有仅限学术用途的说明。双语致函目前暂缓发出，待首批公开勘误核实后附正式 DOI 一并致函上游作者。

每个子字仅保留补充目录中一张代表性标准子字图，整理字序、坐标与参考转写，计算平行辞例并保留差异字位。不分发拓片原图和整片摹本。权利异议按下文统一流程处理。

Li Bang, Luo Donghao, Liang Yujie et al. · [OBIMD paper](https://arxiv.org/abs/2407.03900). We rely on the CC BY 4.0 designation in the Hugging Face snapshot obtained on 2026-11-28. The upstream GitHub README specified academic use only. A bilingual enquiry is currently deferred so it can be sent together with our first verified errata batch and issued DOIs. We selected one standard image per sub-character, organised reading order, coordinates and reference transcriptions, and recorded differing positions in parallel clauses. We distribute no original plate scans or whole-piece hand-copies.

## SEOBI · CC-BY-4.0

CAI, JIAZE，SEOBI v1.0.0，https://doi.org/10.5281/zenodo.19382489 ，CC BY 4.0（https://creativecommons.org/licenses/by/4.0/）。本项目对齐句级转写、分期类组、正向主题与实体提及，保留规则来源 rule_hit 与置信档 confidence，并汇总片级分布。

上游版本 / Upstream version · `v1.0.0`

在源句键上挂接主题与实体，原样保留主题细节、实体规则与置信档。类组用于平行辞例的跨分期比较，主题和否定字计数由本项目计算。

CAI, JIAZE · [SEOBI v1.0.0](https://doi.org/10.5281/zenodo.19382489) · Copyright (c) 2026 SEOBI contributors. We joined themes and entities by sentence ID, retaining annotation details, rules and confidence levels. We used period groups to compare parallel clauses and calculated theme and negation counts.

## SHUOWEN · Apache-2.0

《說文解字檢索數據》，Copyright [2019] [Shuowen.org]，https://github.com/shuowenjiezi/shuowen ，Apache License 2.0。本项目整理索引，声符为本项目基于《说文》原文提取的启发式线索。

上游版本 / Upstream version · `6553a350763ce4feca2c5d1cc2cad7e594dc2975`

《说文》条目与索引采用 Apache-2.0。保留原条目、原注与版权声明，另编制字头、构件及重文检索索引。

The [Shuowen data](https://github.com/shuowenjiezi/shuowen) and indexes use Apache-2.0. We retained the entries, annotations and copyright notice and indexed head characters, components and variants.

## 证据卡与基准 / Evidence cards and benchmark

本项目加工的数据（平行辞例、证据卡、基准切分）以 CC BY 4.0 发布。证据卡按句号和字位号汇总公开转写、标注及标准图索引。公开切分只列公开主字头及其标准子码。请同时署名所用上游来源与本项目，附许可链接并注明改动。

The project releases its parallel clauses, evidence cards and benchmark splits under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The cards group transcriptions, annotations and glyph references by sentence and position. Splits list public character entries and their standard sub-codes. Credit the relevant upstream authors and this project, link the licence and indicate changes.

引用版本 / Cite as · Haning, *Haning Oracle Archive & MCP*, v0.1.0, build `9fa1685fea68`, Software DOI `10.5281/zenodo.25680534`, Dataset DOI `10.5281/zenodo.25680561`.

## 权利异议与撤下 / Rights Concerns & Takedown

请致信 `f@haning.me`。Haning 代表维护团队在 48 小时内回复，核实后下线本项目控制范围内的相关内容（站点、远程 MCP、Release 附件及后续版本）。Zenodo 永久归档不可静默删档；核实后将依开放科学规范发布更正新版本或在原记录提交公开撤回/限制说明。已被他人 fork、下载或由第三方存档的副本，本项目无法收回。请不要在公开 Issue 中上传第三方扫描图或拓片。

Email `f@haning.me`. Haning will reply on behalf of the maintenance team within 48 hours. Once the concern is verified, the team will remove the material from the website, remote MCP, release assets and future versions under the project's control. Permanent Zenodo records cannot be silently deleted; once verified, we will publish a corrected version or request a public withdrawal/restriction notice on Zenodo. The project cannot recall copies already forked, downloaded or archived by third parties. Please keep third-party scans, including original plate scans, out of public issues.
