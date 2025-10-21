# Deployment Guide - Synthetic Competitor Platform

このガイドでは、Synthetic Competitor Platformをウェブサイトとして公開する方法を説明します。

## 目次

1. [ローカルでDocker起動（最速）](#1-ローカルでdocker起動最速)
2. [Render.comにデプロイ（無料枠あり）](#2-rendercomにデプロイ無料枠あり)
3. [Railway.appにデプロイ](#3-railwayappにデプロイ)
4. [手動デプロイ（VPS等）](#4-手動デプロイvps等)

---

## 1. ローカルでDocker起動（最速）

ローカルマシンでWebサイトを起動する最も簡単な方法です。

### 前提条件

- Docker & Docker Compose がインストール済み
- Claude API キー
- SendGrid API キー（メール送信用）

### 手順

1. **環境変数を設定**

```bash
# プロジェクトルートで
cp .env.example .env
```

2. **.envファイルを編集**

```bash
# 必須項目
SECRET_KEY=your-random-secret-key-min-32-characters
CLAUDE_API_KEY=sk-ant-xxxxx  # Claude APIキー
SENDGRID_API_KEY=SG.xxxxx    # SendGrid APIキー
```

3. **Docker Composeで起動**

```bash
docker-compose up -d
```

4. **アクセス**

- フロントエンド: http://localhost:3000
- バックエンドAPI: http://localhost:8000
- API ドキュメント: http://localhost:8000/docs

5. **停止**

```bash
docker-compose down
```

### トラブルシューティング

**ポートが使用中の場合:**
```bash
# docker-compose.ymlのポート番号を変更
ports:
  - "8001:8000"  # backend
  - "3001:80"    # frontend
```

**データベースの初期化:**
```bash
docker-compose down -v  # ボリュームも削除
docker-compose up -d
```

---

## 2. Render.comにデプロイ（無料枠あり）

Render.comは無料枠があり、簡単にデプロイできます。

### 手順

1. **Render.comにサインアップ**
   - https://render.com/ でアカウント作成
   - GitHubアカウントと連携

2. **新しいプロジェクトを作成**
   - Dashboard > New > Blueprint
   - GitHubリポジトリを選択
   - `render.yaml` が自動検出されます

3. **環境変数を設定**

Renderダッシュボードで以下を設定：

**Backend サービス:**
```
CLAUDE_API_KEY=sk-ant-xxxxx
SENDGRID_API_KEY=SG.xxxxx
SENDGRID_FROM_EMAIL=reports@yourdomain.com
```

**Celery Worker/Beat サービス:**
```
CLAUDE_API_KEY=sk-ant-xxxxx
SENDGRID_API_KEY=SG.xxxxx
```

4. **デプロイ**
   - "Apply" ボタンをクリック
   - 自動的にビルド & デプロイが開始

5. **アクセス**
   - フロントエンドURL: `https://synthetic-competitor-frontend.onrender.com`
   - バックエンドURL: `https://synthetic-competitor-backend.onrender.com`

### 注意点

- **無料プラン**: 15分間アクセスがないとスリープします
- **有料プラン**: $7/月〜 でスリープなし
- **データベース**: PostgreSQL Starter プラン（無料）

---

## 3. Railway.appにデプロイ

Railwayはモダンで使いやすいデプロイプラットフォームです。

### 手順

1. **Railway CLIをインストール**

```bash
npm install -g @railway/cli
railway login
```

2. **プロジェクトを作成**

```bash
railway init
```

3. **データベースを追加**

```bash
# PostgreSQL
railway add

# Redisを選択してもう一度
railway add
```

4. **環境変数を設定**

```bash
railway variables set CLAUDE_API_KEY=sk-ant-xxxxx
railway variables set SENDGRID_API_KEY=SG.xxxxx
railway variables set SENDGRID_FROM_EMAIL=reports@yourdomain.com
railway variables set SECRET_KEY=your-secret-key
```

5. **デプロイ**

```bash
railway up
```

6. **ドメインを設定**

Railway ダッシュボード > Settings > Generate Domain

### 料金

- **無料**: $5分の無料クレジット/月
- **有料**: 使用量に応じた従量課金

---

## 4. 手動デプロイ（VPS等）

AWS EC2、DigitalOcean、さくらVPS等での手動デプロイ方法です。

### 前提条件

- Ubuntu 22.04 LTS サーバー
- ドメイン名（オプション）
- SSL証明書（Let's Encrypt推奨）

### 手順

1. **サーバーにSSH接続**

```bash
ssh user@your-server-ip
```

2. **必要なソフトウェアをインストール**

```bash
# Docker & Docker Compose
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Git
sudo apt update
sudo apt install -y git
```

3. **リポジトリをクローン**

```bash
cd /opt
sudo git clone https://github.com/yourusername/paon.git
cd paon
```

4. **環境変数を設定**

```bash
sudo nano .env
# 必要な環境変数を入力
```

5. **Docker Composeで起動**

```bash
sudo docker-compose up -d
```

6. **Nginx（リバースプロキシ）を設定**

```bash
sudo apt install -y nginx certbot python3-certbot-nginx

# Nginx設定
sudo nano /etc/nginx/sites-available/synthetic-competitor
```

```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;

    # Frontend
    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    # Backend API
    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
# 設定を有効化
sudo ln -s /etc/nginx/sites-available/synthetic-competitor /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx

# SSL証明書を取得
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

7. **自動起動設定**

```bash
# Systemdサービスファイルを作成
sudo nano /etc/systemd/system/synthetic-competitor.service
```

```ini
[Unit]
Description=Synthetic Competitor Platform
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/opt/paon
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable synthetic-competitor
sudo systemctl start synthetic-competitor
```

---

## 環境変数一覧

### 必須

| 変数名 | 説明 | 例 |
|--------|------|-----|
| `SECRET_KEY` | JWT署名用シークレットキー（32文字以上） | `a1b2c3d4e5f6...` |
| `CLAUDE_API_KEY` | Anthropic Claude APIキー | `sk-ant-xxxxx` |
| `SENDGRID_API_KEY` | SendGrid APIキー | `SG.xxxxx` |
| `DATABASE_URL` | PostgreSQL接続URL | `postgresql://user:pass@host:5432/db` |
| `REDIS_URL` | Redis接続URL | `redis://host:6379/0` |

### オプション

| 変数名 | 説明 | デフォルト |
|--------|------|-----------|
| `SENDGRID_FROM_EMAIL` | 送信元メールアドレス | `reports@syntheticcompetitor.ai` |
| `DEBUG` | デバッグモード | `False` |
| `SALESFORCE_CLIENT_ID` | Salesforce OAuth ID | - |
| `SALESFORCE_CLIENT_SECRET` | Salesforce OAuth Secret | - |
| `QUICKBOOKS_CLIENT_ID` | QuickBooks OAuth ID | - |
| `QUICKBOOKS_CLIENT_SECRET` | QuickBooks OAuth Secret | - |
| `GOOGLE_CLIENT_ID` | Google OAuth ID | - |
| `GOOGLE_CLIENT_SECRET` | Google OAuth Secret | - |

---

## デプロイ後の確認

### 1. ヘルスチェック

```bash
# Backend
curl https://your-domain.com/api/v1/health

# 期待される応答
{"status":"healthy"}
```

### 2. アカウント作成

1. https://your-domain.com/signup にアクセス
2. 会社情報とユーザー情報を入力
3. アカウント作成

### 3. ログイン

1. https://your-domain.com/login にアクセス
2. 作成したアカウントでログイン
3. ダッシュボードが表示されればOK

### 4. APIドキュメント

- https://your-domain.com/api/v1/docs

---

## 監視とメンテナンス

### ログ確認

**Docker Compose:**
```bash
# すべてのログ
docker-compose logs -f

# 特定のサービス
docker-compose logs -f backend
docker-compose logs -f celery-worker
```

**個別コンテナ:**
```bash
docker logs -f synthetic-competitor-backend
```

### データベースバックアップ

```bash
# バックアップ
docker-compose exec db pg_dump -U postgres syntheticcompetitor > backup.sql

# リストア
docker-compose exec -T db psql -U postgres syntheticcompetitor < backup.sql
```

### アップデート

```bash
# コードを更新
git pull origin main

# 再ビルド & 再起動
docker-compose down
docker-compose build
docker-compose up -d
```

---

## トラブルシューティング

### Backend が起動しない

```bash
# ログを確認
docker-compose logs backend

# よくある原因:
# - DATABASE_URLが間違っている
# - CLAUDE_API_KEYが設定されていない
# - ポートが既に使用中
```

### Celeryワーカーがタスクを実行しない

```bash
# Redisの接続確認
docker-compose exec redis redis-cli ping
# 期待される応答: PONG

# Celeryワーカーのログ確認
docker-compose logs celery-worker
```

### フロントエンドがAPIに接続できない

```bash
# frontend/src/services/api.ts の baseURL を確認
# 本番環境では環境変数で設定する

# Nginx設定でプロキシが正しく設定されているか確認
```

---

## セキュリティベストプラクティス

1. **SECRET_KEYを定期的に変更**
2. **HTTPS を必ず使用**（Let's Encryptで無料）
3. **環境変数をGitにコミットしない**
4. **データベースバックアップを定期実行**
5. **ファイアウォールで不要なポートを閉じる**
6. **依存パッケージを定期的に更新**

---

## サポート

問題が発生した場合：

1. このドキュメントのトラブルシューティングセクションを確認
2. GitHubのIssuesを確認
3. ログファイルを確認して原因を特定

---

## 推奨デプロイ方法

### 開発・テスト
→ **Docker Compose（ローカル）**

### 個人プロジェクト・MVP
→ **Render.com（無料枠あり）**

### 小規模ビジネス
→ **Railway.app（$5〜）**

### 本格運用
→ **VPS（DigitalOcean、AWS EC2等）+ Docker**

---

## 次のステップ

デプロイ後は：

1. ✅ SSL証明書の設定
2. ✅ カスタムドメインの設定
3. ✅ 監視・アラート設定
4. ✅ 定期バックアップの設定
5. ✅ CDNの設定（静的ファイル配信高速化）

---

**Happy Deploying! 🚀**
