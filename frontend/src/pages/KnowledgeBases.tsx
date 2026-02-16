import { useEffect, useState } from 'react'
import { Card, Button, Empty, Spin, message, Modal, Form, Input, Upload, List, Popconfirm, InputNumber } from 'antd'
import { PlusOutlined, DeleteOutlined, UploadOutlined, SearchOutlined, FileTextOutlined } from '@ant-design/icons'
import api from '../utils/api'

interface KnowledgeBase {
  id: string
  name: string
  description: string
  documents_count: number
  created_at: string
}

interface Document {
  id: string
  filename: string
  file_type: string
  file_size: number
  chunks_count: number
  status: string
}

export default function KnowledgeBases() {
  const [knowledgeBases, setKnowledgeBases] = useState<KnowledgeBase[]>([])
  const [loading, setLoading] = useState(true)
  const [createModalVisible, setCreateModalVisible] = useState(false)
  const [detailModalVisible, setDetailModalVisible] = useState(false)
  const [selectedKb, setSelectedKb] = useState<KnowledgeBase | null>(null)
  const [documents, setDocuments] = useState<Document[]>([])
  const [searchQuery, setSearchQuery] = useState('')
  const [searchResults, setSearchResults] = useState<any[]>([])
  const [searchModalVisible, setSearchModalVisible] = useState(false)
  const [form] = Form.useForm()

  useEffect(() => {
    fetchKnowledgeBases()
  }, [])

  const fetchKnowledgeBases = async () => {
    try {
      const response = await api.get('/knowledge')
      setKnowledgeBases(response.data)
    } catch (error) {
      message.error('获取知识库列表失败')
    } finally {
      setLoading(false)
    }
  }

  const createKnowledgeBase = async (values: any) => {
    try {
      await api.post('/knowledge', values)
      message.success('创建成功')
      setCreateModalVisible(false)
      form.resetFields()
      fetchKnowledgeBases()
    } catch (error) {
      message.error('创建失败')
    }
  }

  const deleteKnowledgeBase = async (id: string) => {
    try {
      await api.delete(`/knowledge/${id}`)
      message.success('删除成功')
      fetchKnowledgeBases()
    } catch (error) {
      message.error('删除失败')
    }
  }

  const openDetail = async (kb: KnowledgeBase) => {
    setSelectedKb(kb)
    setDetailModalVisible(true)
    try {
      const response = await api.get(`/knowledge/${kb.id}/documents`)
      setDocuments(response.data)
    } catch (error) {
      message.error('获取文档列表失败')
    }
  }

  const uploadDocument = async (file: File) => {
    if (!selectedKb) return

    const formData = new FormData()
    formData.append('file', file)

    try {
      await api.post(`/knowledge/${selectedKb.id}/documents`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      message.success('上传成功')
      // 刷新文档列表
      const response = await api.get(`/knowledge/${selectedKb.id}/documents`)
      setDocuments(response.data)
    } catch (error) {
      message.error('上传失败')
    }

    return false
  }

  const searchKnowledge = async () => {
    if (!selectedKb || !searchQuery) return

    try {
      const response = await api.post(`/knowledge/${selectedKb.id}/search`, {
        query: searchQuery,
        top_k: 5,
      })
      setSearchResults(response.data.results)
      setSearchModalVisible(true)
    } catch (error) {
      message.error('搜索失败')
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
        <h2 style={{ margin: 0 }}>知识库</h2>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => setCreateModalVisible(true)}>
          新建知识库
        </Button>
      </div>

      {knowledgeBases.length === 0 ? (
        <Empty
          description="暂无知识库"
          style={{ marginTop: 100 }}
        >
          <Button type="primary" onClick={() => setCreateModalVisible(true)}>
            创建第一个知识库
          </Button>
        </Empty>
      ) : (
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: 16 }}>
          {knowledgeBases.map((kb) => (
            <Card
              key={kb.id}
              hoverable
              onClick={() => openDetail(kb)}
              actions={[
                <SearchOutlined
                  key="search"
                  onClick={(e) => {
                    e.stopPropagation()
                    setSelectedKb(kb)
                    setSearchModalVisible(true)
                  }}
                />,
                <Popconfirm
                  key="delete"
                  title="确定删除此知识库？"
                  onConfirm={(e) => {
                    e?.stopPropagation()
                    deleteKnowledgeBase(kb.id)
                  }}
                >
                  <DeleteOutlined
                    style={{ color: '#ff4d4f' }}
                    onClick={(e) => e.stopPropagation()}
                  />
                </Popconfirm>,
              ]}
            >
              <Card.Meta
                title={kb.name}
                description={kb.description || '暂无描述'}
              />
              <div style={{ marginTop: 16, color: '#999', fontSize: 12 }}>
                文档数: {kb.documents_count}
                <br />
                创建: {new Date(kb.created_at).toLocaleString()}
              </div>
            </Card>
          ))}
        </div>
      )}

      {/* 创建知识库弹窗 */}
      <Modal
        title="新建知识库"
        open={createModalVisible}
        onCancel={() => setCreateModalVisible(false)}
        footer={null}
      >
        <Form form={form} onFinish={createKnowledgeBase} layout="vertical">
          <Form.Item name="name" label="名称" rules={[{ required: true }]}>
            <Input placeholder="知识库名称" />
          </Form.Item>
          <Form.Item name="description" label="描述">
            <Input.TextArea rows={3} placeholder="知识库描述" />
          </Form.Item>
          <Form.Item name="chunk_size" label="分块大小" initialValue={500}>
            <InputNumber min={100} max={2000} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="chunk_overlap" label="分块重叠" initialValue={50}>
            <InputNumber min={0} max={200} style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" block>
              创建
            </Button>
          </Form.Item>
        </Form>
      </Modal>

      {/* 知识库详情弹窗 */}
      <Modal
        title={selectedKb?.name}
        open={detailModalVisible}
        onCancel={() => setDetailModalVisible(false)}
        footer={null}
        width={700}
      >
        <div style={{ marginBottom: 16 }}>
          <Upload beforeUpload={uploadDocument} showUploadList={false}>
            <Button icon={<UploadOutlined />}>上传文档</Button>
          </Upload>
          <span style={{ marginLeft: 8, color: '#999' }}>
            支持 PDF、Word、TXT、Markdown
          </span>
        </div>

        <List
          dataSource={documents}
          renderItem={(doc) => (
            <List.Item>
              <List.Item.Meta
                avatar={<FileTextOutlined style={{ fontSize: 24, color: '#6366f1' }} />}
                title={doc.filename}
                description={`大小: ${(doc.file_size / 1024).toFixed(1)}KB | 分块: ${doc.chunks_count} | 状态: ${doc.status}`}
              />
            </List.Item>
          )}
        />
      </Modal>

      {/* 搜索弹窗 */}
      <Modal
        title="搜索知识库"
        open={searchModalVisible}
        onCancel={() => setSearchModalVisible(false)}
        footer={null}
        width={600}
      >
        <Input.Search
          placeholder="输入搜索内容"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          onSearch={searchKnowledge}
          enterButton
          style={{ marginBottom: 16 }}
        />

        <List
          dataSource={searchResults}
          renderItem={(result: any) => (
            <List.Item>
              <div style={{ width: '100%' }}>
                <div style={{ marginBottom: 4, color: '#999' }}>
                  相关度: {(result.score * 100).toFixed(1)}%
                </div>
                <div style={{ background: '#f5f5f5', padding: 12, borderRadius: 6 }}>
                  {result.content}
                </div>
              </div>
            </List.Item>
          )}
        />
      </Modal>
    </div>
  )
}
