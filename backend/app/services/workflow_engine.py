from typing import Dict, Any, List, Optional
from datetime import datetime
from .workflow_service import WorkflowService
from .knowledge_service import KnowledgeService
from ..nodes import get_node_instance, NODE_TYPES
from ..models import WorkflowExecution
import asyncio
import traceback


class WorkflowEngine:
    """工作流执行引擎"""

    def __init__(self, db):
        self.db = db
        self.workflow_service = WorkflowService(db)
        self.knowledge_service = KnowledgeService(db)

    async def execute(self, workflow_id: str, input_data: Dict[str, Any],
                     execution_id: Optional[str] = None) -> Dict[str, Any]:
        """执行工作流"""
        # 获取工作流
        workflow = self.workflow_service.get_workflow(workflow_id)
        if not workflow:
            raise ValueError("工作流不存在")

        # 创建或获取执行记录
        if execution_id:
            execution = self.workflow_service.get_execution(execution_id)
        else:
            execution = self.workflow_service.create_execution(workflow_id, input_data)

        # 更新执行状态
        self.workflow_service.update_execution(
            execution.id,
            status="running",
            started_at=datetime.utcnow()
        )

        # 初始化上下文
        context = {
            "input": input_data,
            "workflow": {
                "id": workflow.id,
                "name": workflow.name
            },
            "$env": {},
            "$system": {
                "datetime": datetime.utcnow().isoformat(),
                "user_id": workflow.owner_id,
                "session_id": execution.id
            }
        }

        # 执行日志
        execution_log = []

        try:
            # 构建执行图
            graph = workflow.graph
            nodes = {n["id"]: n for n in graph.get("nodes", [])}
            edges = graph.get("edges", [])

            # 构建邻接表
            adjacency = {}
            for edge in edges:
                source = edge["source"]
                target = edge["target"]
                if source not in adjacency:
                    adjacency[source] = []
                adjacency[source].append(target)

            # 找到开始节点
            start_nodes = [n for n in nodes.values() if n["type"] == "start"]
            if not start_nodes:
                raise ValueError("工作流没有开始节点")

            # 执行节点（拓扑排序）
            executed = set()
            queue = [start_nodes[0]["id"]]

            while queue:
                node_id = queue.pop(0)
                if node_id in executed:
                    continue

                node_data = nodes.get(node_id)
                if not node_data:
                    continue

                # 执行节点
                node_type = node_data["type"]
                node_config = node_data.get("data", {}).get("config", {})

                try:
                    node_instance = get_node_instance(
                        node_type,
                        node_id,
                        node_config,
                        self.db
                    )

                    start_time = datetime.utcnow()
                    result = await node_instance.execute(context)
                    end_time = datetime.utcnow()

                    # 记录执行日志
                    log_entry = {
                        "node_id": node_id,
                        "node_type": node_type,
                        "status": "success" if result.get("success", True) else "error",
                        "input": context.copy(),
                        "output": result,
                        "started_at": start_time.isoformat(),
                        "ended_at": end_time.isoformat(),
                        "duration_ms": int((end_time - start_time).total_seconds() * 1000)
                    }
                    execution_log.append(log_entry)

                    # 更新上下文
                    context[node_id] = result

                    # 如果是结束节点，保存结果
                    if node_type == "end":
                        context["output"] = result

                    # 添加后继节点到队列（支持条件分支路由）
                    if node_id in adjacency:
                        # 获取当前节点的分支结果（条件节点返回）
                        branch_result = result.get("branch", None) if node_type == "condition" else None

                        for next_node_id in adjacency[node_id]:
                            # 检查是否所有前驱都已执行
                            predecessors = [e["source"] for e in edges if e["target"] == next_node_id]
                            if all(p in executed or p == node_id for p in predecessors):
                                # 如果是条件节点，检查边的 label 是否匹配分支
                                if branch_result is not None:
                                    # 找到从当前节点到下一节点的边
                                    edge = next((e for e in edges if e["source"] == node_id and e["target"] == next_node_id), None)
                                    edge_label = edge.get("label", None) if edge else None

                                    # 如果边有 label，只执行匹配的分支
                                    # label 可以是 "true", "false", "default" 或自定义分支名
                                    if edge_label is not None:
                                        # 标准化比较（支持 true/false/1/0）
                                        normalized_label = str(edge_label).lower()
                                        normalized_branch = str(branch_result).lower()

                                        if normalized_label not in [normalized_branch, "default"]:
                                            continue  # 跳过不匹配的分支

                                queue.append(next_node_id)

                    executed.add(node_id)

                    # 如果节点执行失败，停止执行
                    if not result.get("success", True) and node_type not in ["condition"]:
                        raise Exception(f"节点 {node_id} 执行失败: {result.get('error', '未知错误')}")

                except Exception as e:
                    log_entry = {
                        "node_id": node_id,
                        "node_type": node_type,
                        "status": "error",
                        "error": str(e),
                        "traceback": traceback.format_exc()
                    }
                    execution_log.append(log_entry)

                    self.workflow_service.update_execution(
                        execution.id,
                        status="failed",
                        execution_log=execution_log,
                        error_message=str(e),
                        completed_at=datetime.utcnow()
                    )

                    return {
                        "execution_id": execution.id,
                        "status": "failed",
                        "error": str(e),
                        "execution_log": execution_log
                    }

            # 执行成功
            output_data = context.get("output", {"result": "completed"})

            self.workflow_service.update_execution(
                execution.id,
                status="completed",
                output_data=output_data,
                execution_log=execution_log,
                completed_at=datetime.utcnow()
            )

            return {
                "execution_id": execution.id,
                "status": "completed",
                "output_data": output_data,
                "execution_log": execution_log
            }

        except Exception as e:
            self.workflow_service.update_execution(
                execution.id,
                status="failed",
                execution_log=execution_log,
                error_message=str(e),
                completed_at=datetime.utcnow()
            )

            return {
                "execution_id": execution.id,
                "status": "failed",
                "error": str(e),
                "execution_log": execution_log
            }
