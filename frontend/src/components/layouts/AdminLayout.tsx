import { Boxes, LayoutDashboard, LogOut, Package, ReceiptText, Tags } from "lucide-react";
import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../../auth/AuthContext";

export default function AdminLayout() {
  const auth = useAuth();

  return (
    <div className="admin-shell">
      <aside className="admin-sidebar">
        <div className="admin-brand">
          <div className="admin-logo">
            <LayoutDashboard size={20} />
          </div>
          <div>
            <strong>智购云</strong>
            <small>商家中心</small>
          </div>
        </div>
        <nav className="admin-nav">
          <NavLink to="/admin/products">
            <Package size={18} />
            商品上新
          </NavLink>
          <NavLink to="/admin/categories">
            <Tags size={18} />
            商品分类
          </NavLink>
          <NavLink to="/admin/orders">
            <ReceiptText size={18} />
            订单总览
          </NavLink>
        </nav>
        <div className="admin-profile">
          <Boxes size={18} />
          <div>
            <strong>{auth.user?.nickname || auth.user?.email}</strong>
            <small>店铺管家</small>
          </div>
          <button className="icon-button dark" onClick={auth.logout} title="退出登录">
            <LogOut size={17} />
          </button>
        </div>
      </aside>
      <main className="admin-main">
        <Outlet />
      </main>
    </div>
  );
}
