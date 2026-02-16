import { useEffect, useCallback, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import ReactFlow, {
  Node,
  Controls,
  Background,
  Connection,
  addEdge,
  applyNodeChanges,
  applyEdgeChanges,
  NodeChange,
  EdgeChange,
  NodeTypes,
  MarkerType,
  Handle,
  Position,
  useReactFlow,
  ReactFlowProvider,
} from 'reactflow'
import 'reactflow/dist/style.css'
import { Button, Input, message, Spin, Drawer, Form, InputNumber, Select, Collapse } from 'antd'
import {
  SaveOutlined,
  PlayCircleOutlined,
  ArrowLeftOutlined,
  BugOutlined,
  RobotOutlined,
  DatabaseOutlined,
  BranchesOutlined,
  CodeOutlined,
  EditOutlined,
  GlobalOutlined,
  SyncOutlined,
  PlayCircleOutlined as StartIcon,
  StopOutlined,
} from '@ant-design/icons'
import api from '../utils/api'

const { TextArea } = Input
const { Panel } = Collapse

// 节点图标映射
const nodeIcons: Record<string, any> = {
  start: <StartIcon style={{ color: '#52c41a' }} />,
  end: <StopOutlined style={{ color: '#ff4d4f' }} />,
  llm: <RobotOutlined style={{ color: '#6366f1' }} />,
  knowledge: <DatabaseOutlined style={{ color: '#722ed1' }} />,
  condition: <BranchesOutlined style={{ color: '#fa8c16' }} />,
  loop: <SyncOutlined style={{ color: '#13c2c2' }} />,
  variable: <EditOutlined style={{ color: '#1890ff' }} />,
  http: <GlobalOutlined style={{ color: '#eb2f96' }} />,
  code: <CodeOutlined style={{ color: '#2f54eb' }} />,
}

// 自定义节点组件（带Handle）
const CustomNode = ({ data, selected }: { data: any; selected: boolean }) => {
  const getNodeColor = (type: string) => {
    const colors: Record<string, string> = {
      start: '#52c41a',
      end: '#ff4d4f',
      llm: '#6366f1',
      knowledge: '#722ed1',
      condition: '#fa8c16',
      loop: '#13c2c2',
      variable: '#1890ff',
      http: '#eb2f96',
      code: '#2f54eb',
    }
    return colors[type] || '#6366f1'
  }

  const color = getNodeColor(data.type)

  return (
    <div
      style={{
        padding: '12px 20px',
        borderRadius: 10,
        background: '#fff',
        border: `2px solid ${selected ? '#6366f1' : color}`,
        boxShadow: selected ? '0 0 0 3px rgba(99, 102, 241, 0.3)' : '0 2px 8px rgba(0,0,0,0.1)',
        minWidth: 140,
        display: 'flex',
        alignItems: 'center',
        gap: 8,
      }}
    >
      {/* 输入Handle（除了开始节点） */}
      {data.type !== 'start' && (
        <Handle
          type="target"
          position={Position.Left}
          style={{ width: 12, height: 12, background: color }}
        />
      )}

      <span style={{ fontSize: 18 }}>{nodeIcons[data.type]}</span>
      <div>
        <div style={{ fontWeight: 600 }}>{data.label}</div>
        {data.config?.model && (
          <div style={{ fontSize: 11, color: '#999' }}>{data.config.model}</div>
        )}
      </div>

      {/* 输出Handle（除了结束节点） */}
      {data.type !== 'end' && (
        <Handle
          type="source"
          position={Position.Right}
          style={{ width: 12, height: 12, background: color }}
        />
      )}
    </div>
  )
}

const nodeTypes: NodeTypes = {
  start: CustomNode,
  end: CustomNode,
  llm: CustomNode,
  knowledge: CustomNode,
  condition: CustomNode,
  loop: CustomNode,
  variable: CustomNode,
  http: CustomNode,
  code: CustomNode,
}

// 节点配置面板
function NodeConfigPanel({ node, onUpdate, onDelete }: { node: Node; onUpdate: (id: string, data: any) => void; onDelete: (id: string) => void }) {
  const config = node.data.config || {}

  const updateConfig = (key: string, value: any) => {
    onUpdate(node.id, {
      ...node.data,
      config: { ...config, [key]: value }
    })
  }

  const updateLabel = (label: string) => {
    onUpdate(node.id, { ...node.data, label })
  }

  const renderConfig = () => {
    switch (node.type) {
      case 'llm':
        return (
          <>
            <Form.Item label="选择模型">
              <Select
                value={config.model || 'glm-4'}
                onChange={(v) => updateConfig('model', v)}
                options={[
                  { value: 'glm-4', label: 'GLM-4 (推荐)' },
                  { value: 'glm-4-flash', label: 'GLM-4-Flash (快速)' },
                  { value: 'glm-4-plus', label: 'GLM-4-Plus (高级)' },
                ]}
              />
            </Form.Item>
            <Form.Item label="系统提示词">
              <TextArea
                value={config.system_prompt || ''}
                onChange={(e) => updateConfig('system_prompt', e.target.value)}
                rows={3}
                placeholder="例如：你是一个友好的AI助手，帮助用户解答问题。"
              />
            </Form.Item>
            <Form.Item label="用户提示词">
              <TextArea
                value={config.user_prompt || ''}
                onChange={(e) => updateConfig('user_prompt', e.target.value)}
                rows={3}
                placeholder="输入用户消息内容。可以使用 {{变量名}} 引用变量。"
              />
            </Form.Item>
            <Form.Item label="温度 (创造性)">
              <InputNumber
                value={config.temperature ?? 0.7}
                onChange={(v) => updateConfig('temperature', v)}
                min={0}
                max={2}
                step={0.1}
                style={{ width: '100%' }}
              />
              <div style={{ fontSize: 11, color: '#999', marginTop: 4 }}>值越高，回复越有创造性；值越低，回复越确定</div>
            </Form.Item>
            <Form.Item label="最大回复长度">
              <InputNumber
                value={config.max_tokens ?? 1024}
                onChange={(v) => updateConfig('max_tokens', v)}
                min={100}
                max={4096}
                step={100}
                style={{ width: '100%' }}
              />
            </Form.Item>
          </>
        )

      case 'http':
        return (
          <>
            <Form.Item label="请求方法">
              <Select
                value={config.method || 'GET'}
                onChange={(v) => updateConfig('method', v)}
                options={[
                  { value: 'GET', label: 'GET' },
                  { value: 'POST', label: 'POST' },
                  { value: 'PUT', label: 'PUT' },
                  { value: 'DELETE', label: 'DELETE' },
                ]}
              />
            </Form.Item>
            <Form.Item label="URL地址">
              <Input
                value={config.url || ''}
                onChange={(e) => updateConfig('url', e.target.value)}
                placeholder="https://api.example.com/data"
              />
            </Form.Item>
            <Form.Item label="请求体 (JSON)">
              <TextArea
                value={config.body ? JSON.stringify(config.body, null, 2) : ''}
                onChange={(e) => {
                  try {
                    updateConfig('body', JSON.parse(e.target.value))
                  } catch {}
                }}
                rows={4}
                placeholder='{"key": "value"}'
              />
            </Form.Item>
          </>
        )

      case 'code':
        return (
          <>
            <Form.Item label="Python代码">
              <TextArea
                value={config.code || ''}
                onChange={(e) => updateConfig('code', e.target.value)}
                rows={10}
                style={{ fontFamily: 'monospace', fontSize: 12 }}
                placeholder={`# 可以使用 context 变量访问所有数据
# 使用 input 变量访问输入参数
# 将结果赋值给 result 变量

result = input.get('message', 'Hello')`}
              />
            </Form.Item>
          </>
        )

      case 'knowledge':
        return (
          <>
            <Form.Item label="知识库ID">
              <Input
                value={config.knowledge_base_id || ''}
                onChange={(e) => updateConfig('knowledge_base_id', e.target.value)}
                placeholder="请输入知识库ID"
              />
            </Form.Item>
            <Form.Item label="搜索内容">
              <TextArea
                value={config.query || ''}
                onChange={(e) => updateConfig('query', e.target.value)}
                rows={2}
                placeholder="输入搜索内容，可使用 {{变量名}}"
              />
            </Form.Item>
            <Form.Item label="返回结果数量">
              <InputNumber
                value={config.top_k ?? 5}
                onChange={(v) => updateConfig('top_k', v)}
                min={1}
                max={20}
                style={{ width: '100%' }}
              />
            </Form.Item>
          </>
        )

      case 'condition':
        return (
          <>
            <Form.Item label="条件表达式">
              <TextArea
                value={config.expression || ''}
                onChange={(e) => updateConfig('expression', e.target.value)}
                rows={2}
                placeholder="例如：{{input.score}} > 60"
              />
            </Form.Item>
            <div style={{ fontSize: 12, color: '#999' }}>
              支持的比较符：==, !=, &gt;, &lt;, &gt;=, &lt;=
            </div>
          </>
        )

      default:
        return <div style={{ color: '#999' }}>此节点暂无额外配置</div>
    }
  }

  return (
    <div style={{ width: 320, background: '#fff', borderLeft: '1px solid #e8e8e8', display: 'flex', flexDirection: 'column', height: '100%' }}>
      <div style={{ padding: '16px', borderBottom: '1px solid #e8e8e8', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <span style={{ fontSize: 18 }}>{nodeIcons[node.type || 'llm']}</span>
          <span style={{ fontWeight: 600, fontSize: 16 }}>{node.data.label}</span>
        </div>
        <Button danger size="small" onClick={() => onDelete(node.id)}>删除</Button>
      </div>
      <div style={{ padding: 16, flex: 1, overflow: 'auto' }}>
        <Form layout="vertical">
          <Form.Item label="节点名称">
            <Input
              value={node.data.label}
              onChange={(e) => updateLabel(e.target.value)}
            />
          </Form.Item>
          {renderConfig()}
        </Form>
      </div>
    </div>
  )
}

// 主编辑器组件
function WorkflowEditorInner() {
  const { id } = useParams()
  const navigate = useNavigate()
  const { screenToFlowPosition } = useReactFlow()
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [running, setRunning] = useState(false)
  const [debugVisible, setDebugVisible] = useState(false)
  const [resultVisible, setResultVisible] = useState(false)
  const [workflowId, setWorkflowId] = useState('')
  const [name, setName] = useState('未命名工作流')
  const [nodes, setNodes] = useState<Node[]>([])
  const [edges, setEdges] = useState<any[]>([])
  const [selectedNode, setSelectedNode] = useState<Node | null>(null)
  const [executionLog, setExecutionLog] = useState<any[]>([])
  const [executionResult, setExecutionResult] = useState<any>(null)
  const [inputMessage, setInputMessage] = useState('你好，请介绍一下自己')

  // 加载工作流
  useEffect(() => {
    if (id) loadWorkflow(id)
  }, [id])

  const loadWorkflow = async (wfId: string) => {
    try {
      const res = await api.get(`/workflows/${wfId}`)
      setWorkflowId(res.data.id)
      setName(res.data.name)
      setNodes(res.data.graph?.nodes || [])
      setEdges(res.data.graph?.edges || [])
    } catch (err) {
      message.error('加载失败')
      navigate('/')
    } finally {
      setLoading(false)
    }
  }

  const saveWorkflow = async () => {
    if (!workflowId) return
    setSaving(true)
    try {
      await api.put(`/workflows/${workflowId}`, { name, graph: { nodes, edges } })
      message.success('保存成功')
    } catch (err) {
      message.error('保存失败')
    } finally {
      setSaving(false)
    }
  }

  const runWorkflow = async () => {
    if (!workflowId) return

    // 先自动保存
    await saveWorkflow()

    setRunning(true)
    try {
      const res = await api.post(`/workflows/${workflowId}/execute`, {
        input_data: { message: inputMessage }
      })
      setExecutionLog(res.data.execution_log || [])
      setExecutionResult(res.data.output_data)
      setResultVisible(true)

      if (res.data.status === 'completed') {
        message.success('执行成功！')
      } else {
        message.error(res.data.error_message || '执行失败')
      }
    } catch (err: any) {
      message.error(err.response?.data?.detail || '执行失败')
    } finally {
      setRunning(false)
    }
  }

  const onNodesChange = useCallback((changes: NodeChange[]) => {
    setNodes((nds) => applyNodeChanges(changes, nds))
  }, [])

  const onEdgesChange = useCallback((changes: EdgeChange[]) => {
    setEdges((eds) => applyEdgeChanges(changes, eds))
  }, [])

  const onConnect = useCallback((connection: Connection) => {
    setEdges((eds) => addEdge({ ...connection, markerEnd: { type: MarkerType.ArrowClosed } }, eds))
  }, [])

  const onDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    e.dataTransfer.dropEffect = 'move'
  }, [])

  const onDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault()
    const type = e.dataTransfer.getData('application/reactflow')
    if (!type) return

    const position = screenToFlowPosition({ x: e.clientX, y: e.clientY })
    if (!position) return

    const labels: Record<string, string> = {
      start: '开始', end: '结束', llm: 'LLM', knowledge: '知识库',
      condition: '条件', loop: '循环', variable: '变量', http: 'HTTP', code: '代码'
    }

    const newNode: Node = {
      id: `${type}_${Date.now()}`,
      type,
      position,
      data: { label: labels[type] || type, type, config: {} },
    }
    setNodes((nds) => [...nds, newNode])
  }, [screenToFlowPosition])

  const updateNodeData = useCallback((nodeId: string, data: any) => {
    setNodes((nds) => nds.map((n) => (n.id === nodeId ? { ...n, data } : n)))
    if (selectedNode?.id === nodeId) {
      setSelectedNode((prev) => prev ? { ...prev, data } : null)
    }
  }, [selectedNode])

  const deleteNode = useCallback((nodeId: string) => {
    setNodes((nds) => nds.filter((n) => n.id !== nodeId))
    setEdges((eds) => eds.filter((e) => e.source !== nodeId && e.target !== nodeId))
    setSelectedNode(null)
  }, [])

  if (loading) {
    return <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}><Spin size="large" /></div>
  }

  return (
    <div style={{ height: '100vh', display: 'flex', flexDirection: 'column' }}>
      {/* 工具栏 */}
      <div style={{ padding: '12px 24px', background: '#fff', borderBottom: '1px solid #e8e8e8', display: 'flex', alignItems: 'center', gap: 16 }}>
        <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/')}>返回</Button>
        <Input value={name} onChange={(e) => setName(e.target.value)} style={{ width: 200 }} />
        <div style={{ flex: 1 }} />
        <Button icon={<BugOutlined />} onClick={() => setDebugVisible(true)}>日志</Button>
        <Button type="primary" icon={<SaveOutlined />} loading={saving} onClick={saveWorkflow}>保存</Button>
        <Button type="primary" icon={<PlayCircleOutlined />} loading={running} onClick={runWorkflow} style={{ background: '#52c41a' }}>运行</Button>
      </div>

      {/* 编辑区 */}
      <div style={{ flex: 1, display: 'flex' }}>
        {/* 节点面板 */}
        <div style={{ width: 200, background: '#fafafa', borderRight: '1px solid #e8e8e8', padding: 12 }}>
          <div style={{ fontWeight: 600, marginBottom: 12 }}>拖拽添加节点</div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
            {[
              { type: 'start', label: '开始', desc: '工作流入口' },
              { type: 'llm', label: 'LLM', desc: 'AI对话' },
              { type: 'knowledge', label: '知识库', desc: '文档检索' },
              { type: 'condition', label: '条件', desc: '条件判断' },
              { type: 'http', label: 'HTTP', desc: 'API调用' },
              { type: 'code', label: '代码', desc: 'Python' },
              { type: 'variable', label: '变量', desc: '设置变量' },
              { type: 'end', label: '结束', desc: '工作流出口' },
            ].map((item) => (
              <div
                key={item.type}
                draggable
                onDragStart={(e) => e.dataTransfer.setData('application/reactflow', item.type)}
                style={{
                  padding: '10px 12px',
                  background: '#fff',
                  borderRadius: 8,
                  cursor: 'grab',
                  border: '1px solid #e8e8e8',
                  transition: 'all 0.2s',
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  {nodeIcons[item.type]}
                  <div>
                    <div style={{ fontWeight: 500 }}>{item.label}</div>
                    <div style={{ fontSize: 11, color: '#999' }}>{item.desc}</div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* 画布 */}
        <div style={{ flex: 1 }} onDragOver={onDragOver} onDrop={onDrop}>
          <ReactFlow
            nodes={nodes}
            edges={edges}
            onNodesChange={onNodesChange}
            onEdgesChange={onEdgesChange}
            onConnect={onConnect}
            onNodeClick={(_, node) => setSelectedNode(node)}
            onPaneClick={() => setSelectedNode(null)}
            nodeTypes={nodeTypes}
            fitView
          >
            <Background />
            <Controls />
          </ReactFlow>
        </div>

        {/* 配置面板 */}
        {selectedNode && (
          <NodeConfigPanel
            node={selectedNode}
            onUpdate={updateNodeData}
            onDelete={deleteNode}
          />
        )}
      </div>

      {/* 运行输入 */}
      <Drawer
        title="运行工作流"
        open={running}
        onClose={() => {}}
        closable={false}
        footer={null}
      >
        <div style={{ padding: 20, textAlign: 'center' }}>
          <Spin size="large" />
          <div style={{ marginTop: 16 }}>正在执行工作流...</div>
        </div>
      </Drawer>

      {/* 结果展示 */}
      <Drawer
        title="执行结果"
        open={resultVisible}
        onClose={() => setResultVisible(false)}
        width={500}
      >
        {executionResult && (
          <div>
            <div style={{ marginBottom: 16, padding: 16, background: '#f6ffed', borderRadius: 8, border: '1px solid #b7eb8f' }}>
              <div style={{ fontWeight: 600, marginBottom: 8 }}>AI 回复：</div>
              <div style={{ whiteSpace: 'pre-wrap' }}>{executionResult.content || JSON.stringify(executionResult, null, 2)}</div>
            </div>
            <Collapse ghost>
              <Panel header="查看详细日志" key="1">
                {executionLog.map((log, i) => (
                  <div key={i} style={{ padding: 8, background: log.status === 'error' ? '#fff2f0' : '#f5f5f5', borderRadius: 4, marginBottom: 4, fontSize: 12 }}>
                    <div style={{ fontWeight: 500 }}>{log.node_id}</div>
                    <div style={{ color: '#999' }}>耗时: {log.duration_ms}ms</div>
                    {log.output?.content && <div style={{ marginTop: 4 }}>{log.output.content.slice(0, 100)}...</div>}
                  </div>
                ))}
              </Panel>
            </Collapse>
          </div>
        )}
      </Drawer>

      {/* 调试日志 */}
      <Drawer title="执行日志" open={debugVisible} onClose={() => setDebugVisible(false)} width={500}>
        {executionLog.length === 0 ? (
          <div style={{ color: '#999', textAlign: 'center', padding: 40 }}>暂无执行日志，请先运行工作流</div>
        ) : (
          executionLog.map((log, i) => (
            <div key={i} style={{ padding: 12, background: log.status === 'error' ? '#fff2f0' : '#f5f5f5', borderRadius: 8, marginBottom: 8 }}>
              <div style={{ fontWeight: 600 }}>{log.node_id} ({log.node_type})</div>
              <div style={{ fontSize: 12, color: '#666' }}>状态: {log.status} | 耗时: {log.duration_ms}ms</div>
              {log.output && <pre style={{ margin: '8px 0 0', fontSize: 11, maxHeight: 150, overflow: 'auto' }}>{JSON.stringify(log.output, null, 2)}</pre>}
            </div>
          ))
        )}
      </Drawer>

      {/* 底部输入栏 */}
      <div style={{ padding: '12px 24px', background: '#fff', borderTop: '1px solid #e8e8e8', display: 'flex', gap: 12 }}>
        <Input
          placeholder="输入消息测试工作流..."
          value={inputMessage}
          onChange={(e) => setInputMessage(e.target.value)}
          onPressEnter={runWorkflow}
          style={{ flex: 1 }}
          size="large"
        />
        <Button type="primary" size="large" onClick={runWorkflow} loading={running}>
          发送测试
        </Button>
      </div>
    </div>
  )
}

export default function WorkflowEditor() {
  return (
    <ReactFlowProvider>
      <WorkflowEditorInner />
    </ReactFlowProvider>
  )
}
