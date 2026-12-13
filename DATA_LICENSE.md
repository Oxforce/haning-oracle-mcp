# 数据许可与加工记录

代码采用 Apache-2.0。引用数据请按实际使用的上游来源署名；Zenodo 存档将软件代码（Apache-2.0）与数据附件（CC BY 4.0）分别登记。

## OBIMD · CC-BY-4.0

Li Bang、Luo Donghao、Liang Yujie 等，Oracle Bone Inscriptions Multi-modal Dataset（OBIMD），https://huggingface.co/datasets/KLOBIP/OBIMD ，CC BY 4.0（https://creativecommons.org/licenses/by/4.0/）。本项目选取字头、辞例与标准子字图，依标注坐标合成版式。

上游版本　4820d2f11a8f45f3347591fdcd5f6466706b0dce。

依据 Hugging Face `KLOBIP/OBIMD` 提交 `4820d2f11a8f45f3347591fdcd5f6466706b0dce` 所标的 CC BY 4.0 取用（上游 `LICENSE` 存档 SHA-256：`e576994f883eb8533005f1547f8805cb66e778784b2f05402b097c4a3bcc7312`，取数日期：2026-11-28）；该项目同期 GitHub README 另有学术用途说明，本项目拟随公开站点一并致函上游作者（当前状态：待发信，尚未收到回复）。原片拓片与整片摹本均未分发；仅保留 OBIMD 补充目录提供的每个子字一张代表性标准子字图，整理字序、坐标与参考转写，计算平行辞例并保留差异字位。如有任何权利异议，请致信 `f@haning.me`，48 小时内响应撤下。

## SEOBI · CC-BY-4.0

CAI, JIAZE，SEOBI v1.0.0，https://doi.org/10.5281/zenodo.19382489 ，CC BY 4.0（https://creativecommons.org/licenses/by/4.0/）。本项目对齐句级转写、分期类组、正向主题与实体提及，保留规则来源 rule_hit 与置信档 confidence，并汇总片级分布。

上游版本　v1.0.0。

在源句键上挂接主题与实体，原样保留主题细节、实体规则与置信档。类组用于平行辞例的跨分期比较，主题和否定字计数由本项目计算。

## SHUOWEN · Apache-2.0

《說文解字檢索數據》，Copyright [2019] [Shuowen.org]，https://github.com/shuowenjiezi/shuowen ，Apache License 2.0。本项目整理索引，声符为本项目基于《说文》原文提取的启发式线索。

上游版本　6553a350763ce4feca2c5d1cc2cad7e594dc2975。

保留原条目、原注与版权声明，另编制字头、构件及重文检索索引。所附完整许可见 site/licenses/Apache-2.0.txt。

## 证据卡与基准

证据卡按句号和字位号汇总公开转写、标注及标准图索引。公开切分只列公开主头及其标准子码。使用这些数据时按上述 OBIMD 和 SEOBI 条目署名；引用本项目的加工与评测时注明软件版本和构建号。
