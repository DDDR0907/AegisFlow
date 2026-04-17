import { Tag } from "antd";

const colorMap: Record<string, string> = {
  Critical: "red",
  High: "volcano",
  Medium: "gold",
  Low: "blue",
  Info: "default",
};

export function SeverityTag({ severity }: { severity: string }) {
  return <Tag color={colorMap[severity] || "default"}>{severity}</Tag>;
}
