import { useEffect, useState } from "react";
import { Button, Card, Descriptions, Space, Switch, Tag, Typography, message } from "antd";
import { useParams } from "react-router-dom";

import { api } from "../api/client";
import { SeverityTag } from "../components/SeverityTag";
import type { Finding } from "../types";

export function FindingDetailPage() {
  const { findingId = "" } = useParams();
  const [finding, setFinding] = useState<Finding | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    void api.getFinding(findingId).then(setFinding).catch((error) => {
      message.error(error instanceof Error ? error.message : "加载漏洞失败");
    });
  }, [findingId]);

  const toggleFalsePositive = async (checked: boolean) => {
    setSaving(true);
    try {
      const updated = await api.updateFalsePositive(findingId, checked);
      setFinding(updated);
      message.success("误报状态已更新");
    } catch (error) {
      message.error(error instanceof Error ? error.message : "更新失败");
    } finally {
      setSaving(false);
    }
  };

  if (!finding) {
    return <Card className="page-card">加载漏洞详情中...</Card>;
  }

  return (
    <Space direction="vertical" size={16} style={{ width: "100%" }}>
      <div className="page-title">
        <div>
          <Typography.Title level={2} style={{ margin: 0 }}>
            漏洞详情 #{finding.id}
          </Typography.Title>
          <Typography.Paragraph className="muted">按修复与复测视角组织证据。</Typography.Paragraph>
        </div>
        <Space>
          <SeverityTag severity={finding.severity} />
          <Switch checked={finding.false_positive} loading={saving} onChange={(checked) => void toggleFalsePositive(checked)} />
        </Space>
      </div>

      <Card className="page-card">
        <Descriptions column={1}>
          <Descriptions.Item label="标题">{finding.title}</Descriptions.Item>
          <Descriptions.Item label="类别">{finding.category}</Descriptions.Item>
          <Descriptions.Item label="端点">{finding.endpoint}</Descriptions.Item>
          <Descriptions.Item label="影响">{finding.impact}</Descriptions.Item>
          <Descriptions.Item label="修复建议">{finding.remediation}</Descriptions.Item>
          <Descriptions.Item label="复测建议">{finding.retest}</Descriptions.Item>
          <Descriptions.Item label="标签">
            {finding.tags.map((tag) => (
              <Tag key={`${tag.framework}-${tag.id}`}>{tag.framework} {tag.id}</Tag>
            ))}
          </Descriptions.Item>
        </Descriptions>
      </Card>

      <Card className="page-card" title="证据">
        <pre>{JSON.stringify(finding.evidence, null, 2)}</pre>
      </Card>
    </Space>
  );
}
