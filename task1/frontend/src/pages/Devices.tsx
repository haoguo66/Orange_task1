import { useState, useEffect } from 'react';
import { Table, Button, Modal, Form, Input, Select, Upload, message, Space, Popconfirm } from 'antd';
import { PlusOutlined, UploadOutlined, DeleteOutlined, EditOutlined } from '@ant-design/icons';
import api from '../utils/api';

interface Device {
  id: number;
  device_code: string;
  device_name: string;
  device_type: string;
  location: string;
  status: string;
  created_at: string;
}

export default function Devices() {
  const [devices, setDevices] = useState<Device[]>([]);
  const [loading, setLoading] = useState(false);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingDevice, setEditingDevice] = useState<Device | null>(null);
  const [form] = Form.useForm();

  const fetchDevices = async () => {
    setLoading(true);
    try {
      const res = await api.get('/api/devices');
      setDevices(res.data);
    } catch {
      message.error('获取设备列表失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { fetchDevices(); }, []);

  const handleSubmit = async () => {
    const values = await form.validateFields();
    try {
      if (editingDevice) {
        await api.put(`/api/devices/${editingDevice.id}`, values);
        message.success('更新成功');
      } else {
        await api.post('/api/devices', values);
        message.success('创建成功');
      }
      setModalOpen(false);
      form.resetFields();
      setEditingDevice(null);
      fetchDevices();
    } catch (err: any) {
      message.error(err.response?.data?.detail || '操作失败');
    }
  };

  const handleDelete = async (id: number) => {
    try {
      await api.delete(`/api/devices/${id}`);
      message.success('删除成功');
      fetchDevices();
    } catch {
      message.error('删除失败');
    }
  };

  const handleImport = async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    try {
      const res = await api.post('/api/devices/import', formData);
      message.success(`导入成功 ${res.data.success_count} 条，失败 ${res.data.error_count} 条`);
      if (res.data.errors?.length > 0) {
        Modal.warning({ title: '导入警告', content: res.data.errors.join('\n'), width: 500 });
      }
      fetchDevices();
    } catch (err: any) {
      message.error(err.response?.data?.detail || '导入失败');
    }
    return false;
  };

  const columns = [
    { title: '设备编号', dataIndex: 'device_code', key: 'device_code' },
    { title: '设备名称', dataIndex: 'device_name', key: 'device_name' },
    { title: '设备类型', dataIndex: 'device_type', key: 'device_type' },
    { title: '位置', dataIndex: 'location', key: 'location' },
    { title: '状态', dataIndex: 'status', key: 'status' },
    {
      title: '操作', key: 'action',
      render: (_: any, record: Device) => (
        <Space>
          <Button icon={<EditOutlined />} size="small" onClick={() => {
            setEditingDevice(record);
            form.setFieldsValue(record);
            setModalOpen(true);
          }}>编辑</Button>
          <Popconfirm title="确认删除?" onConfirm={() => handleDelete(record.id)}>
            <Button icon={<DeleteOutlined />} size="small" danger>删除</Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <div style={{ marginBottom: 16, display: 'flex', gap: 8 }}>
        <Button type="primary" icon={<PlusOutlined />} onClick={() => { setEditingDevice(null); form.resetFields(); setModalOpen(true); }}>
          新增设备
        </Button>
        <Upload accept=".csv" showUploadList={false} beforeUpload={(file) => handleImport(file)}>
          <Button icon={<UploadOutlined />}>CSV导入</Button>
        </Upload>
      </div>

      <Table columns={columns} dataSource={devices} rowKey="id" loading={loading} />

      <Modal
        title={editingDevice ? '编辑设备' : '新增设备'}
        open={modalOpen}
        onOk={handleSubmit}
        onCancel={() => { setModalOpen(false); setEditingDevice(null); form.resetFields(); }}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="device_code" label="设备编号" rules={[{ required: true, message: '请输入设备编号' }]}>
            <Input />
          </Form.Item>
          <Form.Item name="device_name" label="设备名称" rules={[{ required: true, message: '请输入设备名称' }]}>
            <Input />
          </Form.Item>
          <Form.Item name="device_type" label="设备类型" rules={[{ required: true, message: '请选择设备类型' }]}>
            <Select options={[
              { value: '空调设备', label: '空调设备' },
              { value: '电力设备', label: '电力设备' },
              { value: '消防设备', label: '消防设备' },
              { value: '电梯设备', label: '电梯设备' },
              { value: '其他', label: '其他' },
            ]} />
          </Form.Item>
          <Form.Item name="location" label="位置" rules={[{ required: true, message: '请输入位置' }]}>
            <Input />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
}
