import { MapPin, Phone, ReceiptText } from "lucide-react";
import { FormEvent, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";
import { createOrder, listCart } from "../../api/shop";
import { useAuth } from "../../auth/AuthContext";
import { EmptyState, ErrorBanner, LoadingBlock, useToast } from "../../components/Feedback";
import { CartItem } from "../../types";
import { money } from "../../utils/format";

export default function CheckoutPage() {
  const auth = useAuth();
  const navigate = useNavigate();
  const { showToast } = useToast();
  const [items, setItems] = useState<CartItem[]>([]);
  const [address, setAddress] = useState(auth.user?.address || "");
  const [phone, setPhone] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const total = useMemo(() => items.reduce((sum, item) => sum + Number(item.product?.price || 0) * item.quantity, 0), [items]);

  async function load() {
    setLoading(true);
    setError("");
    try {
      setItems(await listCart());
    } catch (err) {
      setError(err instanceof Error ? err.message : "结算信息加载失败");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!address.trim()) {
      setError("请填写收货地址");
      return;
    }
    if (!/^1\d{10}$/.test(phone.trim())) {
      setError("请输入 11 位手机号");
      return;
    }
    setSubmitting(true);
    setError("");
    try {
      await createOrder(address.trim(), phone.trim());
      showToast("订单创建成功", "success");
      navigate("/orders");
    } catch (err) {
      setError(err instanceof Error ? err.message : "创建订单失败");
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) return <LoadingBlock label="正在加载结算信息" />;
  if (error && items.length === 0) return <ErrorBanner message={error} onRetry={load} />;

  return (
    <div className="content-page">
      <div className="page-heading">
        <div>
          <p className="eyebrow">确认订单</p>
          <h1>填写收货信息并提交订单</h1>
        </div>
      </div>
      {items.length === 0 ? (
        <EmptyState title="没有可结算商品" description="购物车为空，无法创建订单。" />
      ) : (
        <div className="checkout-layout">
          <form className="panel-card form-stack" onSubmit={submit}>
            {error && <ErrorBanner message={error} />}
            <label className="field">
              <span>收货地址</span>
              <div className="field-control">
                <MapPin size={17} />
                <input value={address} onChange={(event) => setAddress(event.target.value)} placeholder="请输入详细收货地址" />
              </div>
            </label>
            <label className="field">
              <span>联系电话</span>
              <div className="field-control">
                <Phone size={17} />
                <input value={phone} onChange={(event) => setPhone(event.target.value)} placeholder="13800138000" />
              </div>
            </label>
            <button className="button primary wide" disabled={submitting}>
              <ReceiptText size={18} />
              {submitting ? "正在提交" : "提交订单"}
            </button>
          </form>
          <aside className="summary-card">
            {items.map((item) => (
              <div className="summary-row" key={item.id}>
                <span>
                  {item.product?.name} × {item.quantity}
                </span>
                <strong>{money(Number(item.product?.price || 0) * item.quantity)}</strong>
              </div>
            ))}
            <div className="summary-row total">
              <span>应付金额</span>
              <strong>{money(total)}</strong>
            </div>
          </aside>
        </div>
      )}
    </div>
  );
}
