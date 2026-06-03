export type OrderStatus = 'pending' | 'in_progress' | 'pending_review' | 'revision' | 'delivered' | 'completed' | 'cancelled' | 'disputed';

export type PaymentStatus = 'pending' | 'paid';

export type UserRole = 'customer' | 'editor' | 'admin';

export interface Profile {
  id: string;
  role: UserRole;
  nickname: string;
  avatar_url: string;
  email: string;
  phone: string;
  is_active: boolean;
  created_at: string;
}

export interface Order {
  id: number;
  customer_id: string;
  editor_id: string | null;
  token: string;
  status: OrderStatus;
  video_type: string;
  duration: string;
  reference_url: string;
  bgm: string;
  subtitle: string;
  color_grading: string;
  deadline: string;
  is_urgent: boolean;
  base_price: number;
  discount_rate: number;
  final_price: number;
  major_revision_limit: number;
  major_revision_used: number;
  minor_revision_limit: number;
  minor_revision_used: number;
  payment_status: PaymentStatus;
  delivered_url: string;
  notes: string;
  created_at: string;
  updated_at: string;
}

export interface PricingRule {
  id: number;
  duration_range: string;
  video_type: string;
  base_price: number;
  tier: string;
  updated_at: string;
}

export interface OrderMessage {
  id: number;
  order_id: number;
  sender_id: string;
  content: string;
  created_at: string;
}

export interface Dispute {
  id: number;
  order_id: number;
  initiator: UserRole;
  reason: string;
  status: 'pending' | 'accepted' | 'rejected' | 'negotiated';
  resolution: string;
  created_at: string;
}
