"""
渊海子平 - 综合分析模块
整合四柱、十神、神煞、格局、大运流年、五行、六亲等所有模块，
生成完整的八字命盘和综合评述

分析流程：
1. 计算四柱（年月日时）
2. 计算十神
3. 计算神煞
4. 判断格局
5. 计算大运流年
6. 五行分析
7. 六亲分析
8. 生成总评
"""
from datetime import date
from typing import List, Optional

from yuanhai.constants import (
    STEM_ELEMENTS, get_ten_god,
)
from yuanhai.models import (
    BaziChart, FourPillars, Pillar, TenGodInfo, ShenshaInfo,
    LuckCycle, AnnualLuck, PatternInfo, ElementAnalysis,
    Gender, CalendarType,
)
from yuanhai.pillars import PillarCalculator
from yuanhai.ten_gods import TenGodCalculator
from yuanhai.shensha import ShenshaCalculator
from yuanhai.elements import ElementAnalyzer
from yuanhai.relations import SixRelationsAnalyzer
from yuanhai.calendar import CalendarConverter
from yuanhai.patterns import PatternCalculator
from yuanhai.luck import LuckCalculator
from yuanhai.branch_relations import BranchRelationAnalyzer
from yuanhai.twelve_stages import TwelveStagesAnalyzer
from yuanhai.classical_texts import ClassicalTextProvider
from yuanhai.kong_wang import KongWangAnalyzer


class BaziAnalyzer:
    """
    八字综合分析器
    整合所有子模块，生成完整的八字命盘
    """

    # 五行对应行业方向
    ELEMENT_INDUSTRIES = {
        "木": ["教育文化", "出版传媒", "农业林业", "服装纺织", "家具木器",
               "花木园艺", "医疗制药", "宗教慈善", "文学艺术"],
        "火": ["电子科技", "电力能源", "餐饮食品", "照明光学", "化工石油",
               "美容美发", "摄影影视", "广告营销", "心理咨询"],
        "土": ["房地产", "建筑工程", "矿产采掘", "农业畜牧", "陶瓷建材",
               "仓储物流", "保险信托", "殡葬服务", "物业管理"],
        "金": ["金融银行", "机械制造", "汽车交通", "珠宝首饰", "钢铁五金",
               "钟表仪器", "法律军警", "外科牙科", "鉴定评估"],
        "水": ["航运海运", "渔业水产", "饮料酒类", "旅游酒店", "贸易进出口",
               "物流运输", "清洁环保", "信息网络", "水产养殖"],
    }

    # 五行对应身体部位（健康参考）
    ELEMENT_BODY_PARTS = {
        "木": ["肝胆", "筋骨", "眼睛", "神经系统"],
        "火": ["心脏", "血液", "小肠", "眼目"],
        "土": ["脾胃", "肌肉", "口腔", "消化系统"],
        "金": ["肺脏", "大肠", "皮肤", "呼吸系统"],
        "水": ["肾脏", "膀胱", "泌尿系统", "生殖系统"],
    }

    # 八格名称
    EIGHT_PATTERNS = {
        "正官", "七杀", "正财", "偏财",
        "正印", "偏印", "食神", "伤官",
    }

    # ==================================================================
    # 主分析方法
    # ==================================================================

    @staticmethod
    def analyze(
        year: int,
        month: int,
        day: int,
        hour: int,
        minute: int = 0,
        gender: str = "male",
        calendar_type: str = "solar",
        is_leap: bool = False,
        sect: int = 1,
    ) -> BaziChart:
        """
        八字综合分析

        Args:
            year: 年
            month: 月
            day: 日
            hour: 时（24小时制）
            minute: 分
            gender: 性别 male/female
            calendar_type: 历法类型 solar/lunar
            is_leap: 是否闰月
            sect: 早晚子时流派 1=早子时 2=晚子时

        Returns:
            BaziChart: 完整八字命盘
        """
        # 出生信息
        birth_info = {
            "year": year,
            "month": month,
            "day": day,
            "hour": hour,
            "minute": minute,
            "gender": gender,
            "calendar_type": calendar_type,
        }

        # 农历转公历（用于大运计算）
        solar_year, solar_month, solar_day = year, month, day
        solar_hour, solar_minute = hour, minute
        if calendar_type == "lunar":
            try:
                solar = CalendarConverter.lunar_to_solar(year, month, day, is_leap)
                solar_year = solar["year"]
                solar_month = solar["month"]
                solar_day = solar["day"]
            except Exception as e:
                raise ValueError(
                    f"农历转公历失败：year={year}, month={month}, day={day}, "
                    f"is_leap={is_leap}。请检查农历日期是否有效。原始错误：{e}"
                ) from e

        # 1. 计算四柱八字
        four_pillars = PillarCalculator.calculate(
            year, month, day, hour, minute, gender, calendar_type, is_leap, sect
        )

        # 2. 计算十神
        ten_gods = TenGodCalculator.calculate(four_pillars, gender)

        # 3. 计算神煞
        try:
            shensha = ShenshaCalculator.calculate(four_pillars, gender)
        except Exception:
            shensha = []

        # 4. 判断格局（委托给 PatternCalculator）
        patterns = PatternCalculator.calculate(four_pillars)

        # 5. 计算大运流年（委托给 LuckCalculator）
        luck_cycles = LuckCalculator.calculate_major_luck(
            four_pillars, solar_year, solar_month, solar_day, gender,
            solar_hour, solar_minute
        )
        annual_lucks = BaziAnalyzer._calculate_annual_lucks(
            solar_year, four_pillars.day_master
        )

        # 6. 五行分析
        element_analysis = ElementAnalyzer.analyze(four_pillars)

        # 7. 六亲分析
        six_relations = SixRelationsAnalyzer.analyze(
            four_pillars, ten_gods, gender
        )

        # 8. 地支关系分析（刑冲合害破）
        branch_relations = BranchRelationAnalyzer.analyze(four_pillars)

        # 9. 十二长生旺衰分析
        twelve_stages = TwelveStagesAnalyzer.analyze(four_pillars)

        # 10. 空亡分析（四柱旬空）
        kong_wang = KongWangAnalyzer.analyze(four_pillars)
        kong_wang_checks = KongWangAnalyzer.check_branch_in_kong(four_pillars)

        # 11. 命理赋文匹配
        classical_texts = ClassicalTextProvider.get_relevant_texts(
            four_pillars, ten_gods, shensha, patterns,
            element_analysis, branch_relations, twelve_stages
        )

        # 12. 生成总评
        summary = BaziAnalyzer._generate_summary(
            four_pillars, ten_gods, shensha, patterns,
            luck_cycles, element_analysis, six_relations, gender
        )

        return BaziChart(
            birth_info=birth_info,
            four_pillars=four_pillars,
            ten_gods=ten_gods,
            shensha=shensha,
            patterns=patterns,
            luck_cycles=luck_cycles,
            annual_lucks=annual_lucks,
            element_analysis=element_analysis,
            six_relations=six_relations,
            branch_relations=branch_relations,
            twelve_stages=twelve_stages,
            kong_wang=kong_wang,
            kong_wang_checks=kong_wang_checks,
            classical_texts=classical_texts,
            summary=summary,
        )

    # ==================================================================
    # 流年计算
    # ==================================================================

    @staticmethod
    def _calculate_annual_lucks(
        birth_year: int, day_master: str,
        current_year: Optional[int] = None
    ) -> List[AnnualLuck]:
        """
        计算流年

        生成当前年份前后各若干年的流年干支
        """
        if current_year is None:
            current_year = date.today().year

        # 生成前3年到后12年，共16年
        start_year = current_year - 3
        end_year = current_year + 12

        annual_lucks = []
        for y in range(start_year, end_year + 1):
            # 流年干支（以立春为界，使用统一的年柱计算方法）
            stem, branch = CalendarConverter.get_year_pillar(y)

            # 十神
            ten_god = get_ten_god(day_master, stem)

            # 年龄
            age = y - birth_year

            annual_lucks.append(AnnualLuck(
                year=y,
                stem=stem,
                branch=branch,
                age=age,
                ten_god=ten_god,
            ))

        return annual_lucks

    # ==================================================================
    # 总评生成
    # ==================================================================

    @staticmethod
    def _generate_summary(
        four_pillars: FourPillars,
        ten_gods: List[TenGodInfo],
        shensha: List[ShenshaInfo],
        patterns: List[PatternInfo],
        luck_cycles: List[LuckCycle],
        element_analysis: ElementAnalysis,
        six_relations: dict,
        gender: str,
    ) -> str:
        """
        生成命盘总评

        包含：
        - 日主旺衰和喜用神
        - 主要格局分析
        - 一生运势概述
        - 适合的行业方向
        - 注意事项
        """
        lines = []
        lines.append("【命盘总评】")
        lines.append("")

        # 一、日主旺衰与喜用神
        lines.append("一、日主旺衰与喜用神")
        lines.append(BaziAnalyzer._summary_day_master(
            four_pillars, element_analysis
        ))
        lines.append("")

        # 二、格局分析
        lines.append("二、格局分析")
        lines.append(BaziAnalyzer._summary_patterns(patterns))
        lines.append("")

        # 三、一生运势概述
        lines.append("三、一生运势概述")
        lines.append(BaziAnalyzer._summary_luck_cycles(
            luck_cycles, element_analysis
        ))
        lines.append("")

        # 四、适合的行业方向
        lines.append("四、适合的行业方向")
        lines.append(BaziAnalyzer._summary_industries(element_analysis))
        lines.append("")

        # 五、注意事项
        lines.append("五、注意事项")
        lines.append(BaziAnalyzer._summary_warnings(
            four_pillars, element_analysis, shensha, six_relations, gender
        ))

        return "\n".join(lines)

    @staticmethod
    def _summary_day_master(four_pillars: FourPillars,
                            element_analysis: ElementAnalysis) -> str:
        """日主旺衰与喜用神"""
        day_master = four_pillars.day_master
        day_element = element_analysis.day_master_element
        strength = element_analysis.day_master_strength
        month_branch = four_pillars.month.branch

        lines = []
        lines.append(
            f"日主为{day_master}（{day_element}五行），生于{month_branch}月，"
            f"日主{strength}。"
        )

        # 五行分布
        counts = element_analysis.counts
        count_str = "、".join(
            [f"{e}{c}" for e, c in counts.items() if c > 0]
        )
        lines.append(f"五行分布：{count_str}。")

        # 喜用神
        favorable = element_analysis.favorable_elements
        unfavorable = element_analysis.unfavorable_elements
        missing = element_analysis.missing_elements

        if favorable:
            lines.append(f"喜用神为{'、'.join(favorable)}，")
        if unfavorable:
            lines.append(f"忌神为{'、'.join(unfavorable)}，")
        if missing:
            lines.append(f"五行缺{'、'.join(missing)}，宜补之。")
        else:
            lines.append("五行俱全，无缺失。")

        return "".join(lines)

    @staticmethod
    def _summary_patterns(patterns: List[PatternInfo]) -> str:
        """格局分析"""
        if not patterns:
            return "未确定明显格局。"

        lines = []
        main_pattern = next((p for p in patterns if p.is_main), None)

        if main_pattern:
            lines.append(f"命主{main_pattern.name}。")
            if main_pattern.description:
                lines.append(main_pattern.description)

        # 辅助格局
        aux_patterns = [p for p in patterns if not p.is_main]
        if aux_patterns:
            aux_names = "、".join(p.name for p in aux_patterns)
            lines.append(f"兼论{aux_names}。")

        return "".join(lines)

    @staticmethod
    def _summary_luck_cycles(luck_cycles: List[LuckCycle],
                             element_analysis: ElementAnalysis) -> str:
        """一生运势概述"""
        if not luck_cycles:
            return "大运未排。"

        favorable = set(element_analysis.favorable_elements)
        unfavorable = set(element_analysis.unfavorable_elements)
        lines = []

        # 分早年、中年、晚年
        total = len(luck_cycles)
        early = luck_cycles[:max(2, total // 4)]
        middle = luck_cycles[max(2, total // 4):max(2, total * 3 // 4)]
        late = luck_cycles[max(2, total * 3 // 4):]

        # 早年
        early_desc = BaziAnalyzer._analyze_luck_period("早年", early, favorable, unfavorable)
        lines.append(early_desc)

        # 中年
        middle_desc = BaziAnalyzer._analyze_luck_period("中年", middle, favorable, unfavorable)
        lines.append(middle_desc)

        # 晚年
        late_desc = BaziAnalyzer._analyze_luck_period("晚年", late, favorable, unfavorable)
        lines.append(late_desc)

        return "".join(lines)

    @staticmethod
    def _analyze_luck_period(period_name: str, cycles: List[LuckCycle],
                             favorable: set, unfavorable: set) -> str:
        """分析某段大运"""
        if not cycles:
            return f"{period_name}无大运数据。"

        good = []
        bad = []

        for lc in cycles:
            stem_element = STEM_ELEMENTS[lc.stem]
            if stem_element in favorable:
                good.append(f"{lc.ganzhi}（{lc.start_age}-{lc.end_age}岁）")
            elif stem_element in unfavorable:
                bad.append(f"{lc.ganzhi}（{lc.start_age}-{lc.end_age}岁）")

        parts = [f"{period_name}（{cycles[0].start_age}-{cycles[-1].end_age}岁）："]

        if good:
            parts.append(f"行运至{'、'.join(good)}，为喜用神运，运势顺遂。")
        if bad:
            parts.append(f"行运至{'、'.join(bad)}，为忌神运，宜谨慎守成。")
        if not good and not bad:
            parts.append("运势平稳，无大起大落。")

        return "".join(parts)

    @staticmethod
    def _summary_industries(element_analysis: ElementAnalysis) -> str:
        """适合的行业方向"""
        favorable = element_analysis.favorable_elements
        if not favorable:
            return "五行平衡，行业方向不限。"

        lines = []
        all_industries = []

        for elem in favorable:
            industries = BaziAnalyzer.ELEMENT_INDUSTRIES.get(elem, [])
            if industries:
                all_industries.extend(industries)
                lines.append(
                    f"宜从事与{elem}五行相关的行业："
                    f"{'、'.join(industries[:5])}等。"
                )

        if all_industries:
            lines.append(
                f"总体宜从事{'、'.join(all_industries[:8])}等方向。"
            )

        return "".join(lines)

    @staticmethod
    def _summary_warnings(
        four_pillars: FourPillars,
        element_analysis: ElementAnalysis,
        shensha: List[ShenshaInfo],
        six_relations: dict,
        gender: str,
    ) -> str:
        """注意事项"""
        lines = []

        # 1. 五行缺失对应的健康注意
        missing = element_analysis.missing_elements
        if missing:
            for elem in missing:
                parts = BaziAnalyzer.ELEMENT_BODY_PARTS.get(elem, [])
                if parts:
                    lines.append(
                        f"五行缺{elem}，需注意{'、'.join(parts)}方面的健康。"
                    )

        # 2. 忌神对应的健康注意
        unfavorable = element_analysis.unfavorable_elements
        for elem in unfavorable:
            parts = BaziAnalyzer.ELEMENT_BODY_PARTS.get(elem, [])
            if parts and elem not in missing:
                lines.append(
                    f"{elem}为忌神，需注意{'、'.join(parts)}方面的保养。"
                )

        # 3. 凶煞提醒
        evil_stars = [s for s in shensha if s.type == "凶煞"]
        if evil_stars:
            evil_names = list(set(s.name for s in evil_stars))
            lines.append(
                f"命带{'、'.join(evil_names[:5])}，"
                f"行事宜谨慎，注意防范意外与是非。"
            )

        # 4. 六亲提醒
        for group, info in six_relations.items():
            stars = info.get("stars", [])
            if not stars:
                lines.append(f"{group}缘薄，宜多用心经营{group}关系。")

        # 5. 羊刃提醒
        has_yangren = any(s.name == "羊刃" for s in shensha)
        if has_yangren:
            lines.append("命带羊刃，性格刚强，需注意控制脾气，防血光之灾。")

        # 6. 桃花提醒
        has_taohua = any(s.name == "桃花" for s in shensha)
        if has_taohua:
            lines.append("命带桃花，异性缘佳，需注意感情纠纷。")

        if not lines:
            lines.append("命局平和，无特别注意事项，顺其自然即可。")

        return "".join(lines)
