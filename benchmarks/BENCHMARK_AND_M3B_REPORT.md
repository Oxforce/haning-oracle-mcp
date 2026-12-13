# 异体字头找回公开基准与大模型无图评测负结果

本切分与参数投影自公开 OBIMD / SEOBI 语料（CC BY 4.0），复现时仅依赖 CC BY 4.0 OBIMD 标准子字图与 OBIMD/SEOBI 公开辞例语境。

## 术语与口径说明

- **路线一（同库异体找回）**：对同一 OBIMD 主字头留出一种标准子字形及其所在整片，检验能否在其余字头中找回母主头（主头等权 Top-10）。
- **M3a（留出子码找回）**：250 个事先划定的测试主头（743 个子码），同时报“高支持”（87 主头）与“全量”（250 主头）两组分母。
- **M4a（删答案无解对照）**：60 个已识字头在检索前删除正确母主头及其可达别名，衡量在强线索阈值下的误报率。
- **M4b（专名槽与孤例对照）**：20 个平台标未释的高风险字头（A 类专名槽 9 字、B 类孤例 11 字），衡量防误报规则的执行情况。
- **M3b（全字遮盖无图大模型评测）**：25 个已识字头全字遮盖后仅给纯文本上下文，测试大模型直接猜字的命中率与反例筛查效果。

## 一、已识字同库找回（M3a）

每次留出一种标准子字形，考察能否在前十项找回原有主字头。先对同一主头的子码取平均，再对主头等权计分。这项成绩只测量已识异体归并能力，不能作为未识字破译成功率。

| 测试组（事先冻结参数与切分） | 主头 | 子码 | 纯图 Top-10 | 融合 Top-10 | 净增（百分点） | 配对 95% 区间（百分点） |
|---|---:|---:|---:|---:|---:|---:|
| 高支持 | 87 | 329 | 49.36% | 78.60% | +29.24 pp | [+21.59, +37.25] |
| 全量 | 250 | 743 | 50.80% | 60.42% | +9.61 pp | [+5.50, +13.97] |

区间按主头有放回配对抽样 10,000 次，随机种子为 20261201。净增取未四舍五入的配对差。
M3a 的 167 个开发主头与 250 个测试主头的别名组件 100% 为公开 `OBIMD_M:*` 字头，可直接在本版清洁 SQLite 上按第 4 节步骤复现。

## 二、无解对照（M4a / M4b）

M4a 对 60 个已识字删除正确主头及 `exclude_char_ids` 所列可达别名后，按字误报 2/60 = 3.33%（注：原运行含跨源别名剔除；仅用本包公开 `exclude_char_ids` 重跑时请单列实测值对照）。M4b 的专名槽与孤例对照误报 0/20。其中 A 类 9 字、B 类 11 字；入选与停止判定共用规则，这项结果主要反映规则的执行情况。

## 三、全字遮盖无图大模型评测负结果（M3b）

评测模型：`gemini-4-hydrogen`；评测日期：2026-12-01；对象：25 个已识字头（均作全字遮盖，仅给纯文本语境证据包，不提供图像）。
1. **先验记忆排查**：五次强制十选先验测试单次命中 8–10/25（32%–40%），提示大模型预训练记忆可能影响已识字评测；由于先验与主轮使用同一份语料，按先验拆组存在选择偏倚。
2. **允许弃答主轮成绩（k=10，允许交空单）**：全量 25 字命中 4/25（16.0%，Clopper–Pearson 95% 区间 [4.5%, 36.1%]），其中 9 字交空单；20 个中低频测试字命中 4/20（20.0%，95% 区间 [5.7%, 43.7%]）。作为并列背景参考（两者输入模态与计分口径不同，不作直接高低比较）：同一批 20 字在允许使用标准字形与语境的 M3a 主头等权 Top-10 找回率为 57.61%。
3. **独立反例轮效果**：独立反例轮在主轮前五候选中剔除否决项后，Top-1 与 Top-5 变化均为 +0.0 pp。
据此，本工具不让大模型看图识字或直接对未释字下释读结论，仅将其限定为可回查的语料整理与伴读工具；学术判断与反例审阅保留给专业学者。

## 四、按公开切分复现步骤

1. 从同版清洁 SQLite 的 characters 取主字头，由 glyphs_std 按子码定位 site/glyphs_std 的标准图。开发集 167 主头，测试集 250 主头。每个主头至少有两个有图子码；其中至少两个子码各有 5 次有效出现时记为高支持。跨类组标记要求两个子码各有至少 3 片可定类，所见大类互不重合。
2. 使用 route1_public_splits.json 的既定归属。每个查询子码出现的整片都留出，图库排除留出片上的子码，再排除 224 像素画布或 32 像素二值图相同的子码。语境侧同时排除其他片的同文组。查询和参照按规范化释文一文一票，遮盖目标及其公开别名。M4a 另按 exclude_char_ids 删除可达答案。
3. 纯图基线用 DINOv2-small 单代表图 CLS 与均值特征。语境通道依次为左右槽对、有向紧邻、前后两字与整句词袋、前辞类型与著录系列分布。各通道按查询作 z 标准化，截于 [−4, 8]，权重为 0.30、0.35、0.30、0.05。事先冻结参数为 linear / w=0.75 / tau=8 / P=0。不同有效释文数为 n 时，语境权重为 0.75 × n/(n+8)。无可用语境时沿用纯图分数。
4. 以主头等权 Top-10 对照上表，另报高支持与全量分母。M4a 开发/测试为 40/60，M4b 为 20，M3b 为 25。M4b 的两个条件及各字实际命中结构见 JSON；B 类未记录的槽计数留空。

本包提供公开切分、公开输入定位、事先冻结参数与对应实验结果。仅用本包公开别名重跑 M4a 时，建议并列报告实测值。

从发行目录运行以下只读核对，可逐项确认主头及标准子码属于同一份清洁库。

```sh
python3 -B - <<'PY'
import json, sqlite3
from contextlib import closing
from pathlib import Path

data = json.loads(Path('benchmarks/route1_public_splits.json').read_bytes())
uri = Path('release_assets/obi_public_clean.sqlite').resolve().as_uri() + '?mode=ro&immutable=1'
with closing(sqlite3.connect(uri, uri=True)) as db:
    heads = {r[0] for r in db.execute('SELECT char_id FROM characters')}
    glyphs = set(db.execute('SELECT char_id,sub_char_code FROM glyphs_std'))
route = data['route1_multi_subchar']
groups = {**route, **{k: data[k] for k in ('m4a_dev','m4a_sealed_test','m4b','m3b')}}
for name, rows in groups.items():
    ids = {r['char_id'] for r in rows}
    assert len(ids) == len(rows) and ids <= heads
    for row in rows:
        assert set(row.get('exclude_char_ids', [])) <= heads
        assert row.get('alias_component', row['char_id']) in heads
        assert all((row['char_id'], s['sub_char_code']) in glyphs for s in row.get('subcodes', []))
    print(name, len(ids))
PY
```

字形与语境的署名、许可和加工记录见 [DATA_LICENSE.md](../DATA_LICENSE.md)。
