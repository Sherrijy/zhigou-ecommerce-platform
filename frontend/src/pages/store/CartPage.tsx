import { Minus, Plus, ShoppingBag, Trash2 } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { deleteCart, listCart, updateCart } from "../../api/shop";
import { EmptyState, ErrorBanner, LoadingBlock, useConfirm, useToast } from "../../components/Feedback";
import { CartItem } from "../../types";
import { money, productImage } from "../../utils/format";

export default function CartPage() {
  const navigate = useNavigate();
  const { showToast } = useToast();
  const { confirm } = useConfirm();
  const [items, setItems] = useState<CartItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const total = useMemo(() => items.reduce((sum, item) => sum + Number(item.product?.price || 0) * item.quantity, 0), [items]);

  async function load() {
    setLoading(true);
    setError("");
    try {
      setItems(await listCart());
    } catch (err) {
      setError(err instanceof Error ? err.message : "购物车加载失败");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function changeQuantity(item: CartItem, next: number) {
    if (next < 1) return;
    try {
      await updateCart(item.product_id, next);
      setItems((current) => current.map((entry) => (entry.product_id === item.product_id ? { ...entry, quantity: next } : entry)));
    } catch (err) {
      showToast(err instanceof Error ? err.message : "数量修改失败", "error");
    }
  }

  async function remove(item: CartItem) {
    const ok = await confirm({
      title: "删除购物车商品",
      message: `确认移除「${item.product?.name || item.product_id}」吗？`,
      confirmText: "删除",
      danger: true,
    });
    if (!ok) return;
    try {
      await deleteCart(item.product_id);
      setItems((current) => current.filter((entry) => entry.product_id !== item.product_id));
      showToast("已从购物车移除", "success");
    } catch (err) {
      showToast(err instanceof Error ? err.message : "删除失败", "error");
    }
  }

  if (loading) return <LoadingBlock label="正在加载购物车" />;
  if (error) return <ErrorBanner message={error} onRetry={load} />;

  return (
    <div className="content-page">
      <div className="page-heading">
        <div>
          <p className="eyebrow">购物车</p>
          <h1>确认商品和数量</h1>
        </div>
      </div>
      {items.length === 0 ? (
        <EmptyState
          title="购物车是空的"
          description="先去挑选一些商品，再回来统一结算。"
          action={
            <Link to="/" className="button primary compact">
              去逛逛
            </Link>
          }
        />
      ) : (
        <div className="cart-layout">
          <section className="cart-list">
            {items.map((item) => (
              <article className="cart-row" key={item.id}>
                <img src={productImage(item.product?.name || "商品", item.product?.image_url)} alt={item.product?.name || "商品"} />
                <div>
                  <Link to={`/products/${item.product_id}`} className="row-title">
                    {item.product?.name || `商品 ${item.product_id}`}
                  </Link>
                  <p>{item.product?.description}</p>
                </div>
                <strong>{money(item.product?.price)}</strong>
                <div className="quantity-row compact">
                  <button className="icon-button ghost small" onClick={() => changeQuantity(item, item.quantity - 1)}>
                    <Minus size={14} />
                  </button>
                  <span>{item.quantity}</span>
                  <button className="icon-button ghost small" onClick={() => changeQuantity(item, item.quantity + 1)}>
                    <Plus size={14} />
                  </button>
                </div>
                <button className="icon-button ghost danger-text" onClick={() => remove(item)} title="删除">
                  <Trash2 size={18} />
                </button>
              </article>
            ))}
          </section>
          <aside className="summary-card">
            <div className="summary-row">
              <span>商品件数</span>
              <strong>{items.reduce((sum, item) => sum + item.quantity, 0)}</strong>
            </div>
            <div className="summary-row total">
              <span>合计</span>
              <strong>{money(total)}</strong>
            </div>
            <button className="button primary wide" onClick={() => navigate("/checkout")}>
              <ShoppingBag size={18} />
              去结算
            </button>
          </aside>
        </div>
      )}
    </div>
  );
}
