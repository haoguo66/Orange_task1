import { useState, useEffect } from 'react';
import { Card, Row, Col, Statistic, Select, Table, Tag, message, Space } from 'antd';
import { AlertOutlined, ClockCircleOutlined, ToolOutlined, FileSearchOutlined } from '@ant-design/icons';
import dayjs from 'dayjs';
import api from '../utils/api';

interface Stats {
  total_devices: number;
  pending_inspections: number;
  abnormal_work_orders: number;
  timeout_work_orders: number;
}

export default function Dashboard() {
  const [stats, setStats] = useState<Stats>({ total_devices: 0, pending_inspections: 0, abnormal_work_orders: 0, timeout_work_orders: 0 });
  const [orders, setOrders] = useState<any[]>([]);
  const [inspectors, setInspectors] = useState<any[]>([]);
  const [filters, setFilters] = useState<{ status?: string; priority?: string; inspector_id?: number }>({});
  const [loading, setLoading] = useState(false);

  const buildParams = (f: typeof filters) => {
    const params: any = {};
    if (f.status) params.status = f.status;
    if (f.priority) params.priority = f.priority;
    if (f.inspector_id) params.inspector_id = f.inspector_id;
    return params;
  };

  const fetchData = async (f: typeof filters) => {
    setLoading(true);
    try {
      const params = buildParams(f);
      const [statsRes, ordersRes] = await Promise.all([
        api.get('/api/dashboard/stats', { params }),
        api.get('/api/workorders', { params }),
      ]);
      setStats(statsRes.data);
      setOrders(ordersRes.data);
    } catch {
      message.error('获取数据失败');
    } finally {
      setLoading(false);
    }
  };

  const fetchInspectors = async () => {
    try {
      const res = await api.get('/api/devices/inspectors');
      setInspectors(res.data);
    } catch { /* ignore */ }
  };

  useEffect(() => { fetchData(filters); fetchInspectors(); }, []);

  const handleFilterChange = (key: string, value: any) => {
    const newFilters = { ...filters, [key]: value || undefined };
    setFilters(newFilters);
    fetchData(newFilters);
  };

  const statusMap: Record<string, { color: string; label: string }> = {
    open: { color: 'orange', label: '待处理' },
    timeout: { color: 'red', label: '已超时' },
    closed: { color: 'green', label: '已关闭' },
  };
  const priorityColor: Record<string, string> = { high: 'red', medium: 'orange', low: 'green' };
  const priorityLabel: Record<string, string> = { high: '高', medium: '中', low: '低' };

  const columns = [
    { title: '工单ID', dataIndex: 'id', key: 'id', width: 80 },
    { title: '设备', key: 'device', render: (_: any, r: any) => r.device_name ? `${r.device_name} (${r.device_code})` : '-' },
    { title: '巡检员', dataIndex: 'inspector_name', key: 'inspector_name' },
    { title: '优先级', key: 'priority', render: (_: any, r: any) => <Tag color={priorityColor[r.priority]}>{priorityLabel[r.priority]}</Tag> },
    { title: '状态', key: 'status', render: (_: any, r: any) => { const s = statusMap[r.status]; return <Tag color={s?.color}>{s?.label}</Tag>; } },
    { title: '创建时间', key: 'created_at', render: (_: any, r: any) => dayjs(r.created_at).format('MM-DD HH:mm') },
  ];

  return (
    <div>
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card><Statistic title="设备总数" value={stats.total_devices} prefix={<ToolOutlined />} /></Card>
        </Col>
        <Col span={6}>
          <Card><Statistic title="待巡检数量" value={stats.pending_inspections} prefix={<FileSearchOutlined />} valueStyle={{ color: '#1890ff' }} /></Card>
        </Col>
        <Col span={6}>
          <Card><Statistic title="异常工单数" value={stats.abnormal_work_orders} prefix={<AlertOutlined />} valueStyle={{ color: '#faad14' }} /></Card>
        </Col>
        <Col span={6}>
          <Card><Statistic title="超时工单数" value={stats.timeout_work_orders} prefix={<ClockCircleOutlined />} valueStyle={{ color: '#ff4d4f' }} /></Card>
        </Col>
      </Row>

      <Space style={{ marginBottom: 16 }}>
        <Select allowClear placeholder="工单状态" style={{ width: 120 }} onChange={(v) => handleFilterChange('status', v)}
          options={[{ value: 'open', label: '待处理' }, { value: 'timeout', label: '已超时' }, { value: 'closed', label: '已关闭' }]} />
        <Select allowClear placeholder="优先级" style={{ width: 120 }} onChange={(v) => handleFilterChange('priority', v)}
          options={[{ value: 'high', label: '高' }, { value: 'medium', label: '中' }, { value: 'low', label: '低' }]} />
        <Select allowClear placeholder="巡检员" style={{ width: 120 }} onChange={(v) => handleFilterChange('inspector_id', v)}
          options={inspectors.map(i => ({ value: i.id, label: i.display_name }))} />
      </Space>

      <Table columns={columns} dataSource={orders} rowKey="id" loading={loading} size="small" />
    </div>
  );
}
