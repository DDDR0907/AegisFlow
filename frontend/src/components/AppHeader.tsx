import { Button, Space, Tag, Typography } from "antd";

export function AppHeader() {
  return (
    <Space style={{ width: "100%", justifyContent: "space-between" }}>
      <div>
        <Typography.Title level={4} style={{ margin: 0 }}>
          授权 Web 安全扫描器
        </Typography.Title>
        <Typography.Text type="secondary">
          仅面向已授权资产，默认跳过高风险写操作与破坏性验证
        </Typography.Text>
      </div>
      <Space>
        <Tag color="processing">单机模式</Tag>
        <Button href="/api/health" target="_blank">
          API Health
        </Button>
      </Space>
    </Space>
  );
}
