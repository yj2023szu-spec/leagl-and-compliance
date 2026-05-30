"""文书质量校验工具 — 6项自动检查"""
import re, json, os, sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE_DIR, 'tools'))    # 解密模块
sys.path.insert(0, os.path.join(BASE_DIR, 'prompts'))  # Prompt模板
sys.path.insert(0, BASE_DIR)                            # 根目录


from decrypt_knowledge import load_json as _load_encrypted

class QualityChecker:
    """合规文书质量校验器"""

    def __init__(self, doc_type: str = '合规指引'):
        self.doc_type = doc_type
        self.glossary = self._load_glossary()
        self.results = []

    def _load_glossary(self) -> dict:
        g = _load_encrypted('compliance_glossary')
        return g if g else {'glossary': []}

    # ============================================================
    # 检查1：结构完整性
    # ============================================================

    def check_structure(self, text: str, required_sections: list = None) -> list:
        """检查必要章节是否缺失"""
        issues = []
        if not required_sections:
            from prompts.drafting_prompts import DOC_TYPES
            required_sections = DOC_TYPES.get(self.doc_type, {}).get('required_sections', [])

        for section in required_sections:
            # 检查章节标题是否出现（模糊匹配）
            found = False
            for kw in [section, section[:2], section[-2:]]:
                if kw in text:
                    found = True
                    break
            if not found:
                issues.append({
                    'check': '结构完整性',
                    'status': 'ISSUE',
                    'detail': f'缺少必要章节：{section}',
                    'suggestion': f'建议增加"{section}"章节',
                })

        if not issues:
            issues.append({'check': '结构完整性', 'status': 'OK', 'detail': '必要章节齐全'})
        return issues

    # ============================================================
    # 检查2：术语一致性
    # ============================================================

    def check_terminology(self, text: str) -> list:
        """检查术语使用是否一致"""
        issues = []

        # 从术语词典加载标准术语
        term_variants = {}
        for g in self.glossary.get('glossary', []):
            term = g.get('term', '')
            if len(term) >= 3:
                term_variants[term] = []

        # 检测常见不一致模式
        inconsistency_patterns = [
            (r'合规管理(?!体系)', '合规管理体系', '建议统一为"合规管理体系"'),
            (r'合规管控', '合规管理', '"合规管控"建议改为"合规管理"'),
            (r'廉洁审查(?!报告)', '制度廉洁性审查', '建议统一为"制度廉洁性审查"'),
            (r'风险控制(?!措施)', '风险防控', '"风险控制"建议改为"风险防控"'),
            (r'合规内控', '合规管理', '"合规内控"非标准表述，建议改为"合规管理"'),
            (r'腐败风险', '廉洁风险', '根据制度廉洁性审查规范，建议统一为"廉洁风险"'),
        ]

        found_issues = False
        for pattern, suggestion, detail in inconsistency_patterns:
            matches = re.findall(pattern, text)
            if matches:
                found_issues = True
                issues.append({
                    'check': '术语一致性',
                    'status': 'ISSUE',
                    'detail': detail,
                    'suggestion': suggestion,
                    'occurrences': len(matches),
                })

        if not found_issues:
            issues.append({'check': '术语一致性', 'status': 'OK', 'detail': '术语使用一致'})
        return issues

    # ============================================================
    # 检查3：引用有效性
    # ============================================================

    def check_citations(self, text: str) -> list:
        """检查法规引用的有效性"""
        issues = []

        # 常见法规全称映射
        known_laws = {
            '个人信息保护法': '《中华人民共和国个人信息保护法》',
            '数据安全法': '《中华人民共和国数据安全法》',
            '网络安全法': '《中华人民共和国网络安全法》',
            '公司法': '《中华人民共和国公司法》',
            '刑法': '《中华人民共和国刑法》',
            '监察法': '《中华人民共和国监察法》',
            '行政处罚法': '《中华人民共和国行政处罚法》',
            '反不正当竞争法': '《中华人民共和国反不正当竞争法》',
            '反垄断法': '《中华人民共和国反垄断法》',
            '民法典': '《中华人民共和国民法典》',
            '出口管制法': '《中华人民共和国出口管制法》',
            '保守国家秘密法': '《中华人民共和国保守国家秘密法》',
        }

        citations = re.findall(r'《([^》]+)》', text)
        found_issues = False
        for citation in citations:
            clean = citation.replace('中华人民共和国', '')
            if clean in known_laws:
                # 检查是否使用了全称
                full_name = known_laws[clean]
                if full_name not in text and citation not in [full_name, full_name.replace('《', '').replace('》', '')]:
                    found_issues = True
                    issues.append({
                        'check': '引用有效性',
                        'status': 'ISSUE',
                        'detail': f'法规引用建议使用全称：{citation}',
                        'suggestion': f'建议改为"{full_name}"',
                    })

        if not found_issues:
            issues.append({'check': '引用有效性', 'status': 'OK', 'detail': '法规引用格式规范'})

        # 检查是否缺少必要引用
        topic_hints = {
            '数据': ['《中华人民共和国数据安全法》', '《中华人民共和国个人信息保护法》'],
            '个人信息': ['《中华人民共和国个人信息保护法》'],
            '反商业贿赂': ['《中华人民共和国刑法》', '《中华人民共和国反不正当竞争法》'],
            '出口': ['《中华人民共和国出口管制法》'],
            '垄断': ['《中华人民共和国反垄断法》'],
        }
        for kw, expected_laws in topic_hints.items():
            if kw in text:
                for law in expected_laws:
                    if law not in text:
                        found_issues = True
                        issues.append({
                            'check': '引用有效性',
                            'status': 'HINT',
                            'detail': f'涉及"{kw}"但未引用{law}',
                            'suggestion': f'建议补充引用{law}',
                        })

        return issues

    # ============================================================
    # 检查4：逻辑一致性
    # ============================================================

    def check_logic(self, text: str) -> list:
        """检查前后逻辑是否一致"""
        issues = []

        # 检查禁止性条款与罚则的一致性
        prohibitions = re.findall(r'不得\s*(\S{2,30})', text)
        penalties = re.findall(r'(?:处罚|问责|追究|处分)\s*(\S{2,30})', text)

        if prohibitions and not penalties:
            issues.append({
                'check': '逻辑一致性',
                'status': 'HINT',
                'detail': '文书中包含禁止性条款但未设置相应罚则',
                'suggestion': '建议为禁止性条款配置对应的违规处理机制',
            })

        # 检查职责分配与监督机制的对称性
        if '负责' in text and '监督' not in text and '检查' not in text:
            issues.append({
                'check': '逻辑一致性',
                'status': 'HINT',
                'detail': '分配了职责但未设置监督/检查机制',
                'suggestion': '建议增加监督或检查机制，形成管理闭环',
            })

        if not issues:
            issues.append({'check': '逻辑一致性', 'status': 'OK', 'detail': '逻辑结构基本一致'})
        return issues

    # ============================================================
    # 检查5：格式规范性
    # ============================================================

    def check_format(self, text: str) -> list:
        """检查格式是否规范"""
        issues = []

        # 检查是否有编号层级混乱（如"一、"后接"2."）
        mixed_numbering = re.findall(r'[一二三四五]、[^\n]*\n[^\n]*\d+[\.、]', text)
        if mixed_numbering:
            issues.append({
                'check': '格式规范性',
                'status': 'ISSUE',
                'detail': f'检测到编号层级可能混乱（中文数字与阿拉伯数字混用）',
                'suggestion': '建议统一编号层级：章→节→条→款，或 一、→（一）→1.→（1）',
            })

        # 检查是否有未闭合的括号
        for left, right, name in [('（', '）', '中文括号'), ('《', '》', '书名号')]:
            left_count = text.count(left)
            right_count = text.count(right)
            if left_count != right_count:
                issues.append({
                    'check': '格式规范性',
                    'status': 'ISSUE',
                    'detail': f'{name}不匹配：{left}{left_count}个，{right}{right_count}个',
                    'suggestion': f'请检查{name}是否完整闭合',
                })

        if not issues:
            issues.append({'check': '格式规范性', 'status': 'OK', 'detail': '格式基本规范'})
        return issues

    # ============================================================
    # 检查6：时效性警告
    # ============================================================

    def check_timeliness(self, text: str) -> list:
        """检查引用内容是否有过时风险"""
        issues = []

        # 检测引用的年份
        years = re.findall(r'(?:19\d{2}|20\d{2})年', text)
        current_year = 2026
        for y_str in years:
            y = int(y_str.replace('年', ''))
            age = current_year - y
            if age > 5:
                issues.append({
                    'check': '时效性警告',
                    'status': 'WARN',
                    'detail': f'引用了{y}年的信息，距今{age}年，可能已过时',
                    'suggestion': f'请核实{y}年的引用内容是否仍现行有效',
                })

        # 检查是否引用了旧版法规
        old_law_hints = ['（修订前）', '（已废止）', '试行', '暂行']
        for hint in old_law_hints:
            if hint in text:
                issues.append({
                    'check': '时效性警告',
                    'status': 'WARN',
                    'detail': f'可能引用旧版或试行法规："{hint}"',
                    'suggestion': '请核实该法规的现行版本',
                })
                break

        if not issues:
            issues.append({'check': '时效性警告', 'status': 'OK', 'detail': '未检测到明显过时引用'})
        return issues

    # ============================================================
    # 综合检查
    # ============================================================

    def check_all(self, text: str, required_sections: list = None) -> dict:
        """执行全部6项检查"""
        results = {
            'doc_type': self.doc_type,
            'checked_at': __import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'checks': [],
            'summary': {'total': 0, 'ok': 0, 'issue': 0, 'hint': 0, 'warn': 0},
        }

        all_checks = [
            self.check_structure(text, required_sections),
            self.check_terminology(text),
            self.check_citations(text),
            self.check_logic(text),
            self.check_format(text),
            self.check_timeliness(text),
        ]

        for check_group in all_checks:
            results['checks'].extend(check_group)

        for c in results['checks']:
            results['summary']['total'] += 1
            status = c['status'].lower()
            if status == 'ok':
                results['summary']['ok'] += 1
            elif status == 'issue':
                results['summary']['issue'] += 1
            elif status == 'hint':
                results['summary']['hint'] += 1
            elif status == 'warn':
                results['summary']['warn'] += 1

        results['pass'] = results['summary']['issue'] == 0
        return results

    def format_report(self, results: dict) -> str:
        """格式化输出校验报告"""
        lines = [
            "=" * 60,
            f"  合规文书质量校验报告",
            f"  文书类型：{results['doc_type']}",
            f"  校验时间：{results['checked_at']}",
            "=" * 60,
            "",
        ]

        # 总结
        s = results['summary']
        status_str = "[PASS] 通过" if results['pass'] else "[FAIL] 存在问题需修复"
        lines.append(f"校验结果：{status_str}")
        lines.append(f"总计 {s['total']} 项：OK={s['ok']} | ISSUE={s['issue']} | HINT={s['hint']} | WARN={s['warn']}")
        lines.append("")

        for c in results['checks']:
            status_mark = {'OK': '[OK]   ', 'ISSUE': '[ISSUE]', 'HINT': '[HINT] ', 'WARN': '[WARN] '}
            mark = status_mark.get(c['status'], '[?]    ')
            lines.append(f"{mark} [{c['check']}] {c['detail']}")
            if c.get('suggestion'):
                lines.append(f"      建议：{c['suggestion']}")

        return '\n'.join(lines)


# ============================================================
# CLI
# ============================================================

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("用法: python quality_checker.py <文书文本文件路径> [文书类型]")
        print("示例: python quality_checker.py draft_output.txt 审查报告")
        sys.exit(1)

    filepath = sys.argv[1]
    doc_type = sys.argv[2] if len(sys.argv) > 2 else '合规指引'

    with open(filepath, 'r', encoding='utf-8') as f:
        text = f.read()

    checker = QualityChecker(doc_type)
    results = checker.check_all(text)
    print(checker.format_report(results))
