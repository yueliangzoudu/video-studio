'use client';

// ============================================================
// 全局数据持久化层 — 使用 localStorage 模拟数据库
// 所有页面共享同一份数据，刷新不丢失
// ============================================================

export interface OrderItem {
  id: string;
  client: string;
  vtype: string;
  duration: string;
  style: string;
  deadline: string;
  price: number;
  status: number;
  needBGM: boolean;
  needSubtitles: boolean;
  description: string;
  createdAt: string;
  deliveredFile?: string;
  deliveredAt?: string;
  majorUsed: number;
  majorLimit: number;
  minorUsed: number;
  minorLimit: number;
  disputed: boolean;
  disputeReason?: string;
  disputeStatus?: string;
}

export interface ChatMessage {
  role: string;
  text: string;
  time: string;
  orderId: string;
}

export interface EditorStats {
  id: string;
  name: string;
  completedOrders: number;
  monthIncome: number;
  rating: number;
  active: boolean;
  joinedAt: string;
}

// ----- 默认示例数据 -----

const defaultOrders: OrderItem[] = [
  { id: '#V001', client: '小李', vtype: '短视频', duration: '3分钟', style: '生活记录', deadline: '2026-06-05', price: 79, status: 0, needBGM: true, needSubtitles: false, description: '朋友聚会视频剪辑', createdAt: '2026-06-03 10:00', majorUsed: 0, majorLimit: 1, minorUsed: 0, minorLimit: 2, disputed: false },
  { id: '#V002', client: '小王', vtype: '婚礼视频', duration: '5分钟', style: '浪漫温馨', deadline: '2026-06-06', price: 229, status: 0, needBGM: true, needSubtitles: true, description: '婚礼全程剪辑配乐', createdAt: '2026-06-03 10:30', majorUsed: 0, majorLimit: 1, minorUsed: 0, minorLimit: 2, disputed: false },
  { id: '#V003', client: '李女士', vtype: '宣传片', duration: '3分钟', style: '商务大气', deadline: '2026-06-04', price: 169, status: 1, needBGM: true, needSubtitles: true, description: '公司产品宣传片', createdAt: '2026-06-02 14:00', majorUsed: 0, majorLimit: 1, minorUsed: 1, minorLimit: 2, disputed: false },
  { id: '#V004', client: '张先生', vtype: '宣传片', duration: '10分钟+', style: '企业宣传', deadline: '2026-06-07', price: 229, status: 0, needBGM: false, needSubtitles: true, description: '企业年度回顾视频', createdAt: '2026-06-03 11:00', majorUsed: 0, majorLimit: 1, minorUsed: 0, minorLimit: 2, disputed: false },
  { id: '#V005', client: '王女士', vtype: '产品展示', duration: '3分钟', style: '科技感', deadline: '2026-06-07', price: 119, status: 0, needBGM: true, needSubtitles: false, description: '新品发布展示视频', createdAt: '2026-06-03 09:00', majorUsed: 0, majorLimit: 1, minorUsed: 0, minorLimit: 2, disputed: false },
  { id: '#V006', client: '杨先生', vtype: '短视频', duration: '5分钟', style: 'Vlog风格', deadline: '2026-06-08', price: 99, status: 0, needBGM: true, needSubtitles: false, description: '旅行Vlog剪辑', createdAt: '2026-06-03 12:00', majorUsed: 0, majorLimit: 1, minorUsed: 0, minorLimit: 2, disputed: false },
  { id: '#V007', client: '小赵', vtype: '婚礼视频', duration: '10分钟+', style: '唯美感人', deadline: '2026-06-05', price: 299, status: 1, needBGM: true, needSubtitles: true, description: '婚礼全程纪实', createdAt: '2026-06-01 09:00', majorUsed: 0, majorLimit: 1, minorUsed: 0, minorLimit: 2, disputed: false },
  { id: '#V008', client: '陈女士', vtype: '产品展示', duration: '1分钟', style: '简洁明了', deadline: '2026-06-04', price: 89, status: 2, needBGM: false, needSubtitles: true, description: '产品功能介绍短片', createdAt: '2026-06-01 15:00', majorUsed: 0, majorLimit: 1, minorUsed: 1, minorLimit: 2, disputed: false },
  { id: '#V009', client: '刘先生', vtype: '短视频', duration: '3分钟', style: '搞笑创意', deadline: '2026-06-03', price: 79, status: 3, needBGM: true, needSubtitles: false, description: '搞笑短片合集', createdAt: '2026-05-30 10:00', majorUsed: 0, majorLimit: 1, minorUsed: 0, minorLimit: 2, disputed: false, deliveredFile: '搞笑合集_v1.mp4', deliveredAt: '2026-06-02' },
  { id: '#V010', client: '小马', vtype: '宣传片', duration: '5分钟', style: '大气磅礴', deadline: '2026-06-02', price: 189, status: 3, needBGM: true, needSubtitles: true, description: '公司宣传视频', createdAt: '2026-05-28 11:00', majorUsed: 0, majorLimit: 1, minorUsed: 0, minorLimit: 2, disputed: false, deliveredFile: '企业宣传片_final.mp4', deliveredAt: '2026-06-01' },
];

const defaultMessages: ChatMessage[] = [
  { orderId: '#V003', role: 'system', text: '订单已创建，等待兼职接单...', time: '10:30' },
  { orderId: '#V003', role: 'editor', text: '您好，需求已确认，开始制作', time: '10:45' },
  { orderId: '#V003', role: 'customer', text: '请尽快完成，谢谢', time: '10:46' },
  { orderId: '#V003', role: 'editor', text: '第一版已完成，请查看', time: '11:30' },
  { orderId: '#V008', role: 'system', text: '订单已创建', time: '15:00' },
  { orderId: '#V008', role: 'editor', text: '需求收到，开始制作', time: '15:10' },
  { orderId: '#V008', role: 'customer', text: '字幕颜色调亮一些', time: '16:00' },
  { orderId: '#V008', role: 'editor', text: '好的，已调整', time: '16:05' },
];

const defaultEditors: EditorStats[] = [
  { id: 'E001', name: '剪辑师小王', completedOrders: 32, monthIncome: 1280, rating: 4.8, active: true, joinedAt: '2026-01-15' },
  { id: 'E002', name: '视频达人小李', completedOrders: 18, monthIncome: 720, rating: 4.5, active: true, joinedAt: '2026-03-01' },
  { id: 'E003', name: '创意剪辑师', completedOrders: 25, monthIncome: 1000, rating: 4.6, active: true, joinedAt: '2026-02-10' },
  { id: 'E004', name: '新手剪辑师', completedOrders: 5, monthIncome: 200, rating: 4.0, active: false, joinedAt: '2026-04-20' },
];

// ----- 数据存储 Key -----

const STORE_KEY = 'video_studio_data';

interface StoreData {
  orders: OrderItem[];
  messages: ChatMessage[];
  editors: EditorStats[];
  nextOrderNum: number;
}

function loadStore(): StoreData {
  if (typeof window === 'undefined') {
    return { orders: defaultOrders, messages: defaultMessages, editors: defaultEditors, nextOrderNum: 11 };
  }
  try {
    const raw = localStorage.getItem(STORE_KEY);
    if (raw) {
      return JSON.parse(raw);
    }
  } catch {
    // ignore
  }
  const initial: StoreData = { orders: defaultOrders, messages: defaultMessages, editors: defaultEditors, nextOrderNum: 11 };
  saveStore(initial);
  return initial;
}

function saveStore(data: StoreData): void {
  if (typeof window !== 'undefined') {
    try {
      localStorage.setItem(STORE_KEY, JSON.stringify(data));
    } catch {
      // ignore
    }
  }
}

// ----- 公开 API -----

export function getOrders(): OrderItem[] {
  return loadStore().orders;
}

export function getOrderById(id: string): OrderItem | undefined {
  return loadStore().orders.find(o => o.id === id);
}

export function addOrder(order: {
  client: string;
  vtype: string;
  duration: string;
  style: string;
  deadline: string;
  price: number;
  needBGM: boolean;
  needSubtitles: boolean;
  description: string;
}): OrderItem {
  const store = loadStore();
  const num = String(store.nextOrderNum).padStart(3, '0');
  const id = '#V' + num;
  const newOrder: OrderItem = {
    ...order,
    id,
    status: 0,
    createdAt: new Date().toLocaleString('zh-CN'),
    majorUsed: 0,
    majorLimit: 1,
    minorUsed: 0,
    minorLimit: 2,
    disputed: false,
  };
  store.orders.push(newOrder);
  store.nextOrderNum++;
  saveStore(store);
  return newOrder;
}

export function updateOrder(id: string, updates: Partial<OrderItem>): void {
  const store = loadStore();
  const idx = store.orders.findIndex(o => o.id === id);
  if (idx !== -1) {
    store.orders[idx] = { ...store.orders[idx], ...updates };
    saveStore(store);
  }
}

export function getMessages(orderId: string): ChatMessage[] {
  return loadStore().messages.filter(m => m.orderId === orderId);
}

export function addMessage(msg: { orderId: string; role: string; text: string }): ChatMessage {
  const store = loadStore();
  const newMsg: ChatMessage = {
    ...msg,
    time: new Date().toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }),
  };
  store.messages.push(newMsg);
  saveStore(store);
  return newMsg;
}

export function getEditors(): EditorStats[] {
  return loadStore().editors;
}

export function updateEditorIncome(editorId: string, amount: number): void {
  const store = loadStore();
  const idx = store.editors.findIndex(e => e.id === editorId);
  if (idx !== -1) {
    store.editors[idx].monthIncome += amount;
    store.editors[idx].completedOrders++;
    saveStore(store);
  }
}

export function getStats() {
  const orders = getOrders();
  const pending = orders.filter(o => o.status === 0).length;
  const inProgress = orders.filter(o => o.status === 1).length;
  const review = orders.filter(o => o.status === 2).length;
  const delivered = orders.filter(o => o.status === 3).length;
  const totalIncome = orders.reduce((s, o) => s + o.price, 0);
  const monthOrders = orders.length;
  return { pending, inProgress, review, delivered, totalIncome, monthOrders, allOrders: orders };
}

export function getPendingOrders(): OrderItem[] {
  return getOrders().filter(o => o.status === 0);
}
