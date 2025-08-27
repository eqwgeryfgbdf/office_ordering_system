# 團購點餐系統 - 開發環境指南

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

## 🏗️ 開發環境架構

### 服務組成
- **web**: Django開發服務器 (端口8000)
- **db**: MySQL 8.0數據庫 (端口3306)
- **redis**: Redis緩存服務 (端口6379)
- **nginx**: Nginx反向代理 (端口80)

### 數據持久化
- MySQL數據存儲在Docker卷中
- Redis數據存儲在Docker卷中
- 靜態文件和媒體文件持久化

## 🔧 開發命令

### 基本操作
```bash
# 查看所有可用命令
./dev-commands.sh help

# 查看服務狀態
./dev-commands.sh status

# 查看實時日誌
./dev-commands.sh logs

# 重啟環境
./dev-commands.sh restart
```

### Django操作
```bash
# 進入Django容器
./dev-commands.sh shell

# 執行數據庫遷移
./dev-commands.sh migrate

# 創建數據庫遷移
./dev-commands.sh makemigrations

# 收集靜態文件
./dev-commands.sh collectstatic

# 創建超級用戶
./dev-commands.sh createsuperuser

# 運行測試
./dev-commands.sh test
```

### 數據庫操作
```bash
# 進入MySQL數據庫
./dev-commands.sh db
```

## 📱 訪問地址

- **Django應用**: http://localhost:8000
- **Nginx代理**: http://localhost
- **Django管理**: http://localhost:8000/admin
- **數據庫**: localhost:3306
- **Redis**: localhost:6379

## 👤 默認帳號

- **管理員帳號**: admin / admin123
- **數據庫帳號**: django_user / django_password
- **數據庫root**: root / rootpassword

## 🛠️ 開發工具

### 已安裝的開發套件
- `ipython`: 增強的Python shell
- `ipdb`: 調試器
- `django-debug-toolbar`: Django調試工具欄
- `django-extensions`: Django擴展工具

### 熱重載
- Django開發服務器支持代碼熱重載
- 修改代碼後自動重載（無需重啟容器）

## 🔍 調試技巧

### 查看日誌
```bash
# 查看所有服務日誌
./dev-commands.sh logs

# 查看特定服務日誌
docker-compose -f docker-compose.dev.yml logs -f web
docker-compose -f docker-compose.dev.yml logs -f db
```

### 進入容器調試
```bash
# 進入Django容器
./dev-commands.sh shell

# 進入數據庫容器
./dev-commands.sh db
```

### 數據庫操作
```bash
# 在容器內執行Django命令
docker exec group_order_web_dev python manage.py shell
docker exec group_order_web_dev python manage.py dbshell
```

## 🧹 清理和重置

### 清理選項
```bash
# 停止服務，保留數據
./dev-commands.sh stop

# 停止服務，清理數據卷
./dev-commands.sh clean

# 停止服務，移除鏡像
./dev-stop.sh --remove-images
```

### 完全重置
```bash
# 停止所有服務
docker-compose -f docker-compose.dev.yml down

# 移除所有相關容器、網絡、數據卷
docker-compose -f docker-compose.dev.yml down -v

# 移除所有相關鏡像
docker-compose -f docker-compose.dev.yml down --rmi all

# 清理Docker系統
docker system prune -a
```

## 📁 文件結構

```
.
├── docker-compose.dev.yml    # 開發環境配置
├── Dockerfile.dev            # 開發環境Dockerfile
├── nginx.dev.conf            # Nginx開發配置
├── dev.sh                    # 啟動腳本
├── dev-stop.sh               # 停止腳本
├── dev-commands.sh           # 快速命令腳本
├── requirements.txt           # Python依賴
└── README-DEV.md             # 本文件
```

## 🚨 注意事項

1. **端口衝突**: 確保8000、3306、6379、80端口未被佔用
2. **數據持久化**: 開發環境的數據會保存在Docker卷中
3. **環境隔離**: 開發環境完全獨立，不會影響系統環境
4. **熱重載**: 代碼修改會自動重載，無需重啟容器

## 🆘 常見問題

### 端口被佔用
```bash
# 查看端口使用情況
lsof -i :8000
lsof -i :3306

# 停止佔用端口的服務
sudo lsof -ti:8000 | xargs kill -9
```

### 容器無法啟動
```bash
# 查看容器日誌
docker-compose -f docker-compose.dev.yml logs

# 重新構建鏡像
docker-compose -f docker-compose.dev.yml build --no-cache
```

### 數據庫連接失敗
```bash
# 檢查數據庫容器狀態
docker-compose -f docker-compose.dev.yml ps db

# 重啟數據庫服務
docker-compose -f docker-compose.dev.yml restart db
```

## 📞 支持

如果遇到問題，請檢查：
1. Docker Desktop是否正常運行
2. 端口是否被其他服務佔用
3. 容器日誌中的錯誤信息
4. 系統資源是否充足
