import { useEffect, useState } from "react";
import { Alert, Button, Card, Form, Input, Select, Space, Typography, message } from "antd";

import { api } from "../api/client";
import type { Target } from "../types";

export function CredentialsPage() {
  const [targets, setTargets] = useState<Target[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    void api.listTargets().then(setTargets);
  }, []);

  const onFinish = async (values: { target_id: number; label: string; login_url?: string; storage_state?: string }) => {
    setLoading(true);
    try {
      await api.createSession(values.target_id, {
        label: values.label,
        login_url: values.login_url || undefined,
        storage_state: values.storage_state ? JSON.parse(values.storage_state) : undefined,
        interactive: false,
      });
      message.success("会话材料已保存");
    } catch (error) {
      message.error(error instanceof Error ? error.message : "保存失败");
    } finally {
      setLoading(false);
    }
  };

  const startInteractive = async (values: { target_id: number; label: string; login_url?: string }) => {
    setLoading(true);
    try {
      await api.createSession(values.target_id, {
        label: values.label,
        login_url: values.login_url || undefined,
        interactive: true,
      });
      message.success("已通过 Playwright 录制会话");
    } catch (error) {
      message.error(error instanceof Error ? error.message : "交互录制失败");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Space direction="vertical" size={16} style={{ width: "100%" }}>
      <div className="page-title">
        <div>
          <Typography.Title level={2} style={{ margin: 0 }}>
            凭据与设置
          </Typography.Title>
          <Typography.Paragraph className="muted">
            保存 Playwright storageState，供 Authenticated Deep 预设复用。
          </Typography.Paragraph>
        </div>
      </div>

      <div className="page-grid">
        <Card className="page-card" title="会话录制">
          <Alert
            type="info"
            showIcon
            message="推荐流程"
            description="在有桌面环境时，可触发交互式 Playwright 浏览器完成登录；CI 或远程环境则手动粘贴 storageState JSON。"
            style={{ marginBottom: 16 }}
          />
          <Form layout="vertical" onFinish={(values) => void onFinish(values)}>
            <Form.Item label="目标" name="target_id" rules={[{ required: true }]}>
              <Select
                options={targets.map((target) => ({
                  label: `${target.name} (${target.base_url})`,
                  value: target.id,
                }))}
              />
            </Form.Item>
            <Form.Item label="标签" name="label" initialValue="default" rules={[{ required: true }]}>
              <Input />
            </Form.Item>
            <Form.Item label="登录 URL" name="login_url">
              <Input placeholder="https://example.com/login" />
            </Form.Item>
            <Form.Item label="storageState JSON" name="storage_state">
              <Input.TextArea rows={10} placeholder='{"cookies": [], "origins": []}' />
            </Form.Item>
            <Space>
              <Button type="primary" htmlType="submit" loading={loading}>
                保存手工会话
              </Button>
            </Space>
          </Form>
        </Card>

        <Card className="page-card" title="交互式 Playwright">
          <Typography.Paragraph>
            如果后端安装了 Playwright 并可打开本地浏览器，可使用交互录制。触发后会打开登录页，你完成登录后在浏览器调试面板中继续，随后自动保存 storageState。
          </Typography.Paragraph>
          <Form layout="vertical" onFinish={(values) => void startInteractive(values)}>
            <Form.Item label="目标" name="target_id" rules={[{ required: true }]}>
              <Select
                options={targets.map((target) => ({
                  label: `${target.name} (${target.base_url})`,
                  value: target.id,
                }))}
              />
            </Form.Item>
            <Form.Item label="标签" name="label" initialValue="interactive-default" rules={[{ required: true }]}>
              <Input />
            </Form.Item>
            <Form.Item label="登录 URL" name="login_url">
              <Input placeholder="https://example.com/login" />
            </Form.Item>
            <Button htmlType="submit" loading={loading}>
              启动交互录制
            </Button>
          </Form>
        </Card>
      </div>
    </Space>
  );
}
