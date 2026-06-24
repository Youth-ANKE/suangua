"""
渊海子平 - FastAPI 应用入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from api.routes import router
from api.middleware import CacheMiddleware, RateLimitMiddleware

app = FastAPI(
    title="渊海子平八字命理分析系统",
    description="基于《渊海子平》算法的完整八字命理分析API",
    version="1.1.0",
)

# CORS配置（修复：allow_origins=["*"]与allow_credentials=True不兼容）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 限流中间件（每分钟30次请求）
app.add_middleware(RateLimitMiddleware, max_requests=30, window_seconds=60)

# 缓存中间件（缓存500条结果，TTL 1小时）
app.add_middleware(CacheMiddleware, max_size=500, ttl=3600)

# 注册API路由
app.include_router(router)

# 静态文件服务
frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

@app.get("/")
async def root():
    index_path = os.path.join(frontend_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {
        "message": "渊海子平八字命理分析系统",
        "docs": "/docs",
        "api": "/api/bazi",
    }
