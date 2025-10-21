# クイックスタートガイド

## 🚀 5分でWebサイトを起動

### 必要なもの

- Docker Desktop（[ダウンロード](https://www.docker.com/products/docker-desktop/)）
- Claude API キー（[取得方法](https://console.anthropic.com/)）
- SendGrid API キー（[取得方法](https://sendgrid.com/)）※オプション

### ステップ1: コードを取得

```bash
git clone https://github.com/yourusername/paon.git
cd paon
```

### ステップ2: 環境変数を設定

```bash
# .envファイルを作成
cp .env.example .env
```

**.envファイルを編集:**

```env
# 必須
SECRET_KEY=change-this-to-random-32-characters-or-more
CLAUDE_API_KEY=sk-ant-xxxxx  # ← あなたのClaude API キー

# オプション（後で設定可能）
SENDGRID_API_KEY=SG.xxxxx     # メール送信用
SENDGRID_FROM_EMAIL=reports@yourdomain.com
```

> 💡 **SECRET_KEYの生成方法:**
> ```bash
> python -c "import secrets; print(secrets.token_urlsafe(32))"
> ```

### ステップ3: 起動

```bash
docker-compose up -d
```

初回は数分かかります（Dockerイメージのダウンロード＆ビルド）

### ステップ4: アクセス

🌐 **Webサイト**: http://localhost:3000

📚 **API ドキュメント**: http://localhost:8000/docs

---

## 🎯 初回セットアップ

### 1. アカウント作成

1. http://localhost:3000/signup を開く
2. 以下を入力：
   - 氏名
   - メールアドレス
   - パスワード
   - 会社名
3. 「Sign up」をクリック

### 2. ログイン

1. http://localhost:3000/login を開く
2. 作成したメールアドレスとパスワードでログイン
3. ダッシュボードが表示されます 🎉

---

## 📊 機能を試す

### ダッシュボード

- 脅威スコアの表示
- トップ3の攻撃シナリオ
- シナリオ詳細の閲覧

### レポート生成（API経由）

```bash
# ログインしてトークンを取得後
curl -X POST http://localhost:8000/api/v1/reports/generate \
  -H "Authorization: Bearer YOUR_TOKEN"
```

---

## 🛑 停止方法

```bash
docker-compose down
```

データを完全削除する場合:
```bash
docker-compose down -v
```

---

## 🔧 トラブルシューティング

### ポートが既に使用中

エラー: `Bind for 0.0.0.0:3000 failed: port is already allocated`

**解決策:** docker-compose.ymlのポート番号を変更

```yaml
services:
  frontend:
    ports:
      - "3001:80"  # 3000 → 3001に変更
```

### Dockerが起動しない

**Mac/Windows:** Docker Desktopが起動しているか確認

**Linux:**
```bash
sudo systemctl start docker
```

### データベース接続エラー

```bash
# コンテナを再起動
docker-compose restart db backend
```

---

## 📚 次のステップ

1. [デプロイガイド](./DEPLOYMENT.md) - 本番環境への公開方法
2. [実装サマリー](./IMPLEMENTATION_SUMMARY.md) - アーキテクチャの詳細
3. [API ドキュメント](http://localhost:8000/docs) - API仕様

---

## 💡 ヒント

### ログを確認

```bash
# すべてのログ
docker-compose logs -f

# バックエンドのみ
docker-compose logs -f backend

# Celeryワーカー
docker-compose logs -f celery-worker
```

### データベースに接続

```bash
docker-compose exec db psql -U postgres syntheticcompetitor
```

### 開発モードで起動（コード変更を即反映）

```bash
# docker-compose.ymlのvolumesセクションを確認
# 既に設定済みなので、コード変更は自動反映されます
```

---

**問題が解決しない場合:**

1. [トラブルシューティング](./DEPLOYMENT.md#トラブルシューティング)
2. [GitHub Issues](https://github.com/yourusername/paon/issues)

---

**Happy coding! 🎉**
