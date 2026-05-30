"""文书起草引擎 — 需求解析 → 骨架匹配 → 条款检索 → 术语注入 → 生成输出"""
import os, re, json, sys
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE_DIR, 'tools'))     # 解密模块
sys.path.insert(0, os.path.join(BASE_DIR, 'prompts'))   # Prompt模板
from drafting_prompts import DOC_TYPES, DOC_TYPE_INSTRUCTIONS, SYSTEM_PROMPT_BASE, USER_PROMPT_TEMPLATE
from decrypt_knowledge import load_json as _load_encrypted

class DraftingEngine:
    """合规文书起草引擎"""

    def __init__(self):
        self.skel_library = None
        self.clause_library = None
        self.glossary = None
        self._load_knowledge()

    def _load_knowledge(self):
        """加载知识库（优先加密文件，fallback到明文JSON）"""
        self.skel_library = _load_encrypted('skel_library')
        if not self.skel_library:
            self.skel_library = {'skeletons': []}
        self.clause_library = _load_encrypted('clause_library')
        if not self.clause_library:
            self.clause_library = {'clauses': []}
        self.glossary = _load_encrypted('compliance_glossary')
        if not self.glossary:
            self.glossary = {'glossary': []}

    # ============================================================
    # 需求解析
    # ============================================================

    def parse_request(self, user_input: str) -> dict:
        """从用户输入中解析文书类型、行业、主题、详细程度"""
        result = {
            'doc_type': '合规指引',
            'industry': '通用',
            'topic': '',
            'detail_level': '标准版',
            'extra_requirements': '',
        }

        # 检测文书类型
        type_scores = {}
        for dtype, config in DOC_TYPES.items():
            score = 0
            for kw in config['trigger_keywords']:
                if kw in user_input:
                    score += 1
            if score > 0:
                type_scores[dtype] = score
        if type_scores:
            result['doc_type'] = max(type_scores, key=type_scores.get)

        # 检测行业
        industries = {
            '互联网': ['互联网', '网络', '平台', '数据', '电商', 'APP', '算法'],
            '金融': ['金融', '银行', '基金', '证券', '保险', '私募', '投资'],
            '高新技术': ['高新技术', '科技', '软件', '芯片', 'AI', '人工智能'],
            '对外贸易': ['外贸', '跨境', '进出口', '海关', '国际贸易'],
            '国企': ['国有', '国企', '国资', '央企'],
            '医疗': ['医疗', '医院', '医药', '卫生', '健康'],
            '公安': ['公安', '警察', '治安', '交通'],
            '政府': ['政府', '机关', '行政', '党政'],
        }
        for ind, kws in industries.items():
            for kw in kws:
                if kw in user_input:
                    result['industry'] = ind
                    break

        # 检测详细程度
        if '简版' in user_input or '简要' in user_input:
            result['detail_level'] = '简版'
        elif '详版' in user_input or '详细' in user_input or '全面' in user_input:
            result['detail_level'] = '详版'

        result['topic'] = user_input

        return result

    # ============================================================
    # 骨架匹配
    # ============================================================

    def match_skeleton(self, parsed: dict) -> list:
        """匹配最合适的章节骨架"""
        target_type = DOC_TYPES.get(parsed['doc_type'], {}).get('skel_match', '')

        candidates = []
        for skel in self.skel_library.get('skeletons', []):
            if skel.get('doc_type') == target_type:
                candidates.append(skel)

        if not candidates:
            # 放宽匹配：任意类型
            candidates = self.skel_library.get('skeletons', [])

        if not candidates:
            return self._get_default_skeleton(parsed['doc_type'])

        # 优先匹配行业一致的
        best = None
        for c in candidates:
            if c.get('industry') == parsed['industry']:
                best = c
                break
        if not best:
            best = candidates[0]

        return best.get('titles_flat', [])

    def _get_default_skeleton(self, doc_type: str) -> list:
        """返回默认骨架"""
        config = DOC_TYPES.get(doc_type, DOC_TYPES['合规指引'])
        sections = config.get('required_sections', []) + config.get('optional_sections', [])
        return [{'level': 1, 'title': s} for s in sections]

    # ============================================================
    # 条款检索
    # ============================================================

    def retrieve_clauses(self, parsed: dict, max_per_type: int = 5) -> dict:
        """检索相关条款表述，按功能类型分组"""
        clauses_by_type = {}
        doc_type = parsed['doc_type']
        industry = parsed['industry']
        topic = parsed.get('topic', '')

        for clause in self.clause_library.get('clauses', []):
            func_type = clause.get('func_type', '其他')

            # 计算相关性得分
            score = 0
            clause_text = clause.get('text', '')

            # 行业匹配加分
            if clause.get('industry') == industry:
                score += 3
            elif clause.get('industry') == '通用':
                score += 1

            # 功能类型匹配加分（不同文书类型侧重不同功能类型）
            type_func_weights = {
                '合规指引': ['定义类', '适用范围类', '职责类', '保障类'],
                '制度规范': ['定义类', '适用范围类', '职责类', '禁止类', '程序类', '罚则类', '附则类'],
                '审查报告': ['程序类', '罚则类'],
                '实施方案': ['程序类', '保障类', '职责类'],
                '意见书': ['定义类', '罚则类'],
                '培训材料': ['定义类', '禁止类'],
                '工具清单': ['禁止类', '程序类', '罚则类'],
            }
            priority_types = type_func_weights.get(doc_type, [])
            if func_type in priority_types:
                score += 2

            # 主题关键词匹配
            topic_kws = re.findall(r'[一-鿿]{2,6}', topic)
            for kw in topic_kws[:10]:
                if kw in clause_text:
                    score += 1

            if score > 0:
                if func_type not in clauses_by_type:
                    clauses_by_type[func_type] = []
                clauses_by_type[func_type].append({
                    'text': clause_text,
                    'score': score,
                    'source': clause.get('source_file', ''),
                })

        # 每类取top N
        result = {}
        for ft, items in clauses_by_type.items():
            items.sort(key=lambda x: x['score'], reverse=True)
            result[ft] = items[:max_per_type]

        return result

    # ============================================================
    # 术语注入
    # ============================================================

    def inject_glossary(self, draft_text: str, parsed: dict) -> str:
        """在文书草稿中注入相关术语的标准化定义"""
        glossary_entries = self.glossary.get('glossary', [])

        # 筛选有定义且与当前行业/类型相关的术语
        relevant_terms = []
        for g in glossary_entries:
            if not g.get('definition'):
                continue
            term = g.get('term', '')
            domain = g.get('domain', '')
            if term in draft_text and len(term) >= 3:
                relevant_terms.append(g)

        # 生成术语注解块
        if relevant_terms:
            glossary_block = "\n\n---\n## 术语定义参考\n"
            for g in relevant_terms[:15]:  # 最多15个
                glossary_block += f"- **{g['term']}**：{g['definition'][:120]}\n"
            draft_text += glossary_block

        return draft_text

    # ============================================================
    # 上下文构建
    # ============================================================

    def build_context(self, parsed: dict, skeleton: list, clauses: dict) -> str:
        """构建注入Prompt的上下文"""
        parts = []

        # 骨架
        parts.append(f"### 推荐章节骨架（{parsed['doc_type']}）")
        for t in skeleton[:20]:
            indent = '  ' * (t.get('level', 1) - 1)
            parts.append(f"{indent}- {t['title']}")

        # 条款
        parts.append(f"\n### 相关知识库条款（按功能类型）")
        for func_type, items in sorted(clauses.items()):
            if items:
                parts.append(f"\n**{func_type}**（{len(items)}条参考）:")
                for item in items[:3]:
                    parts.append(f"  - {item['text'][:150]}...")
                    parts.append(f"    [来源: {item['source']}]")

        return '\n'.join(parts)

    # ============================================================
    # 主生成流程（供LLM调用的完整上下文）
    # ============================================================

    def prepare_generation(self, user_input: str) -> dict:
        """准备生成所需的所有上下文，返回给LLM"""
        parsed = self.parse_request(user_input)
        skeleton = self.match_skeleton(parsed)
        clauses = self.retrieve_clauses(parsed)
        context = self.build_context(parsed, skeleton, clauses)

        # 构建System Prompt
        doc_type = parsed['doc_type']
        doc_instruction = DOC_TYPE_INSTRUCTIONS.get(doc_type, DOC_TYPE_INSTRUCTIONS['合规指引'])
        task_desc = f"起草{parsed['industry']}{doc_type}，主题为{parsed.get('topic', '未指定')}，详细程度为{parsed['detail_level']}。"
        system_prompt = SYSTEM_PROMPT_BASE.format(task_description=task_desc) + doc_instruction

        # 构建User Prompt
        industry_prefix = parsed['industry'] + '行业' if parsed['industry'] != '通用' else ''
        user_prompt = USER_PROMPT_TEMPLATE.format(
            industry=industry_prefix,
            doc_type=doc_type,
            topic=parsed.get('topic', user_input),
            detail_level=parsed['detail_level'],
            extra_requirements=parsed.get('extra_requirements', ''),
            context=context,
        )

        return {
            'parsed': parsed,
            'skeleton': skeleton,
            'clause_count': sum(len(v) for v in clauses.values()),
            'clause_types': list(clauses.keys()),
            'system_prompt': system_prompt,
            'user_prompt': user_prompt,
            'context': context,
        }

    # ============================================================
    # 直接生成（无LLM时的模板化生成，用于Demo验证）
    # ============================================================

    def generate_demo_draft(self, user_input: str) -> str:
        """Demo模式：基于模板直接生成文书草稿（无需调LLM）"""
        gen = self.prepare_generation(user_input)
        parsed = gen['parsed']
        skeleton = gen['skeleton']

        config = DOC_TYPES.get(parsed['doc_type'], DOC_TYPES['合规指引'])

        lines = []
        # 标题
        industry_str = parsed['industry'] if parsed['industry'] != '通用' else ''
        lines.append(f"# {industry_str}{parsed['doc_type']}")
        lines.append(f"\n> 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}")
        lines.append(f"> 文书类型：{parsed['doc_type']}  |  行业领域：{parsed['industry']}  |  详细程度：{parsed['detail_level']}")
        lines.append(f"> 知识库匹配骨架：{config.get('skel_match', '通用')}")
        lines.append(f"> 匹配条款数：{gen['clause_count']}条（{', '.join(gen['clause_types'])}）")

        # 章节骨架
        lines.append(f"\n## 文书章节骨架")
        for t in skeleton[:30]:
            indent = '  ' * (t.get('level', 1) - 1)
            prefix = {1: '章', 2: '节', 3: '条', 4: '款'}.get(t.get('level', 1), '-')
            lines.append(f"{indent}- [{prefix}] {t['title']}")

        # 条款参考
        clauses = self.retrieve_clauses(parsed, max_per_type=2)
        lines.append(f"\n## 条款表述参考")
        lines.append(f"以下是从知识库中匹配的相关条款表述，供起草时参考：\n")
        for func_type, items in sorted(clauses.items()):
            if items:
                lines.append(f"### {func_type}")
                for i, item in enumerate(items, 1):
                    lines.append(f"{i}. {item['text']}")
                    lines.append(f"   *来源：{item['source']}*")
                lines.append("")

        # 生成建议
        lines.append(f"\n## 生成建议")
        lines.append(f"- 使用上述骨架和条款参考，调用LLM（如Claude）生成完整文书正文")
        lines.append(f"- 或由人工起草者参照此框架和条款素材进行撰写")
        lines.append(f"- 生成后请运行 quality_checker.py 进行质量校验")

        # 必要章节提醒
        required = config.get('required_sections', [])
        lines.append(f"\n## 必要章节清单")
        for s in required:
            lines.append(f"- [ ] {s}")

        lines.append(f"\n---")
        lines.append(f"**【免责声明】** 本文件为AI辅助生成的文书框架，仅供合规专业人士参考使用。")
        lines.append(f"文书中 [需人工补充] 标记处须由具备资质的合规/法律专业人士审核后使用。")

        return '\n'.join(lines)


# ============================================================
# CLI入口
# ============================================================

if __name__ == '__main__':
    engine = DraftingEngine()

    if len(sys.argv) > 1:
        user_input = ' '.join(sys.argv[1:])
    else:
        print("合规法律文书起草引擎 V1.0")
        print("=" * 50)
        user_input = input("请描述您的文书起草需求：\n> ")

    print("\n正在解析需求并匹配知识库...\n")
    gen = engine.prepare_generation(user_input)
    print(f"识别文书类型：{gen['parsed']['doc_type']}")
    print(f"识别行业领域：{gen['parsed']['industry']}")
    print(f"识别详细程度：{gen['parsed']['detail_level']}")
    print(f"匹配骨架章节：{len(gen['skeleton'])}个")
    print(f"匹配相关条款：{gen['clause_count']}条")
    print(f"\n--- System Prompt (前500字) ---")
    print(gen['system_prompt'][:500])
    print(f"\n--- User Prompt (前500字) ---")
    print(gen['user_prompt'][:500])

    print(f"\n\n=== 生成Demo草稿 ===\n")
    draft = engine.generate_demo_draft(user_input)
    print(draft)
