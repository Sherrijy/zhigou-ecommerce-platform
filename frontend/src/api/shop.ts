import {
  AdminCategoryList,
  AdminOrderList,
  AdminProductList,
  AfterSaleRequest,
  AfterSaleType,
  CartItem,
  Category,
  LogisticsRecord,
  Order,
  PaymentRecord,
  Product,
  ProductListData,
  ProductStatus,
  User,
} from "../types";
import { apiRequest } from "./client";

export interface AuthPayload {
  user: User;
  token: string;
}

export function login(email: string, password: string) {
  return apiRequest<AuthPayload>("/api/shop/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export function register(email: string, password: string, nickname: string) {
  return apiRequest<AuthPayload>("/api/shop/auth/register", {
    method: "POST",
    body: JSON.stringify({ email, password, nickname }),
  });
}

export function logout() {
  return apiRequest<{ message: string }>("/api/shop/auth/logout", { method: "POST" });
}

export function me() {
  return apiRequest<{ user: User }>("/api/shop/auth/me");
}

export function listCategories() {
  return apiRequest<Category[]>("/api/shop/categories");
}

export function listProducts(params: { category_id?: number; keyword?: string; page?: number; size?: number }) {
  const search = new URLSearchParams();
  if (params.category_id) search.set("category_id", String(params.category_id));
  if (params.keyword) search.set("keyword", params.keyword);
  if (params.page) search.set("page", String(params.page));
  if (params.size) search.set("size", String(params.size));
  return apiRequest<ProductListData>(`/api/shop/products?${search.toString()}`);
}

export function getProduct(id: number) {
  return apiRequest<Product>(`/api/shop/products/${id}`);
}

export function listCart() {
  return apiRequest<CartItem[]>("/api/shop/cart");
}

export function addCart(product_id: number, quantity: number) {
  return apiRequest<CartItem | Record<string, unknown>>("/api/shop/cart", {
    method: "POST",
    body: JSON.stringify({ product_id, quantity }),
  });
}

export function updateCart(product_id: number, quantity: number) {
  return apiRequest<CartItem | Record<string, unknown>>(`/api/shop/cart/${product_id}`, {
    method: "PUT",
    body: JSON.stringify({ quantity }),
  });
}

export function deleteCart(product_id: number) {
  return apiRequest<null>(`/api/shop/cart/${product_id}`, { method: "DELETE" });
}

export function createOrder(address: string, phone: string) {
  return apiRequest<Order>("/api/shop/orders", {
    method: "POST",
    body: JSON.stringify({ address, phone }),
  });
}

export function listOrders(params: { status?: string; page?: number; size?: number }) {
  const search = new URLSearchParams();
  if (params.status) search.set("status", params.status);
  if (params.page) search.set("page", String(params.page));
  if (params.size) search.set("size", String(params.size));
  return apiRequest<{ orders: Order[]; page: number; size: number; total: number }>(`/api/shop/orders?${search.toString()}`);
}

export function getOrder(id: number) {
  return apiRequest<Order>(`/api/shop/orders/${id}`);
}

export function payOrder(id: number, payment_method = "alipay") {
  const search = new URLSearchParams({ payment_method });
  return apiRequest<{ order: Order; payment: PaymentRecord }>(`/api/shop/orders/${id}/pay?${search.toString()}`, {
    method: "POST",
  });
}

export function cancelOrder(id: number) {
  return apiRequest<Order | Record<string, unknown>>(`/api/shop/orders/${id}/cancel`, { method: "POST" });
}

export function getLogistics(orderId: number) {
  return apiRequest<LogisticsRecord>(`/api/shop/orders/${orderId}/logistics`);
}

export function createAfterSale(order_id: number, type: AfterSaleType, reason: string) {
  return apiRequest<AfterSaleRequest | Record<string, unknown>>("/api/shop/after-sales", {
    method: "POST",
    body: JSON.stringify({ order_id, type, reason }),
  });
}

export function listAfterSales() {
  return apiRequest<AfterSaleRequest[]>("/api/shop/after-sales");
}

export function adminListCategories() {
  return apiRequest<AdminCategoryList>("/api/shop/admin/categories");
}

export function adminCreateCategory(name: string, parent_id: number | null) {
  return apiRequest<{ category: Category }>("/api/shop/admin/categories", {
    method: "POST",
    body: JSON.stringify({ name, parent_id }),
  });
}

export function adminUpdateCategory(categoryId: number, name: string, parent_id: number | null) {
  return apiRequest<{ category: Category }>(`/api/shop/admin/categories/${categoryId}`, {
    method: "PUT",
    body: JSON.stringify({ name, parent_id }),
  });
}

export function adminDeleteCategory(categoryId: number) {
  return apiRequest<null>(`/api/shop/admin/categories/${categoryId}`, { method: "DELETE" });
}

export function adminListProducts(params: { page?: number; size?: number }) {
  const search = new URLSearchParams();
  if (params.page) search.set("page", String(params.page));
  if (params.size) search.set("size", String(params.size));
  return apiRequest<AdminProductList>(`/api/shop/admin/products?${search.toString()}`);
}

export interface ProductInput {
  name: string;
  description: string;
  price: number;
  stock: number;
  category_id: number;
  image_url?: string;
}

export function adminCreateProduct(input: ProductInput) {
  return apiRequest<{ product: Product }>("/api/shop/admin/products", {
    method: "POST",
    body: JSON.stringify(input),
  });
}

export function adminUpdateProduct(productId: number, input: ProductInput) {
  return apiRequest<{ product: Product }>(`/api/shop/admin/products/${productId}`, {
    method: "PUT",
    body: JSON.stringify(input),
  });
}

export function adminUpdateProductStatus(productId: number, status: ProductStatus) {
  return apiRequest<{ product: Product }>(`/api/shop/admin/products/${productId}/status`, {
    method: "PATCH",
    body: JSON.stringify({ status }),
  });
}

export function adminListOrders(params: { status?: string; page?: number; size?: number }) {
  const search = new URLSearchParams();
  if (params.status) search.set("status", params.status);
  if (params.page) search.set("page", String(params.page));
  if (params.size) search.set("size", String(params.size));
  return apiRequest<AdminOrderList>(`/api/shop/admin/orders?${search.toString()}`);
}

export function adminGetOrder(id: number) {
  return apiRequest<Order>(`/api/shop/admin/orders/${id}`);
}
