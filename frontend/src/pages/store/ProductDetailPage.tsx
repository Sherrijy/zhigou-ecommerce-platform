import { ArrowLeft, PackageCheck, ShoppingCart } from "lucide-react";
import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { addCart, getProduct } from "../../api/shop";
import { useAuth } from "../../auth/AuthContext";
import { ErrorBanner, LoadingBlock, StatusBadge, useToast } from "../../components/Feedback";
import { Product } from "../../types";
import { money, productImage } from "../../utils/format";

export default function ProductDetailPage() {
  const params = useParams();
  const navigate = useNavigate();
  const auth = useAuth();
  const { showToast } = useToast();
  const [product, setProduct] = useState<Product | null>(null);
  const [quantity, setQuantity] = useState(1);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function load() {
    const id = Number(params.id);
    if (!id) return;
    setLoading(true);
    setError("");
    try {
      setProduct(await getProduct(id));
    } catch (err) {
      setError(err instanceof Error ? err.message : "商品加载失败");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, [params.id]);

  async function handleAddCart() {
    if (!product) return;
    if (!auth.user) {
      navigate("/login", { state: { from: `/products/${product.id}` } });
      return;
    }
    try {
      await addCart(product.id, quantity);
      showToast("已加入购物车", "success");
    } catch (err) {
      showToast(err instanceof Error ? err.message : "加入购物车失败", "error");
    }
  }

  if (loading) return <LoadingBlock label="正在加载商品详情" />;
  if (error) return <ErrorBanner message={error} onRetry={load} />;
  if (!product) return null;

  return (
    <div className="detail-page">
      <Link className="inline-link" to="/">
        <ArrowLeft size={17} />
        返回商品列表
      </Link>
      <section className="product-detail-card">
        <div className="detail-image">
          <img src={productImage(product.name, product.image_url)} alt={product.name} />
        </div>
        <div className="detail-info">
          <StatusBadge tone={product.status === "on_sale" ? "success" : "neutral"}>{product.status === "on_sale" ? "上架中" : "已下架"}</StatusBadge>
          <h1>{product.name}</h1>
          <p>{product.description}</p>
          <div className="detail-price">{money(product.price)}</div>
          <div className="stock-row">
            <PackageCheck size={18} />
            <span>库存 {product.stock}</span>
          </div>
          <div className="quantity-row">
            <span>数量</span>
            <button className="stepper" onClick={() => setQuantity((current) => Math.max(1, current - 1))}>
              -
            </button>
            <strong>{quantity}</strong>
            <button className="stepper" onClick={() => setQuantity((current) => Math.min(product.stock, current + 1))}>
              +
            </button>
          </div>
          <button className="button primary wide" disabled={product.status !== "on_sale" || product.stock <= 0} onClick={handleAddCart}>
            <ShoppingCart size={18} />
            加入购物车
          </button>
        </div>
      </section>
    </div>
  );
}
