import { Layout as AntLayout, Menu } from 'antd';
import { Outlet, useNavigate, useLocation } from 'react-router-dom';
import {
  DashboardOutlined,
  ToolOutlined,
  FileSearchOutlined,
  AlertOutlined,
  LogoutOutlined,
} from '@ant-design/icons';

const { Header, Sider, Content } = AntLayout;

export default function Layout() {
  const navigate = useNavigate();
  const location = useLocation();
  const role = localStorage.getItem('role');
  const displayName = localStorage.getItem('displayName');

  const menuItems = [
    { key: '/dashboard', icon: <DashboardOutlined />, label: '统计看板' },
    ...(role === 'admin'
      ? [{ key: '/devices', icon: <ToolOutlined />, label: '设备管理' }]
      : []),
    { key: '/inspections', icon: <FileSearchOutlined />, label: '巡检任务' },
    { key: '/workorders', icon: <AlertOutlined />, label: '异常工单' },
  ];

  const handleLogout = () => {
    localStorage.clear();
    navigate('/login');
  };

  return (
    <AntLayout style={{ minHeight: '100vh' }}>
      <Sider theme="dark" width={200}>
        <div style={{ color: '#fff', padding: '16px', textAlign: 'center', fontSize: '16px', fontWeight: 'bold' }}>
          巡检工单系统
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
        />
      </Sider>
      <AntLayout>
        <Header style={{ background: '#fff', padding: '0 24px', display: 'flex', justifyContent: 'flex-end', alignItems: 'center', gap: '16px' }}>
          <span>{displayName} ({role === 'admin' ? '管理员' : '巡检员'})</span>
          <LogoutOutlined onClick={handleLogout} style={{ cursor: 'pointer', fontSize: '18px' }} />
        </Header>
        <Content style={{ margin: '24px', padding: '24px', background: '#fff', borderRadius: '8px' }}>
          <Outlet />
        </Content>
      </AntLayout>
    </AntLayout>
  );
}
