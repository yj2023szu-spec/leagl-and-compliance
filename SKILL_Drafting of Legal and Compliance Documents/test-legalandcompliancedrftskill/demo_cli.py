"""合规法律文书起草Skill — 演示命令行入口"""
import sys, os, json
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE_DIR, 'tools'))
sys.path.insert(0, os.path.join(BASE_DIR, 'prompts'))

from drafting_engine import DraftingEngine
from drafting_prompts import DOC_TYPES
from quality_checker import QualityChecker


def print_banner():
    print("""
╔══════════════════════════════════════════════════════╗
║     合规法律文书起草助手 V1.0 (Demo)                  ║
║     Legal & Compliance Document Drafting Skill       ║
║     知识库：21份专业合规文书 | 19个骨架 | 501条条款      ║
╚══════════════════════════════════════════════════════╝
""")


def guided_mode(engine: DraftingEngine):
    """引导式起草模式"""
    print(">>> 引导式起草模式\n")

    # Step 1: 选择文书类型
    print("支持的文书类型：")
    type_list = list(DOC_TYPES.keys())
    for i, t in enumerate(type_list, 1):
        print(f"  {i}. {t} — {DOC_TYPES[t]['description']}")
    choice = input(f"\n请选择文书类型 (1-{len(type_list)}): ").strip()
    try:
        doc_type = type_list[int(choice) - 1]
    except (ValueError, IndexError):
        doc_type = type_list[0]
    print(f"  → 已选择：{doc_type}\n")

    # Step 2: 选择行业
    industries = ['通用', '互联网', '金融', '高新技术', '对外贸易', '国企', '政府', '医疗', '公安']
    print("适用行业：")
    for i, ind in enumerate(industries, 1):
        print(f"  {i}. {ind}")
    choice = input(f"\n请选择行业 (1-{len(industries)}, 默认1): ").strip()
    try:
        industry = industries[int(choice) - 1]
    except (ValueError, IndexError):
        industry = '通用'
    print(f"  → 已选择：{industry}\n")

    # Step 3: 输入主题
    topic = input("请输入文书主题（如：数据合规管理制度）: ").strip()
    if not topic:
        topic = f"{industry}{doc_type}"

    # Step 4: 详细程度
    print("\n详细程度：")
    print("  1. 简版（核心要点）")
    print("  2. 标准版（完整结构，推荐）")
    print("  3. 详版（含操作指引和附录）")
    choice = input("请选择 (1-3, 默认2): ").strip()
    detail_map = {'1': '简版', '2': '标准版', '3': '详版'}
    detail_level = detail_map.get(choice, '标准版')

    # Step 5: 额外要求
    extra = input("\n是否有特殊要求？（如：需要增加XX章节，直接回车跳过）: ").strip()

    user_input = f"起草一份{industry}行业{doc_type}，主题：{topic}，{detail_level}"
    if extra:
        user_input += f"，特殊要求：{extra}"

    return user_input


def free_mode():
    """自由起草模式"""
    print(">>> 自由起草模式\n")
    print("请直接描述您的文书起草需求。")
    print("示例：起草一份互联网企业的数据合规管理制度，标准版，需要包含跨境数据传输章节")
    user_input = input("\n> ").strip()
    if not user_input:
        print("输入不能为空。")
        return None
    return user_input


def demo_quality_check(draft_text: str, doc_type: str):
    """演示质量校验"""
    print("\n" + "=" * 60)
    print("  运行质量校验...")
    print("=" * 60)
    checker = QualityChecker(doc_type)
    results = checker.check_all(draft_text)
    print(checker.format_report(results))


def save_output(draft_text: str, parsed: dict):
    """保存输出到文件"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    doc_type = parsed.get('doc_type', 'output')
    filename = f"draft_{doc_type}_{timestamp}.md"
    filepath = os.path.join(BASE_DIR, 'tests', 'outputs', filename)
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(draft_text)
    return filepath


def main():
    print_banner()
    engine = DraftingEngine()

    # 选择模式
    print("请选择起草模式：")
    print("  1. 引导式（逐步选择文书类型、行业、主题）")
    print("  2. 自由式（直接输入需求描述）")
    mode = input("\n请选择 (1/2): ").strip()

    if mode == '2':
        user_input = free_mode()
        if not user_input:
            return
    else:
        user_input = guided_mode(engine)

    # 生成
    print("\n" + "=" * 60)
    print("  正在解析需求并匹配知识库...")
    print("=" * 60)

    gen = engine.prepare_generation(user_input)
    parsed = gen['parsed']

    print(f"""
需求解析结果：
  文书类型：{parsed['doc_type']}
  行业领域：{parsed['industry']}
  详细程度：{parsed['detail_level']}
  匹配骨架：{len(gen['skeleton'])}个章节
  匹配条款：{gen['clause_count']}条 ({', '.join(gen['clause_types'][:5])})

正在生成文书框架...
""")

    draft = engine.generate_demo_draft(user_input)

    print(draft)

    # 保存
    filepath = save_output(draft, parsed)
    print(f"\n[已保存] {filepath}")

    # 质量校验
    run_check = input("\n是否运行质量校验？(Y/n): ").strip().lower()
    if run_check != 'n':
        demo_quality_check(draft, parsed['doc_type'])

    print("\n" + "=" * 60)
    print("  Demo运行完毕。")
    print(f"  如需完整LLM生成，请将 System Prompt + User Prompt 发送给Claude。")
    print("=" * 60)


if __name__ == '__main__':
    main()
