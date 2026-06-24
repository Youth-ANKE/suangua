"""
渊海子平 - API 中间件
提供请求缓存和限流功能
"""
import time
from collections import defaultdict, deque
from functools import wraps
from typing import Optional

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware


class CacheMiddleware(BaseHTTPMiddleware):
    """
    简单内存缓存中间件
    缓存 GET 请求和相同的 POST 请求结果
    """

    def __init__(self, app, max_size: int = 500, ttl: int = 3600):
        super().__init__(app)
        self.cache: dict = {}
        self.max_size = max_size
        self.ttl = ttl  # 缓存生存时间（秒）

    def _make_key(self, request: Request, body: bytes) -> str:
        """生成缓存键"""
        return f"{request.method}:{request.url.path}:{body.decode('utf-8', errors='ignore')}"

    async def dispatch(self, request: Request, call_next):
        # 只缓存 /api/bazi/calculate 请求
        if request.url.path != "/api/bazi/calculate":
            return await call_next(request)

        # 读取请求体
        body = await request.body()

        # 对于 POST 请求，使用请求体作为缓存键
        cache_key = self._make_key(request, body)

        # 检查缓存
        if cache_key in self.cache:
            cached_time, cached_response = self.cache[cache_key]
            if time.time() - cached_time < self.ttl:
                return Response(
                    content=cached_response,
                    status_code=200,
                    media_type="application/json",
                    headers={"X-Cache": "HIT"}
                )

        # 执行请求
        response = await call_next(request)

        # 缓存成功的响应
        if response.status_code == 200:
            response_body = b""
            async for chunk in response.body_iterator:
                response_body += chunk

            # 清理过期缓存
            if len(self.cache) >= self.max_size:
                self._cleanup()

            self.cache[cache_key] = (time.time(), response_body)

            return Response(
                content=response_body,
                status_code=200,
                media_type="application/json",
                headers={"X-Cache": "MISS"}
            )

        return response

    def _cleanup(self):
        """清理过期缓存"""
        now = time.time()
        expired = [k for k, (t, _) in self.cache.items() if now - t > self.ttl]
        for k in expired:
            del self.cache[k]
        # 如果还是太多，删除最旧的
        if len(self.cache) >= self.max_size:
            sorted_keys = sorted(self.cache.keys(), key=lambda k: self.cache[k][0])
            for k in sorted_keys[:len(self.cache) - self.max_size // 2]:
                del self.cache[k]


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    简单限流中间件
    基于滑动窗口算法，限制每个IP的请求频率
    """

    def __init__(self, app, max_requests: int = 30, window_seconds: int = 60):
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: dict = defaultdict(deque)

    async def dispatch(self, request: Request, call_next):
        # 只限制 API 请求
        if not request.url.path.startswith("/api/"):
            return await call_next(request)

        # 获取客户端IP
        client_ip = request.client.host if request.client else "unknown"
        now = time.time()

        # 清理过期请求记录
        ip_requests = self.requests[client_ip]
        while ip_requests and now - ip_requests[0] > self.window_seconds:
            ip_requests.popleft()

        # 检查是否超限
        if len(ip_requests) >= self.max_requests:
            return Response(
                content='{"detail":"请求过于频繁，请稍后再试"}',
                status_code=429,
                media_type="application/json",
                headers={
                    "Retry-After": str(self.window_seconds),
                    "X-RateLimit-Limit": str(self.max_requests),
                    "X-RateLimit-Remaining": "0",
                }
            )

        # 记录请求
        ip_requests.append(now)

        response = await call_next(request)

        # 添加限流信息头
        response.headers["X-RateLimit-Limit"] = str(self.max_requests)
        response.headers["X-RateLimit-Remaining"] = str(
            self.max_requests - len(ip_requests)
        )

        return response
