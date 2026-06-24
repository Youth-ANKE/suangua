"""
渊海子平 - 大运流年模块
基于《渊海子平》论行大运法计算大运和流年

论行大运法核心规则：
1. 大运顺逆：阳男阴女从月柱顺推，阴男阳女从月柱逆推
2. 起运年龄：从出生日到下一个/上一个"节"的天数，3天=1年
3. 每步大运管10年
4. 流年以立春为年界，逐年推算干支
"""
from typing import List, Tuple, Union
from yuanhai.constants import (
    SEXAGENARY_CYCLE,
    STEM_YIN_YANG,
    get_ten_god,
)
from yuanhai.models import LuckCycle, AnnualLuck, FourPillars, Gender
from yuanhai.calendar import CalendarConverter


class LuckCalculator:
    """大运流年计算器，基于《渊海子平》论行大运法"""

    # 大运步数（每步10年，8步共80年）
    MAJOR_LUCK_STEPS = 8
    # 每步大运管运年数
    YEARS_PER_CYCLE = 10

    # ============================================================
    # 内部辅助方法
    # ============================================================

    @staticmethod
    def _normalize_gender(gender: Union[str, Gender]) -> str:
        """统一性别参数为字符串 'male'/'female'"""
        if isinstance(gender, Gender):
            return gender.value
        return str(gender).lower()

    @staticmethod
    def _is_forward(year_stem: str, gender: str) -> bool:
        """
        判断大运顺逆推方向

        阳男阴女：顺推（forward=True）
        阴男阳女：逆推（forward=False）

        Args:
            year_stem: 年柱天干
            gender: 性别 'male'/'female'

        Returns:
            True=顺推, False=逆推
        """
        is_male = gender == "male"
        year_stem_yin_yang = STEM_YIN_YANG[year_stem]
        # 阳男或阴女 → 顺推
        return (is_male and year_stem_yin_yang == "阳") or \
               (not is_male and year_stem_yin_yang == "阴")

    @staticmethod
    def _get_next_pillar(stem: str, branch: str, forward: bool) -> Tuple[str, str]:
        """
        从当前干支获取下一柱干支

        在六十甲子中顺推或逆推一位。
        顺推：甲子→乙丑→丙寅→...
        逆推：甲子→癸亥→壬戌→...

        Args:
            stem: 当前天干
            branch: 当前地支
            forward: True=顺推, False=逆推

        Returns:
            (下一柱天干, 下一柱地支)
        """
        current_idx = SEXAGENARY_CYCLE.index((stem, branch))
        if forward:
            next_idx = (current_idx + 1) % 60
        else:
            next_idx = (current_idx - 1) % 60
        return SEXAGENARY_CYCLE[next_idx]

    @staticmethod
    def _get_year_stem(birth_year: int, birth_month: int, birth_day: int) -> str:
        """
        获取八字年柱天干（以立春为界）

        立春前出生者，年柱用上一年。
        """
        bazi_year = CalendarConverter.get_bazi_year(birth_year, birth_month, birth_day)
        year_stem, _ = CalendarConverter.get_year_pillar(bazi_year)
        return year_stem

    # ============================================================
    # 公开接口
    # ============================================================

    @staticmethod
    def calculate_major_luck(
        four_pillars: FourPillars,
        birth_year: int,
        birth_month: int,
        birth_day: int,
        gender: Union[str, Gender],
        birth_hour: int = 12,
        birth_minute: int = 0,
        sect: int = 2,
    ) -> List[LuckCycle]:
        """
        计算大运（论行大运法）

        算法步骤：
        1. 根据年干阴阳和性别确定顺逆推方向
        2. 计算起运年龄：从出生时刻到下一个/上一个"节"的精确时间差
           sect=1: 传统时辰法（3天=1年，1时辰=10天）
           sect=2: 精确分钟法（3天=1年，精确到分钟折算）
        3. 每步大运管10年，计算8步（共80年）
        4. 每步大运计算十神（以日干论大运天干）
        """
        gender_str = LuckCalculator._normalize_gender(gender)
        day_master = four_pillars.day_master
        month_stem = four_pillars.month.stem
        month_branch = four_pillars.month.branch

        year_stem = LuckCalculator._get_year_stem(birth_year, birth_month, birth_day)
        forward = LuckCalculator._is_forward(year_stem, gender_str)

        # 计算起运年龄（精确到分钟）
        start_age, start_months = CalendarConverter.calculate_luck_start_age(
            birth_year, birth_month, birth_day, gender_str, year_stem,
            birth_hour, birth_minute, sect
        )

        # 从月柱开始，顺推或逆推生成8步大运
        luck_cycles: List[LuckCycle] = []
        current_stem = month_stem
        current_branch = month_branch

        for i in range(LuckCalculator.MAJOR_LUCK_STEPS):
            # 从当前柱推进一步，得到下一步大运干支
            current_stem, current_branch = LuckCalculator._get_next_pillar(
                current_stem, current_branch, forward
            )

            # 计算该步大运的起止年龄（每步10年）
            cycle_start_age = start_age + i * LuckCalculator.YEARS_PER_CYCLE
            cycle_end_age = cycle_start_age + LuckCalculator.YEARS_PER_CYCLE - 1

            # 计算起止年份
            cycle_start_year = birth_year + cycle_start_age
            cycle_end_year = birth_year + cycle_end_age

            # 计算十神（以日干论大运天干）
            ten_god = get_ten_god(day_master, current_stem)

            luck_cycles.append(LuckCycle(
                stem=current_stem,
                branch=current_branch,
                start_age=cycle_start_age,
                end_age=cycle_end_age,
                start_year=cycle_start_year,
                end_year=cycle_end_year,
                ten_god=ten_god,
            ))

        return luck_cycles

    @staticmethod
    def calculate_annual_luck(
        four_pillars: FourPillars,
        birth_year: int,
        start_age: int,
        years: int = 80,
    ) -> List[AnnualLuck]:
        """
        计算流年干支和十神

        从起运年龄开始，逐年计算流年干支。
        年柱以立春为界（立春前属上一年）。

        Args:
            four_pillars: 四柱八字
            birth_year: 出生年（公历）
            start_age: 起运年龄
            years: 计算年数（默认80年）

        Returns:
            流年列表，每年包含年份、干支、年龄、十神
        """
        day_master = four_pillars.day_master
        annual_lucks: List[AnnualLuck] = []

        for i in range(years):
            age = start_age + i
            year = birth_year + age

            # 获取年柱干支（以立春为界）
            year_stem, year_branch = CalendarConverter.get_year_pillar(year)

            # 计算十神（以日干论流年天干）
            ten_god = get_ten_god(day_master, year_stem)

            annual_lucks.append(AnnualLuck(
                year=year,
                stem=year_stem,
                branch=year_branch,
                age=age,
                ten_god=ten_god,
            ))

        return annual_lucks

    @staticmethod
    def get_luck_start_age(
        four_pillars: FourPillars,
        birth_year: int,
        birth_month: int,
        birth_day: int,
        gender: Union[str, Gender],
    ) -> Tuple[int, int]:
        """
        获取起运年龄和月份

        起运年龄 = 从出生日到下一个/上一个"节"的天数 / 3
        余数转换为月份（1天=4个月）

        Args:
            four_pillars: 四柱八字
            birth_year: 出生年（公历）
            birth_month: 出生月（公历）
            birth_day: 出生日（公历）
            gender: 性别

        Returns:
            (起运岁数, 起运月数)
        """
        gender_str = LuckCalculator._normalize_gender(gender)
        year_stem = LuckCalculator._get_year_stem(birth_year, birth_month, birth_day)

        return CalendarConverter.calculate_luck_start_age(
            birth_year, birth_month, birth_day, gender_str, year_stem
        )

    @staticmethod
    def get_luck_direction(
        four_pillars: FourPillars,
        birth_year: int,
        birth_month: int,
        birth_day: int,
        gender: Union[str, Gender],
    ) -> str:
        """
        获取大运运行方向

        Args:
            four_pillars: 四柱八字
            birth_year: 出生年（公历）
            birth_month: 出生月（公历）
            birth_day: 出生日（公历）
            gender: 性别

        Returns:
            '顺行' 或 '逆行'
        """
        gender_str = LuckCalculator._normalize_gender(gender)
        year_stem = LuckCalculator._get_year_stem(birth_year, birth_month, birth_day)
        forward = LuckCalculator._is_forward(year_stem, gender_str)
        return "顺行" if forward else "逆行"
