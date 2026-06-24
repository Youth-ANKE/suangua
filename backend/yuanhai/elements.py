"""
渊海子平 - 五行分析模块（量化版）
五行生克、旺衰、平衡分析

改进：
1. 地支藏干加权（本气1.0、中气0.3、余气0.1）
2. 月令权重加倍
3. 各柱位置权重差异化
4. 五行力量量化打分 + 占比
5. 日主旺衰从定性升级为定量
"""
from typing import List
from yuanhai.constants import (
    FIVE_ELEMENTS, ELEMENT_GENERATING, ELEMENT_OVERCOMING,
    ELEMENT_GENERATED_BY, ELEMENT_OVERCOME_BY,
    STEM_ELEMENTS, BRANCH_ELEMENTS, BRANCH_HIDDEN_STEMS,
    STEM_12_STAGES, TWELVE_STAGES,
    HIDDEN_STEM_WEIGHTS, MONTH_HIDDEN_STEM_WEIGHTS,
    STEM_WEIGHT, PILLAR_WEIGHTS,
)
from yuanhai.models import FourPillars, ElementAnalysis


class ElementAnalyzer:
    """五行分析器（量化版）"""

    @staticmethod
    def count_elements(four_pillars: FourPillars) -> dict:
        """统计五行数量（包括天干和地支藏干，简单计数）"""
        counts = {e: 0 for e in FIVE_ELEMENTS}

        for stem in four_pillars.all_stems:
            element = STEM_ELEMENTS[stem]
            counts[element] += 1

        for branch in four_pillars.all_branches:
            hidden = BRANCH_HIDDEN_STEMS.get(branch, [])
            for stem, _ in hidden:
                element = STEM_ELEMENTS[stem]
                counts[element] += 1

        return counts

    @staticmethod
    def get_day_master_element(four_pillars: FourPillars) -> str:
        """获取日主五行"""
        return STEM_ELEMENTS[four_pillars.day_master]

    # ============================================================
    # 量化打分系统
    # ============================================================

    @staticmethod
    def calculate_element_scores(four_pillars: FourPillars) -> dict:
        """
        计算五行力量量化分值

        评分规则：
        - 天干：透干权重 1.0 × 柱位权重
        - 地支藏干：本气1.0/中气0.3/余气0.1 × 柱位权重
        - 月令藏干权重加倍（本气1.8/中气0.6/余气0.2）

        返回各五行的分值和占比
        """
        scores = {e: 0.0 for e in FIVE_ELEMENTS}
        day_master = four_pillars.day_master

        pillars = four_pillars.all_pillars
        for pillar in pillars:
            position = pillar.position
            pillar_weight = PILLAR_WEIGHTS.get(position, 1.0)
            is_month = (position == "月柱")

            # 天干分值
            stem = pillar.stem
            stem_elem = STEM_ELEMENTS[stem]
            scores[stem_elem] += STEM_WEIGHT * pillar_weight

            # 地支藏干分值
            branch = pillar.branch
            hidden = BRANCH_HIDDEN_STEMS.get(branch, [])
            weight_table = MONTH_HIDDEN_STEM_WEIGHTS if is_month else HIDDEN_STEM_WEIGHTS
            for hidden_stem, stem_type in hidden:
                hidden_elem = STEM_ELEMENTS[hidden_stem]
                w = weight_table.get(stem_type, 0.1)
                scores[hidden_elem] += w * pillar_weight

        return scores

    @staticmethod
    def calculate_element_percentages(scores: dict) -> dict:
        """将分值转为占比（百分比）"""
        total = sum(scores.values())
        if total == 0:
            return {e: 0.0 for e in scores}
        return {e: round(v / total * 100, 1) for e, v in scores.items()}

    @staticmethod
    def get_day_master_strength(four_pillars: FourPillars) -> str:
        """
        判断日主旺衰（量化版）

        综合考虑：得令（月令加权）、得地（地支藏干加权）、得势（天干比劫）
        基于量化分值判断，比简单计数更精确
        """
        scores = ElementAnalyzer.calculate_element_scores(four_pillars)
        percentages = ElementAnalyzer.calculate_element_percentages(scores)

        day_master = four_pillars.day_master
        day_element = STEM_ELEMENTS[day_master]

        # 日主同类五行（比劫）分值
        day_master_score = scores[day_element]
        day_master_pct = percentages[day_element]

        # 印星五行（生我者）分值
        resource_element = ELEMENT_GENERATED_BY[day_element]
        resource_score = scores[resource_element]
        resource_pct = percentages[resource_element]

        # 日主力量 = 比劫 + 印星
        support_score = day_master_score + resource_score
        support_pct = day_master_pct + resource_pct

        # 克泄耗力量 = 官杀 + 食伤 + 财星
        officer_element = ELEMENT_OVERCOME_BY[day_element]
        child_element = ELEMENT_GENERATING[day_element]
        wealth_element = ELEMENT_OVERCOMING[day_element]
        against_score = scores[officer_element] + scores[child_element] + scores[wealth_element]
        against_pct = percentages[officer_element] + percentages[child_element] + percentages[wealth_element]

        # 判断旺衰
        # 支持力量占比 > 50% 为旺，< 35% 为弱
        if support_pct >= 55:
            return "偏旺"
        elif support_pct >= 45:
            return "旺"
        elif support_pct >= 35:
            return "平衡"
        elif support_pct >= 25:
            return "弱"
        else:
            return "偏弱"

    @staticmethod
    def get_favorable_elements(four_pillars: FourPillars) -> List[str]:
        """
        确定喜用神（扶抑法）

        日主旺: 喜克泄耗（官杀、食伤、财星）
        日主弱: 喜生扶（印星、比劫）
        日主平衡: 喜调候
        """
        strength = ElementAnalyzer.get_day_master_strength(four_pillars)
        day_element = ElementAnalyzer.get_day_master_element(four_pillars)

        if strength in ("偏旺", "旺"):
            favorable = []
            favorable.append(ELEMENT_OVERCOME_BY[day_element])
            favorable.append(ELEMENT_GENERATING[day_element])
            favorable.append(ELEMENT_OVERCOMING[day_element])
            return list(dict.fromkeys(favorable))
        elif strength in ("偏弱", "弱"):
            favorable = []
            favorable.append(ELEMENT_GENERATED_BY[day_element])
            favorable.append(day_element)
            return list(dict.fromkeys(favorable))
        else:
            return [day_element, ELEMENT_GENERATED_BY[day_element]]

    @staticmethod
    def get_unfavorable_elements(four_pillars: FourPillars) -> List[str]:
        """确定忌神"""
        strength = ElementAnalyzer.get_day_master_strength(four_pillars)
        day_element = ElementAnalyzer.get_day_master_element(four_pillars)

        if strength in ("偏旺", "旺"):
            unfavorable = [day_element, ELEMENT_GENERATED_BY[day_element]]
            return list(dict.fromkeys(unfavorable))
        elif strength in ("偏弱", "弱"):
            unfavorable = [
                ELEMENT_OVERCOME_BY[day_element],
                ELEMENT_GENERATING[day_element],
                ELEMENT_OVERCOMING[day_element],
            ]
            return list(dict.fromkeys(unfavorable))
        else:
            return []

    @staticmethod
    def get_missing_elements(four_pillars: FourPillars) -> List[str]:
        """获取缺失的五行"""
        counts = ElementAnalyzer.count_elements(four_pillars)
        return [e for e, c in counts.items() if c == 0]

    @staticmethod
    def get_twelve_stage(stem: str, branch: str) -> str:
        """获取天干在某地支的十二长生状态"""
        stages = STEM_12_STAGES.get(stem, {})
        for stage_name, stage_branch in stages.items():
            if stage_branch == branch:
                return stage_name
        return ""

    @staticmethod
    def analyze(four_pillars: FourPillars) -> ElementAnalysis:
        """完整五行分析（含量化分值）"""
        counts = ElementAnalyzer.count_elements(four_pillars)
        day_element = ElementAnalyzer.get_day_master_element(four_pillars)
        strength = ElementAnalyzer.get_day_master_strength(four_pillars)
        favorable = ElementAnalyzer.get_favorable_elements(four_pillars)
        unfavorable = ElementAnalyzer.get_unfavorable_elements(four_pillars)
        missing = ElementAnalyzer.get_missing_elements(four_pillars)

        # 量化分值
        detailed = ElementAnalyzer.get_detailed_scores(four_pillars)

        return ElementAnalysis(
            counts=counts,
            day_master_element=day_element,
            day_master_strength=strength,
            favorable_elements=favorable,
            unfavorable_elements=unfavorable,
            missing_elements=missing,
            scores=detailed["scores"],
            percentages=detailed["percentages"],
            support_pct=detailed["support_pct"],
            against_pct=detailed["against_pct"],
        )

    @staticmethod
    def get_detailed_scores(four_pillars: FourPillars) -> dict:
        """
        获取详细的五行量化数据

        返回：
        - scores: 各五行分值
        - percentages: 各五行占比
        - day_master_score: 日主分值
        - support_score: 支持力量（比劫+印星）
        - against_score: 反对力量（官杀+食伤+财星）
        - support_pct: 支持力量占比
        - against_pct: 反对力量占比
        """
        scores = ElementAnalyzer.calculate_element_scores(four_pillars)
        percentages = ElementAnalyzer.calculate_element_percentages(scores)

        day_element = STEM_ELEMENTS[four_pillars.day_master]
        resource_element = ELEMENT_GENERATED_BY[day_element]
        officer_element = ELEMENT_OVERCOME_BY[day_element]
        child_element = ELEMENT_GENERATING[day_element]
        wealth_element = ELEMENT_OVERCOMING[day_element]

        support_score = scores[day_element] + scores[resource_element]
        against_score = scores[officer_element] + scores[child_element] + scores[wealth_element]
        support_pct = percentages[day_element] + percentages[resource_element]
        against_pct = percentages[officer_element] + percentages[child_element] + percentages[wealth_element]

        return {
            "scores": {k: round(v, 2) for k, v in scores.items()},
            "percentages": percentages,
            "day_master_score": round(scores[day_element], 2),
            "support_score": round(support_score, 2),
            "against_score": round(against_score, 2),
            "support_pct": round(support_pct, 1),
            "against_pct": round(against_pct, 1),
        }
