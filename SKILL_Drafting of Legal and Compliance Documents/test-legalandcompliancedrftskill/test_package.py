"""测试加密Skill包的可用性"""
import sys, os
os.environ['COMPLIANCE_SKILL_KEY'] = 'dev-key-compliance-drafting-2026'

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE, 'tools'))
sys.path.insert(0, os.path.join(BASE, 'prompts'))

from drafting_engine import DraftingEngine
from quality_checker import QualityChecker

print("=" * 50)
print("test-legalandcompliancedrftskill 可用性测试")
print("=" * 50)

# 1. 加密知识库加载
engine = DraftingEngine()
skel_count = len(engine.skel_library.get('skeletons', []))
clause_count = len(engine.clause_library.get('clauses', []))
glossary_count = len(engine.glossary.get('glossary', []))
print(f"\n[1] 加密知识库加载: 骨架{skel_count} | 条款{clause_count} | 术语{glossary_count}")
assert skel_count == 19, f"骨架数不对: {skel_count}"
assert clause_count >= 500, f"条款数不对: {clause_count}"
assert glossary_count >= 440, f"术语数不对: {glossary_count}"
print("    PASS")

# 2. 需求解析与上下文生成
gen = engine.prepare_generation('起草一份数据合规管理制度，标准版')
print(f"\n[2] 上下文生成: 类型={gen['parsed']['doc_type']} | 行业={gen['parsed']['industry']} | 骨架={len(gen['skeleton'])}章节 | 条款={gen['clause_count']}条")
assert gen['parsed']['doc_type'] in ['合规指引', '制度规范'], f"类型识别错误: {gen['parsed']['doc_type']}"
assert len(gen['skeleton']) > 0, "骨架为空"
assert gen['clause_count'] > 0, "条款为空"
print("    PASS")

# 3. demo草稿生成
draft = engine.generate_demo_draft('起草一份数据合规管理制度')
print(f"\n[3] Demo草稿生成: {len(draft)}字")
assert '免责声明' in draft, "缺少免责声明"
assert '章节骨架' in draft, "缺少骨架"
print("    PASS")

# 4. 质量校验
checker = QualityChecker('制度规范')
results = checker.check_all(draft)
print(f"\n[4] 质量校验: {results['summary']['total']}项检查 OK={results['summary']['ok']} ISSUE={results['summary']['issue']}")
assert results['summary']['total'] >= 6, "检查项不足"
print("    PASS")

print("\n" + "=" * 50)
print("全部测试通过 — Skill包可用")
print("=" * 50)
