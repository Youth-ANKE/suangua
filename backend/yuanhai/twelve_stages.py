"""
渊海子平 - 十二长生旺衰分析模块

十二长生描述五行在十二地支中的生命周期阶段：
长生→沐浴→冠带→临官→帝旺→衰→病→死→墓→绝→胎→养

阳干顺行，阴干逆行（顺逆法）。
每个天干有对应的长生起点地支，由此顺/逆推十二阶段。

旺衰判断：
- 长生、冠带、临官、帝旺 → 旺相
- 衰、病、死、墓、绝 → 衰弱
- 沐浴、胎、养 → 平稳
"""
from typing import Dict, List, Tuple
from yuanhai.models import FourPillars
from yuanhai.constants import HEAVENLY_STEMS, EARTHLY_BRANCHES, STEM_YIN_YANG


# 十二长生阶段名称（按顺序）
TWELVE_STAGES = [
    "长生", "沐浴", "冠带", "临官", "帝旺",
    "衰", "病", "死", "墓", "绝", "胎", "养",
]

# 旺衰等级
STAGE_STRENGTH = {
    "长生": "旺", "沐浴": "平", "冠带": "旺", "临官": "旺", "帝旺": "旺",
    "衰": "衰", "病": "衰", "死": "衰", "墓": "衰", "绝": "衰",
    "胎": "平", "养": "平",
}

# 各天干长生起点地支
# 阳干顺行，阴干逆行
STEM_CHANGSHENG = {
    "甲": "亥",  # 阳木，长生在亥
    "乙": "午",  # 阴木，长生在午
    "丙": "寅",  # 阳火，长生在寅
    "丁": "酉",  # 阴火，长生在酉
    "戊": "寅",  # 阳土，长生在寅（与丙同）
    "己": "酉",  # 阴土，长生在酉（与丁同）
    "庚": "巳",  # 阳金，长生在巳
    "辛": "子",  # 阴金，长生在子
    "壬": "申",  # 阳水，长生在申
    "癸": "卯",  # 阴水，长生在卯
}

# 阶段描述
STAGE_DESCRIPTIONS = {
    "长生": "如人之初生，充满生机，蓬勃向上",
    "沐浴": "如婴儿洗浴，脆弱易伤，又称桃花",
    "冠带": "如人成年加冠，开始进取",
    "临官": "如人出仕为官，力量充实",
    "帝旺": "如帝王之盛，到达巅峰",
    "衰": "如人中年以后，由盛转衰",
    "病": "如人染病，力量衰退",
    "死": "如人气尽，形骸已死",
    "墓": "如人入墓，收藏归库",
    "绝": "如人绝灭，气息全无",
    "胎": "如人受胎，重新孕育",
    "养": "如人在母腹养胎，蓄势待发",
}


class TwelveStagesAnalyzer:
    """十二长生旺衰分析器"""

    @staticmethod
    def get_stage(stem: str, branch: str) -> str:
        """
        获取天干在地支上的十二长生阶段

        Args:
            stem: 天干
            branch: 地支

        Returns:
            长生阶段名称
        """
        if stem not in STEM_CHANGSHENG:
            return ""

        changsheng_branch = STEM_CHANGSHENG[stem]
        cs_idx = EARTHLY_BRANCHES.index(changsheng_branch)
        branch_idx = EARTHLY_BRANCHES.index(branch)

        is_yang = STEM_YIN_YANG[stem] == "阳"

        if is_yang:
            # 阳干顺行
            stage_idx = (branch_idx - cs_idx) % 12
        else:
            # 阴干逆行
            stage_idx = (cs_idx - branch_idx) % 12

        return TWELVE_STAGES[stage_idx]

    @staticmethod
    def analyze(four_pillars: FourPillars) -> Dict:
        """
        分析四柱中各柱天干的十二长生旺衰

        Returns:
            {
                "stages": [
                    {
                        "position": "年柱",
                        "stem": "甲",
                        "branch": "子",
                        "stage": "沐浴",
                        "strength": "平",
                        "description": "..."
                    },
                    ...
                ],
                "day_master_stage": "临官",  # 日主旺衰阶段
                "day_master_strength": "旺",  # 日主旺衰等级
                "summary": "日主甲木在子月处沐浴之地..."
            }
        """
        stages = []
        positions = [
            ("年柱", four_pillars.year),
            ("月柱", four_pillars.month),
            ("日柱", four_pillars.day),
            ("时柱", four_pillars.hour),
        ]

        day_master = four_pillars.day_master
        day_master_stage = ""
        day_master_strength = ""

        for pos_name, pillar in positions:
            if not pillar or not pillar.stem:
                continue

            stem = pillar.stem
            branch = pillar.branch
            stage = TwelveStagesAnalyzer.get_stage(stem, branch)
            strength = STAGE_STRENGTH.get(stage, "")
            desc = STAGE_DESCRIPTIONS.get(stage, "")

            stages.append({
                "position": pos_name,
                "stem": stem,
                "branch": branch,
                "stage": stage,
                "strength": strength,
                "description": desc,
            })

            if pos_name == "日柱":
                day_master_stage = stage
                day_master_strength = strength

        # 生成总结
        summary = TwelveStagesAnalyzer._generate_summary(
            day_master, day_master_stage, day_master_strength, stages
        )

        return {
            "stages": stages,
            "day_master_stage": day_master_stage,
            "day_master_strength": day_master_strength,
            "summary": summary,
        }

    @staticmethod
    def _generate_summary(
        day_master: str, stage: str, strength: str,
        stages: List[Dict]
    ) -> str:
        """生成十二长生旺衰总结"""
        if not stage:
            return ""

        desc = STAGE_DESCRIPTIONS.get(stage, "")
        parts = [f"日主{day_master}处于「{stage}」之地——{desc}。"]

        if strength == "旺":
            parts.append("日主旺相有力，自身能量充沛，能任财官。")
        elif strength == "衰":
            parts.append("日主衰弱无力，自身能量不足，需印比生扶。")
        else:
            parts.append("日主力量平稳，不偏不倚，需视格局而定。")

        # 检查其他柱的旺衰
        strong_count = sum(1 for s in stages if s["strength"] == "旺")
        weak_count = sum(1 for s in stages if s["strength"] == "衰")
        parts.append(f"四柱中旺相之地{strong_count}处，衰弱之地{weak_count}处。")

        return "".join(parts)
