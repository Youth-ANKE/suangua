"""
渊海子平 - 六亲推断模块
基于十神推断六亲关系，分析六亲星在四柱中的位置、旺衰和宫位

六亲推断原理：
- 以日干为我，根据十神与日干的关系推断六亲
- 男命与女命的六亲对应关系不同
- 六亲星在四柱中的位置代表不同的人生阶段和缘分深浅
- 六亲宫位分析：年柱为父母宫，月柱为兄弟宫，日支为配偶宫，时柱为子女宫
"""
from typing import List
from yuanhai.constants import (
    TEN_GODS_RELATIONS_MALE, TEN_GODS_RELATIONS_FEMALE,
    BRANCH_HIDDEN_STEMS, get_ten_god, STEM_ELEMENTS, BRANCH_ELEMENTS,
)
from yuanhai.models import FourPillars, TenGodInfo


class SixRelationsAnalyzer:
    """六亲推断分析器，基于十神推断六亲关系"""

    # 六亲分组（男命）：将具体六亲归入四大类
    RELATION_GROUPS_MALE = {
        "父母": ["父亲", "母亲", "祖父"],
        "兄弟": ["兄弟", "姐妹"],
        "配偶": ["妻子"],
        "子女": ["儿子", "女儿", "孙子", "孙女"],
    }

    # 六亲分组（女命）
    RELATION_GROUPS_FEMALE = {
        "父母": ["父亲", "母亲", "祖父", "婆婆"],
        "兄弟": ["兄弟", "姐妹"],
        "配偶": ["丈夫", "情人"],
        "子女": ["儿子", "女儿"],
    }

    # 四大类对应的宫位
    PALACE_MAP = {
        "父母": "年月柱",
        "兄弟": "月柱",
        "配偶": "日支",
        "子女": "时柱",
    }

    # 四大类对应的宫位柱（用于判断星是否在本宫）
    PALACE_PILLARS = {
        "父母": ["年柱", "月柱"],
        "兄弟": ["月柱"],
        "配偶": ["日柱"],
        "子女": ["时柱"],
    }

    # 位置前缀到柱名的映射
    POSITION_PREFIX_MAP = {
        "年": "年柱",
        "月": "月柱",
        "日": "日柱",
        "时": "时柱",
    }

    # 位置对应的人生阶段
    POSITION_STAGE_MAP = {
        "年柱": "长辈/早年（1-16岁）",
        "月柱": "父母/青年（16-32岁）",
        "日柱": "配偶/中年（32-48岁）",
        "时柱": "子女/晚年（48岁后）",
    }

    # 宫位坐星分析文本
    PALACE_STAR_TEXT = {
        "比肩": "比劫星，主配偶性格刚强独立，夫妻间易有争执，宜互相包容",
        "劫财": "劫财星，主配偶花钱大方，夫妻间易有财务分歧，需注意理财",
        "食神": "食神星，主配偶温和有福，善于持家，衣食丰足",
        "伤官": "伤官星，主配偶聪明有才华，但性格倔强，需注意沟通",
        "偏财": "偏财星，主配偶善于理财，有偏财运，但易有桃花",
        "正财": "正财星，主配偶勤俭持家，财运稳定，夫妻和睦",
        "七杀": "七杀星，主配偶性格刚烈有威严，事业心强，需以柔克刚",
        "正官": "正官星，主配偶端正有礼，循规蹈矩，夫妻相敬如宾",
        "偏印": "偏印星，主配偶内向多思，有艺术才华，但易多愁善感",
        "正印": "正印星，主配偶温柔体贴，有爱心，善于照顾家庭",
    }

    # ==================================================================
    # 辅助方法
    # ==================================================================

    @staticmethod
    def _get_pillar_from_position(position: str) -> str:
        """从十神位置获取所在柱名"""
        for prefix, pillar in SixRelationsAnalyzer.POSITION_PREFIX_MAP.items():
            if position.startswith(prefix):
                return pillar
        return ""

    @staticmethod
    def _get_star_strength(tg: TenGodInfo) -> str:
        """获取六亲星的力量等级"""
        if tg.is_stem:
            return "天干明现（力量强）"
        pos = tg.position
        if "本气" in pos:
            return "地支本气（力量较强）"
        elif "中气" in pos:
            return "地支中气（力量中等）"
        elif "余气" in pos:
            return "地支余气（力量较弱）"
        return "地支藏干（力量弱）"

    @staticmethod
    def _get_palace_ten_gods(four_pillars: FourPillars, pillar_name: str) -> List[str]:
        """获取某柱的十神列表（天干+地支藏干）"""
        day_master = four_pillars.day_master
        pillar_map = {
            "年柱": four_pillars.year,
            "月柱": four_pillars.month,
            "日柱": four_pillars.day,
            "时柱": four_pillars.hour,
        }
        pillar = pillar_map.get(pillar_name)
        if not pillar:
            return []

        gods = []
        # 天干十神（日柱不取天干，因为日干为日主本身）
        if pillar_name != "日柱":
            god = get_ten_god(day_master, pillar.stem)
            gods.append(god)

        # 地支藏干十神
        hidden = BRANCH_HIDDEN_STEMS.get(pillar.branch, [])
        for stem, _ in hidden:
            god = get_ten_god(day_master, stem)
            gods.append(god)

        return gods

    # ==================================================================
    # 主分析方法
    # ==================================================================

    @staticmethod
    def analyze(four_pillars: FourPillars, ten_gods: List[TenGodInfo],
                gender: str = "male") -> dict:
        """
        六亲推断分析

        Args:
            four_pillars: 四柱八字
            ten_gods: 十神列表（由 TenGodCalculator.calculate 生成）
            gender: 性别 male/female

        Returns:
            六亲分析结果字典，格式:
            {
                "父母": {"stars": [...], "palace": "年月柱", "analysis": "..."},
                "兄弟": {"stars": [...], "palace": "月柱", "analysis": "..."},
                "配偶": {"stars": [...], "palace": "日支", "analysis": "..."},
                "子女": {"stars": [...], "palace": "时柱", "analysis": "..."},
            }
        """
        relations_map = (TEN_GODS_RELATIONS_MALE if gender == "male"
                         else TEN_GODS_RELATIONS_FEMALE)
        relation_groups = (SixRelationsAnalyzer.RELATION_GROUPS_MALE
                           if gender == "male"
                           else SixRelationsAnalyzer.RELATION_GROUPS_FEMALE)

        # 收集所有六亲星信息
        all_stars = []
        for tg in ten_gods:
            relation = relations_map.get(tg.name)
            if relation:
                pillar = SixRelationsAnalyzer._get_pillar_from_position(tg.position)
                strength = SixRelationsAnalyzer._get_star_strength(tg)
                all_stars.append({
                    "relation": relation,
                    "ten_god": tg.name,
                    "position": tg.position,
                    "stem": tg.stem_or_branch,
                    "is_stem": tg.is_stem,
                    "pillar": pillar,
                    "strength": strength,
                })

        # 按四大类分组分析
        result = {}
        for group, relations in relation_groups.items():
            group_stars = [s for s in all_stars if s["relation"] in relations]
            palace = SixRelationsAnalyzer.PALACE_MAP.get(group, "")
            analysis = SixRelationsAnalyzer._analyze_group(
                group, group_stars, palace, four_pillars, gender
            )
            result[group] = {
                "stars": group_stars,
                "palace": palace,
                "analysis": analysis,
            }

        return result

    # ==================================================================
    # 分组分析
    # ==================================================================

    @staticmethod
    def _analyze_group(group: str, stars: list, palace: str,
                       four_pillars: FourPillars, gender: str) -> str:
        """分析某一类六亲的综合情况"""
        palace_pillars = SixRelationsAnalyzer.PALACE_PILLARS.get(group, [])
        lines = []

        # 1. 六亲星有无与多少
        if not stars:
            lines.append(f"四柱中无{group}星透出，主与{group}缘分较薄。")
            # 分析宫位坐星
            palace_analysis = SixRelationsAnalyzer._analyze_palace_content(
                group, palace_pillars, four_pillars
            )
            if palace_analysis:
                lines.append(palace_analysis)
        else:
            # 按具体六亲归类
            relation_groups = {}
            for s in stars:
                rel = s["relation"]
                if rel not in relation_groups:
                    relation_groups[rel] = []
                relation_groups[rel].append(s)

            lines.append(f"命中有{group}星共{len(stars)}处。")

            # 详细描述每个六亲星
            for rel, rel_stars in relation_groups.items():
                positions = "、".join(
                    [f"{s['position']}({s['stem']})" for s in rel_stars]
                )
                strength_desc = "、".join(
                    [s["strength"] for s in rel_stars]
                )
                lines.append(
                    f"  {rel}星（{rel_stars[0]['ten_god']}）："
                    f"见于{positions}，{strength_desc}。"
                )

            # 2. 宫位分析
            in_palace = [s for s in stars if s["pillar"] in palace_pillars]
            if in_palace:
                lines.append(
                    f"{group}星居于{palace}（本宫位），"
                    f"主与{group}缘分深厚，关系密切。"
                )
            else:
                other_pillars = set(s["pillar"] for s in stars)
                stage_map = {
                    "年柱": "早年", "月柱": "青年",
                    "日柱": "中年", "时柱": "晚年",
                }
                stages = "、".join(
                    [stage_map.get(p, p) for p in other_pillars if p]
                )
                lines.append(
                    f"{group}星不在{palace}（本宫位），"
                    f"而见于{stages}，主与{group}缘分稍远，"
                    f"或{group}之事多在{stages}显现。"
                )

        # 3. 综合评估
        assessment = SixRelationsAnalyzer._overall_assessment(
            group, stars, four_pillars, gender
        )
        lines.append(assessment)

        return "\n".join(lines)

    @staticmethod
    def _analyze_palace_content(group: str, palace_pillars: list,
                                four_pillars: FourPillars) -> str:
        """分析宫位内坐星情况（当六亲星不透出时）"""
        lines = []
        for pillar_name in palace_pillars:
            gods = SixRelationsAnalyzer._get_palace_ten_gods(
                four_pillars, pillar_name
            )
            if not gods:
                continue

            # 取主要十神（第一个）
            main_god = gods[0]
            text = SixRelationsAnalyzer.PALACE_STAR_TEXT.get(main_god, "")
            if text:
                lines.append(
                    f"{pillar_name}（{group}宫）坐{main_god}，{text}。"
                )

        return "\n".join(lines)

    @staticmethod
    def _overall_assessment(group: str, stars: list,
                            four_pillars: FourPillars, gender: str) -> str:
        """对某一类六亲做综合评估"""
        if group == "父母":
            return SixRelationsAnalyzer._assess_parents(stars, four_pillars, gender)
        elif group == "兄弟":
            return SixRelationsAnalyzer._assess_siblings(stars, four_pillars, gender)
        elif group == "配偶":
            return SixRelationsAnalyzer._assess_spouse(stars, four_pillars, gender)
        elif group == "子女":
            return SixRelationsAnalyzer._assess_children(stars, four_pillars, gender)
        return ""

    # ==================================================================
    # 各类六亲评估
    # ==================================================================

    @staticmethod
    def _assess_parents(stars: list, four_pillars: FourPillars,
                        gender: str) -> str:
        """评估父母缘分"""
        lines = []
        has_father = any(s["relation"] in ("父亲", "婆婆") for s in stars)
        has_mother = any(s["relation"] == "母亲" for s in stars)

        if has_father and has_mother:
            lines.append("父母星俱全，主父母双全，家庭和睦。")
        elif has_father and not has_mother:
            lines.append("有父星无母星，主与父亲缘分较深，母亲缘分稍弱。")
        elif has_mother and not has_father:
            lines.append("有母星无父星，主与母亲缘分较深，父亲缘分稍弱。")
        else:
            lines.append("父母星均不透，主与父母缘分较薄，早年宜自立。")

        # 父母星在年柱为佳
        year_stars = [s for s in stars if s["pillar"] == "年柱"]
        if year_stars:
            lines.append("父母星见于年柱，主得长辈庇护，早年家境尚可。")

        return "综合来看，" + "".join(lines)

    @staticmethod
    def _assess_siblings(stars: list, four_pillars: FourPillars,
                        gender: str) -> str:
        """评估兄弟姐妹缘分"""
        lines = []

        if not stars:
            lines.append("命中无比劫星，主兄弟姐妹少或缘分薄，宜独立发展。")
        elif len(stars) <= 2:
            lines.append("比劫星不多，主兄弟姐妹较少，但关系尚可。")
        else:
            lines.append("比劫星多现，主兄弟姐妹多，互相有助力，但亦易有竞争。")

        # 月柱为兄弟宫
        month_stars = [s for s in stars if s["pillar"] == "月柱"]
        if month_stars:
            lines.append("比劫星居于月柱（兄弟宫），主兄弟和睦，青年得兄弟相助。")

        return "综合来看，" + "".join(lines)

    @staticmethod
    def _assess_spouse(stars: list, four_pillars: FourPillars,
                      gender: str) -> str:
        """评估配偶缘分"""
        lines = []

        if not stars:
            lines.append("命中无配偶星透出，主姻缘较迟或需主动寻觅。")
            # 看日支坐什么
            day_branch = four_pillars.day.branch
            hidden = BRANCH_HIDDEN_STEMS.get(day_branch, [])
            if hidden:
                day_master = four_pillars.day_master
                main_god = get_ten_god(day_master, hidden[0][0])
                text = SixRelationsAnalyzer.PALACE_STAR_TEXT.get(main_god, "")
                if text:
                    lines.append(f"日支（配偶宫）坐{main_god}，{text}。")
        else:
            if len(stars) == 1:
                lines.append("配偶星仅一现，主感情专一，婚姻稳定。")
            else:
                lines.append("配偶星多现，主异性缘佳，但需防感情纠葛，宜专一。")

            # 配偶星在日支为佳
            day_stars = [s for s in stars if s["pillar"] == "日柱"]
            if day_stars:
                lines.append("配偶星居于日支（配偶宫），主夫妻感情好，配偶贤惠得力。")
            else:
                lines.append("配偶星不在日支，主婚姻需用心经营，宜多沟通包容。")

        return "综合来看，" + "".join(lines)

    @staticmethod
    def _assess_children(stars: list, four_pillars: FourPillars,
                        gender: str) -> str:
        """评估子女缘分"""
        lines = []

        if not stars:
            lines.append("命中无子女星透出，主子女缘分较薄或来得较迟。")
        else:
            if len(stars) <= 2:
                lines.append("子女星不多，主子女数量适中。")
            else:
                lines.append("子女星多现，主子女众多，晚年子孙满堂。")

            # 子女星在时柱为佳
            hour_stars = [s for s in stars if s["pillar"] == "时柱"]
            if hour_stars:
                lines.append("子女星居于时柱（子女宫），主子女孝顺，晚年享福。")
            else:
                lines.append("子女星不在时柱，主子女缘稍远，需多关心子女成长。")

        return "综合来看，" + "".join(lines)
