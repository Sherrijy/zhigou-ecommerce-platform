import { ReactNode } from "react";
import { Navigate, useLocation } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";
import { LoadingBlock } from "./Feedback";

export default function ProtectedRoute({ children, roles }: { children: ReactNode; roles?: Array<"user" | "admin"> }) {
  const auth = useAuth();
  const location = useLocation();

  if (!auth.ready) return <LoadingBlock label="正在确认登录状态" />;

  if (!auth.user) {
    return <Navigate to="/login" state={{ from: location.pathname }} replace />;
  }

  if (roles && !roles.includes(auth.user.role)) {
    return <Navigate to={auth.user.role === "admin" ? "/admin/products" : "/"} replace />;
  }

  return <>{children}</>;
}
