"""
渊海子平 - 四柱排盘模块
根据出生年月日时计算年月日时四柱
"""
from typing import Optional
from yuanhai.constants import (
    HEAVENLY_STEMS, EARTHLY_BRANCHES,
    MONTH_PILLAR_TABLE, HOUR_PILLAR_TABLE,
)
from yuanhai.calendar import CalendarConverter
from yuanhai.models import Pillar, FourPillars, Gender, CalendarType


class PillarCalculator:
    """四柱排盘计算器"""

    @staticmethod
    def calculate(
        year: int, month: int, day: int,
        hour: int, minute: int = 0,
        gender: str = "male",
        calendar_type: str = "solar",
        is_leap: bool = False,
        sect: int = 1,
    ) -> FourPillars:
        """
        计算四柱八字

        Args:
            year: 年
            month: 月
            day: 日
            hour: 时（24小时制）
            minute: 分
            gender: 性别 male/female
            calendar_type: 历法类型 solar/lunar
            is_leap: 是否闰月（仅农历有效）
            sect: 早晚子时流派
                  sect=1: 23:00后归次日（早子时，默认）
                  sect=2: 23:00后仍归当天（晚子时）
        """
        # 如果是农历，先转换为公历
        if calendar_type == "lunar":
            solar = CalendarConverter.lunar_to_solar(year, month, day, is_leap)
            year, month, day = solar["year"], solar["month"], solar["day"]

        # 计算年柱（以立春为界）
        bazi_year = CalendarConverter.get_bazi_year(year, month, day)
        year_stem, year_branch = CalendarConverter.get_year_pillar(bazi_year)
        year_pillar = Pillar(stem=year_stem, branch=year_branch, position="年柱")

        # 计算月柱
        month_stem, month_branch = CalendarConverter.get_month_pillar(year, month, day)
        month_pillar = Pillar(stem=month_stem, branch=month_branch, position="月柱")

        # 计算日柱
        day_stem, day_branch = CalendarConverter.get_day_pillar(year, month, day)
        day_pillar = Pillar(stem=day_stem, branch=day_branch, position="日柱")

        # 计算时柱
        # 处理子时跨日问题
        actual_day_stem = day_stem
        actual_day_branch = day_branch
        if hour >= 23 and sect == 1:
            # sect=1: 23:00后为次日的早子时，日柱应为次日
            from datetime import date as _date, timedelta as _td
            next_date = _date(year, month, day) + _td(days=1)
            actual_day_stem, actual_day_branch = CalendarConverter.get_day_pillar(
                next_date.year, next_date.month, next_date.day
            )
        # sect=2: 23:00后仍归当天（晚子时），日柱不变

        hour_stem, hour_branch = CalendarConverter.get_hour_pillar(
            actual_day_stem, hour, minute
        )
        hour_pillar = Pillar(stem=hour_stem, branch=hour_branch, position="时柱")

        # 计算胎元
        tai_yuan = None
        try:
            tai_stem, tai_branch = CalendarConverter.get_tai_yuan(month_stem, month_branch)
            tai_yuan = Pillar(stem=tai_stem, branch=tai_branch, position="胎元")
        except Exception:
            pass

        # 计算命宫
        ming_gong = None
        try:
            _, gong_branch = CalendarConverter.get_ming_gong(month_branch, hour_branch)
            # 命宫天干用年干五虎遁推算
            gong_stem = PillarCalculator._calc_gong_stem(year_stem, gong_branch)
            ming_gong = Pillar(stem=gong_stem, branch=gong_branch, position="命宫")
        except Exception:
            pass

        # 计算身宫
        shen_gong = None
        try:
            _, shen_branch = CalendarConverter.get_shen_gong(month_branch, hour_branch)
            # 身宫天干同样用年干五虎遁推算
            shen_stem = PillarCalculator._calc_gong_stem(year_stem, shen_branch)
            shen_gong = Pillar(stem=shen_stem, branch=shen_branch, position="身宫")
        except Exception:
            pass

        return FourPillars(
            year=year_pillar,
            month=month_pillar,
            day=day_pillar,
            hour=hour_pillar,
            tai_yuan=tai_yuan,
            ming_gong=ming_gong,
            shen_gong=shen_gong,
        )

    @staticmethod
    def _calc_gong_stem(year_stem: str, gong_branch: str) -> str:
        """计算宫位天干（五虎遁），命宫身宫通用"""
        from yuanhai.constants import BRANCH_MONTHS
        month_num = BRANCH_MONTHS.get(gong_branch, 1)
        month_pillars = MONTH_PILLAR_TABLE[year_stem]
        ganzhi = month_pillars[month_num - 1]
        return ganzhi[0]
