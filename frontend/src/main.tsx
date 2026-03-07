import React from 'react'
import ReactDOM from 'react-dom/client'
import { ConfigProvider, theme } from 'antd'
import zhCN from 'antd/locale/zh_CN'
import App from './App'
import './index.css'

// 黑白灰科技风暗色主题配置
const darkTheme = {
  algorithm: theme.darkAlgorithm,
  token: {
    // 主色调
    colorPrimary: '#fff',
    colorSuccess: '#52c41a',
    colorWarning: '#faad14',
    colorError: '#ff4d4f',
    colorInfo: '#888',

    // 背景色
    colorBgContainer: '#1a1a1a',
    colorBgElevated: '#222',
    colorBgLayout: '#0a0a0a',
    colorBgSpotlight: '#141414',
    colorBgMask: 'rgba(0, 0, 0, 0.6)',

    // 边框
    colorBorder: '#333',
    colorBorderSecondary: '#2a2a2a',

    // 文字
    colorText: '#e5e5e5',
    colorTextSecondary: '#888',
    colorTextTertiary: '#666',
    colorTextQuaternary: '#444',

    // 圆角
    borderRadius: 8,
    borderRadiusLG: 12,
    borderRadiusSM: 4,

    // 阴影
    boxShadow: '0 2px 8px rgba(0, 0, 0, 0.3)',
    boxShadowSecondary: '0 4px 12px rgba(0, 0, 0, 0.4)',

    // 字体
    fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
  },
  components: {
    Button: {
      primaryShadow: '0 0 10px rgba(255, 255, 255, 0.1)',
    },
    Input: {
      colorBgContainer: '#222',
      colorBorder: '#333',
      hoverBorderColor: '#555',
      activeBorderColor: '#888',
    },
    Select: {
      colorBgContainer: '#222',
      colorBorder: '#333',
      optionSelectedBg: '#333',
    },
    Card: {
      colorBgContainer: '#1a1a1a',
      colorBorderSecondary: '#333',
    },
    Menu: {
      darkItemBg: '#141414',
      darkItemSelectedBg: '#222',
      darkItemHoverBg: '#1a1a1a',
    },
    Drawer: {
      colorBgElevated: '#1a1a1a',
    },
    Modal: {
      colorBgElevated: '#1a1a1a',
    },
    Collapse: {
      colorBgContainer: '#1a1a1a',
      headerBg: '#141414',
    },
    Form: {
      labelColor: '#888',
    },
  },
}

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <ConfigProvider locale={zhCN} theme={darkTheme}>
      <App />
    </ConfigProvider>
  </React.StrictMode>,
)
