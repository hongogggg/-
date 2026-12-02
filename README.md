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

| Skill | 用途 | 状态 |
|---|---|---|
| [skill-install-security-review](skills/skill-install-security-review/SKILL.md) | 安装第三方 skill 前的安全审查 | ✅ 可用 |

## 沉淀规矩

1. **触发**：每完成一个可复用流程（分账结算、博主招募审核、合同审核、催稿、发布部署、数据核对…）即沉淀
2. **格式**：按 `_template/SKILL.md`，含触发词 / 步骤 / 判据 / 常见坑
3. **脱敏**：推公开仓库前按 `CONTRIBUTING.md` 逐条过 checklist
4. **双存**：`~/.workbuddy/skills/` 留本地版，本仓库留（脱敏）版

详见 [CONTRIBUTING.md](CONTRIBUTING.md)。
