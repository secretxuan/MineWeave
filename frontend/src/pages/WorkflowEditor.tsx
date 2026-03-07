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
import { Button, Input, message, Spin, Drawer, Form, InputNumber, Select, Collapse, Tag } from 'antd'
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
  PlusOutlined,
  DeleteOutlined,
  ExportOutlined,
} from '@ant-design/icons'
import api from '../utils/api'
import VariableSelector from '../components/VariableSelector'

const { TextArea } = Input
const { Panel } = Collapse

// 节点图标映射（灰度）
const nodeIcons: Record<string, any> = {
  start: <StartIcon style={{ color: '#52c41a' }} />,
  end: <StopOutlined style={{ color: '#ff4d4f' }} />,
  llm: <RobotOutlined style={{ color: '#888' }} />,
  knowledge: <DatabaseOutlined style={{ color: '#777' }} />,
  condition: <BranchesOutlined style={{ color: '#666' }} />,
  loop: <SyncOutlined style={{ color: '#777' }} />,
  variable: <EditOutlined style={{ color: '#888' }} />,
  http: <GlobalOutlined style={{ color: '#777' }} />,
  code: <CodeOutlined style={{ color: '#888' }} />,
}

// 自定义节点组件（带Handle）- 暗色科技风
const CustomNode = ({ data, selected }: { data: any; selected: boolean }) => {
  return (
    <div
      style={{
        padding: '12px 20px',
        borderRadius: 10,
        background: '#1a1a1a',
        border: `2px solid ${selected ? '#fff' : '#444'}`,
        boxShadow: selected
          ? '0 0 20px rgba(255, 255, 255, 0.15), 0 0 0 1px rgba(255, 255, 255, 0.1)'
          : '0 2px 8px rgba(0,0,0,0.4)',
        minWidth: 140,
        display: 'flex',
        alignItems: 'center',
        gap: 8,
        transition: 'all 0.2s ease',
      }}
    >
      {/* 输入Handle（除了开始节点） */}
      {data.type !== 'start' && (
        <Handle
          type="target"
          position={Position.Left}
          style={{ width: 12, height: 12, background: selected ? '#fff' : '#666', border: '2px solid #1a1a1a' }}
        />
      )}

      <span style={{ fontSize: 18 }}>{nodeIcons[data.type]}</span>
      <div>
        <div style={{ fontWeight: 600, color: '#e5e5e5' }}>{data.label}</div>
        {data.config?.model && (
          <div style={{ fontSize: 11, color: '#666' }}>{data.config.model}</div>
        )}
      </div>

      {/* 输出Handle（除了结束节点） */}
      {data.type !== 'end' && (
        <Handle
          type="source"
          position={Position.Right}
          style={{ width: 12, height: 12, background: selected ? '#fff' : '#666', border: '2px solid #1a1a1a' }}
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

// 节点配置面板 - 暗色科技风
function NodeConfigPanel({ node, allNodes, onUpdate, onDelete }: { node: Node; allNodes: Node[]; onUpdate: (id: string, data: any) => void; onDelete: (id: string) => void }) {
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
                value={config.model || 'glm-4.6-flash'}
                onChange={(v) => updateConfig('model', v)}
                options={[
                  { value: 'glm-4.6', label: 'GLM-4.6 (最新旗舰)' },
                  { value: 'glm-4.6-flash', label: 'GLM-4.6-Flash (推荐)' },
                  { value: 'glm-4.6v-flash', label: 'GLM-4.6V-Flash (免费/多模态)' },
                  { value: 'glm-4.5', label: 'GLM-4.5' },
                  { value: 'glm-4.5-flash', label: 'GLM-4.5-Flash' },
                  { value: 'glm-4-plus', label: 'GLM-4-Plus' },
                  { value: 'glm-4', label: 'GLM-4' },
                  { value: 'glm-4-flash', label: 'GLM-4-Flash' },
                  { value: 'glm-4-air', label: 'GLM-4-Air (极速)' },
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
              <div style={{ fontSize: 11, color: '#666', marginTop: 4 }}>值越高，回复越有创造性；值越低，回复越确定</div>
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
                style={{ fontFamily: 'monospace', fontSize: 12, background: '#0a0a0a', color: '#e5e5e5' }}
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
            <Form.Item label="模式">
              <Select
                value={config.mode || 'simple'}
                onChange={(v) => updateConfig('mode', v)}
                options={[
                  { value: 'simple', label: '简单表达式' },
                  { value: 'multiple', label: '多条件分支' },
                ]}
              />
            </Form.Item>

            {config.mode === 'multiple' ? (
              <>
                <Form.Item label="条件分支">
                  {(config.conditions || []).map((cond: any, idx: number) => (
                    <div key={idx} style={{ padding: 12, background: '#0a0a0a', borderRadius: 8, marginBottom: 8, border: '1px solid #333' }}>
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
                        <Tag color="#333" style={{ color: '#888' }}>{cond.branch || `分支 ${idx + 1}`}</Tag>
                        <Button size="small" danger type="text" icon={<DeleteOutlined />} onClick={() => {
                          const newConditions = [...(config.conditions || [])]
                          newConditions.splice(idx, 1)
                          updateConfig('conditions', newConditions)
                        }} />
                      </div>
                      <Form.Item style={{ marginBottom: 8 }}>
                        <Input
                          placeholder="变量路径 如：input.score"
                          value={cond.variable || ''}
                          onChange={(e) => {
                            const newConditions = [...(config.conditions || [])]
                            newConditions[idx] = { ...newConditions[idx], variable: e.target.value }
                            updateConfig('conditions', newConditions)
                          }}
                        />
                      </Form.Item>
                      <div style={{ display: 'flex', gap: 8, marginBottom: 8 }}>
                        <Select
                          style={{ width: 100 }}
                          value={cond.operator || '=='}
                          onChange={(v) => {
                            const newConditions = [...(config.conditions || [])]
                            newConditions[idx] = { ...newConditions[idx], operator: v }
                            updateConfig('conditions', newConditions)
                          }}
                          options={[
                            { value: '==', label: '等于' },
                            { value: '!=', label: '不等于' },
                            { value: '>', label: '大于' },
                            { value: '<', label: '小于' },
                            { value: '>=', label: '大于等于' },
                            { value: '<=', label: '小于等于' },
                            { value: 'contains', label: '包含' },
                            { value: 'is_not_empty', label: '非空' },
                          ]}
                        />
                        <Input
                          placeholder="比较值"
                          value={cond.value || ''}
                          onChange={(e) => {
                            const newConditions = [...(config.conditions || [])]
                            newConditions[idx] = { ...newConditions[idx], value: e.target.value }
                            updateConfig('conditions', newConditions)
                          }}
                          style={{ flex: 1 }}
                        />
                      </div>
                      <Input
                        placeholder="分支名称（用于连线标签）"
                        value={cond.branch || ''}
                        onChange={(e) => {
                          const newConditions = [...(config.conditions || [])]
                          newConditions[idx] = { ...newConditions[idx], branch: e.target.value }
                          updateConfig('conditions', newConditions)
                        }}
                      />
                    </div>
                  ))}
                  <Button type="dashed" block icon={<PlusOutlined />} onClick={() => {
                    updateConfig('conditions', [...(config.conditions || []), { variable: '', operator: '==', value: '', branch: '' }])
                  }}>
                    添加条件
                  </Button>
                </Form.Item>
              </>
            ) : (
              <>
                <Form.Item label="条件表达式">
                  <TextArea
                    value={config.expression || ''}
                    onChange={(e) => updateConfig('expression', e.target.value)}
                    rows={2}
                    placeholder="例如：{{input.score}} > 60"
                  />
                </Form.Item>
                <div style={{ fontSize: 12, color: '#666' }}>
                  <div>支持的操作符：==, !=, &gt;, &lt;, &gt;=, &lt;=, contains</div>
                  <div>表达式为真时走 "true" 分支，否则走 "false" 分支</div>
                </div>
              </>
            )}
          </>
        )

      case 'variable':
        return (
          <>
            <Form.Item label="变量列表">
              {(config.variables || []).map((v: any, idx: number) => (
                <div key={idx} style={{ padding: 12, background: '#0a0a0a', borderRadius: 8, marginBottom: 8, border: '1px solid #333' }}>
                  <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: 8 }}>
                    <Button size="small" danger type="text" icon={<DeleteOutlined />} onClick={() => {
                      const newVars = [...(config.variables || [])]
                      newVars.splice(idx, 1)
                      updateConfig('variables', newVars)
                    }} />
                  </div>
                  <Form.Item style={{ marginBottom: 8 }}>
                    <Input
                      placeholder="变量名"
                      value={v.name || ''}
                      onChange={(e) => {
                        const newVars = [...(config.variables || [])]
                        newVars[idx] = { ...newVars[idx], name: e.target.value }
                        updateConfig('variables', newVars)
                      }}
                    />
                  </Form.Item>
                  <div style={{ display: 'flex', gap: 8, marginBottom: 8 }}>
                    <Select
                      style={{ width: 100 }}
                      value={v.type || 'string'}
                      onChange={(val) => {
                        const newVars = [...(config.variables || [])]
                        newVars[idx] = { ...newVars[idx], type: val }
                        updateConfig('variables', newVars)
                      }}
                      options={[
                        { value: 'string', label: '字符串' },
                        { value: 'number', label: '数字' },
                        { value: 'boolean', label: '布尔' },
                        { value: 'json', label: 'JSON' },
                      ]}
                    />
                    <Input
                      placeholder="变量值（可使用 {{变量}}）"
                      value={v.value || ''}
                      onChange={(e) => {
                        const newVars = [...(config.variables || [])]
                        newVars[idx] = { ...newVars[idx], value: e.target.value }
                        updateConfig('variables', newVars)
                      }}
                      style={{ flex: 1 }}
                    />
                  </div>
                </div>
              ))}
              <Button type="dashed" block icon={<PlusOutlined />} onClick={() => {
                updateConfig('variables', [...(config.variables || []), { name: '', type: 'string', value: '' }])
              }}>
                添加变量
              </Button>
            </Form.Item>
            <div style={{ fontSize: 12, color: '#666' }}>
              变量值可以使用 {'{{变量名}}'} 来引用上下文中的值
            </div>
          </>
        )

      default:
        return <div style={{ color: '#666' }}>此节点暂无额外配置</div>
    }
  }

  // 节点输出变量定义
  const nodeOutputFields: Record<string, { name: string; fields: { name: string; type: string }[] }> = {
    llm: { name: 'LLM', fields: [
      { name: 'content', type: 'string' },
      { name: 'usage.total_tokens', type: 'number' },
      { name: 'model', type: 'string' },
      { name: 'latency_ms', type: 'number' },
    ]},
    knowledge: { name: '知识库', fields: [
      { name: 'results', type: 'array' },
      { name: 'context', type: 'string' },
      { name: 'count', type: 'number' },
    ]},
    http: { name: 'HTTP', fields: [
      { name: 'data', type: 'object' },
      { name: 'status_code', type: 'number' },
    ]},
    code: { name: '代码', fields: [
      { name: 'result', type: 'any' },
      { name: 'output', type: 'string' },
    ]},
    variable: { name: '变量', fields: [
      { name: '(配置的变量名)', type: 'any' },
    ]},
    condition: { name: '条件', fields: [
      { name: 'branch', type: 'string' },
      { name: 'matched', type: 'boolean' },
    ]},
    start: { name: '开始', fields: [
      { name: 'input', type: 'object' },
    ]},
    end: { name: '结束', fields: [] },
    loop: { name: '循环', fields: [
      { name: 'items', type: 'array' },
      { name: 'count', type: 'number' },
    ]},
  }

  const currentOutput = nodeOutputFields[node.type || 'llm']

  return (
    <div style={{ width: 320, background: '#141414', borderLeft: '1px solid #333', display: 'flex', flexDirection: 'column', height: '100%' }}>
      <div style={{ padding: '16px', borderBottom: '1px solid #333', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
          <span style={{ fontSize: 18 }}>{nodeIcons[node.type || 'llm']}</span>
          <span style={{ fontWeight: 600, fontSize: 16, color: '#e5e5e5' }}>{node.data.label}</span>
        </div>
        <Button danger size="small" onClick={() => onDelete(node.id)}>删除</Button>
      </div>

      {/* 变量选择器 */}
      <div style={{ padding: '8px 16px', borderBottom: '1px solid #333', background: '#0a0a0a' }}>
        <VariableSelector
          nodes={allNodes}
          currentNodeId={node.id}
          onInsert={(variable) => {
            // 将变量复制到剪贴板并提示用户
            navigator.clipboard.writeText(variable)
            message.success(`已复制: ${variable}`)
          }}
        />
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

      {/* 节点输出变量 */}
      {currentOutput && currentOutput.fields.length > 0 && (
        <div style={{ padding: 12, borderTop: '1px solid #333', background: '#0a0a0a' }}>
          <div style={{ fontSize: 12, color: '#888', marginBottom: 8, display: 'flex', alignItems: 'center', gap: 4 }}>
            <ExportOutlined /> 输出变量
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 4 }}>
            {currentOutput.fields.map(field => (
              <Tag
                key={field.name}
                style={{
                  background: '#1a1a1a',
                  border: '1px solid #444',
                  color: '#888',
                  fontSize: 11,
                  cursor: 'pointer',
                  margin: 0,
                }}
                onClick={() => {
                  const varPath = field.name.includes('(') ? '' : `{{${node.id}.${field.name}}}`
                  if (varPath) {
                    navigator.clipboard.writeText(varPath)
                    message.success(`已复制: ${varPath}`)
                  }
                }}
              >
                {field.name}
                <span style={{ color: '#555', marginLeft: 4 }}>: {field.type}</span>
              </Tag>
            ))}
          </div>
          <div style={{ fontSize: 10, color: '#555', marginTop: 8 }}>
            点击复制变量引用，格式: {`{{${node.id}.字段名}}`}
          </div>
        </div>
      )}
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
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh', background: '#0a0a0a' }}>
        <Spin size="large" />
      </div>
    )
  }

  return (
    <div style={{ height: '100vh', display: 'flex', flexDirection: 'column', background: '#0a0a0a' }}>
      {/* 工具栏 - 暗色科技风 */}
      <div style={{
        padding: '12px 24px',
        background: '#141414',
        borderBottom: '1px solid #333',
        display: 'flex',
        alignItems: 'center',
        gap: 16
      }}>
        <Button icon={<ArrowLeftOutlined />} onClick={() => navigate('/')} style={{ borderColor: '#333' }}>返回</Button>
        <Input
          value={name}
          onChange={(e) => setName(e.target.value)}
          style={{ width: 200, background: '#1a1a1a', borderColor: '#333', color: '#e5e5e5' }}
        />
        <div style={{ flex: 1 }} />
        <Button icon={<BugOutlined />} onClick={() => setDebugVisible(true)} style={{ borderColor: '#333' }}>日志</Button>
        <Button type="primary" icon={<SaveOutlined />} loading={saving} onClick={saveWorkflow}>保存</Button>
        <Button
          type="primary"
          icon={<PlayCircleOutlined />}
          loading={running}
          onClick={runWorkflow}
          style={{ background: '#52c41a', borderColor: '#52c41a' }}
        >
          运行
        </Button>
      </div>

      {/* 编辑区 */}
      <div style={{ flex: 1, display: 'flex' }}>
        {/* 节点面板 - 暗色科技风 */}
        <div style={{
          width: 200,
          background: '#141414',
          borderRight: '1px solid #333',
          padding: 12
        }}>
          <div style={{ fontWeight: 600, marginBottom: 12, color: '#888' }}>拖拽添加节点</div>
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
                  background: '#1a1a1a',
                  borderRadius: 8,
                  cursor: 'grab',
                  border: '1px solid #333',
                  transition: 'all 0.2s',
                }}
                onMouseEnter={(e) => {
                  e.currentTarget.style.borderColor = '#555'
                  e.currentTarget.style.background = '#222'
                }}
                onMouseLeave={(e) => {
                  e.currentTarget.style.borderColor = '#333'
                  e.currentTarget.style.background = '#1a1a1a'
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  {nodeIcons[item.type]}
                  <div>
                    <div style={{ fontWeight: 500, color: '#e5e5e5' }}>{item.label}</div>
                    <div style={{ fontSize: 11, color: '#666' }}>{item.desc}</div>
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
            <Background color="#252525" gap={16} />
            <Controls />
          </ReactFlow>
        </div>

        {/* 配置面板 */}
        {selectedNode && (
          <NodeConfigPanel
            node={selectedNode}
            allNodes={nodes}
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
            <div style={{
              marginBottom: 16,
              padding: 16,
              background: 'rgba(82, 196, 26, 0.1)',
              borderRadius: 8,
              border: '1px solid rgba(82, 196, 26, 0.3)'
            }}>
              <div style={{ fontWeight: 600, marginBottom: 8, color: '#52c41a' }}>AI 回复：</div>
              <div style={{ whiteSpace: 'pre-wrap', color: '#e5e5e5' }}>{executionResult.content || JSON.stringify(executionResult, null, 2)}</div>
            </div>
            <Collapse ghost>
              <Panel header="查看详细日志" key="1">
                {executionLog.map((log, i) => (
                  <div key={i} style={{
                    padding: 8,
                    background: log.status === 'error' ? 'rgba(255, 77, 79, 0.1)' : '#1a1a1a',
                    borderRadius: 4,
                    marginBottom: 4,
                    fontSize: 12,
                    border: log.status === 'error' ? '1px solid rgba(255, 77, 79, 0.3)' : '1px solid #333'
                  }}>
                    <div style={{ fontWeight: 500, color: '#e5e5e5' }}>{log.node_id}</div>
                    <div style={{ color: '#666' }}>耗时: {log.duration_ms}ms</div>
                    {log.output?.content && <div style={{ marginTop: 4, color: '#888' }}>{log.output.content.slice(0, 100)}...</div>}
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
          <div style={{ color: '#666', textAlign: 'center', padding: 40 }}>暂无执行日志，请先运行工作流</div>
        ) : (
          executionLog.map((log, i) => (
            <div key={i} style={{
              padding: 12,
              background: log.status === 'error' ? 'rgba(255, 77, 79, 0.1)' : '#1a1a1a',
              borderRadius: 8,
              marginBottom: 8,
              border: log.status === 'error' ? '1px solid rgba(255, 77, 79, 0.3)' : '1px solid #333'
            }}>
              <div style={{ fontWeight: 600, color: '#e5e5e5' }}>{log.node_id} ({log.node_type})</div>
              <div style={{ fontSize: 12, color: '#666' }}>状态: {log.status} | 耗时: {log.duration_ms}ms</div>
              {log.output && <pre style={{ margin: '8px 0 0', fontSize: 11, maxHeight: 150, overflow: 'auto', color: '#888' }}>{JSON.stringify(log.output, null, 2)}</pre>}
            </div>
          ))
        )}
      </Drawer>

      {/* 底部输入栏 - 暗色科技风 */}
      <div style={{
        padding: '12px 24px',
        background: '#141414',
        borderTop: '1px solid #333',
        display: 'flex',
        gap: 12
      }}>
        <Input
          placeholder="输入消息测试工作流..."
          value={inputMessage}
          onChange={(e) => setInputMessage(e.target.value)}
          onPressEnter={runWorkflow}
          style={{ flex: 1, background: '#1a1a1a', borderColor: '#333', color: '#e5e5e5' }}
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
