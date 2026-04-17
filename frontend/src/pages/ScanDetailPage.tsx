import { useEffect, useMemo, useState } from "react";
import { Alert, Button, Card, Descriptions, List, Progress, Space, Statistic, Table, Typography, message } from "antd";
import { Link, useParams } from "react-router-dom";

import { api } from "../api/client";
import { SeverityTag } from "../components/SeverityTag";
import type { Finding, Scan } from "../types";

export function ScanDetailPage() {
  const { scanId = "" } = useParams();
  const [scan, setScan] = useState<(Scan & { findings: Finding[] }) | null>(null);
  const [findings, setFindings] = useState<Finding[]>([]);

  const loadData = async () => {
    try {
      const [scanData, findingsData] = await Promise.all([api.getScan(scanId), api.getFindings(scanId)]);
      setScan(scanData);
      setFindings(findingsData);
    } catch (error) {
      message.error(error instanceof Error ? error.message : "加载失败");
    }
  };

  useEffect(() => {
    void loadData();
  }, [scanId]);

  useEffect(() => {
    if (!scanId) return;
    const protocol = location.protocol === "https:" ? "wss" : "ws";
    const ws = new WebSocket(`${protocol}://${location.host}/api/scans/${scanId}/stream`);
    ws.onmessage = (event) => {
      const payload = JSON.parse(event.data) as {
        status: string;
        phase?: string;
        progress?: number;
        stats?: Record<string, unknown>;
      };
      setScan((current) =>
        current
          ? {
              ...current,
              status: payload.status,
              current_phase: payload.phase ?? current.current_phase,
              progress: payload.progress ?? current.progress,
              stats_json: payload.stats ?? current.stats_json,
            }
          : current,
      );
      if (payload.status === "completed") {
        void loadData();
      }
    };
    return () => ws.close();
  }, [scanId]);

  const severitySummary = useMemo(() => {
    const initial: Record<string, number> = { Critical: 0, High: 0, Medium: 0, Low: 0, Info: 0 };
    findings.forEach((finding) => {
      initial[finding.severity] = (initial[finding.severity] || 0) + 1;
    });
    return initial;
  }, [findings]);

  if (!scan) {
    return <Card className="page-card">加载扫描详情中...</Card>;
  }

  return (
    <Space direction="vertical" size={16} style={{ width: "100%" }}>
      <div className="page-title">
        <div>
          <Typography.Title level={2} style={{ margin: 0 }}>
            扫描详情 #{scan.id}
          </Typography.Title>
          <Typography.Paragraph className="muted">
            状态：{scan.status} / 阶段：{scan.current_phase}
          </Typography.Paragraph>
        </div>
        <Space>
          <Button href={`/api/reports/${scan.id}.html`} target="_blank">
            HTML 报告
          </Button>
          <Button href={`/api/reports/${scan.id}.pdf`} target="_blank">
            PDF 报告
          </Button>
        </Space>
      </div>

      {scan.error_message ? <Alert type="error" showIcon message={scan.error_message} /> : null}

      <Card className="page-card">
        <Progress percent={scan.progress} status={scan.status === "failed" ? "exception" : "active"} />
      </Card>

      <div className="metric-grid">
        {Object.entries(severitySummary).map(([level, count]) => (
          <Card className="page-card" key={level}>
            <Statistic title={level} value={count} />
          </Card>
        ))}
      </div>

      <div className="page-grid">
        <Card className="page-card" title="扫描概览">
          <Descriptions column={1} size="small">
            <Descriptions.Item label="Profile">{scan.profile}</Descriptions.Item>
            <Descriptions.Item label="Locale">{scan.locale}</Descriptions.Item>
            <Descriptions.Item label="使用会话">{scan.used_session ? "是" : "否"}</Descriptions.Item>
            <Descriptions.Item label="统计">{JSON.stringify(scan.stats_json)}</Descriptions.Item>
          </Descriptions>
        </Card>
        <Card className="page-card" title="风险摘要">
          <List
            dataSource={findings.slice(0, 5)}
            renderItem={(item) => (
              <List.Item actions={[<Link to={`/findings/${item.id}`}>查看</Link>]}>
                <List.Item.Meta title={item.title} description={item.endpoint} />
                <SeverityTag severity={item.severity} />
              </List.Item>
            )}
          />
        </Card>
      </div>

      <Card className="page-card" title="发现列表">
        <Table
          rowKey="id"
          dataSource={findings}
          pagination={{ pageSize: 8 }}
          columns={[
            { title: "严重级别", dataIndex: "severity", render: (value: string) => <SeverityTag severity={value} /> },
            { title: "标题", dataIndex: "title" },
            { title: "类别", dataIndex: "category" },
            { title: "Endpoint", dataIndex: "endpoint" },
            {
              title: "误报",
              dataIndex: "false_positive",
              render: (value: boolean) => (value ? "已标记" : "未标记"),
            },
            { title: "详情", render: (_, record: Finding) => <Link to={`/findings/${record.id}`}>打开</Link> },
          ]}
        />
      </Card>
    </Space>
  );
}
