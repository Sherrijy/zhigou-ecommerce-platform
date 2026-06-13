import { Search, ShoppingCart, SlidersHorizontal } from "lucide-react";
import { FormEvent, useEffect, useMemo, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { addCart, listCategories, listProducts } from "../../api/shop";
import { useAuth } from "../../auth/AuthContext";
import { EmptyState, ErrorBanner, LoadingBlock, StatusBadge, useToast } from "../../components/Feedback";
import { Category, Product } from "../../types";
import { money, productImage } from "../../utils/format";

export default function StoreHomePage() {
  const auth = useAuth();
  const navigate = useNavigate();
  const { showToast } = useToast();
  const [categories, setCategories] = useState<Category[]>([]);
  const [products, setProducts] = useState<Product[]>([]);
  const [hotProducts, setHotProducts] = useState<Product[]>([]);
  const [categoryId, setCategoryId] = useState<number | undefined>();
  const [keyword, setKeyword] = useState("");
  const [query, setQuery] = useState("");
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const flatCategories = useMemo(() => {
    const result: Category[] = [];
    categories.forEach((category) => {
      result.push(category);
      category.children?.forEach((child) => result.push(child));
    });
    return result;
  }, [categories]);

  async function loadCategories() {
    try {
      const data = await listCategories();
      setCategories(data);
    } catch {
      setCategories([]);
    }
  }

  async function loadProducts() {
    setLoading(true);
    setError("");
    try {
      const data = await listProducts({ category_id: categoryId, keyword: query, page, size: 12 });
      setProducts(data.products || []);
      setHotProducts(data.hot_products || []);
      setTotal(data.total || 0);
    } catch (err) {
      setError(err instanceof Error ? err.message : "商品列表加载失败");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadCategories();
  }, []);

  useEffect(() => {
    loadProducts();
  }, [categoryId, query, page]);

  function submit(event: FormEvent) {
    event.preventDefault();
    setPage(1);
    setQuery(keyword.trim());
  }

  async function handleAddCart(product: Product) {
    if (!auth.user) {
      navigate("/login", { state: { from: "/" } });
      return;
    }
    try {
      await addCart(product.id, 1);
      showToast("已加入购物车", "success");
    } catch (err) {
      showToast(err instanceof Error ? err.message : "加入购物车失败", "error");
    }
  }

  return (
    <div className="page-grid">
      <section className="market-toolbar">
        <div>
          <p className="eyebrow">商城首页</p>
          <h1>从浏览到售后，一站式完成你的购物旅程。</h1>
        </div>
        <form className="search-box" onSubmit={submit}>
          <Search size={18} />
          <input value={keyword} onChange={(event) => setKeyword(event.target.value)} placeholder="搜索商品名称" />
          <button className="button primary compact">搜索</button>
        </form>
      </section>

      <section className="catalog-layout">
        <aside className="filter-panel">
          <div className="section-title tight">
            <SlidersHorizontal size={18} />
            <span>分类筛选</span>
          </div>
          <button className={`category-item ${!categoryId ? "active" : ""}`} onClick={() => setCategoryId(undefined)}>
            全部商品
          </button>
          {flatCategories.map((category) => (
            <button
              key={category.id}
              className={`category-item ${categoryId === category.id ? "active" : ""} ${category.parent_id ? "child" : ""}`}
              onClick={() => {
                setPage(1);
                setCategoryId(category.id);
              }}
            >
              {category.name}
            </button>
          ))}
        </aside>

        <div className="catalog-content">
          {hotProducts.length > 0 && (
            <section className="hot-strip">
              <div className="section-title tight">
                <span>热门推荐</span>
                <StatusBadge tone="brand">今日热选</StatusBadge>
              </div>
              <div className="hot-grid">
                {hotProducts.slice(0, 4).map((product) => (
                  <Link className="hot-item" to={`/products/${product.id}`} key={product.id}>
                    <img src={productImage(product.name, product.image_url)} alt={product.name} />
                    <div>
                      <strong>{product.name}</strong>
                      <span>{money(product.price)}</span>
                    </div>
                  </Link>
                ))}
              </div>
            </section>
          )}

          {error && <ErrorBanner message={error} onRetry={loadProducts} />}
          {loading ? (
            <LoadingBlock label="正在加载商品" />
          ) : products.length === 0 ? (
            <EmptyState title="没有找到商品" description="可以换个关键词，或切换到全部分类。" />
          ) : (
            <>
              <div className="product-grid">
                {products.map((product) => (
                  <article className="product-card" key={product.id}>
                    <Link className="product-image" to={`/products/${product.id}`}>
                      <img src={productImage(product.name, product.image_url)} alt={product.name} />
                    </Link>
                    <div className="product-info">
                      <div>
                        <Link to={`/products/${product.id}`} className="product-name">
                          {product.name}
                        </Link>
                        <p>{product.description}</p>
                      </div>
                      <div className="product-footer">
                        <strong>{money(product.price)}</strong>
                        <button className="icon-button brand" title="加入购物车" onClick={() => handleAddCart(product)}>
                          <ShoppingCart size={18} />
                        </button>
                      </div>
                    </div>
                  </article>
                ))}
              </div>
              <div className="pagination">
                <button className="button subtle compact" disabled={page <= 1} onClick={() => setPage((current) => current - 1)}>
                  上一页
                </button>
                <span>
                  第 {page} 页 / 共 {Math.max(1, Math.ceil(total / 12))} 页
                </span>
                <button className="button subtle compact" disabled={page >= Math.ceil(total / 12)} onClick={() => setPage((current) => current + 1)}>
                  下一页
                </button>
              </div>
            </>
          )}
        </div>
      </section>
    </div>
  );
}
