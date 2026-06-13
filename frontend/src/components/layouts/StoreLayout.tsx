import { BotMessageSquare, LogIn, LogOut, PackageSearch, ReceiptText, ShoppingCart, Store, UserRound } from "lucide-react";
import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../../auth/AuthContext";
import AiAssistant from "../ai/AiAssistant";

export default function StoreLayout() {
  const auth = useAuth();
  const navigate = useNavigate();

  return (
    <div className="app-shell store-shell">
      <header className="store-header">
        <button className="brand-mark" onClick={() => navigate("/")}>
          <span className="brand-icon">
            <Store size={20} />
          </span>
          <span>
            <strong>智购云</strong>
            <small>会购物，也会解答</small>
          </span>
        </button>
        <nav className="store-nav">
          <NavLink to="/">
            <PackageSearch size={17} />
            逛商品
          </NavLink>
          {auth.user?.role !== "admin" && (
            <>
              <NavLink to="/cart">
                <ShoppingCart size={17} />
                购物车
              </NavLink>
              <NavLink to="/orders">
                <ReceiptText size={17} />
                我的订单
              </NavLink>
              <NavLink to="/after-sales">
                <BotMessageSquare size={17} />
                售后
              </NavLink>
            </>
          )}
        </nav>
        <div className="header-actions">
          {auth.user ? (
            <>
              <div className="user-pill">
                <UserRound size={16} />
                <span>{auth.user.nickname || auth.user.email}</span>
              </div>
              <button className="icon-button" title="退出登录" onClick={auth.logout}>
                <LogOut size={18} />
              </button>
            </>
          ) : (
            <button className="button primary compact" onClick={() => navigate("/login")}>
              <LogIn size={16} />
              登录
            </button>
          )}
        </div>
      </header>
      <main className="store-main">
        <Outlet />
      </main>
      {auth.user?.role !== "admin" && <AiAssistant />}
    </div>
  );
}
