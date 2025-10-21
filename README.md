# Synthetic Competitor Platform

A competitive intelligence platform that uses AI to generate synthetic competitor profiles and attack scenarios.

## Project Structure

```
paon/
├── backend/           # FastAPI backend
│   ├── app/
│   │   ├── api/      # API endpoints
│   │   ├── models/   # Database models
│   │   ├── services/ # Business logic
│   │   ├── core/     # Core configurations
│   │   └── utils/    # Utility functions
│   ├── tests/        # Backend tests
│   └── requirements.txt
├── frontend/         # React frontend
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── utils/
│   └── package.json
└── docs/            # Documentation
```

## Features

### MVP Features (Phase 1)

- **F1-F2**: User Authentication (Invitation-based signup, Login)
- **F3**: API Integrations (Salesforce, QuickBooks, Google Analytics)
- **F4**: Data Validation & Preprocessing
- **F5**: Synthetic Competitor Profile Generation (AI-powered)
- **F6**: Attack Scenario Generation Engine (5 attack types)
- **F7**: Weekly Report Generation (PDF/HTML)
- **F8**: Email Delivery System
- **F9**: Dashboard (Home, Scenarios, Reports, Competitor Profile)
- **F10**: Admin Panel (Settings, Users, Integrations)

## Tech Stack

### Backend
- Python 3.11+
- FastAPI
- SQLAlchemy (ORM)
- PostgreSQL
- Celery (Background jobs)
- Redis (Cache & Queue)
- Claude API (Anthropic)
- SendGrid (Email)

### Frontend
- React 18 + TypeScript
- Tailwind CSS
- shadcn/ui
- Recharts
- React Router
- Zustand (State management)

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### Frontend Setup

```bash
cd frontend
npm install
```

### Environment Variables

Create `.env` file in backend directory:

```env
DATABASE_URL=postgresql://user:password@localhost/syntheticcompetitor
REDIS_URL=redis://localhost:6379
SECRET_KEY=your-secret-key
CLAUDE_API_KEY=your-claude-api-key
SENDGRID_API_KEY=your-sendgrid-api-key
AWS_ACCESS_KEY_ID=your-aws-key
AWS_SECRET_ACCESS_KEY=your-aws-secret
S3_BUCKET=your-s3-bucket
```

## Development

### Run Backend

```bash
cd backend
uvicorn app.main:app --reload
```

### Run Frontend

```bash
cd frontend
npm run dev
```

### Run Celery Worker

```bash
cd backend
celery -A app.celery_worker worker -l info
```

### Run Celery Beat (Scheduler)

```bash
cd backend
celery -A app.celery_worker beat -l info
```

## Testing

### Backend Tests

```bash
cd backend
pytest
```

### Frontend Tests

```bash
cd frontend
npm test
```

## Deployment

複数のデプロイ方法をサポートしています。詳細は [DEPLOYMENT.md](./DEPLOYMENT.md) を参照してください。

### クイックスタート（Docker Compose）

最も簡単な方法でローカルまたはサーバーで起動：

```bash
# 環境変数を設定
cp .env.example .env
# .envファイルを編集してAPI キーを設定

# Docker Composeで起動
docker-compose up -d

# アクセス
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

### デプロイオプション

- **Render.com**: 無料枠あり、`render.yaml`で自動デプロイ
- **Railway.app**: モダンなプラットフォーム、GitHub連携
- **VPS/クラウド**: Docker Composeで手動デプロイ

詳細な手順は [DEPLOYMENT.md](./DEPLOYMENT.md) を確認してください。

## License

Proprietary
