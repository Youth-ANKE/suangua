"""
渊海子平 - FastAPI 路由
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Literal

from yuanhai.analysis import BaziAnalyzer

router = APIRouter(prefix="/api/bazi", tags=["八字命理"])


class BaziRequest(BaseModel):
    year: int = Field(..., ge=1900, le=2100, description="出生年")
    month: int = Field(..., ge=1, le=12, description="出生月")
    day: int = Field(..., ge=1, le=31, description="出生日")
    hour: int = Field(..., ge=0, le=23, description="出生时(0-23)")
    minute: int = Field(default=0, ge=0, le=59, description="出生分")
    gender: Literal["male", "female"] = Field(..., description="性别: male/female")
    calendar_type: Literal["solar", "lunar"] = Field(default="solar", description="历法: solar公历/lunar农历")
    is_leap: bool = Field(default=False, description="是否闰月（仅农历有效）")
    name: Optional[str] = Field(default="", description="姓名（可选）")
    sect: int = Field(default=1, ge=1, le=2, description="早晚子时流派: 1=早子时(23:00归次日), 2=晚子时(23:00归当天)")
    city: Optional[str] = Field(default="", description="出生城市（用于真太阳时修正）")
    longitude: Optional[float] = Field(default=None, description="出生地经度（东正西负）")


class BaziResponse(BaseModel):
    success: bool
    data: Optional[dict] = None
    message: str = ""


@router.post("/calculate", response_model=BaziResponse)
async def calculate_bazi(request: BaziRequest):
    """计算八字命盘"""
    try:
        # 真太阳时修正
        actual_hour = request.hour
        actual_minute = request.minute
        true_solar_time_info = None

        if request.city or request.longitude is not None:
            from yuanhai.true_solar_time import TrueSolarTime
            from datetime import datetime
            dt = datetime(request.year, request.month, request.day, request.hour, request.minute, 0)
            result = TrueSolarTime.calculate(
                dt, longitude=request.longitude, city=request.city or None
            )
            true_solar_time_info = result
            tst = result["true_solar_time"]
            actual_hour = tst.hour
            actual_minute = tst.minute

        chart = BaziAnalyzer.analyze(
            year=request.year,
            month=request.month,
            day=request.day,
            hour=actual_hour,
            minute=actual_minute,
            gender=request.gender,
            calendar_type=request.calendar_type,
            is_leap=request.is_leap,
            sect=request.sect,
        )

        data = chart.to_dict()
        if true_solar_time_info:
            data["true_solar_time"] = {
                "clock_time": true_solar_time_info["clock_time"].isoformat(),
                "true_solar_time": true_solar_time_info["true_solar_time"].isoformat(),
                "longitude": true_solar_time_info["longitude"],
                "longitude_correction_min": true_solar_time_info["longitude_correction_min"],
                "equation_of_time_min": true_solar_time_info["equation_of_time_min"],
                "total_correction_min": true_solar_time_info["total_correction_min"],
                "city": true_solar_time_info["city"],
            }

        return BaziResponse(
            success=True,
            data=data,
            message="计算成功"
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/info")
async def get_info():
    """获取系统信息"""
    return {
        "name": "渊海子平八字命理分析系统",
        "version": "2.0.0",
        "features": [
            "四柱排盘（年月日时柱 + 胎元命宫身宫）",
            "六十甲子纳音",
            "十神计算",
            "神煞分析（30+种贵人凶煞）",
            "格局判断（正格/特殊格局/从格/化气格/外格）",
            "大运流年（精确到分钟级起运）",
            "五行量化分析（藏干加权打分）",
            "六亲推断",
            "地支刑冲合害破分析",
            "十二长生旺衰",
            "空亡分析（四柱旬空）",
            "命理赋文智能匹配",
            "真太阳时修正（经度+均时差）",
            "早晚子时流派可配置",
        ]
    }
