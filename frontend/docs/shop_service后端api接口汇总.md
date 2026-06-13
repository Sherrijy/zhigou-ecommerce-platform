# 电商平台 API 文档

## 📋 目录

- [快速开始](#快速开始)
- [认证方式](#认证方式)
- [统一响应格式](#统一响应格式)
- [接口清单](#接口清单)
  - [认证接口](#认证接口)
  - [C端用户接口](#c端用户接口)
  - [B端管理接口](#b端管理接口)
- [数据模型](#数据模型)
- [测试账号](#测试账号)

---

## 🚀 快速开始

### 1. 启动后端服务

```bash
# 在项目根目录运行
docker-compose up -d
```

### 2. 访问文档

- **API 服务**: http://localhost:8080
- **Swagger UI (可视化接口文档)**: http://localhost:8080/docs
- **ReDoc**: http://localhost:8080/redoc

---

## 🔐 认证方式

所有需要认证的接口都需要在请求头中携带 JWT Token：

```
Authorization: Bearer <your-token-here>
```

Token 通过登录接口获取，有效期内可重复使用。

---

## 📡 统一响应格式

所有接口返回统一格式：

```json
{
  "code": 0,
  "message": "success",
  "data": { ... }
}
```

| 字段 | 类型 | 说明 |
|------|------|------|
| code | number | 状态码，0 表示成功 |
| message | string | 响应消息 |
| data | any | 响应数据 |

---

## 📚 接口清单

### 🔐 认证接口 (`/api/shop/auth`)

#### 用户注册

**接口**: `POST /api/shop/auth/register`

**说明**: 注册新用户

**请求体**:
```json
{
  "email": "test@example.com",
  "password": "123456",
  "nickname": "测试用户"
}
```

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "user": { ... },
    "token": "eyJhbGciOiJIUzI1NiIs..."
  }
}
```

---

#### 用户登录

**接口**: `POST /api/shop/auth/login`

**说明**: 用户登录获取 Token

**请求体**:
```json
{
  "email": "user@example.com",
  "password": "123456"
}
```

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "user": { ... },
    "token": "eyJhbGciOiJIUzI1NiIs..."
  }
}
```

---

#### 获取当前用户信息

**接口**: `GET /api/shop/auth/me`

**说明**: 获取当前登录用户的信息

**需要认证**: ✅

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "user": { ... }
  }
}
```

---

#### 用户登出

**接口**: `POST /api/shop/auth/logout`

**说明**: 用户登出，Token 失效

**需要认证**: ✅

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "message": "Logout successful. Please remove the token from your client."
  }
}
```

---

### 🏪 C端用户接口 (`/api/shop`)

#### 分类接口

##### 获取分类树

**接口**: `GET /api/shop/categories`

**说明**: 获取完整的商品分类树

**需要认证**: ❌

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": [
    {
      "id": 1,
      "name": "电子产品",
      "parent_id": null,
      "children": [
        {
          "id": 4,
          "name": "手机数码",
          "parent_id": 1,
          "children": []
        },
        {
          "id": 5,
          "name": "电脑办公",
          "parent_id": 1,
          "children": []
        }
      ]
    },
    {
      "id": 2,
      "name": "服装",
      "parent_id": null,
      "children": [
        {
          "id": 6,
          "name": "男装",
          "parent_id": 2,
          "children": []
        },
        {
          "id": 7,
          "name": "女装",
          "parent_id": 2,
          "children": []
        }
      ]
    },
    {
      "id": 3,
      "name": "食品",
      "parent_id": null,
      "children": [
        {
          "id": 8,
          "name": "零食",
          "parent_id": 3,
          "children": []
        },
        {
          "id": 9,
          "name": "饮料",
          "parent_id": 3,
          "children": []
        }
      ]
    }
  ]
}
```

---

#### 商品接口

##### 获取商品列表

**接口**: `GET /api/shop/products`

**说明**: 获取商品列表，同时返回热门商品

**需要认证**: ❌

**查询参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| category_id | number | 否 | 分类ID（包含子分类） |
| keyword | string | 否 | 搜索关键词（商品名称模糊匹配） |
| page | number | 否 | 页码，默认1 |
| size | number | 否 | 每页数量，默认20，最大100 |

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "products": [ ... ],
    "hot_products": [ ... ],
    "page": 1,
    "size": 20,
    "total": 100
  }
}
```

---

##### 获取商品详情

**接口**: `GET /api/shop/products/{product_id}`

**说明**: 获取指定商品的详细信息

**需要认证**: ❌

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| product_id | number | 是 | 商品ID |

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 1,
    "name": "iPhone 15 Pro",
    "description": "Apple最新旗舰手机",
    "price": 8999.00,
    "image_url": "https://...",
    "stock": 100,
    "category_id": 4,
    "status": "on_sale",
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
}
```

---

#### 购物车接口

##### 获取购物车

**接口**: `GET /api/shop/cart`

**说明**: 获取当前用户的购物车

**需要认证**: ✅

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": [
    {
      "id": 1,
      "user_id": 1,
      "product_id": 1,
      "quantity": 2,
      "product": { ... },
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z"
    }
  ]
}
```

---

##### 添加商品到购物车

**接口**: `POST /api/shop/cart`

**说明**: 添加商品到购物车

**需要认证**: ✅

**请求体**:
```json
{
  "product_id": 1,
  "quantity": 2
}
```

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": { ... }
}
```

---

##### 更新购物车商品数量

**接口**: `PUT /api/shop/cart/{product_id}`

**说明**: 修改购物车中指定商品的数量

**需要认证**: ✅

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| product_id | number | 是 | 商品ID |

**请求体**:
```json
{
  "quantity": 3
}
```

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": { ... }
}
```

---

##### 删除购物车商品

**接口**: `DELETE /api/shop/cart/{product_id}`

**说明**: 从购物车中删除指定商品

**需要认证**: ✅

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| product_id | number | 是 | 商品ID |

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": null
}
```

---

#### 订单接口

##### 创建订单

**接口**: `POST /api/shop/orders`

**说明**: 根据购物车创建订单

**需要认证**: ✅

**请求体**:
```json
{
  "address": "北京市朝阳区xxx街道",
  "phone": "13800138000"
}
```

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 1,
    "user_id": 1,
    "total_amount": 17998.00,
    "status": "pending",
    "address": "北京市朝阳区xxx街道",
    "phone": "13800138000",
    "items": [ ... ],
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z"
  }
}
```

---

##### 获取订单列表

**接口**: `GET /api/shop/orders`

**说明**: 获取当前用户的订单列表

**需要认证**: ✅

**查询参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| status | string | 否 | 订单状态过滤 |
| page | number | 否 | 页码，默认1 |
| size | number | 否 | 每页数量，默认20，最大100 |

**订单状态**:
- `pending`: 待支付
- `paid`: 已支付
- `shipped`: 已发货
- `completed`: 已完成
- `cancelled`: 已取消

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "orders": [ ... ],
    "page": 1,
    "size": 20,
    "total": 10
  }
}
```

---

##### 获取订单详情

**接口**: `GET /api/shop/orders/{order_id}`

**说明**: 获取指定订单的详细信息

**需要认证**: ✅

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| order_id | number | 是 | 订单ID |

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": { ... }
}
```

---

##### 支付订单

**接口**: `POST /api/shop/orders/{order_id}/pay`

**说明**: 模拟支付订单

**需要认证**: ✅

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| order_id | number | 是 | 订单ID |

**查询参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| payment_method | string | 否 | 支付方式，默认 alipay |

**支付说明**:
- 支付成功后订单状态变为 `paid`（已支付
- 同时自动生成物流记录（从已揽件到已签收的完整时间线

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "order": {
      "id": 1,
      "user_id": 1,
      "total_amount": 8999.00,
      "status": "paid",
      "address": "北京市朝阳区xxx街道",
      "phone": "13800138000",
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T10:00:00Z",
      "items": [
        {
          "id": 1,
          "order_id": 1,
          "product_id": 1,
          "product_name": "iPhone 15 Pro",
          "price": 8999.00,
          "quantity": 1,
          "created_at": "2024-01-01T00:00:00Z"
        }
      ]
    },
    "payment": {
      "id": 1,
      "order_id": 1,
      "amount": 8999.00,
      "payment_method": "alipay",
      "status": "success",
      "status_text": "支付成功",
      "transaction_id": "uuid-string-here",
      "created_at": "2024-01-01T10:00:00Z",
      "updated_at": "2024-01-01T10:00:00Z"
    }
  }
}
```

---

##### 取消订单

**接口**: `POST /api/shop/orders/{order_id}/cancel`

**说明**: 取消未支付的订单

**需要认证**: ✅

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| order_id | number | 是 | 订单ID |

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": { ... }
}
```

---

#### 物流接口

##### 查询订单物流信息

**接口**: `GET /api/shop/orders/{order_id}/logistics`

**说明**: 查询指定订单的物流信息

**需要认证**: ✅

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| order_id | number | 是 | 订单ID |

**物流状态**:
- `picked_up`: 已揽件
- `in_transit`: 运输中
- `out_for_delivery`: 派送中
- `delivered`: 已签收

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "order_id": 1,
    "tracking_number": "SF0000000001",
    "carrier": "顺丰速运",
    "current_status": "out_for_delivery",
    "current_status_text": "派送中",
    "current_location": "上海市浦东新区",
    "estimated_delivery": "2024-01-03T14:00:00Z",
    "timeline": [
      {
        "id": 1,
        "order_id": 1,
        "status": "picked_up",
        "status_text": "已揽件",
        "description": "快递员已揽件",
        "location": "北京市朝阳区",
        "created_at": "2024-01-01T10:00:00Z"
      },
      {
        "id": 2,
        "order_id": 1,
        "status": "in_transit",
        "status_text": "运输中",
        "description": "快件已到达北京转运中心",
        "location": "北京市大兴区",
        "created_at": "2024-01-01T12:00:00Z"
      },
      {
        "id": 3,
        "order_id": 1,
        "status": "in_transit",
        "status_text": "运输中",
        "description": "快件已从北京转运中心发出",
        "location": "北京市大兴区",
        "created_at": "2024-01-02T00:00:00Z"
      },
      {
        "id": 4,
        "order_id": 1,
        "status": "in_transit",
        "status_text": "运输中",
        "description": "快件已到达上海转运中心",
        "location": "上海市",
        "created_at": "2024-01-02T10:00:00Z"
      },
      {
        "id": 5,
        "order_id": 1,
        "status": "out_for_delivery",
        "status_text": "派送中",
        "description": "快递员正在派送",
        "location": "上海市浦东新区",
        "created_at": "2024-01-03T10:00:00Z"
      }
    ]
  }
}
```

---

#### 售后接口

##### 申请售后

**接口**: `POST /api/shop/after-sales`

**说明**: 申请售后（退款/退货/换货）

**需要认证**: ✅

**请求体**:
```json
{
  "order_id": 1,
  "type": "refund",
  "reason": "商品质量问题"
}
```

**售后类型**:
- `refund`: 仅退款
- `return`: 退货退款
- `exchange`: 换货

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": { ... }
}
```

---

##### 获取售后列表

**接口**: `GET /api/shop/after-sales`

**说明**: 获取当前用户的售后申请列表

**需要认证**: ✅

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": [ ... ]
}
```

---

### 👨‍💼 B端管理接口 (`/api/shop/admin`)

*注：需要 admin 角色的用户*

*注意：售后审核功能暂时不实现，当前版本仅支持用户申请售后和查看售后进度*

#### 分类管理

##### 获取所有分类

**接口**: `GET /api/shop/admin/categories`

**说明**: 获取所有分类（平铺结构）

**需要认证**: ✅ (admin)

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "categories": [
      {
        "id": 1,
        "name": "电子产品",
        "parent_id": null,
        "sort_order": 1,
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z"
      },
      {
        "id": 4,
        "name": "手机数码",
        "parent_id": 1,
        "sort_order": 1,
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z"
      }
    ]
  }
}
```

---

##### 创建分类

**接口**: `POST /api/shop/admin/categories`

**说明**: 创建新分类

**需要认证**: ✅ (admin)

**请求体**:
```json
{
  "name": "新分类",
  "parent_id": null
}
```

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "category": {
      "id": 10,
      "name": "新分类",
      "parent_id": null,
      "sort_order": 0,
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z"
    }
  }
}
```

---

##### 更新分类

**接口**: `PUT /api/shop/admin/categories/{category_id}`

**说明**: 更新分类信息

**需要认证**: ✅ (admin)

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| category_id | number | 是 | 分类ID |

**请求体**:
```json
{
  "name": "更新后的分类名",
  "parent_id": 1
}
```

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "category": { ... }
  }
}
```

---

##### 删除分类

**接口**: `DELETE /api/shop/admin/categories/{category_id}`

**说明**: 删除指定分类

**需要认证**: ✅ (admin)

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| category_id | number | 是 | 分类ID |

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": null
}
```

---

#### 商品管理

##### 获取商品列表

**接口**: `GET /api/shop/admin/products`

**说明**: 获取所有商品列表（包含所有状态）

**需要认证**: ✅ (admin)

**查询参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | number | 否 | 页码，默认1 |
| size | number | 否 | 每页数量，默认20，最大100 |

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "products": [ ... ],
    "page": 1,
    "size": 20,
    "total": 100
  }
}
```

---

##### 获取商品详情

**接口**: `GET /api/shop/admin/products/{product_id}`

**说明**: 获取指定商品详情（包含所有状态）

**需要认证**: ✅ (admin)

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| product_id | number | 是 | 商品ID |

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": { ... }
}
```

---

##### 创建商品

**接口**: `POST /api/shop/admin/products`

**说明**: 创建新商品

**需要认证**: ✅ (admin)

**请求体**:
```json
{
  "name": "新商品",
  "description": "商品描述",
  "price": 99.99,
  "stock": 100,
  "category_id": 4,
  "image_url": "https://example.com/product-image.jpg"
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| name | string | 是 | 商品名称 |
| description | string | 否 | 商品描述 |
| price | number | 是 | 商品价格（元） |
| stock | number | 是 | 库存数量 |
| category_id | number | 否 | 分类ID |
| image_url | string | 否 | 商品图片URL |

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "product": {
      "id": 14,
      "name": "新商品",
      "description": "商品描述",
      "price": 99.99,
      "image_url": "https://example.com/product-image.jpg",
      "stock": 100,
      "category_id": 4,
      "category_name": "手机数码",
      "status": "on_sale",
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-01T00:00:00Z"
    }
  }
}
```

---

##### 更新商品

**接口**: `PUT /api/shop/admin/products/{product_id}`

**说明**: 更新商品信息

**需要认证**: ✅ (admin)

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| product_id | number | 是 | 商品ID |

**请求体**:
```json
{
  "name": "更新后的商品名",
  "description": "更新后的描述",
  "price": 199.99,
  "stock": 200,
  "category_id": 5,
  "image_url": "https://example.com/new-image.jpg"
}
```

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| name | string | 否 | 商品名称 |
| description | string | 否 | 商品描述 |
| price | number | 否 | 商品价格（元） |
| stock | number | 否 | 库存数量 |
| category_id | number | 否 | 分类ID |
| image_url | string | 否 | 商品图片URL |

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "product": {
      "id": 14,
      "name": "更新后的商品名",
      "description": "更新后的描述",
      "price": 199.99,
      "image_url": "https://example.com/new-image.jpg",
      "stock": 200,
      "category_id": 5,
      "category_name": "电脑办公",
      "status": "on_sale",
      "created_at": "2024-01-01T00:00:00Z",
      "updated_at": "2024-01-02T00:00:00Z"
    }
  }
}
```

---

##### 更新商品状态

**接口**: `PATCH /api/shop/admin/products/{product_id}/status`

**说明**: 更新商品上架状态

**需要认证**: ✅ (admin)

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| product_id | number | 是 | 商品ID |

**请求体**:
```json
{
  "status": "on_sale"
}
```

**商品状态**:
- `on_sale`: 上架（C端可见、可购买）
- `off_sale`: 下架（C端不可见）

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "product": { ... }
  }
}
```

---

#### 订单管理

##### 获取所有订单

**接口**: `GET /api/shop/admin/orders`

**说明**: 获取所有订单列表（支持状态过滤和分页）

**需要认证**: ✅ (admin)

**查询参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| status | string | 否 | 订单状态过滤 |
| page | number | 否 | 页码，默认1 |
| size | number | 否 | 每页数量，默认20，最大100 |

**订单状态**:
- `pending`: 待支付
- `paid`: 已支付
- `shipped`: 已发货
- `completed`: 已完成
- `cancelled`: 已取消

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "orders": [
      {
        "id": 1,
        "user_id": 1,
        "total_amount": 17998.00,
        "status": "paid",
        "address": "北京市朝阳区xxx街道",
        "phone": "13800138000",
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z",
        "items": [ ... ],
        "payment": { ... },
        "logistics": { ... }
      }
    ],
    "page": 1,
    "size": 20,
    "total": 10
  }
}
```

---

##### 获取订单详情

**接口**: `GET /api/shop/admin/orders/{order_id}`

**说明**: 获取指定订单的详细信息（管理员视角）

**需要认证**: ✅ (admin)

**路径参数**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| order_id | number | 是 | 订单ID |

**响应**:
```json
{
  "code": 0,
  "message": "success",
  "data": {
    "id": 1,
    "user_id": 1,
    "total_amount": 17998.00,
    "status": "paid",
    "address": "北京市朝阳区xxx街道",
    "phone": "13800138000",
    "created_at": "2024-01-01T00:00:00Z",
    "updated_at": "2024-01-01T00:00:00Z",
    "items": [ ... ],
    "payment": { ... },
    "logistics": { ... }
  }
}
```

---

## 📝 数据模型

### 商品 (Product)

```javascript
{
  id: number,               // 商品ID
  name: string,             // 商品名称
  description: string,      // 商品描述
  price: number,            // 商品价格（元）
  image_url: string,        // 商品图片URL
  stock: number,            // 库存数量
  category_id: number,      // 分类ID
  category_name: string,    // 分类名称（查询时返回）
  status: 'on_sale' | 'off_sale',  // 商品状态
  created_at: string,       // 创建时间
  updated_at: string        // 更新时间
}
```

| 字段 | 说明 |
|------|------|
| id | 商品唯一标识 |
| name | 商品名称 |
| description | 商品详细描述 |
| price | 商品价格，单位为元 |
| image_url | 商品展示图片URL，可选字段 |
| stock | 当前库存数量 |
| category_id | 所属分类ID |
| category_name | 所属分类名称（仅在查询时返回） |
| status | 商品状态：`on_sale`（上架）、`off_sale`（下架） |

---

### 订单 (Order)

```javascript
{
  id: number,
  user_id: number,
  total_amount: number,
  status: 'pending' | 'paid' | 'shipped' | 'completed' | 'cancelled',
  address: string,
  phone: string,
  created_at: string,
  updated_at: string,
  paid_at?: string,
  cancelled_at?: string,
  items: OrderItem[],
  payment?: PaymentRecord,
  logistics?: LogisticsRecord
}
```

---

### 订单项 (OrderItem)

```javascript
{
  id: number,
  order_id: number,
  product_id: number,
  product_name: string,
  price: number,
  quantity: number,
  created_at: string
}
```

---

### 用户 (User)

```javascript
{
  id: number,
  email: string,
  nickname: string,
  role: 'user' | 'admin',
  address: string,
  created_at: string,
  updated_at: string
}
```

---

### 购物车项 (CartItem)

```javascript
{
  id: number,
  user_id: number,
  product_id: number,
  quantity: number,
  product: Product,
  created_at: string,
  updated_at: string
}
```

---

### 支付记录 (PaymentRecord)

```javascript
{
  id: number,
  order_id: number,
  amount: number,
  payment_method: string,
  status: string,
  status_text: string,
  transaction_id: string,
  created_at: string,
  updated_at: string
}
```

---

### 物流记录 (LogisticsRecord)

```javascript
{
  order_id: number,
  tracking_number: string,
  carrier: string,
  current_status: string,
  current_status_text: string,
  current_location: string,
  estimated_delivery: string,
  timeline: LogisticsTimelineItem[]
}

// 物流时间线项
{
  id: number,
  order_id: number,
  status: string,
  status_text: string,
  description: string,
  location: string,
  created_at: string
}
```

---

### 售后申请 (AfterSaleRequest)

```javascript
{
  id: number,
  user_id: number,
  order_id: number,
  type: 'refund' | 'return' | 'exchange',
  reason: string,
  status: 'pending' | 'approved' | 'rejected',
  created_at: string,
  updated_at: string
}
```

---

## 🎯 测试账号

| 角色 | 邮箱 | 密码 |
|------|------|------|
| 管理员 | admin@example.com | 123456 |
| 普通用户 | user@example.com | 123456 |

---

## 💡 提示

1. 启动服务后，推荐使用 **Swagger UI** (http://localhost:8080/docs) 进行接口测试
2. 所有时间格式使用 ISO 8601 标准
3. 金额字段使用小数，单位为元
4. Token 需要妥善保管，不要在前端硬编码
5. 如果数据库已有数据，重新初始化需要删除数据卷：`docker-compose down -v`
