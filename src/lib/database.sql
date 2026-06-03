-- PPT 工作室数据库建表脚本
-- 在 Supabase SQL Editor 中执行即可

-- ============================================
-- 1. 用户表
-- ============================================
CREATE TABLE profiles (
  id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  role TEXT NOT NULL DEFAULT 'customer' CHECK (role IN ('customer', 'editor', 'admin')),
  nickname TEXT DEFAULT '',
  avatar_url TEXT DEFAULT '',
  email TEXT,
  phone TEXT DEFAULT '',
  is_active BOOLEAN DEFAULT true,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- 2. 定价规则表
-- ============================================
CREATE TABLE pricing_rules (
  id SERIAL PRIMARY KEY,
  ppt_type TEXT NOT NULL,  -- 毕业答辩 / 商业计划书 / 工作总结 / 产品介绍 / 其他
  base_price INTEGER NOT NULL,
  page_price_10_15 INTEGER DEFAULT 0,
  page_price_16_20 INTEGER DEFAULT 10,
  page_price_21_30 INTEGER DEFAULT 25,
  page_price_31_plus INTEGER DEFAULT 40,
  research_fee INTEGER DEFAULT 20,
  data_fee INTEGER DEFAULT 30,
  urgent_24h_fee INTEGER DEFAULT 30,
  urgent_48h_fee INTEGER DEFAULT 15,
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- 3. 订单表
-- ============================================
CREATE TABLE orders (
  id SERIAL PRIMARY KEY,
  customer_id UUID REFERENCES profiles(id),
  editor_id UUID REFERENCES profiles(id),
  token UUID DEFAULT gen_random_uuid() UNIQUE NOT NULL,
  status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'in_progress', 'pending_review', 'revision', 'delivered', 'completed', 'cancelled', 'disputed')),
  ppt_type TEXT DEFAULT '',
  page_count TEXT DEFAULT '',
  style TEXT DEFAULT '',
  deadline TIMESTAMPTZ,
  is_urgent BOOLEAN DEFAULT false,
  need_research BOOLEAN DEFAULT false,
  need_data BOOLEAN DEFAULT false,
  description TEXT DEFAULT '',
  base_price INTEGER DEFAULT 0,
  final_price INTEGER DEFAULT 0,
  major_revision_limit INTEGER DEFAULT 1,
  major_revision_used INTEGER DEFAULT 0,
  minor_revision_limit INTEGER DEFAULT 2,
  minor_revision_used INTEGER DEFAULT 0,
  payment_status TEXT DEFAULT 'pending' CHECK (payment_status IN ('pending', 'paid')),
  delivered_url TEXT DEFAULT '',
  notes TEXT DEFAULT '',
  created_at TIMESTAMPTZ DEFAULT NOW(),
  updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- 4. 订单消息（留言沟通）
-- ============================================
CREATE TABLE order_messages (
  id SERIAL PRIMARY KEY,
  order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
  sender_id UUID REFERENCES profiles(id),
  content TEXT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- 5. 文件表
-- ============================================
CREATE TABLE order_files (
  id SERIAL PRIMARY KEY,
  order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
  uploader_id UUID REFERENCES profiles(id),
  file_url TEXT NOT NULL,
  file_name TEXT DEFAULT '',
  file_size INTEGER DEFAULT 0,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- 6. 仲裁表
-- ============================================
CREATE TABLE disputes (
  id SERIAL PRIMARY KEY,
  order_id INTEGER REFERENCES orders(id) ON DELETE CASCADE,
  initiator TEXT CHECK (initiator IN ('customer', 'editor')),
  reason TEXT NOT NULL,
  status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'accepted', 'rejected', 'negotiated')),
  resolution TEXT DEFAULT '',
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- 7. 交易记录表
-- ============================================
CREATE TABLE transactions (
  id SERIAL PRIMARY KEY,
  order_id INTEGER REFERENCES orders(id),
  type TEXT CHECK (type IN ('income', 'expense')),
  amount INTEGER NOT NULL,
  description TEXT DEFAULT '',
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================
-- 索引
-- ============================================
CREATE INDEX idx_orders_status ON orders(status);
CREATE INDEX idx_orders_customer ON orders(customer_id);
CREATE INDEX idx_orders_editor ON orders(editor_id);
CREATE INDEX idx_orders_token ON orders(token);
CREATE INDEX idx_messages_order ON order_messages(order_id);
CREATE INDEX idx_files_order ON order_files(order_id);

-- ============================================
-- RLS 策略（安全规则）
-- ============================================
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE order_messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE order_files ENABLE ROW LEVEL SECURITY;
ALTER TABLE disputes ENABLE ROW LEVEL SECURITY;
ALTER TABLE transactions ENABLE ROW LEVEL SECURITY;

-- 管理员可见全部
CREATE POLICY admin_all ON profiles FOR ALL USING (
  EXISTS (SELECT 1 FROM profiles WHERE id = auth.uid() AND role = 'admin')
);
CREATE POLICY admin_all_orders ON orders FOR ALL USING (
  EXISTS (SELECT 1 FROM profiles WHERE id = auth.uid() AND role = 'admin')
);

-- 客户可见自己的订单
CREATE POLICY customer_own ON orders FOR ALL USING (
  customer_id = auth.uid()
);

-- 兼职可见被指派的订单
CREATE POLICY editor_assigned ON orders FOR SELECT USING (
  editor_id = auth.uid()
);
