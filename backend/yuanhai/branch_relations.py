"""
渊海子平 - 地支关系分析模块
分析四柱地支之间的刑、冲、合、害、破关系

地支关系类型：
- 六合：子丑合土、寅亥合木、卯戌合火、辰酉合金、巳申合水、午未合太阳太阴
- 三合：申子辰合水、寅午戌合火、巳酉丑合金、亥卯未合木
- 三会：寅卯辰会木、巳午未会火、申酉戌会金、亥子丑会水
- 相冲：子午冲、丑未冲、寅申冲、卯酉冲、辰戌冲、巳亥冲
- 相刑：寅巳申无恩之刑、丑戌未恃势之刑、子卯无礼之刑、辰午酉亥自刑
- 相害：子未害、丑午害、寅巳害、卯辰害、申亥害、酉戌害
- 相破：子酉破、丑辰破、寅亥破、卯午破、巳申破、未戌破
"""
from typing import List, Tuple, Dict
from yuanhai.models import FourPillars


# ===================================================================
# 地支关系常量
# ===================================================================

# 六合
SIX_COMBINATIONS = {
    ("子", "丑"): "合化土",
    ("丑", "子"): "合化土",
    ("寅", "亥"): "合化木",
    ("亥", "寅"): "合化木",
    ("卯", "戌"): "合化火",
    ("戌", "卯"): "合化火",
    ("辰", "酉"): "合化金",
    ("酉", "辰"): "合化金",
    ("巳", "申"): "合化水",
    ("申", "巳"): "合化水",
    ("午", "未"): "合化太阳太阴",
    ("未", "午"): "合化太阳太阴",
}

# 三合局
THREE_HARMONIES = [
    ({"申", "子", "辰"}, "申子辰合水局"),
    ({"寅", "午", "戌"}, "寅午戌合火局"),
    ({"巳", "酉", "丑"}, "巳酉丑合金局"),
    ({"亥", "卯", "未"}, "亥卯未合木局"),
]

# 三会局
THREE_GATHERINGS = [
    ({"寅", "卯", "辰"}, "寅卯辰会东方木"),
    ({"巳", "午", "未"}, "巳午未会南方火"),
    ({"申", "酉", "戌"}, "申酉戌会西方金"),
    ({"亥", "子", "丑"}, "亥子丑会北方水"),
]

# 相冲
SIX_CLASHES = {
    ("子", "午"): "子午冲",
    ("午", "子"): "子午冲",
    ("丑", "未"): "丑未冲",
    ("未", "丑"): "丑未冲",
    ("寅", "申"): "寅申冲",
    ("申", "寅"): "寅申冲",
    ("卯", "酉"): "卯酉冲",
    ("酉", "卯"): "卯酉冲",
    ("辰", "戌"): "辰戌冲",
    ("戌", "辰"): "辰戌冲",
    ("巳", "亥"): "巳亥冲",
    ("亥", "巳"): "巳亥冲",
}

# 相刑
PUNISHMENTS = {
    ("寅", "巳"): "寅巳申无恩之刑",
    ("巳", "申"): "寅巳申无恩之刑",
    ("申", "寅"): "寅巳申无恩之刑",
    ("寅", "申"): "寅巳申无恩之刑",
    ("巳", "寅"): "寅巳申无恩之刑",
    ("申", "巳"): "寅巳申无恩之刑",
    ("丑", "戌"): "丑戌未恃势之刑",
    ("戌", "未"): "丑戌未恃势之刑",
    ("未", "丑"): "丑戌未恃势之刑",
    ("丑", "未"): "丑戌未恃势之刑",
    ("戌", "丑"): "丑戌未恃势之刑",
    ("未", "戌"): "丑戌未恃势之刑",
    ("子", "卯"): "子卯无礼之刑",
    ("卯", "子"): "子卯无礼之刑",
}

# 自刑
SELF_PUNISHMENTS = {
    ("辰", "辰"): "辰自刑",
    ("午", "午"): "午自刑",
    ("酉", "酉"): "酉自刑",
    ("亥", "亥"): "亥自刑",
}

# 相害
SIX_HARMS = {
    ("子", "未"): "子未害",
    ("未", "子"): "子未害",
    ("丑", "午"): "丑午害",
    ("午", "丑"): "丑午害",
    ("寅", "巳"): "寅巳害",
    ("巳", "寅"): "寅巳害",
    ("卯", "辰"): "卯辰害",
    ("辰", "卯"): "卯辰害",
    ("申", "亥"): "申亥害",
    ("亥", "申"): "申亥害",
    ("酉", "戌"): "酉戌害",
    ("戌", "酉"): "酉戌害",
}

# 相破
SIX_BREAKS = {
    ("子", "酉"): "子酉破",
    ("酉", "子"): "子酉破",
    ("丑", "辰"): "丑辰破",
    ("辰", "丑"): "丑辰破",
    ("寅", "亥"): "寅亥破",
    ("亥", "寅"): "寅亥破",
    ("卯", "午"): "卯午破",
    ("午", "卯"): "卯午破",
    ("巳", "申"): "巳申破",
    ("申", "巳"): "巳申破",
    ("未", "戌"): "未戌破",
    ("戌", "未"): "未戌破",
}


class BranchRelationAnalyzer:
    """地支关系分析器"""

    @staticmethod
    def analyze(four_pillars: FourPillars) -> List[Dict]:
        """
        分析四柱地支间的关系

        Returns:
            关系列表，每项包含:
            - type: 关系类型（合/冲/刑/害/破）
            - name: 关系名称
            - branches: 涉及的地支
            - positions: 涉及的柱位
            - description: 描述
        """
        # 收集所有地支及其位置
        branch_positions = []
        for name, pillar in [
            ("年柱", four_pillars.year),
            ("月柱", four_pillars.month),
            ("日柱", four_pillars.day),
            ("时柱", four_pillars.hour),
        ]:
            if pillar and pillar.branch:
                branch_positions.append((pillar.branch, name))

        relations = []

        # 1. 检查三会局
        relations.extend(BranchRelationAnalyzer._check_three_gatherings(branch_positions))

        # 2. 检查三合局
        relations.extend(BranchRelationAnalyzer._check_three_harmonies(branch_positions))

        # 3. 检查六合
        relations.extend(BranchRelationAnalyzer._check_six_combinations(branch_positions))

        # 4. 检查相冲
        relations.extend(BranchRelationAnalyzer._check_clashes(branch_positions))

        # 5. 检查相刑（含自刑）
        relations.extend(BranchRelationAnalyzer._check_punishments(branch_positions))

        # 6. 检查相害
        relations.extend(BranchRelationAnalyzer._check_harms(branch_positions))

        # 7. 检查相破
        relations.extend(BranchRelationAnalyzer._check_breaks(branch_positions))

        return relations

    @staticmethod
    def _check_three_gatherings(branch_positions: list) -> List[Dict]:
        """检查三会局"""
        results = []
        branches_set = {b for b, _ in branch_positions}
        for branch_set, name in THREE_GATHERINGS:
            if branch_set.issubset(branches_set):
                involved = [(b, p) for b, p in branch_positions if b in branch_set]
                results.append({
                    "type": "三会",
                    "name": name,
                    "branches": [b for b, _ in involved],
                    "positions": [p for _, p in involved],
                    "description": f"{'、'.join(p for _, p in involved)}地支{name}，"
                                  f"五行力量大增，气势旺盛。",
                })
        return results

    @staticmethod
    def _check_three_harmonies(branch_positions: list) -> List[Dict]:
        """检查三合局"""
        results = []
        branches_set = {b for b, _ in branch_positions}
        for branch_set, name in THREE_HARMONIES:
            if branch_set.issubset(branches_set):
                involved = [(b, p) for b, p in branch_positions if b in branch_set]
                results.append({
                    "type": "三合",
                    "name": name,
                    "branches": [b for b, _ in involved],
                    "positions": [p for _, p in involved],
                    "description": f"{'、'.join(p for _, p in involved)}地支{name}，"
                                  f"五行凝聚，有贵人助力。",
                })
        return results

    @staticmethod
    def _check_six_combinations(branch_positions: list) -> List[Dict]:
        """检查六合"""
        results = []
        seen = set()
        for i, (b1, p1) in enumerate(branch_positions):
            for j, (b2, p2) in enumerate(branch_positions):
                if i >= j:
                    continue
                key = tuple(sorted([b1, b2]))
                if key in seen:
                    continue
                if (b1, b2) in SIX_COMBINATIONS:
                    seen.add(key)
                    result = SIX_COMBINATIONS[(b1, b2)]
                    results.append({
                        "type": "六合",
                        "name": f"{b1}{b2}合",
                        "branches": [b1, b2],
                        "positions": [p1, p2],
                        "description": f"{p1}({b1})与{p2}({b2}){result}，"
                                      f"有合化之意，关系和谐。",
                    })
        return results

    @staticmethod
    def _check_clashes(branch_positions: list) -> List[Dict]:
        """检查相冲"""
        results = []
        seen = set()
        for i, (b1, p1) in enumerate(branch_positions):
            for j, (b2, p2) in enumerate(branch_positions):
                if i >= j:
                    continue
                key = tuple(sorted([b1, b2]))
                if key in seen:
                    continue
                if (b1, b2) in SIX_CLASHES:
                    seen.add(key)
                    name = SIX_CLASHES[(b1, b2)]
                    results.append({
                        "type": "相冲",
                        "name": name,
                        "branches": [b1, b2],
                        "positions": [p1, p2],
                        "description": f"{p1}({b1})与{p2}({b2}){name}，"
                                      f"地支相冲，动荡不安，变动较多。",
                    })
        return results

    @staticmethod
    def _check_punishments(branch_positions: list) -> List[Dict]:
        """检查相刑（含自刑）"""
        results = []
        seen = set()

        # 检查互刑
        for i, (b1, p1) in enumerate(branch_positions):
            for j, (b2, p2) in enumerate(branch_positions):
                if i >= j:
                    continue
                key = tuple(sorted([b1, b2]))
                if key in seen:
                    continue
                if (b1, b2) in PUNISHMENTS:
                    seen.add(key)
                    name = PUNISHMENTS[(b1, b2)]
                    results.append({
                        "type": "相刑",
                        "name": name,
                        "branches": [b1, b2],
                        "positions": [p1, p2],
                        "description": f"{p1}({b1})与{p2}({b2}){name}，"
                                      f"地支相刑，主是非口舌、官非纠纷。",
                    })

        # 检查自刑
        for i, (b1, p1) in enumerate(branch_positions):
            for j, (b2, p2) in enumerate(branch_positions):
                if i >= j:
                    continue
                if b1 == b2 and (b1, b2) in SELF_PUNISHMENTS:
                    key = (b1, b2, p1, p2)
                    if key in seen:
                        continue
                    seen.add(key)
                    name = SELF_PUNISHMENTS[(b1, b2)]
                    results.append({
                        "type": "自刑",
                        "name": name,
                        "branches": [b1, b2],
                        "positions": [p1, p2],
                        "description": f"{p1}与{p2}同现{b1}，{name}，"
                                      f"主自我纠结、内耗。",
                    })

        return results

    @staticmethod
    def _check_harms(branch_positions: list) -> List[Dict]:
        """检查相害"""
        results = []
        seen = set()
        for i, (b1, p1) in enumerate(branch_positions):
            for j, (b2, p2) in enumerate(branch_positions):
                if i >= j:
                    continue
                key = tuple(sorted([b1, b2]))
                if key in seen:
                    continue
                if (b1, b2) in SIX_HARMS:
                    seen.add(key)
                    name = SIX_HARMS[(b1, b2)]
                    results.append({
                        "type": "相害",
                        "name": name,
                        "branches": [b1, b2],
                        "positions": [p1, p2],
                        "description": f"{p1}({b1})与{p2}({b2}){name}，"
                                      f"地支相害，主暗中不和、人际关系受损。",
                    })
        return results

    @staticmethod
    def _check_breaks(branch_positions: list) -> List[Dict]:
        """检查相破"""
        results = []
        seen = set()
        for i, (b1, p1) in enumerate(branch_positions):
            for j, (b2, p2) in enumerate(branch_positions):
                if i >= j:
                    continue
                key = tuple(sorted([b1, b2]))
                if key in seen:
                    continue
                if (b1, b2) in SIX_BREAKS:
                    seen.add(key)
                    name = SIX_BREAKS[(b1, b2)]
                    results.append({
                        "type": "相破",
                        "name": name,
                        "branches": [b1, b2],
                        "positions": [p1, p2],
                        "description": f"{p1}({b1})与{p2}({b2}){name}，"
                                      f"地支相破，主破坏、分离之象。",
                    })
        return results
