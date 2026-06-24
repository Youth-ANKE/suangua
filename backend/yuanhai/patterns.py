"""
渊海子平 - 格局判断模块
实现正格、特殊格局、外格的判断
"""
from typing import List
from yuanhai.constants import (
    get_ten_god, STEM_ELEMENTS, BRANCH_ELEMENTS,
    BRANCH_HIDDEN_STEMS, ELEMENT_GENERATING, ELEMENT_OVERCOMING,
    ELEMENT_GENERATED_BY, ELEMENT_OVERCOME_BY,
    YANGREN, LUSHEN, BRANCH_THREE_HARMONIES,
    STEM_COMBINATIONS, BRANCH_SIX_COMBINATIONS,
    HEAVENLY_STEMS, EARTHLY_BRANCHES,
)
from yuanhai.models import FourPillars, PatternInfo


class PatternCalculator:
    """格局计算器"""

    @staticmethod
    def calculate(four_pillars: FourPillars) -> List[PatternInfo]:
        """计算所有格局"""
        results = []
        day_master = four_pillars.day_master
        month_branch = four_pillars.month.branch
        month_stem = four_pillars.month.stem
        day_stem = four_pillars.day.stem
        day_branch = four_pillars.day.branch
        
        all_stems = four_pillars.all_stems
        all_branches = four_pillars.all_branches
        all_stems_branches = all_stems + all_branches
        
        # ===== 第一步：判断月令本气 =====
        month_hidden = BRANCH_HIDDEN_STEMS.get(month_branch, [])
        month_main_stem = month_hidden[0][0] if month_hidden else month_stem
        month_main_god = get_ten_god(day_master, month_main_stem)
        
        # ===== 正格判断（八格） =====
        main_pattern = PatternCalculator._determine_main_pattern(
            four_pillars, month_main_god, month_main_stem
        )
        if main_pattern:
            results.append(main_pattern)
        
        # ===== 特殊格局判断 =====
        special_patterns = PatternCalculator._determine_special_patterns(four_pillars)
        results.extend(special_patterns)
        
        # ===== 从格判断 =====
        cong_patterns = PatternCalculator._determine_cong_patterns(four_pillars)
        results.extend(cong_patterns)
        
        # ===== 化气格判断 =====
        huaqi_patterns = PatternCalculator._determine_huaqi_patterns(four_pillars)
        results.extend(huaqi_patterns)
        
        # ===== 外格判断 =====
        outer_patterns = PatternCalculator._determine_outer_patterns(four_pillars)
        results.extend(outer_patterns)
        
        # 标记主格局
        if results:
            results[0].is_main = True
        
        return results

    @staticmethod
    def _determine_main_pattern(four_pillars: FourPillars, month_god: str, month_stem: str) -> PatternInfo:
        """判断正格（八格）"""
        day_master = four_pillars.day_master
        month_branch = four_pillars.month.branch
        
        # 检查月支本气是否透干
        month_hidden = BRANCH_HIDDEN_STEMS.get(month_branch, [])
        month_main_stem = month_hidden[0][0] if month_hidden else ""
        
        # 检查月支本气是否在天干透出
        stems_set = set(four_pillars.all_stems)
        is_tou_chu = month_main_stem in stems_set
        
        # 月刃格：月支为羊刃
        if month_branch in YANGREN.get(day_master, []):
            return PatternInfo(
                name="月刃格",
                type="正格",
                description="月支为日主羊刃，主性格刚强、有魄力",
                is_main=True
            )
        
        # 建禄格：月支为禄神
        if month_branch in LUSHEN.get(day_master, []):
            return PatternInfo(
                name="建禄格",
                type="正格",
                description="月支为日主禄神，主一生衣食丰足",
                is_main=True
            )
        
        # 根据月令十神判断正格
        pattern_map = {
            "正官": ("正官格", "月令为正官，主品行端正、有官运"),
            "七杀": ("七杀格", "月令为七杀，主性格刚烈、有权威"),
            "正财": ("正财格", "月令为正财，主财运亨通、勤俭持家"),
            "偏财": ("偏财格", "月令为偏财，主财源广进、善于理财"),
            "正印": ("正印格", "月令为正印，主聪明好学、有贵人相助"),
            "偏印": ("偏印格", "月令为偏印，主思维独特、有艺术才华"),
            "食神": ("食神格", "月令为食神，主聪明温和、有口福"),
            "伤官": ("伤官格", "月令为伤官，主才华横溢、个性张扬"),
        }
        
        if month_god in pattern_map:
            name, desc = pattern_map[month_god]
            if is_tou_chu:
                desc += "，月令本气透干，格局清纯"
            return PatternInfo(name=name, type="正格", description=desc, is_main=True)
        
        # 杂气格：辰戌丑未月
        if month_branch in ["辰", "戌", "丑", "未"]:
            return PatternInfo(
                name="杂气格",
                type="正格",
                description="月令为辰戌丑未，藏干复杂，需看何者透干",
                is_main=True
            )
        
        return None

    @staticmethod
    def _determine_special_patterns(four_pillars: FourPillars) -> List[PatternInfo]:
        """判断特殊格局（专旺格、化气格等）"""
        results = []
        day_master = four_pillars.day.stem
        day_element = STEM_ELEMENTS[day_master]
        all_branches = four_pillars.all_branches
        all_stems = four_pillars.all_stems
        
        # 炎上格：日干丙丁，地支寅午戌全或巳午未全
        if day_master in ["丙", "丁"]:
            if PatternCalculator._check_branch_combo(all_branches, ["寅", "午", "戌"]):
                results.append(PatternInfo(
                    name="炎上格",
                    type="特殊格局",
                    description="日干丙丁，地支寅午戌全，主聪明文章、富贵之命"
                ))
            elif PatternCalculator._check_branch_combo(all_branches, ["巳", "午", "未"]):
                results.append(PatternInfo(
                    name="炎上格",
                    type="特殊格局",
                    description="日干丙丁，地支巳午未全，主聪明文章、富贵之命"
                ))
        
        # 润下格：日干壬癸，地支申子辰全或亥子丑全
        if day_master in ["壬", "癸"]:
            if PatternCalculator._check_branch_combo(all_branches, ["申", "子", "辰"]):
                results.append(PatternInfo(
                    name="润下格",
                    type="特殊格局",
                    description="日干壬癸，地支申子辰全，主聪明智慧、文章锦绣"
                ))
            elif PatternCalculator._check_branch_combo(all_branches, ["亥", "子", "丑"]):
                results.append(PatternInfo(
                    name="润下格",
                    type="特殊格局",
                    description="日干壬癸，地支亥子丑全，主聪明智慧、文章锦绣"
                ))
        
        # 从革格：日干庚辛，地支巳酉丑全或申酉戌全
        if day_master in ["庚", "辛"]:
            if PatternCalculator._check_branch_combo(all_branches, ["巳", "酉", "丑"]):
                results.append(PatternInfo(
                    name="从革格",
                    type="特殊格局",
                    description="日干庚辛，地支巳酉丑全，主刚毅果断、有权威"
                ))
            elif PatternCalculator._check_branch_combo(all_branches, ["申", "酉", "戌"]):
                results.append(PatternInfo(
                    name="从革格",
                    type="特殊格局",
                    description="日干庚辛，地支申酉戌全，主刚毅果断、有权威"
                ))
        
        # 稼穑格：日干戊己，地支辰戌丑未全
        if day_master in ["戊", "己"]:
            earth_branches = ["辰", "戌", "丑", "未"]
            if all(b in all_branches for b in earth_branches):
                results.append(PatternInfo(
                    name="稼穑格",
                    type="特殊格局",
                    description="日干戊己，地支辰戌丑未全，主诚实厚重、富贵之命"
                ))
        
        # 曲直格：日干甲乙，地支亥卯未全或寅卯辰全
        if day_master in ["甲", "乙"]:
            if PatternCalculator._check_branch_combo(all_branches, ["亥", "卯", "未"]):
                results.append(PatternInfo(
                    name="曲直格",
                    type="特殊格局",
                    description="日干甲乙，地支亥卯未全，主仁慈正直、有才华"
                ))
            elif PatternCalculator._check_branch_combo(all_branches, ["寅", "卯", "辰"]):
                results.append(PatternInfo(
                    name="曲直格",
                    type="特殊格局",
                    description="日干甲乙，地支寅卯辰全，主仁慈正直、有才华"
                ))
        
        return results

    @staticmethod
    def _determine_cong_patterns(four_pillars: FourPillars) -> List[PatternInfo]:
        """
        判断从格
        
        从格条件（《渊海子平》）：
        1. 日主极弱（日主五行≤2，且无印星生扶、无比劫助）
        2. 其他某一行极旺（≥5）
        3. 四柱偏聚一方，无逆违之气
        
        从格类型：
        - 从财格：财星（我克者）独旺
        - 从杀格：官杀（克我者）独旺
        - 从儿格：食伤（我生者）独旺
        - 从势格：多行并旺，日主极弱，顺从大势
        """
        results = []
        day_master = four_pillars.day.stem
        day_element = STEM_ELEMENTS[day_master]
        all_stems = four_pillars.all_stems
        all_branches = four_pillars.all_branches
        
        # 统计各五行数量（含地支藏干）
        element_counts = {e: 0 for e in ["木", "火", "土", "金", "水"]}
        for stem in all_stems:
            element_counts[STEM_ELEMENTS[stem]] += 1
        for branch in all_branches:
            for hidden_stem, _ in BRANCH_HIDDEN_STEMS.get(branch, []):
                element_counts[STEM_ELEMENTS[hidden_stem]] += 1
        
        day_count = element_counts[day_element]
        total = sum(element_counts.values())
        
        # 印星五行（生我者）
        resource_element = ELEMENT_GENERATED_BY[day_element]
        resource_count = element_counts[resource_element]
        
        # 比劫五行（同类）
        sibling_count = day_count - 1  # 除日主本身
        
        # 从格条件：日主极弱，无印生扶，无比劫助力
        if day_count > 2 or resource_count > 1 or sibling_count > 1:
            return results  # 日主有根，不可能是从格
        
        # 检查各五行是否有一行独旺
        wealth_element = ELEMENT_OVERCOMING[day_element]  # 我克者为财
        officer_element = ELEMENT_OVERCOME_BY[day_element]  # 克我者为官杀
        child_element = ELEMENT_GENERATING[day_element]  # 我生者为食伤
        
        wealth_count = element_counts[wealth_element]
        officer_count = element_counts[officer_element]
        child_count = element_counts[child_element]
        
        # 从财格：财星独旺
        if wealth_count >= 5 and wealth_count == max(element_counts.values()):
            results.append(PatternInfo(
                name="从财格",
                type="从格",
                description=(
                    f"日主{day_master}（{day_element}）极弱无根，"
                    f"财星（{wealth_element}）独旺（{wealth_count}个），"
                    f"弃命从财，主大富之命"
                ),
                is_main=True,
            ))
            return results
        
        # 从杀格：官杀独旺
        if officer_count >= 5 and officer_count == max(element_counts.values()):
            results.append(PatternInfo(
                name="从杀格",
                type="从格",
                description=(
                    f"日主{day_master}（{day_element}）极弱无根，"
                    f"官杀（{officer_element}）独旺（{officer_count}个），"
                    f"弃命从杀，主大贵之命"
                ),
                is_main=True,
            ))
            return results
        
        # 从儿格：食伤独旺
        if child_count >= 5 and child_count == max(element_counts.values()):
            results.append(PatternInfo(
                name="从儿格",
                type="从格",
                description=(
                    f"日主{day_master}（{day_element}）极弱无根，"
                    f"食伤（{child_element}）独旺（{child_count}个），"
                    f"弃命从儿，主聪明才华之命"
                ),
                is_main=True,
            ))
            return results
        
        # 从势格：多行并旺，日主极弱
        if day_count <= 1 and resource_count == 0 and sibling_count == 0:
            # 找最旺的两行
            sorted_elements = sorted(element_counts.items(), key=lambda x: x[1], reverse=True)
            top1_elem, top1_count = sorted_elements[0]
            top2_elem, top2_count = sorted_elements[1]
            if top1_count + top2_count >= total * 0.7:
                results.append(PatternInfo(
                    name="从势格",
                    type="从格",
                    description=(
                        f"日主{day_master}（{day_element}）极弱无根，"
                        f"{top1_elem}、{top2_elem}两行并旺，"
                        f"顺从大势，立从势格，主一生随势而成"
                    ),
                    is_main=True,
                ))
                return results
        
        return results

    @staticmethod
    def _determine_huaqi_patterns(four_pillars: FourPillars) -> List[PatternInfo]:
        """
        判断化气格
        
        合化条件（《渊海子平》）：
        1. 天干必须相邻（年月、月日、日时），不相邻不合
        2. 月令必须为化气之根（月支藏干含化气五行，或月支为化气长生/帝旺之地）
        3. 化气五行在四柱中不遭克破
        """
        results = []
        all_stems = four_pillars.all_stems
        month_branch = four_pillars.month.branch
        
        # 只检查相邻天干对
        adjacent_pairs = [
            (0, 1, "年干", "月干"),  # 年干-月干
            (1, 2, "月干", "日干"),  # 月干-日干
            (2, 3, "日干", "时干"),  # 日干-时干
        ]
        
        huaqi_map = {
            ("甲", "己"): ("甲己化土格", "甲己合化土", "土"),
            ("己", "甲"): ("甲己化土格", "甲己合化土", "土"),
            ("乙", "庚"): ("乙庚化金格", "乙庚合化金", "金"),
            ("庚", "乙"): ("乙庚化金格", "乙庚合化金", "金"),
            ("丙", "辛"): ("丙辛化水格", "丙辛合化水", "水"),
            ("辛", "丙"): ("丙辛化水格", "丙辛合化水", "水"),
            ("丁", "壬"): ("丁壬化木格", "丁壬合化木", "木"),
            ("壬", "丁"): ("丁壬化木格", "丁壬合化木", "木"),
            ("戊", "癸"): ("戊癸化火格", "戊癸合化火", "火"),
            ("癸", "戊"): ("戊癸化火格", "戊癸合化火", "火"),
        }
        
        for i, j, pos1, pos2 in adjacent_pairs:
            s1, s2 = all_stems[i], all_stems[j]
            if (s1, s2) in huaqi_map:
                name, desc, huaqi_element = huaqi_map[(s1, s2)]
                
                # 检查月令是否支持化气
                month_hidden = BRANCH_HIDDEN_STEMS.get(month_branch, [])
                month_supports = False
                for hidden_stem, _ in month_hidden:
                    if STEM_ELEMENTS[hidden_stem] == huaqi_element:
                        month_supports = True
                        break
                
                # 也检查月支本身五行
                from yuanhai.constants import BRANCH_ELEMENTS
                if BRANCH_ELEMENTS.get(month_branch) == huaqi_element:
                    month_supports = True
                
                if month_supports:
                    results.append(PatternInfo(
                        name=name,
                        type="化气格",
                        description=(
                            f"{pos1}{s1}与{pos2}{s2}相合，"
                            f"月令{month_branch}支持{huaqi_element}气，"
                            f"合化成功。{desc}，主性格随和、善于变通"
                        ),
                        is_main=False,
                    ))
                else:
                    # 有合无化，仅记录
                    results.append(PatternInfo(
                        name=f"{s1}{s2}合（未化）",
                        type="外格",
                        description=(
                            f"{pos1}{s1}与{pos2}{s2}相合，"
                            f"但月令{month_branch}不支持{huaqi_element}气，"
                            f"有合无化，主性情牵绊"
                        ),
                        is_main=False,
                    ))
        
        return results

    @staticmethod
    def _determine_outer_patterns(four_pillars: FourPillars) -> List[PatternInfo]:
        """判断外格"""
        results = []
        day_stem = four_pillars.day.stem
        day_branch = four_pillars.day.branch
        all_stems = four_pillars.all_stems
        all_branches = four_pillars.all_branches
        
        # 飞天禄马格：日柱为庚壬，地支见寅午或申子
        if day_stem in ["庚", "壬"]:
            if "寅" in all_branches and "午" in all_branches:
                results.append(PatternInfo(
                    name="飞天禄马格",
                    type="外格",
                    description="日主庚壬，地支见寅午，主富贵双全"
                ))
            if "申" in all_branches and "子" in all_branches:
                results.append(PatternInfo(
                    name="飞天禄马格",
                    type="外格",
                    description="日主庚壬，地支见申子，主富贵双全"
                ))
        
        # 倒冲格：日柱为丙，地支见午多
        if day_stem == "丙" and all_branches.count("午") >= 2:
            results.append(PatternInfo(
                name="倒冲格",
                type="外格",
                description="日主丙火，地支午多，主权威富贵"
            ))
        
        # 壬骑龙背格：日柱为壬辰
        if day_stem == "壬" and day_branch == "辰":
            results.append(PatternInfo(
                name="壬骑龙背格",
                type="外格",
                description="日柱壬辰，主大贵之命"
            ))
        
        # 井栏格：日柱为庚申
        if day_stem == "庚" and day_branch == "申":
            results.append(PatternInfo(
                name="井栏格",
                type="外格",
                description="日柱庚申，主聪明富贵"
            ))
        
        # 六乙鼠贵格：日柱为乙，时支为子
        if day_stem == "乙" and four_pillars.hour.branch == "子":
            results.append(PatternInfo(
                name="六乙鼠贵格",
                type="外格",
                description="日主乙木，时支子水，主聪明贵显"
            ))
        
        # 六阴朝阳格：六阴干（乙丁己辛癸）日主，时支为子
        if day_stem in ["乙", "丁", "己", "辛", "癸"] and four_pillars.hour.branch == "子":
            results.append(PatternInfo(
                name="六阴朝阳格",
                type="外格",
                description="阴干日主，时支子水，主聪明文章"
            ))
        
        # 日贵格：日柱为丁酉、丁亥、癸巳、癸卯
        day_ganzhi = day_stem + day_branch
        if day_ganzhi in ["丁酉", "丁亥", "癸巳", "癸卯"]:
            results.append(PatternInfo(
                name="日贵格",
                type="外格",
                description=f"日柱{day_ganzhi}，主为人纯正、有贵气"
            ))
        
        # 日德格：日柱为甲寅、丙辰、戊辰、庚辰、壬戌
        if day_ganzhi in ["甲寅", "丙辰", "戊辰", "庚辰", "壬戌"]:
            results.append(PatternInfo(
                name="日德格",
                type="外格",
                description=f"日柱{day_ganzhi}，主为人慈善、有福德"
            ))
        
        # 魁罡格：日柱为庚辰、庚戌、壬辰、戊戌
        if day_ganzhi in ["庚辰", "庚戌", "壬辰", "戊戌"]:
            results.append(PatternInfo(
                name="魁罡格",
                type="外格",
                description=f"日柱{day_ganzhi}，主性格刚强、有权威"
            ))
        
        # 金神格：日柱为乙丑、己巳、癸酉
        if day_ganzhi in ["乙丑", "己巳", "癸酉"]:
            results.append(PatternInfo(
                name="金神格",
                type="外格",
                description=f"日柱{day_ganzhi}，主刚毅果断、有威严"
            ))
        
        return results

    @staticmethod
    def _check_branch_combo(branches: List[str], required: List[str]) -> bool:
        """检查地支组合是否齐全"""
        return all(b in branches for b in required)
