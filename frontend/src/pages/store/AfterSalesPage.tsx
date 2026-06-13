import { Send } from "lucide-react";
import { FormEvent, useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { createAfterSale, listAfterSales } from "../../api/shop";
import { EmptyState, ErrorBanner, LoadingBlock, StatusBadge, useToast } from "../../components/Feedback";
import { AfterSaleRequest, AfterSaleType } from "../../types";
import { afterSaleStatusText, afterSaleTypeText, dateTime } from "../../utils/format";

export default function AfterSalesPage() {
  const [searchParams] = useSearchParams();
  const { showToast } = useToast();
  const [requests, setRequests] = useState<AfterSaleRequest[]>([]);
  const [orderId, setOrderId] = useState(searchParams.get("order") || "");
  const [type, setType] = useState<AfterSaleType>("refund");
  const [reason, setReason] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  async function load() {
    setLoading(true);
    setError("");
    try {
      setRequests(await listAfterSales());
    } catch (err) {
      setError(err instanceof Error ? err.message : "售后列表加载失败");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  useEffect(() => {
    const order = searchParams.get("order");
    if (order) setOrderId(order);
  }, [searchParams]);

  async function submit(event: FormEvent) {
    event.preventDefault();
    const normalizedOrderId = orderId.trim();
    const orderIdMatch = normalizedOrderId.match(/\d+/);
    if (!orderIdMatch) {
      setError("请输入订单编号中的数字");
      return;
    }
    const parsedOrderId = Number(orderIdMatch[0]);
    if (!reason.trim()) {
      setError("请填写售后原因");
      return;
    }
    setSubmitting(true);
    setError("");
    try {
      await createAfterSale(parsedOrderId, type, reason.trim());
      showToast("售后申请已提交", "success");
      setReason("");
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "提交失败");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="content-page">
      <div className="page-heading">
        <div>
          <p className="eyebrow">售后服务</p>
          <h1>申请退款或查看进度</h1>
        </div>
      </div>
      <div className="after-layout">
        <form className="panel-card form-stack" onSubmit={submit}>
          <h2>发起售后</h2>
          {error && <ErrorBanner message={error} />}
          <label className="field">
            <span>订单编号</span>
            <input
              className="plain-input"
              value={orderId}
              onChange={(event) => setOrderId(event.target.value)}
              inputMode="numeric"
              placeholder="例如 1"
            />
          </label>
          <label className="field">
            <span>售后类型</span>
            <select value={type} onChange={(event) => setType(event.target.value as AfterSaleType)}>
              <option value="refund">仅退款</option>
              <option value="return">退货退款</option>
              <option value="exchange">换货</option>
            </select>
          </label>
          <label className="field">
            <span>原因</span>
            <textarea value={reason} onChange={(event) => setReason(event.target.value)} placeholder="请描述遇到的问题" rows={5} />
          </label>
          <button className="button primary wide" disabled={submitting}>
            <Send size={17} />
            {submitting ? "正在提交" : "提交申请"}
          </button>
        </form>
        <section className="panel-card">
          <div className="section-title">
            <span>售后记录</span>
          </div>
          {loading ? (
            <LoadingBlock label="正在加载售后记录" />
          ) : requests.length === 0 ? (
            <EmptyState title="暂无售后申请" description="提交后会在这里看到处理状态。" />
          ) : (
            <div className="simple-list vertical">
              {requests.map((item) => (
                <div key={item.id}>
                  <span>
                    订单 #{item.order_id} · {afterSaleTypeText[item.type] || item.type}
                    <small>{dateTime(item.created_at)}</small>
                  </span>
                  <StatusBadge tone={item.status === "rejected" ? "danger" : item.status === "pending" ? "warning" : "success"}>
                    {afterSaleStatusText[item.status] || item.status}
                  </StatusBadge>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
