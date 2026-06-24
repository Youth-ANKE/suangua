"""
渊海子平 - 空亡分析模块
计算四柱旬空（年/月/日/时柱各自的空亡地支）

六甲空亡规则：
六十甲子分六旬，每旬十柱，旬首为甲。
每旬有两个地支不在该旬中，即为空亡。

甲子旬(甲子~癸酉): 空亡 戌亥
甲戌旬(甲戌~癸未): 空亡 申酉
甲申旬(甲申~癸巳): 空亡 午未
甲午旬(甲午~癸卯): 空亡 辰巳
甲辰旬(甲辰~癸丑): 空亡 寅卯
甲寅旬(甲寅~癸亥): 空亡 子丑
"""
from typing import List, Tuple
from yuanhai.constants import HEAVENLY_STEMS, EARTHLY_BRANCHES, SEXAGENARY_CYCLE
from yuanhai.models import FourPillars


class KongWangAnalyzer:
    """空亡分析器"""

    # 六甲旬空亡表
    XUN_KONGWANG = {
        "甲子": ("戌", "亥"),
        "甲戌": ("申", "酉"),
        "甲申": ("午", "未"),
        "甲午": ("辰", "巳"),
        "甲辰": ("寅", "卯"),
        "甲寅": ("子", "丑"),
    }

    @staticmethod
    def _get_xun_kongwang(stem: str, branch: str) -> Tuple[str, str]:
        """
        根据干支查所在旬的空亡地支

        返回 (空亡1, 空亡2)
        """
        # 找到干支在六十甲子中的位置
        sexagenary_idx = None
        for i, (s, b) in enumerate(SEXAGENARY_CYCLE):
            if s == stem and b == branch:
                sexagenary_idx = i
                break

        if sexagenary_idx is None:
            return ("", "")

        # 旬首索引（0, 10, 20, 30, 40, 50）
        xun_start = (sexagenary_idx // 10) * 10
        xun_head = SEXAGENARY_CYCLE[xun_start]
        xun_name = f"{xun_head[0]}{xun_head[1]}"

        return KongWangAnalyzer.XUN_KONGWANG.get(xun_name, ("", ""))

    @staticmethod
    def analyze(four_pillars: FourPillars) -> List[dict]:
        """
        计算四柱旬空

        对年/月/日/时四柱分别计算所在旬的空亡地支，
        并检查四柱地支中哪些落入空亡。

        Returns:
            list of dict:
                - pillar: 柱位（年柱/月柱/日柱/时柱）
                - ganzhi: 该柱干支
                - xun: 所在旬名
                - kong_wang: 空亡地支列表
                - is_kong: 该柱地支是否落入空亡
        """
        results = []
        pillars = four_pillars.all_pillars

        for pillar in pillars:
            stem = pillar.stem
            branch = pillar.branch
            kw1, kw2 = KongWangAnalyzer._get_xun_kongwang(stem, branch)

            # 旬名
            sexagenary_idx = None
            for i, (s, b) in enumerate(SEXAGENARY_CYCLE):
                if s == stem and b == branch:
                    sexagenary_idx = i
                    break
            if sexagenary_idx is not None:
                xun_start = (sexagenary_idx // 10) * 10
                xun_head = SEXAGENARY_CYCLE[xun_start]
                xun_name = f"{xun_head[0]}{xun_head[1]}旬"
            else:
                xun_name = ""

            # 该柱地支是否落入其他柱的空亡
            # 主要看日柱空亡对其他柱的影响
            is_kong = branch in (kw1, kw2)

            results.append({
                "pillar": pillar.position,
                "ganzhi": f"{stem}{branch}",
                "xun": xun_name,
                "kong_wang": [kw1, kw2],
                "is_kong": is_kong,
            })

        return results

    @staticmethod
    def get_day_pillar_kongwang(four_pillars: FourPillars) -> Tuple[str, str]:
        """获取日柱空亡（最常用）"""
        return KongWangAnalyzer._get_xun_kongwang(
            four_pillars.day.stem, four_pillars.day.branch
        )

    @staticmethod
    def check_branch_in_kong(four_pillars: FourPillars) -> List[dict]:
        """
        检查四柱地支是否落入日柱空亡

        日柱空亡是最重要的空亡，年/月/时柱地支落入日柱空亡有不同含义：
        - 年支空亡：祖业空虚
        - 月支空亡：父母缘薄
        - 时支空亡：子女缘薄
        """
        day_kw = KongWangAnalyzer.get_day_pillar_kongwang(four_pillars)
        if not day_kw[0]:
            return []

        results = []
        pillar_meanings = {
            "年柱": "祖业空虚，早年辛苦",
            "月柱": "父母缘薄，兄弟无助",
            "日柱": "自身空亡，做事难成",
            "时柱": "子女缘薄，晚景孤寂",
        }

        for pillar in four_pillars.all_pillars:
            if pillar.branch in day_kw:
                results.append({
                    "pillar": pillar.position,
                    "branch": pillar.branch,
                    "kong_wang": list(day_kw),
                    "meaning": pillar_meanings.get(pillar.position, ""),
                })

        return results
