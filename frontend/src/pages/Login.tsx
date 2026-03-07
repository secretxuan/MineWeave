import { Form, Input, Button, Card, message } from 'antd'
import { UserOutlined, LockOutlined } from '@ant-design/icons'
import { useNavigate, Link } from 'react-router-dom'
import { useAuthStore } from '../stores/authStore'
import api from '../utils/api'

export default function Login() {
  const navigate = useNavigate()
  const { setAuth } = useAuthStore()
  const [form] = Form.useForm()

  const onFinish = async (values: { email: string; password: string }) => {
    try {
      const response = await api.post('/users/login', values)
      const { access_token } = response.data

      // 获取用户信息
      const userResponse = await api.get('/users/me', {
        headers: { Authorization: `Bearer ${access_token}` },
      })

      setAuth(access_token, userResponse.data)
      message.success('登录成功')
      navigate('/')
    } catch (error: any) {
      message.error(error.response?.data?.detail || '登录失败')
    }
  }

  return (
    <div
      style={{
        height: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: '#0a0a0a',
        position: 'relative',
        overflow: 'hidden',
      }}
    >
      {/* 科技感网格背景 */}
      <div
        style={{
          position: 'absolute',
          top: 0,
          left: 0,
          right: 0,
          bottom: 0,
          backgroundImage: `
            linear-gradient(rgba(255, 255, 255, 0.03) 1px, transparent 1px),
            linear-gradient(90deg, rgba(255, 255, 255, 0.03) 1px, transparent 1px)
          `,
          backgroundSize: '50px 50px',
        }}
      />

      {/* 装饰性渐变线条 */}
      <div
        style={{
          position: 'absolute',
          top: '30%',
          left: 0,
          right: 0,
          height: 1,
          background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.1), transparent)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          top: '70%',
          left: 0,
          right: 0,
          height: 1,
          background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.05), transparent)',
        }}
      />

      {/* 发光圆点装饰 */}
      <div
        style={{
          position: 'absolute',
          top: '20%',
          left: '15%',
          width: 4,
          height: 4,
          borderRadius: '50%',
          background: 'rgba(255,255,255,0.3)',
          boxShadow: '0 0 10px rgba(255,255,255,0.3)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          bottom: '25%',
          right: '20%',
          width: 6,
          height: 6,
          borderRadius: '50%',
          background: 'rgba(255,255,255,0.2)',
          boxShadow: '0 0 15px rgba(255,255,255,0.2)',
        }}
      />

      <Card
        style={{
          width: 400,
          background: '#141414',
          border: '1px solid #333',
          boxShadow: '0 8px 32px rgba(0,0,0,0.4)',
          borderRadius: 16,
          position: 'relative',
          zIndex: 1,
        }}
        styles={{ body: { padding: 32 } }}
      >
        <div style={{ textAlign: 'center', marginBottom: 32 }}>
          <h1
            style={{
              fontSize: 32,
              margin: 0,
              color: '#fff',
              fontWeight: 700,
              letterSpacing: 2,
            }}
          >
            MineWeave
          </h1>
          <div
            style={{
              width: 60,
              height: 2,
              background: 'linear-gradient(90deg, transparent, #fff, transparent)',
              margin: '12px auto',
            }}
          />
          <p style={{ color: '#666', marginTop: 8, fontSize: 13 }}>AI 工作流自动化平台</p>
        </div>
        <Form form={form} onFinish={onFinish} size="large">
          <Form.Item
            name="email"
            rules={[{ required: true, message: '请输入邮箱' }]}
          >
            <Input
              prefix={<UserOutlined style={{ color: '#666' }} />}
              placeholder="邮箱"
              style={{ background: '#1a1a1a', border: '1px solid #333', color: '#e5e5e5' }}
            />
          </Form.Item>
          <Form.Item
            name="password"
            rules={[{ required: true, message: '请输入密码' }]}
          >
            <Input.Password
              prefix={<LockOutlined style={{ color: '#666' }} />}
              placeholder="密码"
              style={{ background: '#1a1a1a', border: '1px solid #333', color: '#e5e5e5' }}
            />
          </Form.Item>
          <Form.Item>
            <Button
              type="primary"
              htmlType="submit"
              block
              style={{
                background: '#fff',
                color: '#000',
                fontWeight: 600,
                height: 48,
                fontSize: 15,
                border: 'none',
              }}
            >
              登录
            </Button>
          </Form.Item>
        </Form>
        <div style={{ textAlign: 'center' }}>
          <Link to="/register" style={{ color: '#888', fontSize: 13 }}>
            没有账号？<span style={{ color: '#fff' }}>立即注册</span>
          </Link>
        </div>
      </Card>
    </div>
  )
}
