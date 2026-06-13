import { Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./auth/AuthContext";
import { ConfirmProvider, ToastProvider } from "./components/Feedback";
import AdminLayout from "./components/layouts/AdminLayout";
import StoreLayout from "./components/layouts/StoreLayout";
import ProtectedRoute from "./components/ProtectedRoute";
import AdminCategoriesPage from "./pages/admin/AdminCategoriesPage";
import AdminOrdersPage from "./pages/admin/AdminOrdersPage";
import AdminProductsPage from "./pages/admin/AdminProductsPage";
import AfterSalesPage from "./pages/store/AfterSalesPage";
import AuthPage from "./pages/AuthPage";
import CartPage from "./pages/store/CartPage";
import CheckoutPage from "./pages/store/CheckoutPage";
import OrdersPage from "./pages/store/OrdersPage";
import ProductDetailPage from "./pages/store/ProductDetailPage";
import StoreHomePage from "./pages/store/StoreHomePage";

export default function App() {
  return (
    <AuthProvider>
      <ToastProvider>
        <ConfirmProvider>
          <Routes>
            <Route path="/login" element={<AuthPage />} />
            <Route element={<StoreLayout />}>
              <Route path="/" element={<StoreHomePage />} />
              <Route path="/products/:id" element={<ProductDetailPage />} />
              <Route
                path="/cart"
                element={
                  <ProtectedRoute roles={["user"]}>
                    <CartPage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/checkout"
                element={
                  <ProtectedRoute roles={["user"]}>
                    <CheckoutPage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/orders"
                element={
                  <ProtectedRoute roles={["user"]}>
                    <OrdersPage />
                  </ProtectedRoute>
                }
              />
              <Route
                path="/after-sales"
                element={
                  <ProtectedRoute roles={["user"]}>
                    <AfterSalesPage />
                  </ProtectedRoute>
                }
              />
            </Route>
            <Route
              path="/admin"
              element={
                <ProtectedRoute roles={["admin"]}>
                  <AdminLayout />
                </ProtectedRoute>
              }
            >
              <Route index element={<Navigate to="/admin/products" replace />} />
              <Route path="categories" element={<AdminCategoriesPage />} />
              <Route path="products" element={<AdminProductsPage />} />
              <Route path="orders" element={<AdminOrdersPage />} />
            </Route>
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </ConfirmProvider>
      </ToastProvider>
    </AuthProvider>
  );
}
