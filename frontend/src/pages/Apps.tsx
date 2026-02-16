import { useEffect, useState } from 'react'
import { Button, Empty, Spin, message, Modal, Form, Input, Select, Table, Tag, Typography, Popconfirm } from 'antd'
import { PlusOutlined } from '@ant-design/icons'
import api from '../utils/api'

interface App {
  id: string
  name: string
  description: string
  app_type: string
  api_key: string
  is_active: boolean
  workflow_id: string
  created_at: string
}

interface Workflow {
  id: string
  name: string
}

const { Paragraph } = Typography

export default function Apps() {
  const [apps, setApps] = useState<App[]>([])
  const [workflows, setWorkflows] = useState<Workflow[]>([])
  const [loading, setLoading] = useState(true)
  const [createModalVisible, setCreateModalVisible] = useState(false)
  const [detailModalVisible, setDetailModalVisible] = useState(false)
  const [selectedApp, setSelectedApp] = useState<App | null>(null)
  const [form] = Form.useForm()

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    try {
      const [appsRes, workflowsRes] = await Promise.all([
        api.get('/apps'),
        api.get('/workflows'),
      ])
      setApps(appsRes.data)
      setWorkflows(workflowsRes.data)
    } catch (error) {
      message.error('获取数据失败')
    } finally {
      setLoading(false)
    }
  }

  const createApp = async (values: any) => {
    try {
      await api.post('/apps', values)
      message.success('创建成功')
      setCreateModalVisible(false)
      form.resetFields()
      fetchData()
    } catch (error) {
      message.error('创建失败')
    }
  }

  const deleteApp = async (id: string) => {
    try {
      await api.delete(`/apps/${id}`)
      message.success('删除成功')
      fetchData()
    } catch (error) {
      message.error('删除失败')
    }
  }

  const regenerateKey = async (id: string) => {
    try {
      await api.post(`/apps/${id}/regenerate-key`)
      message.success('API Key已重新生成')
      fetchData()
    } catch (error) {
      message.error('重新生成失败')
    }
  }

  const openDetail = (app: App) => {
    setSelectedApp(app)
    setDetailModalVisible(true)
  }

  const getWorkflowName = (workflowId: string) => {
    const workflow = workflows.find((w) => w.id === workflowId)
    return workflow?.name || '未知'
  }

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%' }}>
        <Spin size="large" />
      </div>
    )
  }

  const columns = [
    {
      title: '应用名称',
      dataIndex: 'name',
      key: 'name',
    },
    {
      title: '类型',
      dataIndex: 'app_type',
      key: 'app_type',
      render: (type: string) => (
        <Tag color={type === 'chat' ? 'blue' : type === 'completion' ? 'green' : 'orange'}>
          {type === 'chat' ? '对话' : type === 'completion' ? '补全' : 'Agent'}
        </Tag>
      ),
    },
    {
      title: '关联工作流',
      dataIndex: 'workflow_id',
      key: 'workflow_id',
      render: (workflowId: string) => getWorkflowName(workflowId),
    },
    {
      title: '状态',
      dataIndex: 'is_active',
      key: 'is_active',
      render: (active: boolean) => (
        <Tag color={active ? 'success' : 'error'}>{active ? '启用' : '禁用'}</Tag>
      ),
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (date: string) => new Date(date).toLocaleString(),
    },
    {
      title: '操作',
      key: 'action',
      render: (_: any, record: App) => (
        <div style={{ display: 'flex', gap: 8 }}>
          <Button type="link" onClick={() => openDetail(record)}>
            详情
          </Button>
          <Popconfirm
            title="确定删除此应用？"
            onConfirm={() => deleteApp(record.id)}
          >
            <Button type="link" danger>
              删除
            </Button>
          </Popconfirm>
        </div>
      ),
    },
  ]

  return (
    <div style={{ padding: 24 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <h2 style={{ margin: 0 }}>应用管理</h2>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setCreateModalVisible(true)}>
          新建应用
        </Button>
      </div>

      {apps.length === 0 ? (
        <Empty
          description="暂无应用"
          style={{ marginTop: 100 }}
        >
          <Button type="primary" onClick={() => setCreateModalVisible(true)}>
            创建第一个应用
          </Button>
        </Empty>
      ) : (
        <Table columns={columns} dataSource={apps} rowKey="id" />
      )}

      {/* 创建应用弹窗 */}
      <Modal
        title="新建应用"
        open={createModalVisible}
        onCancel={() => setCreateModalVisible(false)}
        footer={null}
      >
        <Form form={form} onFinish={createApp} layout="vertical">
          <Form.Item name="name" label="应用名称" rules={[{ required: true }]}>
            <Input placeholder="应用名称" />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={3} placeholder="应用描述" />
          </Form.Item>
          <Form.Item name="workflow_id" label="关联工作流" rules={[{ required: true }]}>
            <Select placeholder="选择工作流">
              {workflows.map((wf) => (
                <Select.Option key={wf.id} value={wf.id}>
                  {wf.name}
                </Select.Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="app_type" label="应用类型" initialValue="chat">
            <Select>
              <Select.Option value="chat">对话</Select.Option>
              <Select.Option value="completion">补全</Select.Option>
              <Select.Option value="agent">Agent</Select.Option>
            </Select>
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" block>
              创建
            </Button>
          </Form.Item>
        </Form>
      </Modal>

      {/* 应用详情弹窗 */}
      <Modal
        title={selectedApp?.name}
        open={detailModalVisible}
        onCancel={() => setDetailModalVisible(false)}
        footer={null}
        width={600}
      >
        {selectedApp && (
          <div>
            <div style={{ marginBottom: 16 }}>
              <label style={{ fontWeight: 600 }}>API Key:</label>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginTop: 8 }}>
                <Paragraph
                  copyable={{ text: selectedApp.api_key }}
                  style={{ margin: 0, flex: 1, background: '#f5f5f5', padding: '8px 12px', borderRadius: 6 }}
                >
                  {selectedApp.api_key}
                </Paragraph>
                <Button onClick={() => regenerateKey(selectedApp.id)}>
                  重新生成
                </Button>
              </div>
            </div>

            <div style={{ marginBottom: 16 }}>
              <label style={{ fontWeight: 600 }}>API 端点:</label>
              <Paragraph
                copyable
                style={{ margin: 0, marginTop: 8, background: '#f5f5f5', padding: '8px 12px', borderRadius: 6 }}
              >
                POST /api/apps/chat/{selectedApp.id}
              </Paragraph>
            </div>

            <div style={{ marginBottom: 16 }}>
              <label style={{ fontWeight: 600 }}>调用示例 (curl):</label>
              <pre
                style={{
                  background: '#1e1e1e',
                  color: '#d4d4d4',
                  padding: 16,
                  borderRadius: 6,
                  marginTop: 8,
                  overflow: 'auto',
                  fontSize: 12,
                }}
              >
{`curl -X POST "http://localhost:8000/api/apps/chat/${selectedApp.id}" \\
  -H "Authorization: Bearer ${selectedApp.api_key}" \\
  -H "Content-Type: application/json" \\
  -d '{"message": "你好"}'`}
              </pre>
            </div>

            <div style={{ marginBottom: 16 }}>
              <label style={{ fontWeight: 600 }}>调用示例 (JavaScript):</label>
              <pre
                style={{
                  background: '#1e1e1e',
                  color: '#d4d4d4',
                  padding: 16,
                  borderRadius: 6,
                  marginTop: 8,
                  overflow: 'auto',
                  fontSize: 12,
                }}
              >
{`const response = await fetch('http://localhost:8000/api/apps/chat/${selectedApp.id}', {
  method: 'POST',
  headers: {
    'Authorization': 'Bearer ${selectedApp.api_key}',
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({ message: '你好' })
});
const data = await response.json();
console.log(data.content);`}
              </pre>
            </div>
          </div>
        )}
      </Modal>
    </div>
  )
}
