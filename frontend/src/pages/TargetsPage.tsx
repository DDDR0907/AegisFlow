import { useEffect, useState } from "react";
import { Button, Card, Form, Input, InputNumber, Modal, Space, Table, Tag, Typography, message } from "antd";

import { api } from "../api/client";
import type { Target } from "../types";

export function TargetsPage() {
  const [targets, setTargets] = useState<Target[]>([]);
  const [open, setOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [form] = Form.useForm();

  const loadTargets = async () => {
    const data = await api.listTargets();
    setTargets(data);
  };

  useEffect(() => {
    void loadTargets();
  }, []);

  const handleSubmit = async () => {
    setLoading(true);
    try {
      const values = await form.validateFields();
      await api.createTarget({
        ...values,
        scope_rules: values.scope_rules ? values.scope_rules.split("\n").filter(Boolean) : ["/"],
        allowed_write_paths: values.allowed_write_paths
          ? values.allowed_write_paths.split("\n").filter(Boolean)
          : [],
      });
      message.success("目标已创建");
      setOpen(false);
      form.resetFields();
      await loadTargets();
    } catch (error) {
      if (error instanceof Error) {
        message.error(error.message);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <Space direction="vertical" size={16} style={{ width: "100%" }}>
      <div className="page-title">
        <div>
          <Typography.Title level={2} style={{ margin: 0 }}>
            目标管理
          </Typography.Title>
          <Typography.Paragraph className="muted">
            管理域名、根 URL、扫描范围、速率限制和写操作 allowlist。
          </Typography.Paragraph>
        </div>
        <Button type="primary" onClick={() => setOpen(true)}>
          新建目标
        </Button>
      </div>

      <Card className="page-card">
        <Table
          rowKey="id"
          dataSource={targets}
          pagination={false}
          columns={[
            { title: "ID", dataIndex: "id", width: 80 },
            { title: "名称", dataIndex: "name" },
            { title: "Base URL", dataIndex: "base_url" },
            {
              title: "Scope",
              dataIndex: "scope_rules",
              render: (rules: string[]) => rules.map((rule) => <Tag key={rule}>{rule}</Tag>),
            },
            { title: "速率", dataIndex: "rate_limit", render: (value: number) => `${value} req/s` },
            { title: "认证模式", dataIndex: "auth_mode" },
          ]}
        />
      </Card>

      <Modal
        title="新建目标"
        open={open}
        onCancel={() => setOpen(false)}
        onOk={() => void handleSubmit()}
        okButtonProps={{ loading }}
      >
        <Form layout="vertical" form={form}>
          <Form.Item label="目标名称" name="name" rules={[{ required: true }]}>
            <Input placeholder="例如：主站生产环境" />
          </Form.Item>
          <Form.Item label="Base URL" name="base_url" rules={[{ required: true, type: "url" }]}>
            <Input placeholder="https://example.com" />
          </Form.Item>
          <Form.Item label="扫描范围（每行一个前缀）" name="scope_rules" initialValue="/">
            <Input.TextArea rows={4} />
          </Form.Item>
          <Form.Item label="写操作 allowlist（每行一个路径前缀）" name="allowed_write_paths">
            <Input.TextArea rows={3} placeholder="/safe-replay" />
          </Form.Item>
          <Form.Item label="请求速率限制" name="rate_limit" initialValue={5}>
            <InputNumber min={1} max={50} style={{ width: "100%" }} />
          </Form.Item>
          <Form.Item label="认证模式" name="auth_mode" initialValue="none">
            <Input placeholder="none / session" />
          </Form.Item>
        </Form>
      </Modal>
    </Space>
  );
}
