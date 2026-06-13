import { AfterSaleStatus, AfterSaleType, OrderStatus, ProductStatus } from "../types";

export function money(value?: number) {
  const amount = Number(value || 0);
  return `￥${amount.toFixed(2)}`;
}

export function dateTime(value?: string) {
  if (!value) return "-";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString("zh-CN", {
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export const orderStatusText: Record<OrderStatus, string> = {
  pending: "待支付",
  paid: "已支付",
  shipped: "已发货",
  completed: "已完成",
  cancelled: "已取消",
};

export const productStatusText: Record<ProductStatus, string> = {
  on_sale: "上架",
  off_sale: "下架",
};

export const afterSaleTypeText: Record<AfterSaleType, string> = {
  refund: "仅退款",
  return: "退货退款",
  exchange: "换货",
};

export const afterSaleStatusText: Record<AfterSaleStatus, string> = {
  pending: "待处理",
  approved: "已通过",
  rejected: "已拒绝",
  completed: "已完成",
};

export function productImage(productName: string, imageUrl?: string) {
  if (imageUrl) return imageUrl;
  const label = encodeURIComponent(productName.slice(0, 8) || "商品");
  return `https://placehold.co/640x480/e7f3f2/2f7a78?text=${label}`;
}
