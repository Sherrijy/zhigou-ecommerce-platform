import { BadgeCheck, BotMessageSquare, CreditCard, PackageSearch, QrCode, RefreshCw, Wallet, XCircle } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { cancelOrder, getLogistics, listOrders, payOrder } from "../../api/shop";
import { EmptyState, ErrorBanner, LoadingBlock, StatusBadge, useConfirm, useToast } from "../../components/Feedback";
import { LogisticsRecord, Order, OrderStatus, PaymentRecord } from "../../types";
import { dateTime, money, orderStatusText } from "../../utils/format";

const statusOptions: Array<{ value: "" | OrderStatus; label: string }> = [
  { value: "", label: "全部" },
  { value: "pending", label: "待支付" },
  { value: "paid", label: "已支付" },
  { value: "cancelled", label: "已取消" },
];

const paymentMethods = [
  { value: "alipay", label: "支付宝", description: "即时模拟到账", icon: QrCode },
  { value: "wechat", label: "微信支付", description: "模拟扫码支付", icon: Wallet },
  { value: "mock", label: "余额支付", description: "演示账户扣款", icon: CreditCard },
] as const;

type PaymentMethod = (typeof paymentMethods)[number]["value"];

function statusTone(status: OrderStatus) {
  if (status === "paid" || status === "completed" || status === "shipped") return "success";
  if (status === "pending") return "warning";
  if (status === "cancelled") return "neutral";
  return "brand";
}

const logisticsStatusText: Record<string, string> = {
  picked_up: "已揽件",
  in_transit: "运输中",
  out_for_delivery: "派送中",
  delivered: "已签收",
};

function logisticsTone(status?: string) {
  if (status === "delivered") return "success";
  if (status === "out_for_delivery") return "warning";
  if (status === "picked_up" || status === "in_transit") return "brand";
  return "neutral";
}

export default function OrdersPage() {
  const { showToast } = useToast();
  const { confirm } = useConfirm();
  const [searchParams] = useSearchParams();
  const [orders, setOrders] = useState<Order[]>([]);
  const [status, setStatus] = useState<"" | OrderStatus>("");
  const [selected, setSelected] = useState<Order | null>(null);
  const [logistics, setLogistics] = useState<LogisticsRecord | null>(null);
  const [paymentMethod, setPaymentMethod] = useState<PaymentMethod>("alipay");
  const [payingOrderId, setPayingOrderId] = useState<number | null>(null);
  const [lastPayment, setLastPayment] = useState<PaymentRecord | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function load(preferredOrderId?: number) {
    setLoading(true);
    setError("");
    try {
      const data = await listOrders({ status: status || undefined, page: 1, size: 20 });
      const list = data.orders || [];
      setOrders(list);
      const focus = Number(searchParams.get("focus"));
      setSelected(list.find((item) => item.id === preferredOrderId) || list.find((item) => item.id === focus) || list[0] || null);
      setLogistics(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "订单加载失败");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, [status]);

  async function pay(order: Order) {
    setPayingOrderId(order.id);
    try {
      const data = await payOrder(order.id, paymentMethod);
      const paidOrder: Order = {
        ...data.order,
        status: "paid",
        paid_at: data.order.paid_at || data.payment.created_at,
        payment: data.payment,
      };
      setLastPayment(data.payment);
      setSelected(paidOrder);
      setOrders((current) => current.map((item) => (item.id === order.id ? paidOrder : item)));
      setLogistics(null);
      showToast(data.payment.status_text || "支付成功", "success");
    } catch (err) {
      showToast(err instanceof Error ? err.message : "支付失败", "error");
    } finally {
      setPayingOrderId(null);
    }
  }

  async function cancel(order: Order) {
    const ok = await confirm({
      title: "取消订单",
      message: `确认取消订单 #${order.id} 吗？库存会自动回滚。`,
      confirmText: "取消订单",
      danger: true,
    });
    if (!ok) return;
    try {
      await cancelOrder(order.id);
      showToast("订单已取消", "success");
      load();
    } catch (err) {
      showToast(err instanceof Error ? err.message : "取消失败", "error");
    }
  }

  async function loadLogistics(order: Order) {
    try {
      setLogistics(await getLogistics(order.id));
    } catch (err) {
      showToast(err instanceof Error ? err.message : "物流查询失败", "error");
    }
  }

  const payment = selected?.payment || (lastPayment?.order_id === selected?.id ? lastPayment : null);
  const paymentMethodText = payment?.payment_method || payment?.method;
  const currentPaymentMethod = paymentMethods.find((method) => method.value === paymentMethod) || paymentMethods[0];
  const logisticsStatus = logistics?.current_status || logistics?.status;
  const logisticsStatusLabel =
    logistics?.current_status_text || logistics?.status_text || (logisticsStatus ? logisticsStatusText[logisticsStatus] : "") || logisticsStatus || "物流更新中";

  return (
    <div className="content-page">
      <div className="page-heading">
        <div>
          <p className="eyebrow">我的订单</p>
          <h1>支付、取消、查看物流</h1>
        </div>
        <button className="button subtle compact" onClick={() => load()}>
          <RefreshCw size={16} />
          刷新
        </button>
      </div>
      <div className="segmented">
        {statusOptions.map((option) => (
          <button key={option.value} className={status === option.value ? "active" : ""} onClick={() => setStatus(option.value)}>
            {option.label}
          </button>
        ))}
      </div>
      {error && <ErrorBanner message={error} onRetry={load} />}
      {loading ? (
        <LoadingBlock label="正在加载订单" />
      ) : orders.length === 0 ? (
        <EmptyState title="暂无订单" description="完成一次下单后，这里会展示订单状态和操作。" />
      ) : (
        <div className="orders-layout">
          <section className="order-list">
            {orders.map((order) => (
              <button className={`order-item ${selected?.id === order.id ? "active" : ""}`} key={order.id} onClick={() => setSelected(order)}>
                <div>
                  <strong>订单 #{order.id}</strong>
                  <span>{dateTime(order.created_at)}</span>
                </div>
                <div>
                  <StatusBadge tone={statusTone(order.status)}>{orderStatusText[order.status] || order.status}</StatusBadge>
                  <strong>{money(order.total_amount)}</strong>
                </div>
              </button>
            ))}
          </section>
          {selected && (
            <section className="panel-card order-detail">
              <div className="detail-header">
                <div>
                  <p className="eyebrow">订单 #{selected.id}</p>
                  <h2>{money(selected.total_amount)}</h2>
                </div>
                <StatusBadge tone={statusTone(selected.status)}>{orderStatusText[selected.status] || selected.status}</StatusBadge>
              </div>
              <div className="info-grid">
                <span>收货地址</span>
                <strong>{selected.address}</strong>
                <span>联系电话</span>
                <strong>{selected.phone}</strong>
                <span>创建时间</span>
                <strong>{dateTime(selected.created_at)}</strong>
                {selected.paid_at && (
                  <>
                    <span>支付时间</span>
                    <strong>{dateTime(selected.paid_at)}</strong>
                  </>
                )}
              </div>
              {selected.status === "pending" && (
                <div className="payment-box">
                  <div className="payment-head">
                    <div>
                      <p className="eyebrow">模拟收银台</p>
                      <h3>确认支付 {money(selected.total_amount)}</h3>
                    </div>
                    <StatusBadge tone="warning">待支付</StatusBadge>
                  </div>
                  <div className="payment-methods" role="radiogroup" aria-label="支付方式">
                    {paymentMethods.map((method) => {
                      const Icon = method.icon;
                      return (
                        <button
                          key={method.value}
                          className={paymentMethod === method.value ? "active" : ""}
                          type="button"
                          onClick={() => setPaymentMethod(method.value)}
                          disabled={payingOrderId === selected.id}
                        >
                          <Icon size={18} />
                          <span>
                            <strong>{method.label}</strong>
                            <small>{method.description}</small>
                          </span>
                        </button>
                      );
                    })}
                  </div>
                  <div className="payment-summary">
                    <span>支付方式</span>
                    <strong>{currentPaymentMethod.label}</strong>
                    <span>订单金额</span>
                    <strong>{money(selected.total_amount)}</strong>
                  </div>
                  <button className="button primary wide" onClick={() => pay(selected)} disabled={payingOrderId === selected.id}>
                    <CreditCard size={18} />
                    {payingOrderId === selected.id ? "正在支付" : "确认模拟支付"}
                  </button>
                </div>
              )}
              {payment && selected.status !== "pending" && (
                <div className="payment-receipt success">
                  <div className="section-title tight">
                    <BadgeCheck size={18} />
                    <span>支付成功</span>
                    <StatusBadge tone="success">已完成</StatusBadge>
                  </div>
                  <div className="info-grid compact">
                    <span>流水号</span>
                    <strong>{payment.transaction_id || `PAY-${payment.id}`}</strong>
                    <span>支付方式</span>
                    <strong>{paymentMethodText || "-"}</strong>
                    <span>支付金额</span>
                    <strong>{money(payment.amount)}</strong>
                    <span>支付状态</span>
                    <strong>{payment.status_text || payment.status}</strong>
                    <span>记录时间</span>
                    <strong>{dateTime(payment.created_at)}</strong>
                  </div>
                </div>
              )}
              <div className="order-actions">
                {selected.status === "pending" && (
                  <button className="button danger compact" onClick={() => cancel(selected)} disabled={payingOrderId === selected.id}>
                    <XCircle size={16} />
                    取消订单
                  </button>
                )}
                <button className="button subtle compact" onClick={() => loadLogistics(selected)}>
                  <PackageSearch size={16} />
                  查看物流
                </button>
                <Link className="button subtle compact" to={`/after-sales?order=${selected.id}`}>
                  <BotMessageSquare size={16} />
                  申请售后
                </Link>
              </div>
              {selected.items && selected.items.length > 0 && (
                <div className="simple-list">
                  {selected.items.map((item) => (
                    <div key={item.id}>
                      <span>
                        {item.product_name} × {item.quantity}
                      </span>
                      <strong>{money(item.price * item.quantity)}</strong>
                    </div>
                  ))}
                </div>
              )}
              {logistics && (
                <div className="logistics-card">
                  <div className="section-title tight">
                    <span>{logistics.carrier}</span>
                    <StatusBadge tone={logisticsTone(logisticsStatus)}>{logisticsStatusLabel}</StatusBadge>
                  </div>
                  <p>
                    单号 {logistics.tracking_number} · 当前位置 {logistics.current_location}
                  </p>
                  <p>预计送达：{dateTime(logistics.estimated_delivery)}</p>
                  {logistics.timeline.length > 0 && (
                    <div className="logistics-timeline">
                      {logistics.timeline.map((item) => (
                        <div className="timeline-item" key={item.id}>
                          <div className="timeline-dot" />
                          <div>
                            <strong>{item.status_text || logisticsStatusText[item.status] || item.status}</strong>
                            <span>{dateTime(item.created_at)}</span>
                            <p>{item.description}</p>
                            <small>{item.location}</small>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </section>
          )}
        </div>
      )}
    </div>
  );
}
