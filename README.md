# 團購點餐系統

基於Django的團購型點餐系統，使用Docker容器化開發環境。

## 🚀 快速開始

### 前置要求
- Docker Desktop
- Docker Compose

### 啟動開發環境
```bash
# 啟動完整開發環境
./dev.sh

# 或者使用快速命令
./dev-commands.sh start
```

### 停止開發環境
```bash
# 停止服務
./dev-commands.sh stop

# 清理環境（清除數據）
./dev-commands.sh clean
```

## 📱 訪問地址

- **Django應用**: http://localhost:8000
- **Nginx代理**: http://localhost
- **Django管理**: http://localhost:8000/admin

## 👤 默認帳號

- **管理員帳號**: admin / admin123

## 🔧 開發命令

```bash
# 查看所有可用命令
./dev-commands.sh help

# 進入Django容器
./dev-commands.sh shell

# 查看日誌
./dev-commands.sh logs
```

## 📁 項目結構

```
.
├── docker-compose.dev.yml    # Docker開發環境配置
├── Dockerfile.dev            # 開發環境Dockerfile
├── nginx.dev.conf            # Nginx開發配置
├── dev.sh                    # 啟動腳本
├── dev-stop.sh               # 停止腳本
├── dev-commands.sh           # 快速命令腳本
├── requirements.txt           # Python依賴
├── manage.py                 # Django管理腳本
├── group_order_system/       # Django項目配置
├── accounts/                 # 用戶帳號應用
├── stores/                   # 餐廳管理應用
├── group_buys/               # 團購管理應用
├── orders/                   # 訂單管理應用
├── templates/                # HTML模板
└── README-DEV.md             # 詳細開發文檔
```

## 📚 詳細文檔

更多詳細信息請參考 [README-DEV.md](README-DEV.md)
