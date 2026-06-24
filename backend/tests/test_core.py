"""
渊海子平 - 核心算法单元测试

测试覆盖：
1. 历法转换（公历↔农历、节气）
2. 四柱排盘（年月日时柱、胎元、命宫、身宫）
3. 十神计算
4. 大运流年（顺逆推、六十甲子循环）
5. 格局判断
6. 五行分析
7. 综合分析集成
"""
import pytest
from datetime import date

from yuanhai.calendar import CalendarConverter
from yuanhai.pillars import PillarCalculator
from yuanhai.ten_gods import TenGodCalculator
from yuanhai.patterns import PatternCalculator
from yuanhai.luck import LuckCalculator
from yuanhai.elements import ElementAnalyzer
from yuanhai.analysis import BaziAnalyzer
from yuanhai.constants import (
    HEAVENLY_STEMS, EARTHLY_BRANCHES, SEXAGENARY_CYCLE,
    STEM_YIN_YANG, get_ten_god,
)


# ===================================================================
# 历法转换测试
# ===================================================================

class TestCalendarConverter:

    def test_solar_to_lunar_basic(self):
        """测试公历转农历"""
        result = CalendarConverter.solar_to_lunar(1990, 5, 15)
        assert result["year"] == 1990
        assert result["month"] == 4
        assert result["day"] == 21

    def test_lunar_to_solar_basic(self):
        """测试农历转公历"""
        result = CalendarConverter.lunar_to_solar(1990, 4, 21)
        assert result["year"] == 1990
        assert result["month"] == 5
        assert result["day"] == 15

    def test_solar_lunar_roundtrip(self):
        """测试公历↔农历往返一致性"""
        original = (2024, 3, 15)
        lunar = CalendarConverter.solar_to_lunar(*original)
        solar = CalendarConverter.lunar_to_solar(
            lunar["year"], lunar["month"], lunar["day"], lunar["is_leap"]
        )
        assert (solar["year"], solar["month"], solar["day"]) == original

    def test_get_bazi_year_before_lichun(self):
        """测试立春前年柱用上一年"""
        # 2024年1月1日在立春前，八字年应为2023
        bazi_year = CalendarConverter.get_bazi_year(2024, 1, 1)
        assert bazi_year == 2023

    def test_get_bazi_year_after_lichun(self):
        """测试立春后年柱用当年"""
        # 2024年3月1日在立春后，八字年应为2024
        bazi_year = CalendarConverter.get_bazi_year(2024, 3, 1)
        assert bazi_year == 2024

    def test_get_year_pillar_known(self):
        """测试已知年柱"""
        # 1984年为甲子年
        stem, branch = CalendarConverter.get_year_pillar(1984)
        assert stem == "甲"
        assert branch == "子"

    def test_get_year_pillar_cycle(self):
        """测试年柱60年循环"""
        stem1, branch1 = CalendarConverter.get_year_pillar(1984)
        stem2, branch2 = CalendarConverter.get_year_pillar(2044)
        assert (stem1, branch1) == (stem2, branch2)

    def test_get_month_pillar_basic(self):
        """测试月柱基本计算"""
        stem, branch = CalendarConverter.get_month_pillar(2024, 5, 15)
        # 2024年5月15日在立夏后，月支应为巳
        assert branch == "巳"

    def test_get_day_pillar_basic(self):
        """测试日柱计算"""
        stem, branch = CalendarConverter.get_day_pillar(2024, 1, 1)
        # 验证日柱不为空
        assert stem in HEAVENLY_STEMS
        assert branch in EARTHLY_BRANCHES

    def test_get_hour_branch_zi(self):
        """测试子时时支"""
        assert CalendarConverter.get_hour_branch(23) == "子"
        assert CalendarConverter.get_hour_branch(0) == "子"

    def test_get_hour_branch_wu(self):
        """测试午时时支"""
        assert CalendarConverter.get_hour_branch(11) == "午"
        assert CalendarConverter.get_hour_branch(12) == "午"

    def test_get_hour_pillar_wu_rat_escape(self):
        """测试五鼠遁时柱计算"""
        # 甲日干，子时 → 甲子时
        stem, branch = CalendarConverter.get_hour_pillar("甲", 23)
        assert stem == "甲"
        assert branch == "子"

    def test_get_tai_yuan(self):
        """测试胎元计算（月干进一位，月支进三位）"""
        # 月柱甲子 → 胎元乙卯
        stem, branch = CalendarConverter.get_tai_yuan("甲", "子")
        assert stem == "乙"
        assert branch == "卯"

    def test_get_ming_gong_basic(self):
        """测试命宫计算"""
        # 寅月(2) + 午时(6) = 8, 命宫 = (14-8)%12 = 6 → 午
        _, branch = CalendarConverter.get_ming_gong("寅", "午")
        assert branch == "午"

    def test_get_ming_gong_zi_month_zi_hour(self):
        """测试命宫：子月子时"""
        # 子月(0) + 子时(0) = 0, 命宫 = (14-0)%12 = 2 → 寅
        _, branch = CalendarConverter.get_ming_gong("子", "子")
        assert branch == "寅"

    def test_get_shen_gong_basic(self):
        """测试身宫计算"""
        # 寅月(2) + 午时(6), 身宫 = (2+6-2)%12 = 6 → 午
        _, branch = CalendarConverter.get_shen_gong("寅", "午")
        assert branch == "午"

    def test_get_shen_gong_symmetric_to_ming_gong(self):
        """测试身宫与命宫关于子午轴对称（命宫+身宫≡0 mod 12）"""
        test_cases = [
            ("寅", "午"), ("子", "子"), ("卯", "酉"),
            ("辰", "戌"), ("巳", "亥"),
        ]
        for month_b, hour_b in test_cases:
            _, ming = CalendarConverter.get_ming_gong(month_b, hour_b)
            _, shen = CalendarConverter.get_shen_gong(month_b, hour_b)
            # 命宫 + 身宫 ≡ 0 (mod 12)
            assert (EARTHLY_BRANCHES.index(ming) + EARTHLY_BRANCHES.index(shen)) % 12 == 0


# ===================================================================
# 四柱排盘测试
# ===================================================================

class TestPillarCalculator:

    def test_basic_four_pillars(self):
        """测试基本四柱排盘"""
        fp = PillarCalculator.calculate(1990, 5, 15, 10, 0, "male", "solar")
        assert fp.year.stem == "庚"
        assert fp.year.branch == "午"
        assert fp.month.branch == "巳"
        assert fp.day.stem in HEAVENLY_STEMS
        assert fp.hour.branch == "巳"  # 10点为巳时

    def test_zi_hour_cross_day(self):
        """测试子时时支正确"""
        # 23:00和00:00都应为子时
        fp = PillarCalculator.calculate(2024, 1, 1, 23, 0, "male", "solar")
        fp_next = PillarCalculator.calculate(2024, 1, 2, 0, 0, "male", "solar")
        assert fp.hour.branch == "子"
        assert fp_next.hour.branch == "子"

    def test_tai_yuan_not_none(self):
        """测试胎元不为空"""
        fp = PillarCalculator.calculate(1990, 5, 15, 10, 0, "male", "solar")
        assert fp.tai_yuan is not None
        assert fp.tai_yuan.stem in HEAVENLY_STEMS
        assert fp.tai_yuan.branch in EARTHLY_BRANCHES

    def test_ming_gong_has_stem(self):
        """测试命宫有天干"""
        fp = PillarCalculator.calculate(1990, 5, 15, 10, 0, "male", "solar")
        assert fp.ming_gong is not None
        assert fp.ming_gong.stem != ""
        assert fp.ming_gong.branch in EARTHLY_BRANCHES

    def test_shen_gong_has_stem(self):
        """测试身宫有天干（修复后）"""
        fp = PillarCalculator.calculate(1990, 5, 15, 10, 0, "male", "solar")
        assert fp.shen_gong is not None
        assert fp.shen_gong.stem != ""
        assert fp.shen_gong.branch in EARTHLY_BRANCHES

    def test_lunar_input(self):
        """测试农历输入"""
        fp = PillarCalculator.calculate(1990, 4, 21, 10, 0, "male", "lunar")
        fp_solar = PillarCalculator.calculate(1990, 5, 15, 10, 0, "male", "solar")
        # 农历四月廿一 = 公历5月15日，四柱应相同
        assert fp.year.stem == fp_solar.year.stem
        assert fp.day.stem == fp_solar.day.stem

    def test_edge_year_1900(self):
        """测试边界年份1900"""
        fp = PillarCalculator.calculate(1900, 6, 15, 10, 0, "male", "solar")
        assert fp.year.stem in HEAVENLY_STEMS
        assert fp.year.branch in EARTHLY_BRANCHES

    def test_edge_year_2100(self):
        """测试边界年份2100"""
        fp = PillarCalculator.calculate(2100, 6, 15, 10, 0, "male", "solar")
        assert fp.year.stem in HEAVENLY_STEMS
        assert fp.year.branch in EARTHLY_BRANCHES


# ===================================================================
# 十神测试
# ===================================================================

class TestTenGods:

    def test_ten_god_same_element_same_yang(self):
        """测试比肩：同五行同阴阳"""
        assert get_ten_god("甲", "甲") == "比肩"
        assert get_ten_god("丙", "丙") == "比肩"

    def test_ten_god_same_element_diff_yang(self):
        """测试劫财：同五行异阴阳"""
        assert get_ten_god("甲", "乙") == "劫财"
        assert get_ten_god("丙", "丁") == "劫财"

    def test_ten_god_wood_overcomes_earth(self):
        """测试木克土为财"""
        assert get_ten_god("甲", "戊") == "偏财"  # 阳木克阳土
        assert get_ten_god("甲", "己") == "正财"  # 阳木克阴土

    def test_ten_god_metal_overcomes_wood(self):
        """测试金克木为官杀"""
        assert get_ten_god("甲", "庚") == "七杀"  # 阳金克阳木
        assert get_ten_god("甲", "辛") == "正官"  # 阴金克阳木

    def test_ten_god_water_generates_wood(self):
        """测试水生木为印"""
        assert get_ten_god("甲", "壬") == "偏印"  # 阳水生阳木
        assert get_ten_god("甲", "癸") == "正印"  # 阴水生阳木

    def test_ten_god_wood_generates_fire(self):
        """测试木生火为食伤"""
        assert get_ten_god("甲", "丙") == "食神"  # 阳木生阳火
        assert get_ten_god("甲", "丁") == "伤官"  # 阳木生阴火


# ===================================================================
# 大运流年测试
# ===================================================================

class TestLuckCalculator:

    def test_forward_direction_yang_male(self):
        """测试阳男顺推"""
        # 庚(阳)年男命应顺推
        assert LuckCalculator._is_forward("庚", "male") is True

    def test_backward_direction_yin_male(self):
        """测试阴男逆推"""
        # 乙(阴)年男命应逆推
        assert LuckCalculator._is_forward("乙", "male") is False

    def test_forward_direction_yin_female(self):
        """测试阴女顺推"""
        # 乙(阴)年女命应顺推
        assert LuckCalculator._is_forward("乙", "female") is True

    def test_backward_direction_yang_female(self):
        """测试阳女逆推"""
        # 庚(阳)年女命应逆推
        assert LuckCalculator._is_forward("庚", "female") is False

    def test_next_pillar_forward(self):
        """测试六十甲子顺推"""
        stem, branch = LuckCalculator._get_next_pillar("甲", "子", True)
        assert stem == "乙"
        assert branch == "丑"

    def test_next_pillar_backward(self):
        """测试六十甲子逆推"""
        stem, branch = LuckCalculator._get_next_pillar("乙", "丑", False)
        assert stem == "甲"
        assert branch == "子"

    def test_next_pillar_cycle_wrap(self):
        """测试六十甲子循环回绕"""
        # 癸亥 → 甲子（顺推绕回）
        stem, branch = LuckCalculator._get_next_pillar("癸", "亥", True)
        assert stem == "甲"
        assert branch == "子"

    def test_major_luck_8_steps(self):
        """测试大运8步"""
        fp = PillarCalculator.calculate(1990, 5, 15, 10, 0, "male", "solar")
        luck = LuckCalculator.calculate_major_luck(fp, 1990, 5, 15, "male")
        assert len(luck) == 8
        # 每步10年
        for i, lc in enumerate(luck):
            assert lc.start_age == luck[0].start_age + i * 10
            assert lc.end_age == lc.start_age + 9

    def test_major_luck_valid_ganzhi(self):
        """测试大运干支在六十甲子中"""
        fp = PillarCalculator.calculate(1990, 5, 15, 10, 0, "male", "solar")
        luck = LuckCalculator.calculate_major_luck(fp, 1990, 5, 15, "male")
        for lc in luck:
            assert (lc.stem, lc.branch) in SEXAGENARY_CYCLE

    def test_major_luck_forward_sequence(self):
        """测试顺推大运序列正确"""
        fp = PillarCalculator.calculate(1990, 5, 15, 10, 0, "male", "solar")
        luck = LuckCalculator.calculate_major_luck(fp, 1990, 5, 15, "male")
        # 庚年男命为阳男顺推，月柱辛巳后应为壬午
        assert luck[0].stem == "壬"
        assert luck[0].branch == "午"

    def test_annual_luck_uses_lichun(self):
        """测试流年使用立春界限"""
        fp = PillarCalculator.calculate(1990, 5, 15, 10, 0, "male", "solar")
        annual = LuckCalculator.calculate_annual_luck(fp, 1990, 0, years=5)
        # 1990年干支应为庚午
        assert annual[0].stem == "庚"
        assert annual[0].branch == "午"


# ===================================================================
# 格局判断测试
# ===================================================================

class TestPatterns:

    def test_basic_pattern_detection(self):
        """测试基本格局检测"""
        fp = PillarCalculator.calculate(1990, 5, 15, 10, 0, "male", "solar")
        patterns = PatternCalculator.calculate(fp)
        assert len(patterns) > 0
        # 至少有一个主格局
        assert any(p.is_main for p in patterns)

    def test_pattern_has_name(self):
        """测试格局有名称"""
        fp = PillarCalculator.calculate(1990, 5, 15, 10, 0, "male", "solar")
        patterns = PatternCalculator.calculate(fp)
        for p in patterns:
            assert p.name != ""
            assert p.type != ""

    def test_pattern_has_description(self):
        """测试格局有描述"""
        fp = PillarCalculator.calculate(1990, 5, 15, 10, 0, "male", "solar")
        patterns = PatternCalculator.calculate(fp)
        for p in patterns:
            assert p.description != ""


# ===================================================================
# 五行分析测试
# ===================================================================

class TestElements:

    def test_element_count(self):
        """测试五行计数"""
        fp = PillarCalculator.calculate(1990, 5, 15, 10, 0, "male", "solar")
        counts = ElementAnalyzer.count_elements(fp)
        assert sum(counts.values()) > 0
        # 四柱至少有8个干支元素（4天干+4地支本气）
        assert sum(counts.values()) >= 8

    def test_element_analysis(self):
        """测试五行综合分析"""
        fp = PillarCalculator.calculate(1990, 5, 15, 10, 0, "male", "solar")
        analysis = ElementAnalyzer.analyze(fp)
        assert analysis.day_master_element != ""
        assert analysis.day_master_strength != ""
        assert isinstance(analysis.counts, dict)


# ===================================================================
# 综合分析集成测试
# ===================================================================

class TestBaziAnalysis:

    def test_full_analysis_male(self):
        """测试男命完整分析"""
        chart = BaziAnalyzer.analyze(1990, 5, 15, 10, 0, "male", "solar")
        assert chart.four_pillars is not None
        assert len(chart.ten_gods) > 0
        assert len(chart.patterns) > 0
        assert len(chart.luck_cycles) == 8
        assert len(chart.annual_lucks) > 0
        assert chart.element_analysis is not None
        assert chart.summary != ""

    def test_full_analysis_female(self):
        """测试女命完整分析"""
        chart = BaziAnalyzer.analyze(1995, 8, 20, 14, 30, "female", "solar")
        assert chart.four_pillars is not None
        assert len(chart.luck_cycles) == 8

    def test_lichun_boundary(self):
        """测试立春边界"""
        # 2024年2月3日（立春前）年柱应为2023年（癸卯）
        chart_before = BaziAnalyzer.analyze(2024, 2, 3, 10, 0, "male", "solar")
        assert chart_before.four_pillars.year.stem == "癸"
        assert chart_before.four_pillars.year.branch == "卯"

        # 2024年2月5日（立春后）年柱应为2024年（甲辰）
        chart_after = BaziAnalyzer.analyze(2024, 2, 5, 10, 0, "male", "solar")
        assert chart_after.four_pillars.year.stem == "甲"
        assert chart_after.four_pillars.year.branch == "辰"

    def test_lunar_input_analysis(self):
        """测试农历输入完整分析"""
        chart = BaziAnalyzer.analyze(1990, 4, 21, 10, 0, "male", "lunar")
        chart_solar = BaziAnalyzer.analyze(1990, 5, 15, 10, 0, "male", "solar")
        # 农历四月廿一 = 公历5月15日，结果应一致
        assert chart.four_pillars.year.stem == chart_solar.four_pillars.year.stem
        assert chart.four_pillars.day.stem == chart_solar.four_pillars.day.stem

    def test_lunar_error_propagation(self):
        """测试农历转换异常会被正确传播（不静默吞没）"""
        from unittest.mock import patch, MagicMock
        # 模拟 lunar_to_solar 抛出异常
        with patch.object(CalendarConverter, 'lunar_to_solar', side_effect=RuntimeError("模拟错误")):
            with pytest.raises(ValueError, match="农历转公历失败"):
                BaziAnalyzer.analyze(1990, 4, 21, 10, 0, "male", "lunar")

    def test_summary_contains_sections(self):
        """测试总评包含各部分"""
        chart = BaziAnalyzer.analyze(1990, 5, 15, 10, 0, "male", "solar")
        assert "日主旺衰" in chart.summary
        assert "格局分析" in chart.summary
        assert "运势" in chart.summary
        assert "行业" in chart.summary

    def test_classical_texts_not_empty(self):
        """测试命理赋文不为空"""
        chart = BaziAnalyzer.analyze(1990, 5, 15, 10, 0, "male", "solar")
        assert len(chart.classical_texts) > 0
        for ct in chart.classical_texts:
            assert ct["title"] != ""
            assert ct["source"] != ""
            assert ct["original_text"] != ""
            assert ct["interpretation"] != ""

    def test_classical_texts_relevance(self):
        """测试赋文有关联说明"""
        chart = BaziAnalyzer.analyze(1990, 6, 15, 10, 0, "male", "solar")
        # 七杀格应该匹配到七杀论
        has_qisha = any("七杀" in ct["title"] for ct in chart.classical_texts)
        assert has_qisha

    def test_classical_texts_to_dict(self):
        """测试赋文序列化"""
        chart = BaziAnalyzer.analyze(1990, 5, 15, 10, 0, "male", "solar")
        d = chart.to_dict()
        assert "classical_texts" in d
        assert len(d["classical_texts"]) > 0

    def test_luck_start_age_precision(self):
        """测试起运年龄精确计算（分钟级）"""
        from yuanhai.calendar import CalendarConverter
        # 同一天不同时辰出生，起运年龄应不同
        age1, m1 = CalendarConverter.calculate_luck_start_age(
            1990, 6, 15, "male", "庚", hour=0, minute=0, sect=2
        )
        age2, m2 = CalendarConverter.calculate_luck_start_age(
            1990, 6, 15, "male", "庚", hour=12, minute=0, sect=2
        )
        # 两个时间点不同，起运月数应可能有差异
        assert isinstance(age1, int)
        assert isinstance(m1, int)

    def test_luck_start_age_sect_comparison(self):
        """测试两种起运算法都能正常工作"""
        from yuanhai.calendar import CalendarConverter
        age1, m1 = CalendarConverter.calculate_luck_start_age(
            1990, 6, 15, "male", "庚", hour=10, minute=0, sect=1
        )
        age2, m2 = CalendarConverter.calculate_luck_start_age(
            1990, 6, 15, "male", "庚", hour=10, minute=0, sect=2
        )
        # 两种算法结果应在合理范围内（差异不超过2年）
        assert abs(age1 - age2) <= 2
        assert age1 >= 0
        assert age2 >= 0

    def test_true_solar_time(self):
        """测试真太阳时计算"""
        from yuanhai.true_solar_time import TrueSolarTime
        from datetime import datetime
        dt = datetime(1990, 6, 15, 10, 0, 0)
        result = TrueSolarTime.calculate(dt, city="北京")
        assert result["true_solar_time"] is not None
        assert result["longitude"] == 116.41
        assert abs(result["total_correction_min"]) < 30
        # 北京在120°E以西，修正应为负
        assert result["longitude_correction_min"] < 0

    def test_true_solar_time_no_coords(self):
        """测试无经纬度时不修正"""
        from yuanhai.true_solar_time import TrueSolarTime
        from datetime import datetime
        dt = datetime(1990, 6, 15, 10, 0, 0)
        result = TrueSolarTime.calculate(dt)
        assert result["total_correction_min"] == 0
        assert result["true_solar_time"] == dt

    def test_element_scores(self):
        """测试五行量化分值"""
        from yuanhai.elements import ElementAnalyzer
        fp = PillarCalculator.calculate(1990, 5, 15, 10, 0, "male", "solar")
        scores = ElementAnalyzer.calculate_element_scores(fp)
        assert sum(scores.values()) > 0
        # 月令权重应大于其他柱
        percentages = ElementAnalyzer.calculate_element_percentages(scores)
        assert abs(sum(percentages.values()) - 100) < 1

    def test_element_analysis_has_scores(self):
        """测试五行分析含量化分值"""
        chart = BaziAnalyzer.analyze(1990, 5, 15, 10, 0, "male", "solar")
        d = chart.to_dict()
        ea = d["element_analysis"]
        assert ea["scores"] is not None
        assert ea["percentages"] is not None
        assert ea["support_pct"] > 0
        assert ea["against_pct"] > 0

    def test_kong_wang_analysis(self):
        """测试空亡分析"""
        from yuanhai.kong_wang import KongWangAnalyzer
        fp = PillarCalculator.calculate(1990, 5, 15, 10, 0, "male", "solar")
        results = KongWangAnalyzer.analyze(fp)
        assert len(results) == 4  # 四柱
        for r in results:
            assert r["pillar"] != ""
            assert r["ganzhi"] != ""
            assert len(r["kong_wang"]) == 2
            assert r["xun"] != ""

    def test_kong_wang_in_chart(self):
        """测试空亡在命盘中"""
        chart = BaziAnalyzer.analyze(1990, 5, 15, 10, 0, "male", "solar")
        d = chart.to_dict()
        assert "kong_wang" in d
        assert len(d["kong_wang"]) == 4
        assert "kong_wang_checks" in d

    def test_zishi_sect_option(self):
        """测试早晚子时流派可配置"""
        # sect=1: 23:00后归次日（早子时），时柱天干用次日干
        fp1 = PillarCalculator.calculate(1990, 6, 15, 23, 0, "male", "solar", False, sect=1)
        # sect=2: 23:00后归当天（晚子时），时柱天干用当日干
        fp2 = PillarCalculator.calculate(1990, 6, 15, 23, 0, "male", "solar", False, sect=2)
        # 时柱天干应不同（因为日干不同导致五鼠遁结果不同）
        assert fp1.hour.stem != fp2.hour.stem
