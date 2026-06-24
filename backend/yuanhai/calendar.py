"""
渊海子平 - 历法转换模块
处理公历↔农历转换、节气计算、日期干支推算
"""
import sxtwl
from datetime import datetime, date, timedelta
from typing import Optional, Tuple
from yuanhai.constants import (
    HEAVENLY_STEMS, EARTHLY_BRANCHES, SEXAGENARY_CYCLE,
    SOLAR_TERMS, SOLAR_TERM_MONTH, JIE_QI,
)


class CalendarConverter:
    """历法转换器，基于寿星天文历(sxtwl)"""

    # 二十四节气对应的太阳黄经
    SOLAR_TERM_ANGLES = [
        315, 330, 345, 0, 15, 30,    # 春季节气
        45, 60, 75, 90, 105, 120,     # 夏季节气
        135, 150, 165, 180, 195, 210,  # 秋季节气
        225, 240, 255, 270, 285, 300,  # 冬季节气
    ]

    @staticmethod
    def solar_to_lunar(year: int, month: int, day: int) -> dict:
        """公历转农历"""
        day_obj = sxtwl.fromSolar(year, month, day)
        return {
            "year": day_obj.getLunarYear(),
            "month": day_obj.getLunarMonth(),
            "day": day_obj.getLunarDay(),
            "is_leap": day_obj.isLunarLeap(),
            "lunar_month_name": CalendarConverter._get_lunar_month_name(
                day_obj.getLunarMonth(), day_obj.isLunarLeap()
            ),
            "lunar_day_name": CalendarConverter._get_lunar_day_name(day_obj.getLunarDay()),
            "zodiac": CalendarConverter._get_zodiac(day_obj.getLunarYear()),
        }

    @staticmethod
    def lunar_to_solar(year: int, month: int, day: int, is_leap: bool = False) -> dict:
        """农历转公历"""
        day_obj = sxtwl.fromLunar(year, month, day, is_leap)
        return {
            "year": day_obj.getSolarYear(),
            "month": day_obj.getSolarMonth(),
            "day": day_obj.getSolarDay(),
        }

    @staticmethod
    def get_solar_term(year: int, month: int, day: int) -> Optional[str]:
        """获取某日对应的节气（如果是节气当天）"""
        day_obj = sxtwl.fromSolar(year, month, day)
        term = day_obj.getJieQi()
        if term is not None:
            # sxtwl 返回的节气索引
            # 0=冬至, 1=小寒, 2=大寒, 3=立春, 4=雨水, ...
            # 需要映射到我们的节气名称
            term_names = [
                "冬至", "小寒", "大寒", "立春", "雨水", "惊蛰",
                "春分", "清明", "谷雨", "立夏", "小满", "芒种",
                "夏至", "小暑", "大暑", "立秋", "处暑", "白露",
                "秋分", "寒露", "霜降", "立冬", "小雪", "大雪",
            ]
            if 0 <= term < len(term_names):
                return term_names[term]
        return None

    @staticmethod
    def get_current_month_branch(year: int, month: int, day: int) -> str:
        """
        根据公历日期确定月柱地支
        月柱以"节"为分界，不是公历月份
        优化：使用 sxtwl.getJieQiByYear 批量获取节气，避免逐日循环
        """
        target_date = date(year, month, day)

        # 获取当年和上一年的节气列表
        all_terms = []
        for y in [year - 1, year]:
            jq_list = sxtwl.getJieQiByYear(y)
            for item in jq_list:
                dd = sxtwl.JD2DD(item.jd)
                term_date = date(dd.Y, dd.M, dd.D)
                term_name = CalendarConverter._jq_index_to_name(item.jqIndex)
                if term_name and term_name in SOLAR_TERM_MONTH:
                    all_terms.append((term_date, term_name))

        # 找到目标日期之前最近的节
        all_terms.sort(key=lambda x: x[0])
        for term_date, term_name in reversed(all_terms):
            if term_date <= target_date:
                return SOLAR_TERM_MONTH[term_name]

        # 兜底
        month_branch_map = {
            2: "寅", 3: "卯", 4: "辰", 5: "巳", 6: "午",
            7: "未", 8: "申", 9: "酉", 10: "戌", 11: "亥",
            12: "子", 1: "丑",
        }
        return month_branch_map.get(month, "寅")

    @staticmethod
    def get_bazi_year(year: int, month: int, day: int) -> int:
        """
        获取八字年份（以立春为分界）
        立春前出生的人，年柱用上一年
        """
        # 获取当年的立春日期
        lichun = CalendarConverter._get_solar_term_date(year, "立春")
        if lichun is None:
            # 近似：立春通常在2月4日左右
            lichun = date(year, 2, 4)
        
        birth_date = date(year, month, day)
        if birth_date < lichun:
            return year - 1
        return year

    @staticmethod
    def _get_solar_term_date(year: int, term_name: str) -> Optional[date]:
        """获取某年某节气的日期"""
        term_map = {
            "冬至": 0, "小寒": 1, "大寒": 2, "立春": 3, "雨水": 4, "惊蛰": 5,
            "春分": 6, "清明": 7, "谷雨": 8, "立夏": 9, "小满": 10, "芒种": 11,
            "夏至": 12, "小暑": 13, "大暑": 14, "立秋": 15, "处暑": 16, "白露": 17,
            "秋分": 18, "寒露": 19, "霜降": 20, "立冬": 21, "小雪": 22, "大雪": 23,
        }

        if term_name not in term_map:
            return None

        target_idx = term_map[term_name]

        # getJieQiByYear 返回从当年立春到次年立春的25个节气信息
        jq_list = sxtwl.getJieQiByYear(year)
        for item in jq_list:
            if item.jqIndex == target_idx:
                dd = sxtwl.JD2DD(item.jd)
                return date(dd.Y, dd.M, dd.D)

        # 小寒、大寒在立春之前，可能在上一年的列表中
        prev_jq_list = sxtwl.getJieQiByYear(year - 1)
        for item in prev_jq_list:
            if item.jqIndex == target_idx:
                dd = sxtwl.JD2DD(item.jd)
                if dd.Y == year:
                    return date(dd.Y, dd.M, dd.D)

        return None

    @staticmethod
    def get_year_pillar(year: int) -> Tuple[str, str]:
        """计算年柱天干地支"""
        # 以立春为年界
        # 公元4年为甲子年
        # 天干: (year - 4) % 10
        # 地支: (year - 4) % 12
        stem_idx = (year - 4) % 10
        branch_idx = (year - 4) % 12
        return HEAVENLY_STEMS[stem_idx], EARTHLY_BRANCHES[branch_idx]

    @staticmethod
    def get_month_pillar(year: int, month: int, day: int) -> Tuple[str, str]:
        """计算月柱天干地支"""
        # 确定八字年份（以立春为界）
        bazi_year = CalendarConverter.get_bazi_year(year, month, day)
        
        # 获取年柱天干
        year_stem, _ = CalendarConverter.get_year_pillar(bazi_year)
        
        # 确定月支
        month_branch = CalendarConverter.get_current_month_branch(year, month, day)
        
        # 根据年干和月支确定月干（五虎遁元）
        from yuanhai.constants import MONTH_PILLAR_TABLE, BRANCH_MONTHS
        month_num = BRANCH_MONTHS[month_branch]  # 1-12
        
        month_pillars = MONTH_PILLAR_TABLE[year_stem]
        month_ganzhi = month_pillars[month_num - 1]
        
        return month_ganzhi[0], month_ganzhi[1]

    @staticmethod
    def get_day_pillar(year: int, month: int, day: int) -> Tuple[str, str]:
        """计算日柱天干地支"""
        # 使用sxtwl获取日干支
        day_obj = sxtwl.fromSolar(year, month, day)
        gz = day_obj.getDayGZ()
        # tg 为天干索引(0-9)，dz 为地支索引(0-11)
        return HEAVENLY_STEMS[gz.tg], EARTHLY_BRANCHES[gz.dz]

    @staticmethod
    def get_hour_branch(hour: int, minute: int = 0) -> str:
        """根据小时确定时支"""
        # 子时: 23:00-01:00 (跨日)
        # 丑时: 01:00-03:00
        # ...
        if hour == 23 or hour == 0:
            return "子"
        elif hour == 1 or hour == 2:
            return "丑"
        elif hour == 3 or hour == 4:
            return "寅"
        elif hour == 5 or hour == 6:
            return "卯"
        elif hour == 7 or hour == 8:
            return "辰"
        elif hour == 9 or hour == 10:
            return "巳"
        elif hour == 11 or hour == 12:
            return "午"
        elif hour == 13 or hour == 14:
            return "未"
        elif hour == 15 or hour == 16:
            return "申"
        elif hour == 17 or hour == 18:
            return "酉"
        elif hour == 19 or hour == 20:
            return "戌"
        elif hour == 21 or hour == 22:
            return "亥"
        return "子"

    @staticmethod
    def get_hour_pillar(day_stem: str, hour: int, minute: int = 0) -> Tuple[str, str]:
        """计算时柱天干地支"""
        from yuanhai.constants import HOUR_PILLAR_TABLE
        
        hour_branch = CalendarConverter.get_hour_branch(hour, minute)
        
        # 时支对应的索引 (子=0, 丑=1, ...)
        branch_idx = EARTHLY_BRANCHES.index(hour_branch)
        
        # 根据日干和时支确定时干（五鼠遁元）
        hour_pillars = HOUR_PILLAR_TABLE[day_stem]
        hour_ganzhi = hour_pillars[branch_idx]
        
        return hour_ganzhi[0], hour_ganzhi[1]

    @staticmethod
    def get_tai_yuan(month_stem: str, month_branch: str) -> Tuple[str, str]:
        """
        计算胎元
        胎元 = 月柱天干进一位 + 月柱地支进三位
        """
        stem_idx = HEAVENLY_STEMS.index(month_stem)
        branch_idx = EARTHLY_BRANCHES.index(month_branch)
        
        tai_stem = HEAVENLY_STEMS[(stem_idx + 1) % 10]
        tai_branch = EARTHLY_BRANCHES[(branch_idx + 3) % 12]
        
        return tai_stem, tai_branch

    @staticmethod
    def get_ming_gong(month_branch: str, hour_branch: str) -> Tuple[str, str]:
        """
        计算命宫
        
        传统算法：从子上起正月，逆数到生月，再从生月逆数到生时。
        
        公式（0-based索引，子=0）：
          命宫 = (14 - 月支 - 时支) % 12
        
        验证：
          寅月(2) + 午时(6) = 8, 命宫 = (14-8)%12 = 6 → 午
          子月(0) + 子时(0) = 0, 命宫 = (14-0)%12 = 2 → 寅
        """
        month_idx = EARTHLY_BRANCHES.index(month_branch)
        hour_idx = EARTHLY_BRANCHES.index(hour_branch)
        
        gong_idx = (14 - month_idx - hour_idx) % 12
        gong_branch = EARTHLY_BRANCHES[gong_idx]
        
        return "", gong_branch

    @staticmethod
    def get_shen_gong(month_branch: str, hour_branch: str) -> Tuple[str, str]:
        """
        计算身宫
        
        传统算法：从子上起正月，顺数到生月，再从生月顺数到生时。
        身宫与命宫关于子午轴对称（命宫+身宫≡0 mod 12）。
        
        公式（0-based索引，子=0）：
          身宫 = (月支 + 时支 - 2) % 12
        
        验证：
          寅月(2) + 午时(6), 身宫 = (2+6-2)%12 = 6 → 午
          子月(0) + 子时(0), 身宫 = (0+0-2)%12 = 10 → 戌
          命宫+身宫 = (14-m-h)+(m+h-2) = 12 ≡ 0 (mod 12) ✓
        """
        month_idx = EARTHLY_BRANCHES.index(month_branch)
        hour_idx = EARTHLY_BRANCHES.index(hour_branch)
        
        gong_idx = (month_idx + hour_idx - 2) % 12
        gong_branch = EARTHLY_BRANCHES[gong_idx]
        
        return "", gong_branch

    @staticmethod
    def calculate_luck_start_age(
        year: int, month: int, day: int,
        gender: str, year_stem: str,
        hour: int = 12, minute: int = 0,
        sect: int = 2,
    ) -> Tuple[int, int]:
        """
        计算起运年龄（精确版）

        阳男阴女顺推到下一个节，阴男阳女逆推到上一个节。
        时间差精确到分钟，按两种折算法计算：

        sect=1（传统时辰法）：
          3天=1年，1天=4个月，1时辰(2h)=10天
        sect=2（精确分钟法）：
          3天=1年，1天=4个月，1小时=10天/24≈0.417月，1分钟=10天/1440

        Args:
            year/month/day: 出生日期（公历）
            gender: 性别
            year_stem: 年柱天干
            hour/minute: 出生时分（用于精确计算时间差）
            sect: 1=传统时辰法, 2=精确分钟法

        Returns:
            (起运岁数, 起运月数)
        """
        from yuanhai.constants import STEM_YIN_YANG

        is_male = gender == "male"
        year_stem_yin_yang = STEM_YIN_YANG[year_stem]

        forward = (is_male and year_stem_yin_yang == "阳") or \
                  (not is_male and year_stem_yin_yang == "阴")

        # 出生时刻（精确到分钟）
        birth_dt = datetime(year, month, day, hour, minute, 0)

        if forward:
            term_dt = CalendarConverter._find_next_jie_dt(year, month, day, hour, minute)
            if term_dt is None:
                term_dt = birth_dt + timedelta(days=3)
            delta = term_dt - birth_dt
        else:
            term_dt = CalendarConverter._find_prev_jie_dt(year, month, day, hour, minute)
            if term_dt is None:
                term_dt = birth_dt - timedelta(days=3)
            delta = birth_dt - term_dt

        total_minutes = delta.total_seconds() / 60.0

        if sect == 1:
            # 传统时辰法：3天=1年
            total_days = delta.days
            remaining_seconds = delta.seconds
            # 1时辰=2小时=7200秒, 1时辰=10天(命理年龄)
            remaining_shichen = remaining_seconds / 7200.0
            # 3天=1年, 1天=4月, 1时辰=10天=10/30月
            start_age = total_days // 3
            remaining_days = total_days % 3
            start_months = int(remaining_days * 4 + remaining_shichen * (10.0 / 30.0))
            if start_months >= 12:
                start_age += start_months // 12
                start_months = start_months % 12
            return int(start_age), start_months
        else:
            # 精确分钟法：3天=1年=4320分钟
            minutes_per_year = 3 * 24 * 60  # 4320
            total_years = total_minutes / minutes_per_year
            start_age = int(total_years)
            remaining_minutes = total_minutes - start_age * minutes_per_year
            # 1年=12月, 余数折月
            start_months = int(remaining_minutes / (minutes_per_year / 12))
            return start_age, start_months

    @staticmethod
    def _jq_index_to_name(jq_idx: int) -> Optional[str]:
        """将 sxtwl 节气索引转为中文名称"""
        term_names = [
            "冬至", "小寒", "大寒", "立春", "雨水", "惊蛰",
            "春分", "清明", "谷雨", "立夏", "小满", "芒种",
            "夏至", "小暑", "大暑", "立秋", "处暑", "白露",
            "秋分", "寒露", "霜降", "立冬", "小雪", "大雪",
        ]
        if 0 <= jq_idx < len(term_names):
            return term_names[jq_idx]
        return None

    @staticmethod
    def _find_next_jie(year: int, month: int, day: int) -> Optional[date]:
        """找到出生日期之后的第一个节（非气）- 优化版"""
        target_date = date(year, month, day)
        all_terms = []
        for y in [year, year + 1]:
            jq_list = sxtwl.getJieQiByYear(y)
            for item in jq_list:
                dd = sxtwl.JD2DD(item.jd)
                term_date = date(dd.Y, dd.M, dd.D)
                term_name = CalendarConverter._jq_index_to_name(item.jqIndex)
                if term_name and term_name in JIE_QI:
                    all_terms.append(term_date)
        all_terms.sort()
        for term_date in all_terms:
            if term_date > target_date:
                return term_date
        return None

    @staticmethod
    def _find_prev_jie(year: int, month: int, day: int) -> Optional[date]:
        """找到出生日期之前的第一个节（非气）- 优化版"""
        target_date = date(year, month, day)
        all_terms = []
        for y in [year - 1, year]:
            jq_list = sxtwl.getJieQiByYear(y)
            for item in jq_list:
                dd = sxtwl.JD2DD(item.jd)
                term_date = date(dd.Y, dd.M, dd.D)
                term_name = CalendarConverter._jq_index_to_name(item.jqIndex)
                if term_name and term_name in JIE_QI:
                    all_terms.append(term_date)
        all_terms.sort(reverse=True)
        for term_date in all_terms:
            if term_date <= target_date:
                return term_date
        return None

    @staticmethod
    def _find_next_jie_dt(year: int, month: int, day: int,
                          hour: int = 12, minute: int = 0) -> Optional[datetime]:
        """
        找到出生时刻之后的第一个节（精确到分钟）

        利用 sxtwl 节气的精确时刻（含时分），而非仅取日期。
        """
        birth_dt = datetime(year, month, day, hour, minute, 0)
        all_terms = []
        for y in [year, year + 1]:
            jq_list = sxtwl.getJieQiByYear(y)
            for item in jq_list:
                dd = sxtwl.JD2DD(item.jd)
                term_name = CalendarConverter._jq_index_to_name(item.jqIndex)
                if term_name and term_name in JIE_QI:
                    term_dt = CalendarConverter._dd_to_datetime(dd)
                    all_terms.append(term_dt)
        all_terms.sort()
        for term_dt in all_terms:
            if term_dt > birth_dt:
                return term_dt
        return None

    @staticmethod
    def _find_prev_jie_dt(year: int, month: int, day: int,
                          hour: int = 12, minute: int = 0) -> Optional[datetime]:
        """
        找到出生时刻之前的第一个节（精确到分钟）

        利用 sxtwl 节气的精确时刻（含时分），而非仅取日期。
        """
        birth_dt = datetime(year, month, day, hour, minute, 0)
        all_terms = []
        for y in [year - 1, year]:
            jq_list = sxtwl.getJieQiByYear(y)
            for item in jq_list:
                dd = sxtwl.JD2DD(item.jd)
                term_name = CalendarConverter._jq_index_to_name(item.jqIndex)
                if term_name and term_name in JIE_QI:
                    term_dt = CalendarConverter._dd_to_datetime(dd)
                    all_terms.append(term_dt)
        all_terms.sort(reverse=True)
        for term_dt in all_terms:
            if term_dt <= birth_dt:
                return term_dt
        return None

    @staticmethod
    def _dd_to_datetime(dd) -> datetime:
        """将 sxtwl.JD2DD 返回的对象转为 datetime（精确到秒）"""
        return datetime(
            int(dd.Y), int(dd.M), int(dd.D),
            int(dd.h), int(dd.m), int(dd.s),
        )

    @staticmethod
    def _get_lunar_month_name(month: int, is_leap: bool) -> str:
        """获取农历月名"""
        month_names = ["正", "二", "三", "四", "五", "六",
                      "七", "八", "九", "十", "冬", "腊"]
        name = month_names[month - 1] if 1 <= month <= 12 else str(month)
        if is_leap:
            name = "闰" + name
        return name + "月"

    @staticmethod
    def _get_lunar_day_name(day: int) -> str:
        """获取农历日名"""
        day_names_10 = ["初", "十", "廿", "三"]
        day_names_1 = ["十", "一", "二", "三", "四", "五", "六", "七", "八", "九"]
        
        if day == 10:
            return "初十"
        elif day == 20:
            return "二十"
        elif day == 30:
            return "三十"
        elif day < 10:
            return "初" + day_names_1[day % 10]
        elif day < 20:
            return "十" + day_names_1[day % 10]
        elif day < 30:
            return "廿" + day_names_1[day % 10]
        return str(day)

    @staticmethod
    def _get_zodiac(lunar_year: int) -> str:
        """获取生肖"""
        from yuanhai.constants import BRANCH_ZODIAC
        branch_idx = (lunar_year - 4) % 12
        branch = EARTHLY_BRANCHES[branch_idx]
        return BRANCH_ZODIAC[branch]
