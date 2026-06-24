"""
渊海子平 - 神煞计算模块
实现30+种神煞的计算，包括贵人、凶煞等
"""
from typing import List
from yuanhai.constants import (
    TIANYI_NOBLE, TIANGUAN_NOBLE, TAIJI_NOBLE, SANQI_NOBLE,
    YUEDE_NOBLE, TIANDE_NOBLE, TIANCHU_NOBLE, FUXING_NOBLE,
    YIMA, HUAGAI, TIANSHA_DAYS, XUETANG, SHILU, JINYANG_LU,
    YANGREN, TIANLUO, DIWANG, SHIE_DABAI_DAYS, SIFEI_DAYS,
    KONGWANG, TAOHUA, JIANGXING, WANGSHEN, JIESHA, ZAISHA,
    YUANCHEN_MALE, YUANCHEN_FEMALE, GUCHEN_GUASHU,
    TIANXI, HONGLUAN, TIANYI_DOCTOR, WENCHANG, GUOYIN,
    CIGUAN, JINYU, LUSHEN, XUEZHI,
    HEAVENLY_STEMS, EARTHLY_BRANCHES, SEXAGENARY_CYCLE,
    STEM_ELEMENTS, BRANCH_ELEMENTS,
)
from yuanhai.models import FourPillars, ShenshaInfo


class ShenshaCalculator:
    """神煞计算器"""

    @staticmethod
    def calculate(four_pillars: FourPillars, gender: str = "male") -> List[ShenshaInfo]:
        """计算所有神煞"""
        results = []
        day_stem = four_pillars.day.stem
        year_branch = four_pillars.year.branch
        day_branch = four_pillars.day.branch
        month_branch = four_pillars.month.branch

        # 所有柱的干支
        all_stems = four_pillars.all_stems
        all_branches = four_pillars.all_branches
        all_pillars = four_pillars.all_pillars

        # ===== 贵人神煞 =====
        
        # 天乙贵人
        noble_branches = TIANYI_NOBLE.get(day_stem, [])
        for branch in noble_branches:
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="天乙贵人",
                        type="贵人",
                        position=pos,
                        description="命中最大的贵人星，主逢凶化吉、贵人相助"
                    ))

        # 天官贵人
        for branch in TIANGUAN_NOBLE.get(day_stem, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="天官贵人",
                        type="贵人",
                        position=pos,
                        description="主官运亨通、有掌权之能"
                    ))

        # 太极贵人
        for branch in TAIJI_NOBLE.get(day_stem, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="太极贵人",
                        type="贵人",
                        position=pos,
                        description="主聪明好学、有钻劲、正直"
                    ))

        # 三奇贵人
        stems_set = set(all_stems)
        for qiname, qistems in SANQI_NOBLE.items():
            if set(qistems).issubset(stems_set):
                results.append(ShenshaInfo(
                    name=f"{qiname}",
                    type="贵人",
                    position="四柱天干",
                    description="主精神超人、才华出众、可成大器"
                ))

        # 月德贵人
        for stem in YUEDE_NOBLE.get(month_branch, []):
            if stem in all_stems:
                for i, s in enumerate(all_stems):
                    if s == stem:
                        pos = ["年干", "月干", "日干", "时干"][i]
                        results.append(ShenshaInfo(
                            name="月德贵人",
                            type="贵人",
                            position=pos,
                            description="主逢凶化吉、慈祥仁善"
                        ))

        # 天德贵人
        for item in TIANDE_NOBLE.get(month_branch, []):
            for i, s in enumerate(all_stems):
                if s == item:
                    pos = ["年干", "月干", "日干", "时干"][i]
                    results.append(ShenshaInfo(
                        name="天德贵人",
                        type="贵人",
                        position=pos,
                        description="主一生吉利、逢凶化吉"
                    ))
            for i, b in enumerate(all_branches):
                if b == item:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="天德贵人",
                        type="贵人",
                        position=pos,
                        description="主一生吉利、逢凶化吉"
                    ))

        # 天厨贵人
        for branch in TIANCHU_NOBLE.get(day_stem, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="天厨贵人",
                        type="贵人",
                        position=pos,
                        description="主食禄丰厚、一生不愁衣食"
                    ))

        # 福星贵人
        for branch in FUXING_NOBLE.get(day_stem, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="福星贵人",
                        type="贵人",
                        position=pos,
                        description="主福寿绵长、一生福禄无缺"
                    ))

        # 文昌贵人
        for branch in WENCHANG.get(day_stem, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="文昌贵人",
                        type="贵人",
                        position=pos,
                        description="主聪明好学、文采出众"
                    ))

        # 国印贵人
        for branch in GUOYIN.get(day_stem, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="国印贵人",
                        type="贵人",
                        position=pos,
                        description="主诚实可靠、有掌权之能"
                    ))

        # 学堂
        for branch in XUETANG.get(day_stem, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="学堂",
                        type="吉神",
                        position=pos,
                        description="主聪明好学、学业有成"
                    ))

        # 词馆
        for branch in CIGUAN.get(day_stem, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="词馆",
                        type="吉神",
                        position=pos,
                        description="主文才出众、能言善辩"
                    ))

        # 金舆
        for branch in JINYU.get(day_stem, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="金舆",
                        type="吉神",
                        position=pos,
                        description="主富贵双全、有车马之福"
                    ))

        # 禄神
        for branch in LUSHEN.get(day_stem, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="禄神",
                        type="吉神",
                        position=pos,
                        description="主食禄丰厚、财源广进"
                    ))

        # 十干食禄
        for branch in SHILU.get(day_stem, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="食禄",
                        type="吉神",
                        position=pos,
                        description="主食禄丰厚、有口福"
                    ))

        # 金羊禄
        for branch in JINYANG_LU.get(day_stem, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="金羊禄",
                        type="吉神",
                        position=pos,
                        description="主富贵之命"
                    ))

        # 天医
        for branch in TIANYI_DOCTOR.get(year_branch, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="天医",
                        type="吉神",
                        position=pos,
                        description="主身体健康、适合从事医学"
                    ))

        # 天喜
        for branch in TIANXI.get(year_branch, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="天喜",
                        type="吉神",
                        position=pos,
                        description="主婚姻美满、喜事临门"
                    ))

        # 红鸾
        for branch in HONGLUAN.get(year_branch, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="红鸾",
                        type="吉神",
                        position=pos,
                        description="主婚姻感情、桃花旺盛"
                    ))

        # ===== 驿马、华盖等 =====

        # 驿马（以年支查）
        for branch in YIMA.get(year_branch, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="驿马",
                        type="吉凶参半",
                        position=pos,
                        description="主奔波劳碌、外出远行、变动"
                    ))

        # 华盖
        for branch in HUAGAI.get(year_branch, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="华盖",
                        type="吉凶参半",
                        position=pos,
                        description="主聪明孤僻、有艺术才华、宗教缘"
                    ))

        # 将星
        for branch in JIANGXING.get(year_branch, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="将星",
                        type="吉神",
                        position=pos,
                        description="主有领导才能、掌权之命"
                    ))

        # 桃花（咸池）
        for branch in TAOHUA.get(year_branch, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="桃花",
                        type="吉凶参半",
                        position=pos,
                        description="主人缘好、异性缘佳、风流"
                    ))

        # 亡神
        for branch in WANGSHEN.get(year_branch, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="亡神",
                        type="凶煞",
                        position=pos,
                        description="主心机深、易有是非"
                    ))

        # 劫煞
        for branch in JIESHA.get(year_branch, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="劫煞",
                        type="凶煞",
                        position=pos,
                        description="主意外破财、灾祸"
                    ))

        # 灾煞
        for branch in ZAISHA.get(year_branch, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="灾煞",
                        type="凶煞",
                        position=pos,
                        description="主病灾、意外"
                    ))

        # 元辰（大耗）
        yuanchen_table = YUANCHEN_MALE if gender == "male" else YUANCHEN_FEMALE
        for branch in yuanchen_table.get(year_branch, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="元辰(大耗)",
                        type="凶煞",
                        position=pos,
                        description="主破财耗损、行事不顺"
                    ))

        # 孤辰寡宿
        guchen, guashu = GUCHEN_GUASHU.get(year_branch, ([], []))
        for branch in [guchen] if guchen else []:
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="孤辰",
                        type="凶煞",
                        position=pos,
                        description="主孤独、婚姻不顺"
                    ))
        for branch in [guashu] if guashu else []:
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="寡宿",
                        type="凶煞",
                        position=pos,
                        description="主孤独、婚姻不顺"
                    ))

        # ===== 空亡 =====

        # 六甲空亡
        kongwang_branches = ShenshaCalculator._get_kongwang(four_pillars)
        for kw_branch in kongwang_branches:
            for i, b in enumerate(all_branches):
                if b == kw_branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="空亡",
                        type="凶煞",
                        position=pos,
                        description="主虚耗、不实、缘分薄"
                    ))

        # ===== 羊刃 =====

        for branch in YANGREN.get(day_stem, []):
            for i, b in enumerate(all_branches):
                if b == branch:
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="羊刃",
                        type="凶煞",
                        position=pos,
                        description="主刚强好斗、易有血光之灾"
                    ))

        # ===== 天罗地网 =====

        for branch in TIANLUO:
            for i, b in enumerate(all_branches):
                if b == branch and gender == "male":
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="天罗",
                        type="凶煞",
                        position=pos,
                        description="主官非诉讼、行动受限"
                    ))
        for branch in DIWANG:
            for i, b in enumerate(all_branches):
                if b == branch and gender == "female":
                    pos = ["年支", "月支", "日支", "时支"][i]
                    results.append(ShenshaInfo(
                        name="地网",
                        type="凶煞",
                        position=pos,
                        description="主官非诉讼、行动受限"
                    ))

        # ===== 十恶大败日 =====

        day_ganzhi = (four_pillars.day.stem, four_pillars.day.branch)
        if day_ganzhi in SHIE_DABAI_DAYS:
            results.append(ShenshaInfo(
                name="十恶大败日",
                type="凶煞",
                position="日柱",
                description="主破财耗损、不宜求财"
            ))

        # ===== 天赦日 =====

        if day_ganzhi in TIANSHA_DAYS:
            results.append(ShenshaInfo(
                name="天赦日",
                type="吉神",
                position="日柱",
                description="主逢凶化吉、百事皆宜"
            ))

        # 去重
        seen = set()
        unique_results = []
        for r in results:
            key = (r.name, r.position)
            if key not in seen:
                seen.add(key)
                unique_results.append(r)

        return unique_results

    @staticmethod
    def _get_kongwang(four_pillars: FourPillars) -> List[str]:
        """计算六甲空亡"""
        # 以日柱所在旬查空亡
        day_stem_idx = HEAVENLY_STEMS.index(four_pillars.day.stem)
        day_branch_idx = EARTHLY_BRANCHES.index(four_pillars.day.branch)
        
        # 旬首：天干从甲开始，地支从子开始
        # 甲子旬: 甲子~癸酉, 空亡: 戌亥
        # 甲戌旬: 甲戌~癸未, 空亡: 申酉
        # ...
        
        # 找到日柱所在的旬
        sexagenary_idx = None
        for i, (s, b) in enumerate(SEXAGENARY_CYCLE):
            if s == four_pillars.day.stem and b == four_pillars.day.branch:
                sexagenary_idx = i
                break
        
        if sexagenary_idx is None:
            return []
        
        # 旬首索引（0, 10, 20, 30, 40, 50）
        xun_start = (sexagenary_idx // 10) * 10
        
        # 旬首地支
        xun_branch_idx = EARTHLY_BRANCHES.index(SEXAGENARY_CYCLE[xun_start][1])
        
        # 空亡地支 = 旬首地支往后数10、11位
        kw1 = EARTHLY_BRANCHES[(xun_branch_idx + 10) % 12]
        kw2 = EARTHLY_BRANCHES[(xun_branch_idx + 11) % 12]
        
        return [kw1, kw2]
