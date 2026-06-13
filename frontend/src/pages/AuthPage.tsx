import { ArrowRight, LockKeyhole, Mail, Store, UserRound } from "lucide-react";
import { FormEvent, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { ErrorBanner } from "../components/Feedback";

export default function AuthPage() {
  const auth = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [loginRole, setLoginRole] = useState<"user" | "admin">("user");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [nickname, setNickname] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function chooseLoginRole(role: "user" | "admin") {
    setLoginRole(role);
    setMode("login");
    setError("");
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError("");
    if (!/^\S+@\S+\.\S+$/.test(email)) {
      setError("请输入正确的邮箱地址");
      return;
    }
    if (password.length < 6) {
      setError("密码至少需要 6 位");
      return;
    }
    if (mode === "register" && !nickname.trim()) {
      setError("请输入昵称");
      return;
    }

    setLoading(true);
    try {
      const user = mode === "login" ? await auth.login(email, password) : await auth.register(email, password, nickname);
      if (user.role === "admin") {
        navigate("/admin/products", { replace: true });
      } else {
        const from = (location.state as { from?: string } | null)?.from;
        navigate(from && from.startsWith("/admin") ? "/" : from || "/", { replace: true });
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "登录失败，请稍后重试");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="auth-page">
      <section className="auth-preview">
        <Link className="brand-mark auth-brand" to="/">
          <span className="brand-icon">
            <Store size={20} />
          </span>
          <span>
            <strong>智购云</strong>
            <small>会购物，也会解答</small>
          </span>
        </Link>
        <div className="auth-copy">
          <p className="eyebrow">欢迎来到智购云</p>
          <h1>更清晰的购物流程，更聪明的服务体验。</h1>
          <p>从挑选商品到查看物流，再到售后咨询，每一次购物都有智能客服陪伴。</p>
        </div>
        <div className="auth-metrics">
          <div>
            <strong>12</strong>
            <span>购物流程</span>
          </div>
          <div>
            <strong>2</strong>
            <span>用户与商家</span>
          </div>
          <div>
            <strong>AI</strong>
            <span>订单随问</span>
          </div>
        </div>
      </section>
      <section className="auth-card">
        <div className="auth-tabs" role="tablist">
          <button className={mode === "login" ? "active" : ""} onClick={() => setMode("login")}>
            登录
          </button>
          <button className={mode === "register" ? "active" : ""} onClick={() => setMode("register")}>
            注册
          </button>
        </div>
        {mode === "login" && (
          <div className="role-switch" aria-label="登录角色">
            <button className={loginRole === "user" ? "active" : ""} type="button" onClick={() => chooseLoginRole("user")}>
              <strong>用户登录</strong>
              <span>进入商城选好物</span>
            </button>
            <button className={loginRole === "admin" ? "active" : ""} type="button" onClick={() => chooseLoginRole("admin")}>
              <strong>管理员登录</strong>
              <span>进入商家中心</span>
            </button>
          </div>
        )}
        <form onSubmit={submit} className="form-stack">
          {error && <ErrorBanner message={error} />}
          <label className="field">
            <span>邮箱</span>
            <div className="field-control">
              <Mail size={17} />
              <input value={email} onChange={(event) => setEmail(event.target.value)} placeholder="请输入邮箱" />
            </div>
          </label>
          {mode === "register" && (
            <label className="field">
              <span>昵称</span>
              <div className="field-control">
                <UserRound size={17} />
                <input value={nickname} onChange={(event) => setNickname(event.target.value)} placeholder="请输入昵称" />
              </div>
            </label>
          )}
          <label className="field">
            <span>密码</span>
            <div className="field-control">
              <LockKeyhole size={17} />
              <input value={password} onChange={(event) => setPassword(event.target.value)} type="password" placeholder="至少 6 位" />
            </div>
          </label>
          <button className="button primary wide" disabled={loading}>
            {loading ? "正在处理" : mode === "login" ? "登录并进入" : "注册并进入"}
            <ArrowRight size={17} />
          </button>
        </form>
      </section>
    </div>
  );
}
