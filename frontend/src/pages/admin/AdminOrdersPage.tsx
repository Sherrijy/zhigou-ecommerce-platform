import { RefreshCw } from "lucide-react";
import { useEffect, useState } from "react";
import { adminListOrders } from "../../api/shop";
import { EmptyState, ErrorBanner, LoadingBlock, StatusBadge } from "../../components/Feedback";
import { Order, OrderStatus } from "../../types";
import { dateTime, money, orderStatusText } from "../../utils/format";

const statusOptions: Array<{ value: "" | OrderStatus; label: string }> = [
  { value: "", label: "全部" },
  { value: "pending", label: "待支付" },
  { value: "paid", label: "已支付" },
  { value: "cancelled", label: "已取消" },
];

function statusTone(status: OrderStatus) {
  if (status === "paid" || status === "completed" || status === "shipped") return "success";
  if (status === "pending") return "warning";
  if (status === "cancelled") return "neutral";
  return "brand";
}

export default function AdminOrdersPage() {
  const [orders, setOrders] = useState<Order[]>([]);
  const [status, setStatus] = useState<"" | OrderStatus>("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function load() {
    setLoading(true);
    setError("");
    try {
      const data = await adminListOrders({ status: status || undefined, page: 1, size: 50 });
      setOrders(data.orders || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "订单加载失败");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, [status]);

  return (
    <div className="admin-page">
      <div className="admin-heading">
        <div>
          <p className="eyebrow">订单查看</p>
          <h1>查看店铺全部订单</h1>
        </div>
        <button className="button subtle compact" onClick={load}>
          <RefreshCw size={16} />
          刷新
        </button>
      </div>
      <div className="segmented admin-segmented">
        {statusOptions.map((option) => (
          <button key={option.value} className={status === option.value ? "active" : ""} onClick={() => setStatus(option.value)}>
            {option.label}
          </button>
        ))}
      </div>
      <section className="panel-card">
        {error && <ErrorBanner message={error} onRetry={load} />}
        {loading ? (
          <LoadingBlock label="正在加载订单" />
        ) : orders.length === 0 ? (
          <EmptyState title="暂无订单" description="顾客下单后，商家中心会按时间倒序展示。" />
        ) : (
          <div className="admin-table-wrap">
            <table className="admin-table">
              <thead>
                <tr>
                  <th>订单</th>
                  <th>用户</th>
                  <th>金额</th>
                  <th>状态</th>
                  <th>地址</th>
                  <th>时间</th>
                </tr>
              </thead>
              <tbody>
                {orders.map((order) => (
                  <tr key={order.id}>
                    <td>#{order.id}</td>
                    <td>{order.user_id}</td>
                    <td>{money(order.total_amount)}</td>
                    <td>
                      <StatusBadge tone={statusTone(order.status)}>{orderStatusText[order.status] || order.status}</StatusBadge>
                    </td>
                    <td>{order.address}</td>
                    <td>{dateTime(order.created_at)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
