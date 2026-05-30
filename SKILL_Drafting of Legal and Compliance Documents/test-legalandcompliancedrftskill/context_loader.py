"""上下文加载器 — 为LLM准备完整的知识库上下文"""
import sys, os, json

# 路径设置
BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, 'tools'))
sys.path.insert(0, os.path.join(BASE, 'prompts'))
from drafting_engine import DraftingEngine

def load_context(user_input: str) -> dict:
    """加载完整生成上下文"""
    engine = DraftingEngine()
    gen = engine.prepare_generation(user_input)
    return gen

def format_context(gen: dict) -> str:
    """格式化上下文为LLM可读的文本"""
    parsed = gen['parsed']
    skeleton = gen['skeleton']
    clauses = engine.retrieve_clauses(parsed, max_per_type=8)

    # 获取术语
    glossary_terms = []
    if engine.glossary:
        for g in engine.glossary.get('glossary', []):
            if g.get('definition') and len(g.get('term', '')) >= 3:
                glossary_terms.append(g)

    lines = []
    lines.append("=" * 60)
    lines.append("合规文书起草 — 知识库上下文")
    lines.append("=" * 60)

    # 一、需求解析
    lines.append(f"\n## 需求解析")
    lines.append(f"- 文书类型：{parsed['doc_type']}")
    lines.append(f"- 行业领域：{parsed['industry']}")
    lines.append(f"- 详细程度：{parsed['detail_level']}")

    # 二、推荐章节骨架
    lines.append(f"\n## 推荐章节骨架（共{len(skeleton)}个章节节点）")
    lines.append("请按以下层级结构展开文书：\n")
    for t in skeleton[:40]:
        indent = '  ' * (t.get('level', 1) - 1)
        prefix = {1: '章', 2: '节', 3: '', 4: ''}.get(t.get('level', 1), '')
        title = t['title'].strip()
        if prefix:
            lines.append(f"{indent}[{prefix}] {title}")
        else:
            lines.append(f"{indent}- {title}")

    # 三、条款参考
    lines.append(f"\n## 条款表述参考（按功能类型分组）")
    lines.append("以下条款来自知识库，请在起草时参考其表述方式和法律依据：\n")

    total = 0
    for func_type, items in sorted(clauses.items()):
        if items:
            lines.append(f"### {func_type}（{len(items)}条）")
            for i, item in enumerate(items, 1):
                text = item['text'][:200]
                src = item['source']
                lines.append(f"{i}. {text}")
                lines.append(f"   [来源: {src}]")
            lines.append("")
            total += len(items)

    lines.append(f"> 共匹配 {total} 条相关条款")

    # 四、相关术语定义
    if glossary_terms:
        # 筛选当前主题相关术语
        topic_kw = set()
        for w in re.findall(r'[一-鿿]{2,6}', parsed.get('topic', '')):
            topic_kw.add(w)

        relevant_terms = []
        for g in glossary_terms:
            term = g.get('term', '')
            score = 0
            for kw in topic_kw:
                if kw in term or term in kw:
                    score += 1
            if g.get('domain', '') == parsed['industry']:
                score += 1
            if score > 0:
                relevant_terms.append((score, g))

        relevant_terms.sort(key=lambda x: x[0], reverse=True)

        if relevant_terms:
            lines.append(f"\n## 相关术语标准定义（前15个）")
            lines.append("请在文书首次出现以下术语时，插入其标准定义：\n")
            for i, (score, g) in enumerate(relevant_terms[:15], 1):
                lines.append(f"{i}. **{g['term']}**：{g.get('definition', '')[:120]}")
                lines.append(f"   [领域: {g.get('domain', '')}]")

    # 五、必要章节
    from drafting_prompts import DOC_TYPES
    config = DOC_TYPES.get(parsed['doc_type'], DOC_TYPES['合规指引'])
    required = config.get('required_sections', [])
    optional = config.get('optional_sections', [])

    lines.append(f"\n## 结构要求")
    lines.append(f"必要章节：{' → '.join(required)}")
    if optional:
        lines.append(f"可选章节：{'、'.join(optional)}")

    # 六、起草指令
    lines.append(f"\n## 起草指令")
    lines.append(f"请基于以上知识库上下文，生成一份完整的{parsed['industry']}{parsed['doc_type']}。")
    lines.append(f"主题：{parsed.get('topic', '')}")
    lines.append(f"详细程度：{parsed['detail_level']}")
    lines.append("")
    lines.append("要求：")
    lines.append("1. 使用上述章节骨架展开，章-节-条-款层级完整")
    lines.append("2. 参考条款表述，保持专业合规语体")
    lines.append("3. 法规在正文中使用全称（如《XX法》第X条），不在条款下方添加 [来源/依据] 标注行")
    lines.append("4. 首次出现的专业术语在正文中自然融入标准定义")
    lines.append("5. 不确定内容标注 [需人工补充: ...]")
    lines.append("6. 末尾附带完整免责声明")

    return '\n'.join(lines)


if __name__ == '__main__':
    import re
    engine = DraftingEngine()

    if len(sys.argv) > 1:
        user_input = ' '.join(sys.argv[1:])
    else:
        print("用法: python context_loader.py <文书起草需求描述>")
        sys.exit(1)

    gen = load_context(user_input)
    context_text = format_context(gen)

    # 保存到文件
    output_dir = os.path.join(BASE, 'outputs')
    os.makedirs(output_dir, exist_ok=True)
    from datetime import datetime
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_path = os.path.join(output_dir, f'context_{timestamp}.md')

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(context_text)

    # 同时输出到stdout
    print(context_text)
    print(f"\n\n[上下文已保存至: {output_path}]")
