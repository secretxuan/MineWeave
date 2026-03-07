import { Outlet, useNavigate, useLocation } from 'react-router-dom'
import { Layout as AntLayout, Menu, Button, Dropdown, Avatar } from 'antd'
import {
  AppstoreOutlined,
  DatabaseOutlined,
  ApiOutlined,
  LogoutOutlined,
  UserOutlined,
} from '@ant-design/icons'
import { useAuthStore } from '../stores/authStore'

const { Header, Sider, Content } = AntLayout

export default function LayoutComponent() {
  const navigate = useNavigate()
  const location = useLocation()
  const { user, logout } = useAuthStore()

  const menuItems = [
    {
      key: '/workflows',
      icon: <AppstoreOutlined />,
      label: '工作流',
    },
    {
      key: '/knowledge',
      icon: <DatabaseOutlined />,
      label: '知识库',
    },
    {
      key: '/apps',
      icon: <ApiOutlined />,
      label: '应用',
    },
  ]

  const userMenuItems = [
    {
      key: 'profile',
      icon: <UserOutlined />,
      label: user?.email || '用户',
    },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出登录',
      danger: true,
    },
  ]

  const handleUserMenuClick = ({ key }: { key: string }) => {
    if (key === 'logout') {
      logout()
      navigate('/login')
    }
  }

  // 确定当前选中的菜单
  const getSelectedKey = () => {
    const path = location.pathname
    if (path.includes('/workflows')) return '/workflows'
    if (path.includes('/knowledge')) return '/knowledge'
    if (path.includes('/apps')) return '/apps'
    return '/workflows'
  }

  return (
    <AntLayout style={{ minHeight: '100vh', background: '#0a0a0a' }}>
      <Sider
        width={220}
        style={{
          background: '#141414',
          borderRight: '1px solid #333',
        }}
      >
        <div
          style={{
            height: 64,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'center',
            borderBottom: '1px solid #333',
          }}
        >
          <span
            style={{
              fontSize: 20,
              fontWeight: 'bold',
              color: '#fff',
              letterSpacing: 2,
            }}
          >
            MineWeave
          </span>
        </div>
        <Menu
          mode="inline"
          selectedKeys={[getSelectedKey()]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
          style={{
            borderRight: 0,
            background: 'transparent',
            color: '#888',
          }}
          theme="light"
        />
      </Sider>
      <AntLayout style={{ background: '#0a0a0a' }}>
        <Header
          style={{
            background: '#141414',
            padding: '0 24px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'flex-end',
            borderBottom: '1px solid #333',
            height: 64,
          }}
        >
          <Dropdown
            menu={{ items: userMenuItems, onClick: handleUserMenuClick }}
            placement="bottomRight"
          >
            <Button
              type="text"
              style={{ color: '#e5e5e5' }}
            >
              <Avatar
                icon={<UserOutlined />}
                style={{
                  marginRight: 8,
                  background: '#333',
                  color: '#888',
                }}
              />
              {user?.username}
            </Button>
          </Dropdown>
        </Header>
        <Content
          style={{
            margin: 0,
            background: '#0a0a0a',
            overflow: 'auto',
          }}
        >
          <Outlet />
        </Content>
      </AntLayout>
    </AntLayout>
  )
}
