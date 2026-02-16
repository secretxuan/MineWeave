import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Card, Button, Empty, Spin, message, Popconfirm } from 'antd'
import { PlusOutlined, DeleteOutlined, EditOutlined } from '@ant-design/icons'
import api from '../utils/api'

interface Workflow {
  id: string
  name: string
  description: string
  status: string
  created_at: string
  updated_at: string
}

export default function Dashboard() {
  const navigate = useNavigate()
  const [workflows, setWorkflows] = useState<Workflow[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchWorkflows()
  }, [])

  const fetchWorkflows = async () => {
    try {
      const response = await api.get('/workflows')
      setWorkflows(response.data)
    } catch (error) {
      message.error('获取工作流列表失败')
    } finally {
      setLoading(false)
    }
  }

  const createWorkflow = async () => {
    try {
      const response = await api.post('/workflows', {
        name: '新工作流',
        description: '',
        graph: {
          nodes: [
            {
              id: 'start_1',
              type: 'start',
              position: { x: 100, y: 200 },
              data: { label: '开始', type: 'start', config: {} },
            },
            {
              id: 'llm_1',
              type: 'llm',
              position: { x: 350, y: 200 },
              data: { label: 'LLM', type: 'llm', config: {} },
            },
            {
              id: 'end_1',
              type: 'end',
              position: { x: 600, y: 200 },
              data: { label: '结束', type: 'end', config: {} },
            },
          ],
          edges: [
            { id: 'e1', source: 'start_1', target: 'llm_1' },
            { id: 'e2', source: 'llm_1', target: 'end_1' },
          ],
        },
      })
      navigate(`/workflows/${response.data.id}`)
    } catch (error) {
      message.error('创建工作流失败')
    }
  }

  const deleteWorkflow = async (id: string) => {
    try {
      await api.delete(`/workflows/${id}`)
      message.success('删除成功')
      fetchWorkflows()
    } catch (error) {
      message.error('删除失败')
    }
  }

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%' }}>
        <Spin size="large" />
      </div>
    )
  }

  return (
    <div style={{ padding: 24 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <h2 style={{ margin: 0 }}>工作流</h2>
        <Button type="primary" icon={<PlusOutlined />} onClick={createWorkflow}>
          新建工作流
        </Button>
      </div>

      {workflows.length === 0 ? (
        <Empty
          description="暂无工作流"
          style={{ marginTop: 100 }}
        >
          <Button type="primary" onClick={createWorkflow}>
            创建第一个工作流
          </Button>
        </Empty>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: 16 }}>
          {workflows.map((workflow) => (
            <Card
              key={workflow.id}
              hoverable
              actions={[
                <EditOutlined
                  key="edit"
                  onClick={() => navigate(`/workflows/${workflow.id}`)}
                />,
                <Popconfirm
                  key="delete"
                  title="确定删除此工作流？"
                  onConfirm={() => deleteWorkflow(workflow.id)}
                >
                  <DeleteOutlined style={{ color: '#ff4d4f' }} />
                </Popconfirm>,
              ]}
            >
              <Card.Meta
                title={workflow.name}
                description={workflow.description || '暂无描述'}
              />
              <div style={{ marginTop: 16, color: '#999', fontSize: 12 }}>
                状态: {workflow.status === 'published' ? '已发布' : '草稿'}
                <br />
                更新: {new Date(workflow.updated_at).toLocaleString()}
              </div>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}
