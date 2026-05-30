# 合规法律文书起草助手 V1.0 Demo

## 一、Skill概览

基于21份专业合规文书构建的文书起草Skill，覆盖7类合规文书类型。

### 支持的文书类型

| 类型 | 示例 |
|------|------|
| 合规指引 | 行业合规指引、专项合规指南 |
| 制度规范 | 合规管理制度、管理办法、实施细则 |
| 审查报告 | 制度廉洁性审查报告、合规评估报告 |
| 实施方案 | 合规建设方案、审查工作方案 |
| 意见书 | 法律合规意见书、咨询意见 |
| 培训材料 | 培训大纲、案例教学材料 |
| 工具清单 | 风险清单、自查自评表 |

## 二、目录结构

```
V1-legalandcompliancedrftskill/
├── SKILL.md              # Skill定义文件（含系统Prompt）
├── README.md             # 本文件
├── demo_cli.py           # 演示命令行入口
├── prompts/
│   └── drafting_prompts.py   # 7类文书Prompt模板
├── tools/
│   ├── drafting_engine.py    # 文书生成引擎
│   └── quality_checker.py    # 质量校验工具
└── tests/
    ├── test_cases.json       # 测试用例（7个）
    └── outputs/              # 生成输出存档
```

### 依赖知识库（位于上级目录）

```
../knowledge/
├── skel_library.json         # 19个章节骨架
├── clause_library.json       # 501条条款表达
└── compliance_glossary.json  # 441个合规术语
```

## 三、快速开始

### 环境要求

- Python 3.8+
- 依赖包：无外部依赖（仅使用标准库+json）

### 运行Demo

```bash
# 交互式运行
python demo_cli.py

# 引擎直接测试
python tools/drafting_engine.py "起草一份互联网企业数据合规指引"
```

### 使用模式

**引导式**（推荐新用户）：
```
python demo_cli.py → 选择模式1 → 逐步选择文书类型/行业/主题
```

**自由式**（专业用户）：
```
python demo_cli.py → 选择模式2 → 直接输入需求描述
```

### 将Skill注册到Claude Code

1. 将本目录内容放置于项目 `.claude/skills/` 下
2. 或通过 `/skill` 命令加载 `SKILL.md`
3. 在对话中输入起草需求，Skill自动激活

## 四、检测验证方法

### 方法1：运行Demo CLI

```bash
cd V1-legalandcompliancedrftskill
python demo_cli.py
```

验证点：
- [ ] 需求解析正确（文书类型、行业、详细程度）
- [ ] 骨架匹配合理（章节数≥5）
- [ ] 条款检索相关（条款数≥10）
- [ ] 输出格式完整（标题+骨架+条款+免责声明）

### 方法2：运行质量校验

```bash
python tools/quality_checker.py <生成的文书文件.txt> <文书类型>
```

6项自动检查全部执行并输出报告。

### 方法3：用测试用例验证

在Claude Code中依次输入 `tests/test_cases.json` 中7个用例的 `input` 字段，验证：
- [ ] 文书类型识别准确
- [ ] 行业识别准确
- [ ] 骨架匹配合理
- [ ] 输出符合预期结构

## 五、版本记录

| 版本 | 日期 | 内容 |
|------|------|------|
| V1.0.0-demo | 2026-05-30 | 初始Demo：7类文书、19骨架、501条款、441术语 |
