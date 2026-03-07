import { useState, useMemo } from 'react'
import { Dropdown, Tree, Input, Button, Tag, Empty } from 'antd'
import { CodeOutlined, SearchOutlined } from '@ant-design/icons'
import type { TreeDataNode, TreeProps } from 'antd'
import { Node } from 'reactflow'

// 节点输出变量定义
const NODE_OUTPUT_SCHEMA: Record<string, { name: string; fields: { name: string; type: string; description: string }[] }> = {
  start: {
    name: '开始',
    fields: [
      { name: 'output', type: 'object', description: '输入参数对象' },
    ]
  },
  llm: {
    name: 'LLM',
    fields: [
      { name: 'content', type: 'string', description: 'AI响应内容' },
      { name: 'usage.total_tokens', type: 'number', description: '总Token数' },
      { name: 'usage.prompt_tokens', type: 'number', description: '提示Token数' },
      { name: 'usage.completion_tokens', type: 'number', description: '完成Token数' },
      { name: 'model', type: 'string', description: '使用的模型' },
      { name: 'latency_ms', type: 'number', description: '响应时间(ms)' },
      { name: 'success', type: 'boolean', description: '是否成功' },
    ]
  },
  knowledge: {
    name: '知识库',
    fields: [
      { name: 'results', type: 'array', description: '检索结果数组' },
      { name: 'results[].content', type: 'string', description: '结果内容' },
      { name: 'results[].score', type: 'number', description: '相似度分数' },
      { name: 'context', type: 'string', description: '格式化上下文' },
      { name: 'count', type: 'number', description: '结果数量' },
      { name: 'success', type: 'boolean', description: '是否成功' },
    ]
  },
  http: {
    name: 'HTTP',
    fields: [
      { name: 'data', type: 'object', description: '响应数据' },
      { name: 'status_code', type: 'number', description: 'HTTP状态码' },
      { name: 'headers', type: 'object', description: '响应头' },
      { name: 'success', type: 'boolean', description: '是否成功' },
    ]
  },
  code: {
    name: '代码',
    fields: [
      { name: 'result', type: 'any', description: '代码执行结果' },
      { name: 'output', type: 'string', description: '结果字符串' },
      { name: 'success', type: 'boolean', description: '是否成功' },
    ]
  },
  variable: {
    name: '变量',
    fields: [
      { name: '(动态)', type: 'any', description: '配置的变量名' },
      { name: 'success', type: 'boolean', description: '是否成功' },
    ]
  },
  condition: {
    name: '条件',
    fields: [
      { name: 'branch', type: 'string', description: '匹配的分支名' },
      { name: 'matched', type: 'boolean', description: '是否匹配' },
      { name: 'success', type: 'boolean', description: '是否成功' },
    ]
  },
  loop: {
    name: '循环',
    fields: [
      { name: 'items', type: 'array', description: '循环数组' },
      { name: 'count', type: 'number', description: '数组长度' },
      { name: 'success', type: 'boolean', description: '是否成功' },
    ]
  },
  end: {
    name: '结束',
    fields: []
  }
}

// 系统变量
const SYSTEM_VARIABLES = [
  { name: 'input', type: 'object', description: '用户输入参数' },
  { name: 'workflow.id', type: 'string', description: '工作流ID' },
  { name: 'workflow.name', type: 'string', description: '工作流名称' },
  { name: '$system.datetime', type: 'string', description: '当前时间' },
  { name: '$system.user_id', type: 'string', description: '用户ID' },
  { name: '$system.session_id', type: 'string', description: '会话ID' },
]

interface VariableSelectorProps {
  nodes: Node[]
  currentNodeId?: string
  onInsert: (variable: string) => void
}

export default function VariableSelector({ nodes, currentNodeId, onInsert }: VariableSelectorProps) {
  const [search, setSearch] = useState('')
  const [open, setOpen] = useState(false)

  // 构建树形数据
  const treeData = useMemo(() => {
    const data: TreeDataNode[] = []

    // 系统变量分组
    const systemChildren: TreeDataNode[] = SYSTEM_VARIABLES
      .filter(v => !search || v.name.toLowerCase().includes(search.toLowerCase()) || v.description.includes(search))
      .map(v => ({
        key: `system.${v.name}`,
        title: (
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '4px 0' }}>
            <code style={{ color: '#52c41a', fontSize: 12 }}>{`{{${v.name}}}`}</code>
            <span style={{ color: '#666', fontSize: 11 }}>{v.description}</span>
          </div>
        ),
        isLeaf: true,
      }))

    if (systemChildren.length > 0) {
      data.push({
        key: 'system',
        title: <span style={{ color: '#888' }}>📦 系统变量</span>,
        children: systemChildren,
      })
    }

    // 过滤掉当前节点，只显示上游节点
    const availableNodes = nodes.filter(n => n.id !== currentNodeId)

    // 节点输出分组
    const nodeGroups: Record<string, TreeDataNode[]> = {}

    availableNodes.forEach(node => {
      const nodeType = node.type || 'unknown'
      const schema = NODE_OUTPUT_SCHEMA[nodeType]
      if (!schema) return

      const nodeLabel = node.data?.label || nodeType
      const fields = schema.fields.filter(f =>
        !search ||
        f.name.toLowerCase().includes(search.toLowerCase()) ||
        f.description.includes(search)
      )

      if (fields.length === 0) return

      const children: TreeDataNode[] = fields.map(field => ({
        key: `${node.id}.${field.name}`,
        title: (
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '4px 0' }}>
            <code style={{ color: '#fff', fontSize: 12 }}>{`{{${node.id}.${field.name}}}`}</code>
            <Tag style={{ fontSize: 10, padding: '0 4px', background: '#333', border: 'none', color: '#888' }}>{field.type}</Tag>
            <span style={{ color: '#666', fontSize: 11 }}>{field.description}</span>
          </div>
        ),
        isLeaf: true,
      }))

      // 按类别分组
      const category = nodeType === 'llm' || nodeType === 'knowledge' ? 'ai' :
                       nodeType === 'condition' || nodeType === 'loop' ? 'flow' :
                       nodeType === 'http' || nodeType === 'code' ? 'tool' : 'basic'

      if (!nodeGroups[category]) {
        nodeGroups[category] = []
      }

      nodeGroups[category].push({
        key: node.id,
        title: (
          <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
            <span style={{ color: '#e5e5e5', fontWeight: 500 }}>{nodeLabel}</span>
            <Tag style={{ fontSize: 10, padding: '0 4px', background: '#222', border: '1px solid #444', color: '#888' }}>{schema.name}</Tag>
          </div>
        ),
        children,
      })
    })

    // 添加节点分组到树
    const categoryLabels: Record<string, string> = {
      basic: '🔷 基础节点',
      ai: '🤖 AI节点',
      flow: '🔀 流程节点',
      tool: '🔧 工具节点',
    }

    Object.entries(nodeGroups).forEach(([category, nodes]) => {
      if (nodes.length > 0) {
        data.push({
          key: `category_${category}`,
          title: <span style={{ color: '#888' }}>{categoryLabels[category] || category}</span>,
          children: nodes,
        })
      }
    })

    return data
  }, [nodes, currentNodeId, search])

  const handleSelect: TreeProps['onSelect'] = (selectedKeys) => {
    if (selectedKeys.length > 0) {
      const key = selectedKeys[0] as string
      if (key.startsWith('system.')) {
        const varName = key.replace('system.', '')
        onInsert(`{{${varName}}}`)
      } else if (key.includes('.')) {
        // 节点变量
        onInsert(`{{${key}}}`)
      }
      setOpen(false)
    }
  }

  const dropdownContent = (
    <div style={{
      width: 400,
      maxHeight: 400,
      background: '#1a1a1a',
      border: '1px solid #333',
      borderRadius: 8,
      overflow: 'hidden'
    }}>
      <div style={{ padding: 8, borderBottom: '1px solid #333' }}>
        <Input
          placeholder="搜索变量..."
          prefix={<SearchOutlined style={{ color: '#666' }} />}
          value={search}
          onChange={e => setSearch(e.target.value)}
          style={{ background: '#0a0a0a', border: '1px solid #333', color: '#e5e5e5' }}
          allowClear
        />
      </div>
      <div style={{ maxHeight: 320, overflow: 'auto' }}>
        {treeData.length > 0 ? (
          <Tree
            treeData={treeData}
            onSelect={handleSelect}
            defaultExpandAll
            style={{ background: 'transparent', color: '#e5e5e5', padding: 8 }}
            className="variable-tree"
          />
        ) : (
          <Empty
            description={search ? "未找到匹配变量" : "暂无可用变量"}
            style={{ padding: 40, color: '#666' }}
          />
        )}
      </div>
    </div>
  )

  return (
    <Dropdown
      dropdownRender={() => dropdownContent}
      trigger={['click']}
      open={open}
      onOpenChange={setOpen}
    >
      <Button
        icon={<CodeOutlined />}
        size="small"
        style={{
          background: '#222',
          border: '1px solid #444',
          color: '#888',
        }}
      >
        插入变量
      </Button>
    </Dropdown>
  )
}
