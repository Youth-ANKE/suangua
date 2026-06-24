# 渊海子平 - 八字命理分析系统

基于《渊海子平》经典命理学著作，构建的完整八字命理分析全栈 Web 应用。

## 功能特性

- **四柱排盘**：年月日时柱 + 胎元 + 命宫 + 身宫
- **精确起运**：基于节气精确时刻的分钟级起运计算，支持传统时辰法和精确分钟法
- **真太阳时**：经度修正 + 均时差（NOAA 公式），内置 36 个中国城市坐标
- **五行量化**：藏干加权打分系统（本气1.0/中气0.3/余气0.1），月令权重加倍
- **十神分析**：完整十神计算
- **格局判断**：正格八格 + 专旺格 + 从格 + 化气格 + 外格
- **神煞系统**：30+ 种贵人凶煞
- **大运流年**：80 年运势推演
- **六亲推断**：基于十神的六亲关系分析
- **地支关系**：三会/三合/六合/相冲/相刑/相害/相破
- **十二长生**：日主旺衰长生状态分析
- **空亡分析**：四柱旬空 + 日柱空亡检查
- **命理赋文**：20 条《渊海子平》经典赋文智能匹配
- **早晚子时**：支持早子时/晚子时流派切换
- **农历闰月**：完整农历闰月支持

## 技术栈

- **后端**：Python + FastAPI + sxtwl（寿星天文历）
- **前端**：HTML + Tailwind CSS + Vanilla JS
- **部署**：Docker + Docker Compose

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 启动后端
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8000

# 前端直接用浏览器打开 frontend/index.html
```

## API 接口

### POST /api/bazi/calculate

```json
{
  "year": 1990,
  "month": 6,
  "day": 15,
  "hour": 10,
  "minute": 0,
  "gender": "male",
  "calendar_type": "solar",
  "sect": 1,
  "city": "北京"
}
```

## 项目结构

```
yuanhai-bazi/
├── backend/
│   ├── yuanhai/
│   │   ├── analysis.py          # 综合分析
│   │   ├── calendar.py          # 历法转换
│   │   ├── constants.py         # 常量数据
│   │   ├── elements.py          # 五行量化分析
│   │   ├── patterns.py          # 格局判断
│   │   ├── pillars.py           # 四柱排盘
│   │   ├── luck.py              # 大运流年
│   │   ├── shensha.py           # 神煞
│   │   ├── ten_gods.py          # 十神
│   │   ├── relations.py         # 六亲分析
│   │   ├── branch_relations.py  # 地支关系
│   │   ├── twelve_stages.py     # 十二长生
│   │   ├── kong_wang.py         # 空亡分析
│   │   ├── true_solar_time.py   # 真太阳时
│   │   ├── classical_texts.py   # 命理赋文
│   │   └── models.py            # 数据模型
│   ├── api/
│   │   ├── routes.py            # API 路由
│   │   └── middleware.py        # 缓存+限流
│   ├── tests/
│   │   └── test_core.py         # 65 个单元测试
│   └── main.py                  # FastAPI 入口
├── frontend/
│   └── index.html               # 前端单页应用
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .gitignore
```

## 许可证

MIT License

## 声明

本项目仅供中国传统文化研究参考。
