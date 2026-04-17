import { Layout, Menu } from "antd";
import {
  AlertOutlined,
  FileSearchOutlined,
  FlagOutlined,
  HomeOutlined,
  LockOutlined,
  RadarChartOutlined,
  SafetyCertificateOutlined,
} from "@ant-design/icons";
import { Route, Routes, useLocation, useNavigate } from "react-router-dom";

import { AppHeader } from "./components/AppHeader";
import { CredentialsPage } from "./pages/CredentialsPage";
import { FindingDetailPage } from "./pages/FindingDetailPage";
import { LandingPage } from "./pages/LandingPage";
import { NewScanPage } from "./pages/NewScanPage";
import { ScanDetailPage } from "./pages/ScanDetailPage";
import { TargetsPage } from "./pages/TargetsPage";

const { Sider, Header, Content } = Layout;

const navItems = [
  { key: "/", icon: <HomeOutlined />, label: "启动页" },
  { key: "/targets", icon: <RadarChartOutlined />, label: "目标管理" },
  { key: "/scans/new", icon: <SafetyCertificateOutlined />, label: "创建扫描" },
  { key: "/credentials", icon: <LockOutlined />, label: "凭据与设置" },
  { key: "/placeholder-detail", icon: <FileSearchOutlined />, label: "扫描详情" },
  { key: "/placeholder-finding", icon: <AlertOutlined />, label: "漏洞详情" },
  { key: "/placeholder-remediation", icon: <FlagOutlined />, label: "修复视图" },
];

export default function App() {
  const location = useLocation();
  const navigate = useNavigate();
  const selectedKey = (() => {
    if (location.pathname.startsWith("/targets")) return "/targets";
    if (location.pathname.startsWith("/scans/new")) return "/scans/new";
    if (location.pathname.startsWith("/scans/")) return "/placeholder-detail";
    if (location.pathname.startsWith("/findings/")) return "/placeholder-finding";
    if (location.pathname.startsWith("/credentials")) return "/credentials";
    return "/";
  })();

  return (
    <Layout style={{ minHeight: "100vh" }}>
      <Sider breakpoint="lg" collapsedWidth="0" theme="light" width={240}>
        <div className="brand">Authorized Scanner</div>
        <Menu
          mode="inline"
          selectedKeys={[selectedKey || "/"]}
          items={navItems}
          onClick={({ key }) => {
            if (key === "/placeholder-detail") navigate("/scans/1");
            else if (key === "/placeholder-finding" || key === "/placeholder-remediation") navigate("/findings/1");
            else navigate(key);
          }}
        />
      </Sider>
      <Layout>
        <Header className="app-header">
          <AppHeader />
        </Header>
        <Content className="content-shell">
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/targets" element={<TargetsPage />} />
            <Route path="/scans/new" element={<NewScanPage />} />
            <Route path="/scans/:scanId" element={<ScanDetailPage />} />
            <Route path="/findings/:findingId" element={<FindingDetailPage />} />
            <Route path="/credentials" element={<CredentialsPage />} />
          </Routes>
        </Content>
      </Layout>
    </Layout>
  );
}
