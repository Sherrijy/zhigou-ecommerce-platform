export type UserRole = "user" | "admin";

export interface User {
  id: number;
  email: string;
  nickname?: string;
  role: UserRole;
  address?: string;
  created_at?: string;
  updated_at?: string;
}

export interface Category {
  id: number;
  name: string;
  parent_id: number | null;
  sort_order?: number;
  children?: Category[];
  created_at?: string;
  updated_at?: string;
}

export type ProductStatus = "on_sale" | "off_sale";

export interface Product {
  id: number;
  name: string;
  description: string;
  price: number;
  image_url?: string;
  stock: number;
  category_id: number;
  status: ProductStatus;
  created_at?: string;
  updated_at?: string;
}

export interface ProductListData {
  products: Product[];
  hot_products: Product[];
  page: number;
  size: number;
  total: number;
}

export interface CartItem {
  id: number;
  user_id: number;
  product_id: number;
  quantity: number;
  product: Product;
  created_at?: string;
  updated_at?: string;
}

export type OrderStatus = "pending" | "paid" | "shipped" | "completed" | "cancelled";

export interface OrderItem {
  id: number;
  order_id: number;
  product_id: number;
  product_name: string;
  price: number;
  quantity: number;
  created_at?: string;
}

export interface PaymentRecord {
  id: number;
  order_id: number;
  amount: number;
  method?: string;
  payment_method?: string;
  status: string;
  status_text?: string;
  transaction_id?: string;
  created_at?: string;
  updated_at?: string;
}

export interface LogisticsTimelineItem {
  id: number;
  order_id: number;
  status: "picked_up" | "in_transit" | "out_for_delivery" | "delivered" | string;
  status_text?: string;
  description: string;
  location: string;
  created_at?: string;
}

export interface LogisticsRecord {
  id?: number;
  order_id: number;
  tracking_number: string;
  carrier: string;
  status?: "picked_up" | "in_transit" | "out_for_delivery" | "delivered" | string;
  status_text?: string;
  current_status?: "picked_up" | "in_transit" | "out_for_delivery" | "delivered" | string;
  current_status_text?: string;
  current_location: string;
  estimated_delivery: string;
  timeline: LogisticsTimelineItem[];
  created_at?: string;
  updated_at?: string;
}

export interface Order {
  id: number;
  user_id: number;
  total_amount: number;
  status: OrderStatus;
  address: string;
  phone: string;
  created_at?: string;
  updated_at?: string;
  paid_at?: string;
  cancelled_at?: string;
  items?: OrderItem[];
  payment?: PaymentRecord;
  logistics?: LogisticsRecord;
}

export type AfterSaleType = "refund" | "return" | "exchange";
export type AfterSaleStatus = "pending" | "approved" | "rejected" | "completed";

export interface AfterSaleRequest {
  id: number;
  user_id: number;
  order_id: number;
  type: AfterSaleType;
  reason: string;
  status: AfterSaleStatus;
  created_at?: string;
  updated_at?: string;
}

export interface Conversation {
  conversation_id: string;
  user_id: string;
  title: string | null;
  status: "active" | "closed";
  created_at: string;
  updated_at: string;
}

export interface ChatMessage {
  id?: number | string;
  conversation_id?: string;
  role: "user" | "assistant";
  content: string;
  turn_number?: number;
  metadata?: Record<string, unknown> | null;
  created_at?: string;
}

export interface AdminCategoryList {
  categories: Category[];
}

export interface AdminProductList {
  products: Product[];
  page: number;
  size: number;
  total: number;
}

export interface AdminOrderList {
  orders: Order[];
  page: number;
  size: number;
  total: number;
}
