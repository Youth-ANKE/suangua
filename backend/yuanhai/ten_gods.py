"""
渊海子平 - 十神模块
计算天干十神和地支藏干十神
"""
from typing import List
from yuanhai.constants import (
    get_ten_god, STEM_ELEMENTS, BRANCH_HIDDEN_STEMS,
    TEN_GODS_RELATIONS_MALE, TEN_GODS_RELATIONS_FEMALE,
)
from yuanhai.models import FourPillars, TenGodInfo


class TenGodCalculator:
    """十神计算器"""

    @staticmethod
    def calculate(four_pillars: FourPillars, gender: str = "male") -> List[TenGodInfo]:
        """
        计算所有十神
        
        Returns:
            十神信息列表，包含天干十神和地支藏干十神
        """
        day_master = four_pillars.day_master
        results = []

        # 天干十神（年干、月干、时干）
        positions = [
            ("年干", four_pillars.year.stem),
            ("月干", four_pillars.month.stem),
            ("时干", four_pillars.hour.stem),
        ]
        
        for pos, stem in positions:
            if stem == day_master:
                continue  # 日干不计算
            god = get_ten_god(day_master, stem)
            results.append(TenGodInfo(
                name=god,
                position=pos,
                stem_or_branch=stem,
                is_stem=True
            ))

        # 地支藏干十神
        branch_positions = [
            ("年支", four_pillars.year.branch),
            ("月支", four_pillars.month.branch),
            ("日支", four_pillars.day.branch),
            ("时支", four_pillars.hour.branch),
        ]
        
        for pos, branch in branch_positions:
            hidden = BRANCH_HIDDEN_STEMS.get(branch, [])
            for stem, qi_type in hidden:
                god = get_ten_god(day_master, stem)
                results.append(TenGodInfo(
                    name=god,
                    position=f"{pos}{qi_type}",
                    stem_or_branch=f"{branch}({stem})",
                    is_stem=False
                ))

        return results

    @staticmethod
    def get_six_relations(ten_gods: List[TenGodInfo], gender: str = "male") -> dict:
        """
        根据十神推断六亲
        """
        relations_map = (TEN_GODS_RELATIONS_MALE if gender == "male" 
                        else TEN_GODS_RELATIONS_FEMALE)
        
        six_relations = {}
        for tg in ten_gods:
            relation = relations_map.get(tg.name)
            if relation:
                if relation not in six_relations:
                    six_relations[relation] = []
                six_relations[relation].append({
                    "position": tg.position,
                    "stem_or_branch": tg.stem_or_branch,
                })
        
        return six_relations

    @staticmethod
    def get_ten_god_for_branch(day_master: str, branch: str) -> List[tuple]:
        """获取地支藏干的十神"""
        hidden = BRANCH_HIDDEN_STEMS.get(branch, [])
        results = []
        for stem, qi_type in hidden:
            god = get_ten_god(day_master, stem)
            results.append((god, stem, qi_type))
        return results
