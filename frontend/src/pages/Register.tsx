import { Form, Input, Button, Card, message } from 'antd'
import { UserOutlined, LockOutlined, MailOutlined } from '@ant-design/icons'
import { useNavigate, Link } from 'react-router-dom'
import api from '../utils/api'

export default function Register() {
  const navigate = useNavigate()
  const [form] = Form.useForm()

  const onFinish = async (values: { email: string; username: string; password: string }) => {
    try {
      await api.post('/users/register', values)
      message.success('注册成功，请登录')
      navigate('/login')
    } catch (error: any) {
      message.error(error.response?.data?.detail || '注册失败')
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
          top: '25%',
          left: 0,
          right: 0,
          height: 1,
          background: 'linear-gradient(90deg, transparent, rgba(255,255,255,0.08), transparent)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          top: '75%',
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
          top: '15%',
          right: '25%',
          width: 5,
          height: 5,
          borderRadius: '50%',
          background: 'rgba(255,255,255,0.25)',
          boxShadow: '0 0 12px rgba(255,255,255,0.25)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          bottom: '30%',
          left: '18%',
          width: 4,
          height: 4,
          borderRadius: '50%',
          background: 'rgba(255,255,255,0.3)',
          boxShadow: '0 0 10px rgba(255,255,255,0.3)',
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
          <p style={{ color: '#666', marginTop: 8, fontSize: 13 }}>创建新账号</p>
        </div>
        <Form form={form} onFinish={onFinish} size="large">
          <Form.Item
            name="email"
            rules={[
              { required: true, message: '请输入邮箱' },
              { type: 'email', message: '请输入有效的邮箱' },
            ]}
          >
            <Input
              prefix={<MailOutlined style={{ color: '#666' }} />}
              placeholder="邮箱"
              style={{ background: '#1a1a1a', border: '1px solid #333', color: '#e5e5e5' }}
            />
          </Form.Item>
          <Form.Item
            name="username"
            rules={[{ required: true, message: '请输入用户名' }]}
          >
            <Input
              prefix={<UserOutlined style={{ color: '#666' }} />}
              placeholder="用户名"
              style={{ background: '#1a1a1a', border: '1px solid #333', color: '#e5e5e5' }}
            />
          </Form.Item>
          <Form.Item
            name="password"
            rules={[
              { required: true, message: '请输入密码' },
              { min: 6, message: '密码至少6位' },
            ]}
          >
            <Input.Password
              prefix={<LockOutlined style={{ color: '#666' }} />}
              placeholder="密码"
              style={{ background: '#1a1a1a', border: '1px solid #333', color: '#e5e5e5' }}
            />
          </Form.Item>
          <Form.Item
            name="confirmPassword"
            dependencies={['password']}
            rules={[
              { required: true, message: '请确认密码' },
              ({ getFieldValue }) => ({
                validator(_, value) {
                  if (!value || getFieldValue('password') === value) {
                    return Promise.resolve()
                  }
                  return Promise.reject(new Error('两次密码不一致'))
                },
              }),
            ]}
          >
            <Input.Password
              prefix={<LockOutlined style={{ color: '#666' }} />}
              placeholder="确认密码"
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
              注册
            </Button>
          </Form.Item>
        </Form>
        <div style={{ textAlign: 'center' }}>
          <Link to="/login" style={{ color: '#888', fontSize: 13 }}>
            已有账号？<span style={{ color: '#fff' }}>立即登录</span>
          </Link>
        </div>
      </Card>
    </div>
  )
}
