# Legal & Compliance Document Drafting Skill

基于21份专业合规文书训练的AI文书起草助手，覆盖7类合规文书类型。

## 快速开始

### 安装依赖

```bash
pip install python-docx PyMuPDF pdfplumber python-pptx openpyxl cryptography
```

### 运行

```bash
cd test-legalandcompliancedrftskill
python context_loader.py "起草一份数据合规管理制度，标准版"
```

无需额外配置，内置默认密钥，解压即用。

## 支持的文书类型

| 类型 | 示例 |
|------|------|
| 合规指引 | 行业合规指南、合规手册 |
| 制度规范 | 企业合规管理制度、管理办法 |
| 审查报告 | 制度廉洁性审查、合规评估报告 |
| 实施方案 | 合规建设方案、整改工作计划 |
| 法律意见书 | 合规法律意见、咨询意见 |
| 培训材料 | 合规培训大纲、课程框架 |
| 工具清单 | 风险清单、自查自评表 |

## 项目结构

```
test-legalandcompliancedrftskill/   # 自包含发布包
├── SKILL.md                       # Skill定义
├── context_loader.py              # 上下文加载器
├── prompts/drafting_prompts.py    # 7类文书Prompt模板
├── tools/
│   ├── drafting_engine.py         # 文书生成引擎
│   ├── quality_checker.py         # 质量校验（6项检查）
│   └── decrypt_knowledge.py       # 知识库解密模块
├── knowledge_encrypted/           # 加密知识库
│   ├── skel_library.enc           # 19个章节骨架
│   ├── clause_library.enc         # 501条条款表达
│   └── compliance_glossary.enc    # 441个合规术语
└── tests/test_cases.json          # 测试用例
```

## 详细文档

参见 [使用说明_合规法律文书起草Skill.md](使用说明_合规法律文书起草Skill.md)（含网页版零门槛使用方法）。

## 特别鸣谢

本项目知识库核心素材来源于**深圳大学合规研究院**的研究成果和实务文件。

## 免责声明

本工具由AI辅助生成文书草稿，所有输出内容须经合规/法律专业人士审核后方可使用。

---

> V1.0 | 2026年5月 | Dr. YANJIN
