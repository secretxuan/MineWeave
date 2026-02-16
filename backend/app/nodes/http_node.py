from .base import BaseNode
from typing import Dict, Any
import httpx
import json


class HttpNode(BaseNode):
    """HTTP请求节点"""

    node_type = "http"
    category = "tool"

    async def execute(self, context: Dict[str, Any]) -> Dict[str, Any]:
        config = self.config

        # 获取请求配置
        method = config.get("method", "GET").upper()
        url = self.render_template(config.get("url", ""), context)
        headers = config.get("headers", {})
        timeout = int(config.get("timeout", 30))

        # 处理请求体
        body = config.get("body")
        if body:
            body = self.render_template(body, context)
            # 尝试解析为JSON
            try:
                body = json.loads(body)
            except (json.JSONDecodeError, TypeError):
                pass

        # 渲染headers
        rendered_headers = {}
        for key, value in headers.items():
            rendered_headers[key] = self.render_template(str(value), context)

        try:
            async with httpx.AsyncClient(timeout=timeout) as client:
                if method == "GET":
                    response = await client.get(url, headers=rendered_headers)
                elif method == "POST":
                    response = await client.post(url, headers=rendered_headers, json=body)
                elif method == "PUT":
                    response = await client.put(url, headers=rendered_headers, json=body)
                elif method == "DELETE":
                    response = await client.delete(url, headers=rendered_headers)
                elif method == "PATCH":
                    response = await client.patch(url, headers=rendered_headers, json=body)
                else:
                    return {"error": f"不支持的HTTP方法: {method}", "success": False}

                # 解析响应
                try:
                    response_data = response.json()
                except:
                    response_data = response.text

                return {
                    "status_code": response.status_code,
                    "headers": dict(response.headers),
                    "data": response_data,
                    "success": response.status_code < 400
                }

        except httpx.TimeoutException:
            return {"error": "请求超时", "success": False}
        except Exception as e:
            return {"error": str(e), "success": False}

    def get_output_schema(self) -> Dict[str, Any]:
        return {
            "status_code": {"type": "number", "description": "HTTP状态码"},
            "data": {"type": "object", "description": "响应数据"},
            "success": {"type": "boolean", "description": "请求是否成功"}
        }
