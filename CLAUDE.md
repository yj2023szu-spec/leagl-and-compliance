# 合规文件Agent项目

## 项目目标

基于文件夹内的合规、法律、廉洁建设等专业文件，构建面向企业合规和法律领域的专业AI Skills。

## 当前目录结构

```
合规文件agent项目/
├── CLAUDE.md                                    # 项目说明（本文件）
├── .claude/
│   ├── settings.local.json                      # 项目权限配置
│   └── skills/
│       └── legal-compliance-drafting.md          # 文书起草Skill注册文件
├── 原始文本数据/                                  # 所有原始合规/法律文档（80+份）
│   ├── *.docx, *.doc, *.pdf, *.pptx             # 合规指引、防贪锦囊、审查报告等
│   ├── 合规体检系统/                              # 体检问卷、南检指标、ESG题库
│   └── 深度合成治理研究/                           # AI治理论文60+篇、法规、案例
├── 方案设计/                                     # 项目方案文档
│   ├── 00-项目总说明书.md
│   ├── 01-合规知识问答Agent.md
│   ├── 02-合规体检Agent.md
│   ├── 03-法律研究Agent.md
│   ├── 04-文书起草Agent.md
│   └── 05-双Skill可行性分析与实施方案.md
└── SKILL_Drafting of Legal and Compliance Documents/  # 文书起草Skill
    ├── 实施计划_文书起草Skill.md                  # 完整实施方案（人力+步骤）
    ├── 任务一文本解析.md                          # 任务一记录
    ├── 任务二知识提取.md                          # 任务二记录
    ├── 使用说明_合规法律文书起草Skill.md           # 面向法学生/律师的用户手册
    ├── context_loader.py                         # LLM上下文加载器
    ├── knowledge/                                # 知识库明文（任务二产出）
    ├── knowledge_encrypted/                      # AES-256-GCM加密知识库（任务六）
    │   ├── skel_library.enc / clause_library.enc / compliance_glossary.enc
    │   └── key_hint.txt
    ├── 文本素材/                                  # 任务一产出（21个txt+meta）
    ├── V1-legalandcompliancedrftskill/           # V1 Skill Demo（开发版）
    │   ├── SKILL.md / README.md / demo_cli.py
    │   ├── prompts/drafting_prompts.py
    │   └── tools/ (drafting_engine + quality_checker + decrypt_knowledge)
    ├── test-legalandcompliancedrftskill/         # 加密Skill发布包（任务七）
    │   ├── SKILL.md / README.md / demo_cli.py
    │   ├── prompts/ + tools/ (含decrypt)
    │   ├── knowledge_encrypted/ (3个.enc)
    │   └── tests/test_cases.json
    ├── AI生成物企业合规内部指引_完整版.md           # 示范产出1：AI合规指引
    ├── 生物技术出口合规指引_完整版.md               # 示范产出2：政府生物技术出口
    └── outputs/                                  # 上下文加载器输出存档
```

## 决策历程

### 2026-05-30：四Agent构想 → 双Skill聚焦 → 文书起草Skill先行

- **初始想法**：四个Agent（合规问答/合规体检/法律研究/文书起草）
- **第一次收敛**：聚焦两个Skill（文书起草 + 合规法律交叉研究），文书起草优先
- **当前状态**：文书起草Skill V1.0 已完成，知识库AES加密，发布包已封装，使用说明已编写

## 任务完成记录

### 任务一：文本解析 ✅ 完成

- **日期**：2026-05-30
- **产出**：`文本素材/txt/`（21个txt）+ `文本素材/meta/`（21个json）+ 解析报告
- **排除**：3份旧.doc格式（需LibreOffice转换）、PDF/PPT文件（留后续处理）

### 任务二：知识提取 ✅ 完成

- **日期**：2026-05-30
- **产出**：`knowledge/skel_library.json`（19骨架）+ `clause_library.json`（501条款）+ `compliance_glossary.json`（441术语）+ 术语核对表

### 任务三：V1 Skill Demo 构建 ✅ 完成

- **日期**：2026-05-30
- **产出**：`V1-legalandcompliancedrftskill/` 完整Skill包 + 注册到 `.claude/skills/`

### 任务四：完整文书生成验证 ✅ 完成

- **日期**：2026-05-30
- **产出**：`AI生成物企业合规内部指引_完整版.md`（39条+2附录）
- **追加产出**：`生物技术出口合规指引_完整版.md`（30条+2附录，政府部门视角）

### 任务五：Skill标注规则修改 ✅ 完成

- **日期**：2026-05-30
- **内容**：去除文书中条款下方的 [来源:] / [依据:] 标注行，法规引用改为正文全称
- **修改范围**：.claude/skills/ + V1 SKILL.md + drafting_prompts.py + context_loader.py

### 任务六：知识库AES加密 ✅ 完成

- **日期**：2026-05-30
- **内容**：AES-256-GCM加密3个知识库JSON → `.enc` 文件，引擎改为内存解密加载
- **产出**：`knowledge_encrypted/`（3个.enc文件）+ `decrypt_knowledge.py` 解密模块
- **验证**：解密后骨架19/条款501/术语441，数据完整性校验通过

### 任务七：加密Skill发布包 ✅ 完成

- **日期**：2026-05-30
- **产出**：`test-legalandcompliancedrftskill/` — 自包含发布包（13个文件，零配置即可用）
- **验证**：端到端测试（加载→解析→生成→校验）全部PASS
- **产出文书**：`东盟进出口合规指引_深圳海关_完整版.md`（30条+2附录+东盟10国商品表）

### 任务八：使用说明文档 ✅ 完成

- **日期**：2026-05-30
- **产出**：`使用说明_合规法律文书起草Skill.md`
- **内容**：面向法学生/律师的非技术说明，含两种使用方法（有Python/无Python网页版）、自检清单、FAQ
- **鸣谢**：深圳大学合规研究院 + 法硕团队

## 文书起草Skill — 核心数据

| 资产 | 规模 | 位置 |
|------|------|------|
| 源文件 | 21份专业合规文书 | `原始文本数据/` |
| 章节骨架 | 19个（9种类型×4级层级） | `knowledge_encrypted/skel_library.enc` |
| 条款表达 | 501条（9种功能类型） | `knowledge_encrypted/clause_library.enc` |
| 合规术语 | 441个（6种Skill激活方式） | `knowledge_encrypted/compliance_glossary.enc` |
| Prompt模板 | 7类文书 | `V1.../prompts/drafting_prompts.py` |
| 质量校验 | 6项自动检查 | `V1.../tools/quality_checker.py` |
| 测试用例 | 7个 | `V1.../tests/test_cases.json` |
| 发布包 | test-legalandcompliancedrftskill (13文件) | 自包含，零配置可用 |
| 示范产出 | 3份完整合规文书 | AI生成物 / 生物技术出口 / 东盟进出口 |

## 技术环境

- **Python路径**：`C:\ProgramData\anaconda3\python.exe`（Anaconda 3.13.5）
- **依赖包**：python-docx, PyMuPDF, pdfplumber, python-pptx, openpyxl, cryptography
- **加密方案**：AES-256-GCM + PBKDF2-SHA256（20万次迭代）
- **LLM**：Claude（生成）+ 本地规则（批量提取）
