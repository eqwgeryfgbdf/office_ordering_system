# 辦公室團購點餐系統

基於Django框架開發的現代化辦公室團購點餐管理平台，支持團購活動管理、訂單追蹤、商家評價等完整功能。

## ✨ 主要功能

### 🛒 團購管理
- 創建和管理團購活動
- 邀請鏈接生成和管理
- 團購狀態追蹤
- 參與者管理

### 📋 訂單系統
- 用戶下單和支付
- 訂單狀態實時更新
- 匿名訂單支持
- 訂單歷史記錄

### 🏪 商家管理
- 商家信息維護
- 菜單導入和管理
- 商家評價系統
- 營業狀態管理

### 👥 用戶系統
- 用戶註冊和登錄
- 權限管理
- 個人資料管理
- 活動參與記錄

### 🔌 API接口
- RESTful API設計
- 完整的CRUD操作
- 數據序列化
- 權限驗證

## 🏗️ 技術架構

### 後端技術
- **框架**: Django 4.2+
- **API**: Django REST Framework
- **數據庫**: PostgreSQL/MySQL
- **緩存**: Redis
- **認證**: Django內建認證系統

### 前端技術
- **模板引擎**: Django Templates
- **樣式**: Bootstrap 5
- **JavaScript**: 原生JS + jQuery
- **響應式設計**: 支持移動端

### 部署和開發
- **容器化**: Docker + Docker Compose
- **Web服務器**: Nginx
- **開發環境**: 熱重載支持
- **數據庫遷移**: Django Migrations

## 🚀 快速開始

### 前置要求
- Docker Desktop 20.10+
- Docker Compose 2.0+
- Git

### 1. 克隆項目
```bash
git clone <your-repository-url>
cd office_odersystem
```

### 2. 啟動開發環境
```bash
# 啟動完整開發環境
docker-compose -f docker-compose.dev.yml up -d

# 或者使用便捷腳本
./dev.sh
```

### 3. 初始化數據庫
```bash
# 進入Django容器
docker-compose -f docker-compose.dev.yml exec web python manage.py migrate

# 創建超級用戶
docker-compose -f docker-compose.dev.yml exec web python manage.py createsuperuser
```

### 4. 訪問應用
- **主應用**: http://localhost:8000
- **管理後台**: http://localhost:8000/admin
- **API接口**: http://localhost:8000/api/

## 📁 項目結構

```
office_odersystem/
├── accounts/                 # 用戶帳號應用
│   ├── models.py            # 用戶模型
│   ├── views.py             # 用戶視圖
│   └── migrations/          # 數據庫遷移
├── stores/                   # 商家管理應用
│   ├── models.py            # 商家和菜單模型
│   ├── views.py             # 商家相關視圖
│   └── forms.py             # 商家表單
├── group_buys/               # 團購管理應用
│   ├── models.py            # 團購相關模型
│   ├── views.py             # 團購視圖
│   └── forms.py             # 團購表單
├── orders/                   # 訂單管理應用
│   ├── models.py            # 訂單和支付模型
│   ├── views.py             # 訂單視圖
│   └── forms.py             # 訂單表單
├── api/                      # API接口應用
│   ├── serializers.py       # 數據序列化
│   ├── views.py             # API視圖
│   └── urls.py              # API路由
├── templates/                # HTML模板
│   ├── base.html            # 基礎模板
│   ├── accounts/            # 用戶相關模板
│   ├── stores/              # 商家相關模板
│   ├── group_buys/          # 團購相關模板
│   └── orders/              # 訂單相關模板
├── group_order_system/       # Django項目配置
│   ├── settings.py          # 項目設置
│   ├── urls.py              # 主路由配置
│   └── wsgi.py              # WSGI配置
├── docker-compose.dev.yml    # Docker開發環境配置
├── Dockerfile.dev            # 開發環境Dockerfile
├── nginx.dev.conf            # Nginx開發配置
├── requirements.txt          # Python依賴
└── manage.py                # Django管理腳本
```

## 🔧 開發命令

### 常用Docker命令
```bash
# 啟動服務
docker-compose -f docker-compose.dev.yml up -d

# 停止服務
docker-compose -f docker-compose.dev.yml down

# 查看日誌
docker-compose -f docker-compose.dev.yml logs -f

# 進入容器
docker-compose -f docker-compose.dev.yml exec web bash
```

### Django管理命令
```bash
# 數據庫遷移
python manage.py migrate

# 創建遷移文件
python manage.py makemigrations

# 創建超級用戶
python manage.py createsuperuser

# 收集靜態文件
python manage.py collectstatic

# 運行測試
python manage.py test
```

## 📊 數據庫設計

### 主要模型
- **User**: 用戶帳號信息
- **Store**: 商家信息
- **MenuItem**: 菜單項目
- **GroupBuy**: 團購活動
- **Order**: 訂單信息
- **Payment**: 支付記錄
- **StoreReview**: 商家評價

## 🔒 安全特性

- CSRF保護
- SQL注入防護
- XSS防護
- 用戶權限驗證
- 安全的密碼存儲
- 會話管理

## 🚀 部署

### 生產環境部署
1. 配置生產環境變量
2. 使用生產級數據庫
3. 配置SSL證書
4. 設置備份策略
5. 配置監控和日誌

### 環境變量
```bash
DEBUG=False
SECRET_KEY=your-secret-key
DATABASE_URL=postgresql://user:pass@host:port/db
REDIS_URL=redis://host:port
ALLOWED_HOSTS=your-domain.com
```

## 🤝 貢獻指南

1. Fork 項目
2. 創建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 開啟 Pull Request

## 📝 更新日誌

### v1.0.0 (2025-01-27)
- 初始版本發布
- 基礎團購功能
- 訂單管理系統
- 商家管理功能
- Docker開發環境

## 📄 許可證

本項目採用 MIT 許可證 - 查看 [LICENSE](LICENSE) 文件了解詳情

## 📞 聯繫方式

- 項目維護者: Lung, Yu-Cheng
- 郵箱: 0988288034sky@gmail.com
- 項目地址: [GitHub Repository](your-repo-url)

## 🙏 致謝

感謝所有為此項目做出貢獻的開發者和用戶！

---

**注意**: 這是一個開發中的項目，某些功能可能仍在開發中。如有問題或建議，請提交 Issue 或 Pull Request。
