import { Edit3, Plus, RefreshCw } from "lucide-react";
import { FormEvent, useEffect, useState } from "react";
import {
  adminCreateProduct,
  adminListCategories,
  adminListProducts,
  adminUpdateProduct,
  adminUpdateProductStatus,
  ProductInput,
} from "../../api/shop";
import { EmptyState, ErrorBanner, LoadingBlock, StatusBadge, useToast } from "../../components/Feedback";
import { Category, Product, ProductStatus } from "../../types";
import { money, productImage, productStatusText } from "../../utils/format";

const initialForm: ProductInput = {
  name: "",
  description: "",
  price: 0,
  stock: 0,
  category_id: 0,
  image_url: "",
};

export default function AdminProductsPage() {
  const { showToast } = useToast();
  const [products, setProducts] = useState<Product[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [editing, setEditing] = useState<Product | null>(null);
  const [form, setForm] = useState<ProductInput>(initialForm);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  async function load() {
    setLoading(true);
    setError("");
    try {
      const [productData, categoryData] = await Promise.all([adminListProducts({ page: 1, size: 50 }), adminListCategories()]);
      setProducts(productData.products || []);
      setCategories(categoryData.categories || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "商品加载失败");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  function startEdit(product: Product) {
    setEditing(product);
    setForm({
      name: product.name,
      description: product.description,
      price: product.price,
      stock: product.stock,
      category_id: product.category_id,
      image_url: product.image_url || "",
    });
  }

  function resetForm() {
    setEditing(null);
    setForm(initialForm);
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!form.name.trim() || !form.description.trim() || !form.category_id) {
      setError("请完整填写商品名称、描述和分类");
      return;
    }
    setSubmitting(true);
    setError("");
    try {
      if (editing) {
        await adminUpdateProduct(editing.id, form);
        showToast("商品已更新", "success");
      } else {
        await adminCreateProduct(form);
        showToast("商品已创建", "success");
      }
      resetForm();
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "保存失败");
    } finally {
      setSubmitting(false);
    }
  }

  async function changeStatus(product: Product, status: ProductStatus) {
    try {
      await adminUpdateProductStatus(product.id, status);
      showToast(status === "on_sale" ? "商品已上架" : "商品已下架", "success");
      load();
    } catch (err) {
      showToast(err instanceof Error ? err.message : "状态修改失败", "error");
    }
  }

  return (
    <div className="admin-page">
      <div className="admin-heading">
        <div>
          <p className="eyebrow">商品管理</p>
          <h1>发布、编辑和上下架商品</h1>
        </div>
        <button className="button subtle compact" onClick={load}>
          <RefreshCw size={16} />
          刷新
        </button>
      </div>
      <div className="admin-split wide">
        <form className="panel-card form-stack" onSubmit={submit}>
          <h2>{editing ? "编辑商品" : "发布商品"}</h2>
          {error && <ErrorBanner message={error} />}
          <label className="field">
            <span>商品名称</span>
            <input className="plain-input" value={form.name} onChange={(event) => setForm({ ...form, name: event.target.value })} />
          </label>
          <label className="field">
            <span>图片 URL</span>
            <input className="plain-input" value={form.image_url} onChange={(event) => setForm({ ...form, image_url: event.target.value })} placeholder="https://..." />
          </label>
          <label className="field">
            <span>商品描述</span>
            <textarea value={form.description} onChange={(event) => setForm({ ...form, description: event.target.value })} rows={4} />
          </label>
          <div className="form-grid-two">
            <label className="field">
              <span>价格</span>
              <input className="plain-input" type="number" min="0" value={form.price} onChange={(event) => setForm({ ...form, price: Number(event.target.value) })} />
            </label>
            <label className="field">
              <span>库存</span>
              <input className="plain-input" type="number" min="0" value={form.stock} onChange={(event) => setForm({ ...form, stock: Number(event.target.value) })} />
            </label>
          </div>
          <label className="field">
            <span>分类</span>
            <select value={form.category_id || ""} onChange={(event) => setForm({ ...form, category_id: Number(event.target.value) })}>
              <option value="">选择分类</option>
              {categories.map((category) => (
                <option key={category.id} value={category.id}>
                  {category.name}
                </option>
              ))}
            </select>
          </label>
          <div className="form-actions">
            <button className="button primary compact" disabled={submitting}>
              <Plus size={16} />
              {submitting ? "保存中" : editing ? "保存修改" : "发布商品"}
            </button>
            {editing && (
              <button className="button subtle compact" type="button" onClick={resetForm}>
                取消编辑
              </button>
            )}
          </div>
        </form>
        <section className="panel-card">
          {loading ? (
            <LoadingBlock label="正在加载商品" />
          ) : products.length === 0 ? (
            <EmptyState title="暂无商品" description="发布商品后，商城会展示上架商品。" />
          ) : (
            <div className="admin-table-wrap">
              <table className="admin-table products">
                <thead>
                  <tr>
                    <th>商品</th>
                    <th>价格</th>
                    <th>库存</th>
                    <th>状态</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  {products.map((product) => (
                    <tr key={product.id}>
                      <td>
                        <div className="product-cell">
                          <img src={productImage(product.name, product.image_url)} alt={product.name} />
                          <div>
                            <strong>{product.name}</strong>
                            <span>分类 {product.category_id}</span>
                          </div>
                        </div>
                      </td>
                      <td>{money(product.price)}</td>
                      <td>{product.stock}</td>
                      <td>
                        <StatusBadge tone={product.status === "on_sale" ? "success" : "neutral"}>{productStatusText[product.status]}</StatusBadge>
                      </td>
                      <td>
                        <div className="table-actions">
                          <button className="icon-button ghost" onClick={() => startEdit(product)} title="编辑">
                            <Edit3 size={16} />
                          </button>
                          <button
                            className="button subtle compact"
                            onClick={() => changeStatus(product, product.status === "on_sale" ? "off_sale" : "on_sale")}
                          >
                            {product.status === "on_sale" ? "下架" : "上架"}
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
