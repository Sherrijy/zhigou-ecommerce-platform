import { Edit3, Plus, RefreshCw, Trash2 } from "lucide-react";
import { FormEvent, useEffect, useMemo, useState } from "react";
import { adminCreateCategory, adminDeleteCategory, adminListCategories, adminUpdateCategory } from "../../api/shop";
import { EmptyState, ErrorBanner, LoadingBlock, useConfirm, useToast } from "../../components/Feedback";
import { Category } from "../../types";

export default function AdminCategoriesPage() {
  const { showToast } = useToast();
  const { confirm } = useConfirm();
  const [categories, setCategories] = useState<Category[]>([]);
  const [editing, setEditing] = useState<Category | null>(null);
  const [name, setName] = useState("");
  const [parentId, setParentId] = useState("");
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const parentOptions = useMemo(() => categories.filter((category) => category.parent_id === null && category.id !== editing?.id), [categories, editing]);

  async function load() {
    setLoading(true);
    setError("");
    try {
      const data = await adminListCategories();
      setCategories(data.categories || []);
    } catch (err) {
      setError(err instanceof Error ? err.message : "分类加载失败");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    load();
  }, []);

  function startEdit(category: Category) {
    setEditing(category);
    setName(category.name);
    setParentId(category.parent_id ? String(category.parent_id) : "");
  }

  function resetForm() {
    setEditing(null);
    setName("");
    setParentId("");
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!name.trim()) {
      setError("请输入分类名称");
      return;
    }
    setSubmitting(true);
    setError("");
    try {
      if (editing) {
        await adminUpdateCategory(editing.id, name.trim(), parentId ? Number(parentId) : null);
        showToast("分类已更新", "success");
      } else {
        await adminCreateCategory(name.trim(), parentId ? Number(parentId) : null);
        showToast("分类已创建", "success");
      }
      resetForm();
      load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "保存失败");
    } finally {
      setSubmitting(false);
    }
  }

  async function remove(category: Category) {
    const ok = await confirm({
      title: "删除分类",
      message: `确认删除「${category.name}」吗？如果有关联商品，后端会拒绝删除。`,
      confirmText: "删除",
      danger: true,
    });
    if (!ok) return;
    try {
      await adminDeleteCategory(category.id);
      showToast("分类已删除", "success");
      load();
    } catch (err) {
      showToast(err instanceof Error ? err.message : "删除失败", "error");
    }
  }

  return (
    <div className="admin-page">
      <div className="admin-heading">
        <div>
          <p className="eyebrow">分类管理</p>
          <h1>维护二级商品分类</h1>
        </div>
        <button className="button subtle compact" onClick={load}>
          <RefreshCw size={16} />
          刷新
        </button>
      </div>
      <div className="admin-split">
        <form className="panel-card form-stack" onSubmit={submit}>
          <h2>{editing ? "编辑分类" : "新增分类"}</h2>
          {error && <ErrorBanner message={error} />}
          <label className="field">
            <span>分类名称</span>
            <input className="plain-input" value={name} onChange={(event) => setName(event.target.value)} placeholder="如：手机数码" />
          </label>
          <label className="field">
            <span>父级分类</span>
            <select value={parentId} onChange={(event) => setParentId(event.target.value)}>
              <option value="">一级分类</option>
              {parentOptions.map((category) => (
                <option value={category.id} key={category.id}>
                  {category.name}
                </option>
              ))}
            </select>
          </label>
          <div className="form-actions">
            <button className="button primary compact" disabled={submitting}>
              <Plus size={16} />
              {submitting ? "保存中" : editing ? "保存修改" : "创建分类"}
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
            <LoadingBlock label="正在加载分类" />
          ) : categories.length === 0 ? (
            <EmptyState title="暂无分类" description="创建分类后，商城分类导航会同步展示。" />
          ) : (
            <div className="admin-table-wrap">
              <table className="admin-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th>名称</th>
                    <th>父级</th>
                    <th>操作</th>
                  </tr>
                </thead>
                <tbody>
                  {categories.map((category) => (
                    <tr key={category.id}>
                      <td>{category.id}</td>
                      <td>{category.name}</td>
                      <td>{category.parent_id || "-"}</td>
                      <td>
                        <div className="table-actions">
                          <button className="icon-button ghost" onClick={() => startEdit(category)} title="编辑">
                            <Edit3 size={16} />
                          </button>
                          <button className="icon-button ghost danger-text" onClick={() => remove(category)} title="删除">
                            <Trash2 size={16} />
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
