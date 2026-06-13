-- ============================================
-- Shop Service 数据库初始化脚本
-- ============================================
-- 该脚本用于初始化电商平台的数据库结构和预置数据
-- 包含：
-- 1. 启用必要的扩展（pgvector）
-- 2. 创建 shop schema 和所有业务表
-- 3. 创建 customer_service schema（AI客服相关）
-- 4. 插入预置的管理员账号、分类和商品数据

-- ============================================
-- 启用 pgvector 扩展（用于AI客服的向量搜索）
-- ============================================
CREATE EXTENSION IF NOT EXISTS vector;

-- ============================================
-- shop schema（电商服务全部表）
-- ============================================
-- 所有电商业务表都放在 shop schema 下，便于管理和隔离
CREATE SCHEMA IF NOT EXISTS shop;

-- ============================================
-- 商品分类表
-- ============================================
-- 支持二级分类树结构
CREATE TABLE shop.categories (
    id          SERIAL PRIMARY KEY,           -- 分类ID
    name        VARCHAR(100) NOT NULL,       -- 分类名称
    parent_id   INTEGER REFERENCES shop.categories(id),  -- 父分类ID（NULL表示一级分类）
    sort_order  INTEGER DEFAULT 0,            -- 排序顺序
    created_at  TIMESTAMPTZ DEFAULT NOW(),    -- 创建时间
    updated_at  TIMESTAMPTZ DEFAULT NOW()     -- 更新时间
);

-- ============================================
-- 商品表
-- ============================================
CREATE TABLE shop.products (
    id          SERIAL PRIMARY KEY,           -- 商品ID
    name        VARCHAR(255) NOT NULL,       -- 商品名称
    description TEXT,                         -- 商品描述
    price       DECIMAL(10,2) NOT NULL,      -- 价格
    image_url   VARCHAR(500),                -- 商品图片URL
    stock       INTEGER NOT NULL DEFAULT 0 CHECK(stock >= 0),  -- 库存（不能为负）
    category_id INTEGER NOT NULL REFERENCES shop.categories(id),  -- 所属分类
    status      VARCHAR(20) DEFAULT 'on_sale', -- 状态：on_sale/off_sale
    created_at  TIMESTAMPTZ DEFAULT NOW(),    -- 创建时间
    updated_at  TIMESTAMPTZ DEFAULT NOW()     -- 更新时间
);

-- 商品表索引
CREATE INDEX idx_products_category ON shop.products(category_id);
CREATE INDEX idx_products_status  ON shop.products(status);

-- ============================================
-- 用户表
-- ============================================
CREATE TABLE shop.users (
    id          SERIAL PRIMARY KEY,           -- 用户ID
    email       VARCHAR(255) NOT NULL UNIQUE, -- 邮箱（唯一）
    password    VARCHAR(255) NOT NULL,       -- 密码（bcrypt哈希）
    nickname    VARCHAR(100),                -- 昵称
    role        VARCHAR(20) DEFAULT 'user',   -- 角色：user/admin
    address     TEXT,                         -- 收货地址
    created_at  TIMESTAMPTZ DEFAULT NOW(),    -- 创建时间
    updated_at  TIMESTAMPTZ DEFAULT NOW()     -- 更新时间
);

-- ============================================
-- 购物车表
-- ============================================
CREATE TABLE shop.cart_items (
    id          SERIAL PRIMARY KEY,           -- 购物车项ID
    user_id     INTEGER NOT NULL REFERENCES shop.users(id),     -- 用户ID
    product_id  INTEGER NOT NULL REFERENCES shop.products(id),  -- 商品ID
    quantity    INTEGER NOT NULL DEFAULT 1 CHECK(quantity > 0), -- 数量（至少1）
    created_at  TIMESTAMPTZ DEFAULT NOW(),    -- 创建时间
    updated_at  TIMESTAMPTZ DEFAULT NOW(),    -- 更新时间
    UNIQUE(user_id, product_id)              -- 同一用户同一商品只能有一条记录
);

-- ============================================
-- 订单表
-- ============================================
CREATE TABLE shop.orders (
    id              SERIAL PRIMARY KEY,           -- 订单ID
    user_id         INTEGER NOT NULL REFERENCES shop.users(id),  -- 用户ID
    total_amount    DECIMAL(10,2) NOT NULL,      -- 订单总金额
    status          VARCHAR(20) DEFAULT 'pending', -- 状态：pending/paid/shipped/completed/cancelled
    address         TEXT NOT NULL,                -- 收货地址
    phone           VARCHAR(20),                  -- 联系电话
    created_at      TIMESTAMPTZ DEFAULT NOW(),    -- 创建时间
    updated_at      TIMESTAMPTZ DEFAULT NOW(),    -- 更新时间
    paid_at         TIMESTAMPTZ,                  -- 支付时间
    cancelled_at    TIMESTAMPTZ                   -- 取消时间
);

-- 订单表索引
CREATE INDEX idx_orders_user   ON shop.orders(user_id);
CREATE INDEX idx_orders_status ON shop.orders(status);
CREATE INDEX idx_orders_pending_time ON shop.orders(created_at) WHERE status = 'pending';

-- ============================================
-- 订单项表
-- ============================================
CREATE TABLE shop.order_items (
    id            SERIAL PRIMARY KEY,           -- 订单项ID
    order_id      INTEGER NOT NULL REFERENCES shop.orders(id),  -- 所属订单
    product_id    INTEGER NOT NULL,            -- 商品ID
    product_name  VARCHAR(255) NOT NULL,       -- 商品名称（快照）
    price         DECIMAL(10,2) NOT NULL,      -- 价格（快照）
    quantity      INTEGER NOT NULL,            -- 数量
    created_at    TIMESTAMPTZ DEFAULT NOW()     -- 创建时间
);

-- ============================================
-- 支付记录表
-- ============================================
CREATE TABLE shop.payment_records (
    id          SERIAL PRIMARY KEY,           -- 支付记录ID
    order_id    INTEGER NOT NULL REFERENCES shop.orders(id),  -- 关联订单
    amount      DECIMAL(10,2) NOT NULL,      -- 支付金额
    method      VARCHAR(50) DEFAULT 'mock',   -- 支付方式
    status      VARCHAR(20) DEFAULT 'success', -- 支付状态
    transaction_id VARCHAR(100),              -- 交易流水号
    created_at  TIMESTAMPTZ DEFAULT NOW(),    -- 创建时间
    updated_at  TIMESTAMPTZ DEFAULT NOW()     -- 更新时间
);

-- ============================================
-- 物流记录表
-- ============================================
CREATE TABLE shop.logistics_records (
    id                  SERIAL PRIMARY KEY,           -- 物流记录ID
    order_id            INTEGER NOT NULL REFERENCES shop.orders(id),  -- 关联订单
    tracking_number     VARCHAR(100) NOT NULL,       -- 运单号
    carrier             VARCHAR(50) DEFAULT 'SF-Express',  -- 快递公司
    status              VARCHAR(30) DEFAULT 'picked_up',  -- 物流状态
    current_location    VARCHAR(255),                -- 当前位置
    estimated_delivery  TIMESTAMPTZ,                 -- 预计送达时间
    timeline            JSONB DEFAULT '[]',           -- 物流时间线
    created_at          TIMESTAMPTZ DEFAULT NOW(),    -- 创建时间
    updated_at          TIMESTAMPTZ DEFAULT NOW()     -- 更新时间
);

CREATE INDEX idx_logistics_order ON shop.logistics_records(order_id);

-- ============================================
-- 售后申请表
-- ============================================
CREATE TABLE shop.after_sale_requests (
    id          SERIAL PRIMARY KEY,           -- 售后申请ID
    user_id     INTEGER NOT NULL REFERENCES shop.users(id),     -- 用户ID
    order_id    INTEGER NOT NULL REFERENCES shop.orders(id),    -- 关联订单
    type        VARCHAR(20) NOT NULL,        -- 售后类型：refund/return/exchange
    reason      TEXT,                         -- 申请原因
    status      VARCHAR(20) DEFAULT 'pending', -- 状态：pending/approved/rejected
    created_at  TIMESTAMPTZ DEFAULT NOW(),    -- 创建时间
    updated_at  TIMESTAMPTZ DEFAULT NOW()     -- 更新时间
);

CREATE INDEX idx_after_sale_user  ON shop.after_sale_requests(user_id);
CREATE INDEX idx_after_sale_order ON shop.after_sale_requests(order_id);

-- ============================================
-- AI 客服 schema（供外部 AI 服务使用）
-- ============================================
CREATE SCHEMA IF NOT EXISTS customer_service;

-- FAQ向量表（用于语义搜索）
CREATE TABLE IF NOT EXISTS customer_service.faq_embeddings (
    id          SERIAL PRIMARY KEY,           -- ID
    question    TEXT NOT NULL,                -- 问题
    answer      TEXT NOT NULL,                -- 答案
    embedding   vector(1536),                -- 向量嵌入（1536维）
    metadata    JSONB DEFAULT '{}'           -- 元数据
);

-- FAQ向量索引（hnsw索引用于快速向量搜索）
CREATE INDEX IF NOT EXISTS idx_faq_embedding
    ON customer_service.faq_embeddings
    USING hnsw (embedding vector_cosine_ops);

-- 对话表
CREATE TABLE IF NOT EXISTS customer_service.conversations (
    id          TEXT PRIMARY KEY,             -- 对话ID（UUID）
    user_id     TEXT NOT NULL,                -- 用户ID
    title       TEXT,                         -- 对话标题
    status      TEXT DEFAULT 'active',        -- 状态：active/closed
    created_at  TIMESTAMPTZ DEFAULT NOW(),    -- 创建时间
    updated_at  TIMESTAMPTZ DEFAULT NOW()     -- 更新时间
);

-- 消息表
CREATE TABLE IF NOT EXISTS customer_service.messages (
    id              SERIAL PRIMARY KEY,           -- 消息ID
    conversation_id TEXT NOT NULL,                -- 所属对话
    role            TEXT NOT NULL CHECK(role IN ('user', 'assistant', 'system')),  -- 角色
    content         TEXT NOT NULL,                -- 消息内容
    turn_number     INTEGER NOT NULL,             -- 对话轮次
    metadata        JSONB,                        -- 元数据
    created_at      TIMESTAMPTZ DEFAULT NOW(),    -- 创建时间
    FOREIGN KEY (conversation_id) REFERENCES customer_service.conversations(id)
);

CREATE INDEX IF NOT EXISTS idx_messages_conv
    ON customer_service.messages(conversation_id, turn_number);

-- ============================================
-- 预置种子数据
-- ============================================

-- 管理员账号（密码 admin123 的 bcrypt 哈希）
INSERT INTO shop.users (email, password, nickname, role)
VALUES ('admin@example.com', '$2b$12$CR5dppfFWu7JOS6/Ir/VL.ynUjgVpt3vM0ojpetkptmw9wLJAacJ6', '管理员', 'admin')
ON CONFLICT (email) DO NOTHING;

-- 演示用户账号
INSERT INTO shop.users (email, password, nickname, role, address)
VALUES 
    ('user@example.com', '$2b$12$CR5dppfFWu7JOS6/Ir/VL.ynUjgVpt3vM0ojpetkptmw9wLJAacJ6', '普通用户', 'user', '北京市朝阳区xxx街道')
ON CONFLICT (email) DO NOTHING;

-- 插入商品分类（二级分类树）
INSERT INTO shop.categories (id, name, parent_id, sort_order) VALUES
  (1, '电子产品', NULL, 1),
  (2, '服装', NULL, 2),
  (3, '食品', NULL, 3),
  (4, '手机数码', 1, 1),
  (5, '电脑办公', 1, 2),
  (6, '男装', 2, 1),
  (7, '女装', 2, 2),
  (8, '零食', 3, 1),
  (9, '饮料', 3, 2)
ON CONFLICT (id) DO NOTHING;

-- 插入测试商品（至少10个）
INSERT INTO shop.products (id, name, description, price, image_url, stock, category_id, status) VALUES
    (1, 'iPhone 15 Pro', 'Apple最新旗舰手机，A17芯片，钛金属边框', 8999.00, 'https://loremflickr.com/400/400/iphone,smartphone', 100, 4, 'on_sale'),
    (2, 'MacBook Pro 14', 'M3 Pro芯片，18小时续航，Liquid Retina XDR屏幕', 14999.00, 'https://loremflickr.com/400/400/macbook,laptop,computer', 50, 5, 'on_sale'),
    (3, 'AirPods Pro', '主动降噪，空间音频，无线充电盒', 1899.00, 'https://loremflickr.com/400/400/airpods,headphones', 200, 4, 'on_sale'),
    (4, '男士商务衬衫', '纯棉面料，免烫工艺，修身版型', 299.00, 'https://loremflickr.com/400/400/shirt,business,men', 300, 6, 'on_sale'),
    (5, '女士连衣裙', '雪纺面料，优雅设计，多色可选', 399.00, 'https://loremflickr.com/400/400/dress,fashion,women', 250, 7, 'on_sale'),
    (6, '坚果礼盒', '混合坚果，健康零食，送礼佳品', 168.00, 'https://loremflickr.com/400/400/nuts,snacks,food', 500, 8, 'on_sale'),
    (7, '有机绿茶', '高山云雾茶，有机认证，回甘持久', 128.00, 'https://loremflickr.com/400/400/green,tea,drink', 300, 9, 'on_sale'),
    (8, 'iPad Pro', 'M2芯片，Liquid Retina XDR屏幕，Apple Pencil支持', 6799.00, 'https://loremflickr.com/400/400/ipad,tablet,apple', 80, 5, 'on_sale'),
    (9, '男士休闲夹克', '防风防水，透气舒适，多口袋设计', 599.00, 'https://loremflickr.com/400/400/jacket,men,clothing', 150, 6, 'on_sale'),
    (10, '进口巧克力礼盒', '比利时进口，丝滑口感，精美包装', 198.00, 'https://loremflickr.com/400/400/chocolate,candy,sweet', 200, 8, 'on_sale'),
    (11, '机械键盘', 'Cherry青轴，RGB背光，全键无冲', 399.00, 'https://loremflickr.com/400/400/keyboard,gaming,computer', 180, 5, 'on_sale'),
    (12, '无线鼠标', '人体工学设计，2.4G+蓝牙双模，静音按键', 129.00, 'https://loremflickr.com/400/400/mouse,computer,wireless', 400, 5, 'on_sale')
ON CONFLICT (id) DO NOTHING;
