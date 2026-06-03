import { useState, useEffect } from 'react';
import { Table, Tag, Button, message, Popconfirm } from 'antd';
import { CheckCircleOutlined } from '@ant-design/icons';
import dayjs from 'dayjs';
import api from '../utils/api';

interface WorkOrder {
  id: number;
  inspection_task_id: number;
  status: string;
  priority: string;
  created_at: string;
  closed_at: string | null;
  device_name: string | null;
  device_code: string | null;
  inspector_name: string | null;
  remark: string | null;
}

export default function WorkOrders() {
  const [orders, setOrders] = useState<WorkOrder[]>([]);
  const [loading, setLoading] = useState(false);

  const fetchOrders = async () => {
    setLoading(true);
    try {
      const res = await api.get('/api/workorders');
      setOrders(res.data);
    } catch {
      message.error('获取工单列表失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchOrders(); }, []);

  const handleClose = async (id: number) => {
    try {
      await api.put(`/api/workorders/${id}/close`);
      message.success('工单已关闭');
      fetchOrders();
    } catch {
      message.error('操作失败');
    }
  };

  const statusMap: Record<string, { color: string; label: string }> = {
    open: { color: 'orange', label: '待处理' },
    timeout: { color: 'red', label: '已超时' },
    closed: { color: 'green', label: '已关闭' },
  };

  const priorityColor: Record<string, string> = { high: 'red', medium: 'orange', low: 'green' };
  const priorityLabel: Record<string, string> = { high: '高', medium: '中', low: '低' };

  const columns = [
    { title: '工单ID', dataIndex: 'id', key: 'id' },
    { title: '设备', key: 'device', render: (_: any, r: WorkOrder) => r.device_name ? `${r.device_name} (${r.device_code})` : '-' },
    { title: '巡检员', dataIndex: 'inspector_name', key: 'inspector_name' },
    { title: '优先级', key: 'priority', render: (_: any, r: WorkOrder) => <Tag color={priorityColor[r.priority]}>{priorityLabel[r.priority]}</Tag> },
    { title: '状态', key: 'status', render: (_: any, r: WorkOrder) => { const s = statusMap[r.status]; return <Tag color={s?.color}>{s?.label}</Tag>; } },
    { title: '备注', dataIndex: 'remark', key: 'remark', ellipsis: true },
    { title: '创建时间', key: 'created_at', render: (_: any, r: WorkOrder) => dayjs(r.created_at).format('YYYY-MM-DD HH:mm') },
    {
      title: '操作', key: 'action',
      render: (_: any, r: WorkOrder) => r.status !== 'closed' ? (
        <Popconfirm title="确认关闭工单?" onConfirm={() => handleClose(r.id)}>
          <Button icon={<CheckCircleOutlined />} size="small" type="primary">关闭</Button>
        </Popconfirm>
      ) : null,
    },
  ];

  return (
    <div>
      <h2 style={{ marginBottom: 16 }}>异常工单列表</h2>
      <Table columns={columns} dataSource={orders} rowKey="id" loading={loading} />
    </div>
  );
}
