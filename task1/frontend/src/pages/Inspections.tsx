import { useState, useEffect } from 'react';
import { Table, Button, Modal, Form, Select, DatePicker, Tag, message, Upload, Input } from 'antd';
import { PlusOutlined, CheckCircleOutlined } from '@ant-design/icons';
import dayjs from 'dayjs';
import api from '../utils/api';

interface InspectionTask {
  id: number;
  device_id: number;
  inspector_id: number;
  planned_time: string;
  priority: string;
  status: string;
  result: string | null;
  remark: string | null;
  image_path: string | null;
  completed_at: string | null;
  device: { device_code: string; device_name: string; location: string } | null;
  inspector_name: string | null;
}

export default function Inspections() {
  const [tasks, setTasks] = useState<InspectionTask[]>([]);
  const [loading, setLoading] = useState(false);
  const [createOpen, setCreateOpen] = useState(false);
  const [submitOpen, setSubmitOpen] = useState(false);
  const [currentTask, setCurrentTask] = useState<InspectionTask | null>(null);
  const [devices, setDevices] = useState<any[]>([]);
  const [inspectors, setInspectors] = useState<any[]>([]);
  const [form] = Form.useForm();
  const [submitForm] = Form.useForm();
  const role = localStorage.getItem('role');

  const fetchTasks = async () => {
    setLoading(true);
    try {
      const res = await api.get('/api/inspections');
      setTasks(res.data);
    } catch {
      message.error('获取任务列表失败');
    } finally {
      setLoading(false);
    }
  };

  const fetchDevicesAndInspectors = async () => {
    try {
      const [devRes, insRes] = await Promise.all([
        api.get('/api/devices'),
        api.get('/api/devices/inspectors'),
      ]);
      setDevices(devRes.data);
      setInspectors(insRes.data);
    } catch { /* ignore */ }
  };

  useEffect(() => { fetchTasks(); fetchDevicesAndInspectors(); }, []);

  const handleCreate = async () => {
    const values = await form.validateFields();
    try {
      await api.post('/api/inspections', {
        ...values,
        planned_time: values.planned_time.toISOString(),
      });
      message.success('创建成功');
      setCreateOpen(false);
      form.resetFields();
      fetchTasks();
    } catch (err: any) {
      message.error(err.response?.data?.detail || '创建失败');
    }
  };

  const handleSubmit = async () => {
    if (!currentTask) return;
    const values = await submitForm.validateFields();
    const formData = new FormData();
    formData.append('result', values.result);
    if (values.remark) formData.append('remark', values.remark);
    if (values.image?.[0]?.originFileObj) {
      formData.append('image', values.image[0].originFileObj);
    }
    try {
      await api.post(`/api/inspections/${currentTask.id}/submit`, formData);
      message.success('提交成功');
      setSubmitOpen(false);
      submitForm.resetFields();
      setCurrentTask(null);
      fetchTasks();
    } catch (err: any) {
      message.error(err.response?.data?.detail || '提交失败');
    }
  };

  const priorityColor: Record<string, string> = { high: 'red', medium: 'orange', low: 'green' };
  const priorityLabel: Record<string, string> = { high: '高', medium: '中', low: '低' };

  const columns = [
    { title: '设备', key: 'device', render: (_: any, r: InspectionTask) => r.device ? `${r.device.device_name} (${r.device.device_code})` : '-' },
    { title: '位置', key: 'location', render: (_: any, r: InspectionTask) => r.device?.location || '-' },
    { title: '巡检员', dataIndex: 'inspector_name', key: 'inspector_name' },
    { title: '计划时间', key: 'planned_time', render: (_: any, r: InspectionTask) => dayjs(r.planned_time).format('YYYY-MM-DD HH:mm') },
    { title: '优先级', key: 'priority', render: (_: any, r: InspectionTask) => <Tag color={priorityColor[r.priority]}>{priorityLabel[r.priority]}</Tag> },
    { title: '状态', key: 'status', render: (_: any, r: InspectionTask) => r.status === 'completed' ? <Tag color="blue">已完成</Tag> : <Tag>待巡检</Tag> },
    { title: '结果', key: 'result', render: (_: any, r: InspectionTask) => r.result === 'normal' ? <Tag color="green">正常</Tag> : r.result === 'abnormal' ? <Tag color="red">异常</Tag> : '-' },
    {
      title: '操作', key: 'action',
      render: (_: any, r: InspectionTask) => r.status === 'pending' ? (
        <Button icon={<CheckCircleOutlined />} size="small" type="primary" onClick={() => { setCurrentTask(r); setSubmitOpen(true); submitForm.resetFields(); }}>
          提交结果
        </Button>
      ) : null,
    },
  ];

  return (
    <div>
      {role === 'admin' && (
        <div style={{ marginBottom: 16 }}>
          <Button type="primary" icon={<PlusOutlined />} onClick={() => { setCreateOpen(true); form.resetFields(); }}>
            创建巡检计划
          </Button>
        </div>
      )}

      <Table columns={columns} dataSource={tasks} rowKey="id" loading={loading} />

      <Modal title="创建巡检计划" open={createOpen} onOk={handleCreate} onCancel={() => setCreateOpen(false)}>
        <Form form={form} layout="vertical">
          <Form.Item name="device_id" label="设备" rules={[{ required: true, message: '请选择设备' }]}>
            <Select options={devices.map(d => ({ value: d.id, label: `${d.device_name} (${d.device_code})` }))} showSearch optionFilterProp="label" />
          </Form.Item>
          <Form.Item name="inspector_id" label="巡检员" rules={[{ required: true, message: '请选择巡检员' }]}>
            <Select options={inspectors.map(i => ({ value: i.id, label: i.display_name }))} />
          </Form.Item>
          <Form.Item name="planned_time" label="计划时间" rules={[{ required: true, message: '请选择计划时间' }]}>
            <DatePicker showTime style={{ width: '100%' }} />
          </Form.Item>
          <Form.Item name="priority" label="优先级" rules={[{ required: true, message: '请选择优先级' }]}>
            <Select options={[
              { value: 'high', label: '高' },
              { value: 'medium', label: '中' },
              { value: 'low', label: '低' },
            ]} />
          </Form.Item>
        </Form>
      </Modal>

      <Modal title="提交巡检结果" open={submitOpen} onOk={handleSubmit} onCancel={() => { setSubmitOpen(false); setCurrentTask(null); }}>
        <Form form={submitForm} layout="vertical">
          <Form.Item name="result" label="巡检结果" rules={[{ required: true, message: '请选择巡检结果' }]}>
            <Select options={[
              { value: 'normal', label: '正常' },
              { value: 'abnormal', label: '异常' },
            ]} />
          </Form.Item>
          <Form.Item name="remark" label="备注">
            <Input.TextArea rows={3} />
          </Form.Item>
          <Form.Item name="image" label="现场图片" valuePropName="fileList" getValueFromEvent={(e) => Array.isArray(e) ? e : e?.fileList}>
            <Upload beforeUpload={() => false} maxCount={1} listType="picture">
              <Button>上传图片</Button>
            </Upload>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
