import { useEffect, useState } from "react";
import { Alert, Button, Card, Form, Select, Space, Typography, message } from "antd";
import { useNavigate } from "react-router-dom";

import { api } from "../api/client";
import type { Target } from "../types";

const profiles = [
  { label: "Recon", value: "Recon" },
  { label: "Safe Deep", value: "Safe Deep" },
  { label: "Authenticated Deep", value: "Authenticated Deep" },
];

export function NewScanPage() {
  const [targets, setTargets] = useState<Target[]>([]);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    void api.listTargets().then(setTargets);
  }, []);

  const onFinish = async (values: { target_id: number; profile: string; locale: string }) => {
    setLoading(true);
    try {
      const scan = await api.createScan(values);
      message.success("扫描已创建");
      navigate(`/scans/${scan.id}`);
    } catch (error) {
      message.error(error instanceof Error ? error.message : "创建扫描失败");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Space direction="vertical" size={16} style={{ width: "100%" }}>
      <div className="page-title">
        <div>
          <Typography.Title level={2} style={{ margin: 0 }}>
            创建扫描
          </Typography.Title>
          <Typography.Paragraph className="muted">
            使用固定扫描预设，确保输出结果可审计、可复现。
          </Typography.Paragraph>
        </div>
      </div>

      <Card className="page-card">
        <Alert
          type="info"
          showIcon
          message="安全边界"
          description="Authenticated Deep 依赖已保存的会话状态。系统默认跳过未明确授权的写操作，只记录结构信息。"
          style={{ marginBottom: 16 }}
        />
        <Form layout="vertical" onFinish={(values) => void onFinish(values)} initialValues={{ locale: "zh-CN" }}>
          <Form.Item label="目标" name="target_id" rules={[{ required: true }]}>
            <Select
              placeholder="选择目标"
              options={targets.map((target) => ({
                label: `${target.name} (${target.base_url})`,
                value: target.id,
              }))}
            />
          </Form.Item>
          <Form.Item label="扫描预设" name="profile" rules={[{ required: true }]}>
            <Select options={profiles} />
          </Form.Item>
          <Form.Item label="报告语言" name="locale" rules={[{ required: true }]}>
            <Select options={[{ label: "中文", value: "zh-CN" }, { label: "English", value: "en-US" }]} />
          </Form.Item>
          <Button type="primary" htmlType="submit" loading={loading}>
            启动扫描
          </Button>
        </Form>
      </Card>
    </Space>
  );
}
