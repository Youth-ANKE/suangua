"""
渊海子平 - 数据模型模块
定义八字命理系统的核心数据结构
"""
from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


class Gender(Enum):
    MALE = "male"
    FEMALE = "female"


class CalendarType(Enum):
    SOLAR = "solar"   # 公历
    LUNAR = "lunar"   # 农历


@dataclass
class Pillar:
    """一柱（天干地支）"""
    stem: str          # 天干
    branch: str        # 地支
    position: str = ""  # 位置: 年/月/日/时
    
    @property
    def ganzhi(self) -> str:
        return f"{self.stem}{self.branch}"
    
    @property
    def stem_element(self) -> str:
        from yuanhai.constants import STEM_ELEMENTS
        return STEM_ELEMENTS.get(self.stem, "")
    
    @property
    def branch_element(self) -> str:
        from yuanhai.constants import BRANCH_ELEMENTS
        return BRANCH_ELEMENTS[self.branch]
    
    @property
    def nayin(self) -> str:
        from yuanhai.constants import NAYIN_TABLE
        return NAYIN_TABLE.get((self.stem, self.branch), "")
    
    @property
    def hidden_stems(self):
        from yuanhai.constants import BRANCH_HIDDEN_STEMS
        return BRANCH_HIDDEN_STEMS.get(self.branch, [])
    
    def to_dict(self) -> dict:
        return {
            "stem": self.stem,
            "branch": self.branch,
            "ganzhi": self.ganzhi,
            "position": self.position,
            "stem_element": self.stem_element,
            "branch_element": self.branch_element,
            "nayin": self.nayin,
            "hidden_stems": [(s, t) for s, t in self.hidden_stems],
        }


@dataclass
class FourPillars:
    """四柱八字"""
    year: Pillar
    month: Pillar
    day: Pillar
    hour: Pillar
    tai_yuan: Optional[Pillar] = None   # 胎元
    ming_gong: Optional[Pillar] = None  # 命宫
    shen_gong: Optional[Pillar] = None   # 身宫
    
    @property
    def day_master(self) -> str:
        """日主（日干）"""
        return self.day.stem
    
    @property
    def all_pillars(self) -> list[Pillar]:
        return [self.year, self.month, self.day, self.hour]
    
    @property
    def all_stems(self) -> list[str]:
        return [p.stem for p in self.all_pillars]
    
    @property
    def all_branches(self) -> list[str]:
        return [p.branch for p in self.all_pillars]
    
    def to_dict(self) -> dict:
        return {
            "year": self.year.to_dict(),
            "month": self.month.to_dict(),
            "day": self.day.to_dict(),
            "hour": self.hour.to_dict(),
            "tai_yuan": self.tai_yuan.to_dict() if self.tai_yuan else None,
            "ming_gong": self.ming_gong.to_dict() if self.ming_gong else None,
            "shen_gong": self.shen_gong.to_dict() if self.shen_gong else None,
            "day_master": self.day_master,
        }


@dataclass
class TenGodInfo:
    """十神信息"""
    name: str           # 十神名称
    position: str       # 位置: 年干/月干/时干/年支/月支/日支/时支
    stem_or_branch: str  # 对应的天干或地支
    is_stem: bool = True  # 是天干还是地支藏干
    
    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "position": self.position,
            "stem_or_branch": self.stem_or_branch,
            "is_stem": self.is_stem,
        }


@dataclass
class ShenshaInfo:
    """神煞信息"""
    name: str           # 神煞名称
    type: str           # 类型: 贵人/凶煞/吉神
    position: str       # 位置
    description: str = ""  # 说明
    
    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "type": self.type,
            "position": self.position,
            "description": self.description,
        }


@dataclass
class LuckCycle:
    """大运"""
    stem: str
    branch: str
    start_age: int      # 起运年龄
    end_age: int         # 结束年龄
    start_year: int      # 起始年份
    end_year: int         # 结束年份
    ten_god: str = ""    # 十神（以日干论）
    
    @property
    def ganzhi(self) -> str:
        return f"{self.stem}{self.branch}"
    
    def to_dict(self) -> dict:
        return {
            "stem": self.stem,
            "branch": self.branch,
            "ganzhi": self.ganzhi,
            "start_age": self.start_age,
            "end_age": self.end_age,
            "start_year": self.start_year,
            "end_year": self.end_year,
            "ten_god": self.ten_god,
        }


@dataclass
class AnnualLuck:
    """流年"""
    year: int
    stem: str
    branch: str
    age: int
    ten_god: str = ""
    
    @property
    def ganzhi(self) -> str:
        return f"{self.stem}{self.branch}"
    
    def to_dict(self) -> dict:
        return {
            "year": self.year,
            "stem": self.stem,
            "branch": self.branch,
            "ganzhi": self.ganzhi,
            "age": self.age,
            "ten_god": self.ten_god,
        }


@dataclass
class PatternInfo:
    """格局信息"""
    name: str
    type: str           # 类型: 内格/外格/特殊格局
    description: str = ""
    is_main: bool = False  # 是否主格局
    
    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "type": self.type,
            "description": self.description,
            "is_main": self.is_main,
        }


@dataclass
class ElementAnalysis:
    """五行分析"""
    counts: dict        # 各五行数量
    day_master_element: str  # 日主五行
    day_master_strength: str  # 日主旺衰: 旺/弱/偏旺/偏弱/平衡
    favorable_elements: list  # 喜用神
    unfavorable_elements: list  # 忌神
    missing_elements: list  # 缺失五行
    scores: dict = None  # 各五行量化分值
    percentages: dict = None  # 各五行占比
    support_pct: float = 0  # 支持力量占比
    against_pct: float = 0  # 反对力量占比

    def to_dict(self) -> dict:
        return {
            "counts": self.counts,
            "day_master_element": self.day_master_element,
            "day_master_strength": self.day_master_strength,
            "favorable_elements": self.favorable_elements,
            "unfavorable_elements": self.unfavorable_elements,
            "missing_elements": self.missing_elements,
            "scores": self.scores,
            "percentages": self.percentages,
            "support_pct": self.support_pct,
            "against_pct": self.against_pct,
        }


@dataclass
class BaziChart:
    """完整八字命盘"""
    birth_info: dict          # 出生信息
    four_pillars: FourPillars  # 四柱
    ten_gods: list            # 十神列表
    shensha: list             # 神煞列表
    patterns: list            # 格局列表
    luck_cycles: list         # 大运列表
    annual_lucks: list        # 流年列表
    element_analysis: Optional[ElementAnalysis] = None  # 五行分析
    six_relations: Optional[dict] = None  # 六亲分析
    branch_relations: list = None  # 地支刑冲合害破
    twelve_stages: dict = None  # 十二长生旺衰
    kong_wang: list = None  # 四柱旬空
    kong_wang_checks: list = None  # 空亡检查
    classical_texts: list = None  # 命理赋文
    summary: str = ""         # 总评

    def __post_init__(self):
        if self.branch_relations is None:
            self.branch_relations = []
        if self.twelve_stages is None:
            self.twelve_stages = {}
        if self.kong_wang is None:
            self.kong_wang = []
        if self.kong_wang_checks is None:
            self.kong_wang_checks = []
        if self.classical_texts is None:
            self.classical_texts = []

    def to_dict(self) -> dict:
        return {
            "birth_info": self.birth_info,
            "four_pillars": self.four_pillars.to_dict(),
            "ten_gods": [tg.to_dict() if hasattr(tg, 'to_dict') else tg for tg in self.ten_gods],
            "shensha": [s.to_dict() if hasattr(s, 'to_dict') else s for s in self.shensha],
            "patterns": [p.to_dict() if hasattr(p, 'to_dict') else p for p in self.patterns],
            "luck_cycles": [lc.to_dict() if hasattr(lc, 'to_dict') else lc for lc in self.luck_cycles],
            "annual_lucks": [al.to_dict() if hasattr(al, 'to_dict') else al for al in self.annual_lucks],
            "element_analysis": self.element_analysis.to_dict() if self.element_analysis else None,
            "six_relations": self.six_relations,
            "branch_relations": self.branch_relations,
            "twelve_stages": self.twelve_stages,
            "kong_wang": self.kong_wang,
            "kong_wang_checks": self.kong_wang_checks,
            "classical_texts": self.classical_texts,
            "summary": self.summary,
        }
