# 工作流程 Skill 库

梅总的 MCN 工作流程沉淀仓库。每跑通一个可复用流程，就在这里留一份结构化 skill，本地 + GitHub 双份留痕。

> ⚠️ 若为公开仓库，涉及博主姓名、支付宝/收款账号、金额、分成比例、客户/品牌名、合同细节的内容，**必须脱敏后才能推送**。原始版本只留本地。

## 目录结构

```
.
├── README.md              # 本文件，skill 索引
├── CONTRIBUTING.md        # 沉淀规范 + 脱敏 checklist
├── _template/
│   └── SKILL.md           # skill 标准模板
└── skills/
    └── <skill-slug>/
        └── SKILL.md       # 一份流程一个目录
```

## Skill 索引

| Skill | 大白话用途 | 状态 |
|---|---|---|
| [blogger-recruit-review](skills/blogger-recruit-review/SKILL.md) | 筛博主时用统一尺子打分，不靠感觉拍脑袋，谁该签一目了然 | ✅ 可用 |
| [profit-share-settlement](skills/profit-share-settlement/SKILL.md) | 算分账——一笔合作款怎么拆成博主和机构各拿多少，顺序错了数就错 | ✅ 可用 |
| [contract-review](skills/contract-review/SKILL.md) | 签合同前逐条挑坑——付款、违约、样品、退款、审计，标出必须改的 | ✅ 可用 |
| [content-deadline-tracking](skills/content-deadline-tracking/SKILL.md) | 盯着一堆博主的稿子进度和交期，到点按节奏催，不漏不惹毛人 | ✅ 可用 |
| [payment-collection-ledger](skills/payment-collection-ledger/SKILL.md) | 收博主账号、记打款台账，月底批量打款不漏不重 | ✅ 可用 |
| [blogger-complaint-handling](skills/blogger-complaint-handling/SKILL.md) | 博主闹情绪/要投诉时怎么接话——先接情绪再谈方案，别越谈越僵 | ✅ 可用 |
| [skill-install-security-review](skills/skill-install-security-review/SKILL.md) | 装别人做的 skill 之前，先验货——看它会不会偷你的账号信息、乱删东西 | ✅ 可用 |
| [public-content-publish](skills/public-content-publish/SKILL.md) | 东西发到公网前先把名字、公司、金额擦干净，发完再复查一遍 | ✅ 可用 |
| [cpolar-tunnel-sync](skills/cpolar-tunnel-sync/SKILL.md) | 每天拿当天最新的公网访问链接，先自己打开试试再发给大家 | ✅ 可用 |
| [settlement-system-iteration](skills/settlement-system-iteration/SKILL.md) | 分账系统一版一版改，每版只动一处，你确认了才往下走 | ✅ 可用 |
| [automation-task-setup](skills/automation-task-setup/SKILL.md) | 建定时任务（每天签到、每周提醒）——写清楚任务内容，调度单独设 | ✅ 可用 |

## 沉淀规矩

1. **触发**：每完成一个可复用流程（分账结算、博主招募审核、合同审核、催稿、发布部署、数据核对…）即沉淀
2. **格式**：按 `_template/SKILL.md`，开头必须有**大白话说明**（这是干嘛的 / 啥时候用 / 怎么用 / 注意啥），再接触发词 / 步骤 / 判据 / 常见坑。**用说人话的方式写，不整官方腔**
3. **脱敏**：推公开仓库前按 `CONTRIBUTING.md` 逐条过 checklist
4. **双存**：`~/.workbuddy/skills/` 留本地版，本仓库留（脱敏）版

详见 [CONTRIBUTING.md](CONTRIBUTING.md)。
