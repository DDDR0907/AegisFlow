import { Alert, Button, Card, Col, List, Row, Space, Statistic, Typography } from "antd";
import { Link } from "react-router-dom";

export function LandingPage() {
  return (
    <Space direction="vertical" size={16} style={{ width: "100%" }}>
      <Card className="hero-card">
        <div className="page-title">
          <div>
            <Typography.Title style={{ marginTop: 0 }} level={2}>
              面向授权资产的修复导向扫描平台
            </Typography.Title>
            <Typography.Paragraph className="muted">
              v1 聚焦 Web 资产发现、配置弱点、登录态检查、静态资源暴露和非破坏性输入验证。
            </Typography.Paragraph>
          </div>
          <Space>
            <Button type="primary">
              <Link to="/scans/new">创建扫描</Link>
            </Button>
            <Button>
              <Link to="/targets">管理目标</Link>
            </Button>
          </Space>
        </div>
        <Alert
          type="warning"
          showIcon
          message="授权声明"
          description="仅可扫描你拥有或明确获授权的目标。系统默认跳过 POST/PUT/PATCH/DELETE 的主动提交，除非目标配置中显式允许。"
        />
      </Card>

      <Row gutter={[16, 16]}>
        <Col xs={24} md={8}>
          <Card className="page-card">
            <Statistic title="预设扫描档位" value={3} suffix="个" />
          </Card>
        </Col>
        <Col xs={24} md={8}>
          <Card className="page-card">
            <Statistic title="核心检查类别" value={6} suffix="类" />
          </Card>
        </Col>
        <Col xs={24} md={8}>
          <Card className="page-card">
            <Statistic title="报告导出格式" value={2} suffix="种" />
          </Card>
        </Col>
      </Row>

      <div className="page-grid">
        <Card className="page-card" title="主路径">
          <List
            dataSource={[
              "1. 新建目标并定义 scope / 写操作 allowlist",
              "2. 录制 Playwright 登录态或手工导入 storageState",
              "3. 选择 Recon / Safe Deep / Authenticated Deep",
              "4. 查看进度、证据、漏洞与修复建议",
              "5. 标记误报并导出 HTML / PDF 报告",
            ]}
            renderItem={(item) => <List.Item>{item}</List.Item>}
          />
        </Card>
        <Card className="page-card" title="设计边界">
          <List
            dataSource={[
              "不做横向移动、攻击利用链拼接、密码爆破或分布式扫网",
              "默认仅对 GET / HEAD / OPTIONS 与安全可重放表单做主动验证",
              "所有证据默认做脱敏处理，避免在界面与报告中泄漏凭据",
            ]}
            renderItem={(item) => <List.Item>{item}</List.Item>}
          />
        </Card>
      </div>
    </Space>
  );
}
