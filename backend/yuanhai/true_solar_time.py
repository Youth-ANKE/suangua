"""
渊海子平 - 真太阳时模块
实现经度修正 + 均时差（Equation of Time）的真太阳时计算

真太阳时 = 钟表时间 + 经度修正 + 均时差修正

原理：
1. 经度修正：每度差 4 分钟。标准子午线（如北京时间 120°E）与出生地经度之差，
   每差 1° = 4 分钟。东加西减。
2. 均时差（Equation of Time）：地球椭圆轨道+自转轴倾斜导致太阳日不均匀，
   全年偏差在 -14 ~ +16 分钟之间。使用 NOAA 近似公式计算。
"""
import math
from datetime import datetime, timedelta
from typing import Optional, Tuple


class TrueSolarTime:
    """真太阳时计算器"""

    # 常用城市经纬度
    CITY_COORDS = {
        "北京": (116.41, 39.90),
        "上海": (121.47, 31.23),
        "广州": (113.26, 23.13),
        "深圳": (114.06, 22.55),
        "成都": (104.07, 30.57),
        "重庆": (106.55, 29.56),
        "杭州": (120.16, 30.27),
        "南京": (118.78, 32.06),
        "武汉": (114.31, 30.60),
        "西安": (108.94, 34.34),
        "天津": (117.20, 39.13),
        "长沙": (112.94, 28.23),
        "苏州": (120.62, 31.32),
        "郑州": (113.62, 34.75),
        "青岛": (120.38, 36.07),
        "沈阳": (123.43, 41.80),
        "哈尔滨": (126.64, 45.75),
        "长春": (125.32, 43.82),
        "大连": (121.62, 38.91),
        "济南": (117.00, 36.65),
        "昆明": (102.83, 24.88),
        "贵阳": (106.63, 26.65),
        "南宁": (108.37, 22.82),
        "兰州": (103.83, 36.06),
        "太原": (112.55, 37.87),
        "合肥": (117.27, 31.86),
        "南昌": (115.86, 28.68),
        "福州": (119.30, 26.08),
        "厦门": (118.09, 24.48),
        "海口": (110.32, 20.04),
        "石家庄": (114.51, 38.04),
        "呼和浩特": (111.75, 40.84),
        "乌鲁木齐": (87.62, 43.83),
        "拉萨": (91.13, 29.65),
        "银川": (106.23, 38.49),
        "西宁": (101.78, 36.62),
        "香港": (114.17, 22.32),
        "台北": (121.56, 25.03),
        "澳门": (113.55, 22.20),
    }

    # 标准时区子午线（东八区=120°E）
    DEFAULT_STANDARD_MERIDIAN = 120.0

    @staticmethod
    def calculate(
        dt: datetime,
        longitude: Optional[float] = None,
        latitude: Optional[float] = None,
        city: Optional[str] = None,
        standard_meridian: Optional[float] = None,
    ) -> dict:
        """
        计算真太阳时

        Args:
            dt: 钟表时间（datetime）
            longitude: 经度（东正西负），如不提供则从 city 查找
            latitude: 纬度（北正西负），如不提供则从 city 查找
            city: 城市名（用于自动查找经纬度）
            standard_meridian: 标准时区子午线（度），默认 120°E（北京时间）

        Returns:
            dict:
                - true_solar_time: 真太阳时 datetime
                - clock_time: 原始钟表时间 datetime
                - longitude: 经度
                - latitude: 纬度
                - longitude_correction_min: 经度修正（分钟）
                - equation_of_time_min: 均时差（分钟）
                - total_correction_min: 总修正量（分钟）
                - city: 城市名（如有）
        """
        # 解析经纬度
        if city and city in TrueSolarTime.CITY_COORDS:
            lon, lat = TrueSolarTime.CITY_COORDS[city]
            if longitude is None:
                longitude = lon
            if latitude is None:
                latitude = lat
        elif longitude is None:
            # 无经纬度信息，不做修正
            return {
                "true_solar_time": dt,
                "clock_time": dt,
                "longitude": None,
                "latitude": None,
                "longitude_correction_min": 0,
                "equation_of_time_min": 0,
                "total_correction_min": 0,
                "city": city,
            }

        if latitude is None:
            latitude = 0.0

        if standard_meridian is None:
            standard_meridian = TrueSolarTime.DEFAULT_STANDARD_MERIDIAN

        # 1. 经度修正：每度差 4 分钟，东加西减
        # 如果出生地在标准子午线以东，真太阳时比钟表时间快（加）
        # 如果在西边，真太阳时比钟表时间慢（减）
        longitude_correction = (longitude - standard_meridian) * 4.0  # 分钟

        # 2. 均时差（Equation of Time）
        eot = TrueSolarTime._equation_of_time(dt)  # 分钟

        # 3. 总修正
        total_correction = longitude_correction + eot  # 分钟

        # 4. 真太阳时
        true_solar_time = dt + timedelta(minutes=total_correction)

        return {
            "true_solar_time": true_solar_time,
            "clock_time": dt,
            "longitude": longitude,
            "latitude": latitude,
            "longitude_correction_min": round(longitude_correction, 2),
            "equation_of_time_min": round(eot, 2),
            "total_correction_min": round(total_correction, 2),
            "city": city,
        }

    @staticmethod
    def _equation_of_time(dt: datetime) -> float:
        """
        计算均时差（Equation of Time）

        使用 NOAA 近似公式，精度约 ±0.5 分钟。

        均时差 = 真太阳时 - 平太阳时
        正值表示真太阳比钟表快（需要加修正）
        负值表示真太阳比钟表慢（需要减修正）

        返回值单位：分钟
        """
        # 计算年积日（Day of Year）
        year = dt.year
        month = dt.month
        day = dt.day

        # 各月天数前缀和
        days_in_month = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
        if (year % 4 == 0 and year % 100 != 0) or (year % 400 == 0):
            days_in_month[1] = 29

        day_of_year = sum(days_in_month[:month - 1]) + day

        # 角度（弧度）
        # B = 2π * (N - 81) / 365  （N 为年积日，81 为春分附近）
        B = 2 * math.pi * (day_of_year - 81) / 365.0

        # 均时差（分钟）
        # EoT = 9.87 * sin(2B) - 7.53 * cos(B) - 1.5 * sin(B)
        eot = 9.87 * math.sin(2 * B) - 7.53 * math.cos(B) - 1.5 * math.sin(B)

        return eot

    @staticmethod
    def get_city_coords(city: str) -> Optional[Tuple[float, float]]:
        """获取城市经纬度"""
        return TrueSolarTime.CITY_COORDS.get(city)

    @staticmethod
    def get_hour_from_true_solar_time(
        dt: datetime,
        longitude: Optional[float] = None,
        city: Optional[str] = None,
    ) -> Tuple[int, int]:
        """
        根据真太阳时获取修正后的时辰

        返回修正后的 (hour, minute)
        """
        result = TrueSolarTime.calculate(dt, longitude=longitude, city=city)
        tst = result["true_solar_time"]
        return tst.hour, tst.minute
