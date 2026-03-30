# 🧠 Vietnamese NLP Knowledge Graph System

Hệ thống xử lý Ngôn ngữ tự nhiên và xây dựng Đồ thị Tri thức cho văn bản Tiếng Việt

## 🎯 Tổng quan

Dự án này xây dựng một hệ thống hoàn chỉnh để:
- Xử lý văn bản tin tức tiếng Việt
- Trích xuất thực thể (NER) và quan hệ (RE)
- Xây dựng đồ thị tri thức trên Neo4j
- Trực quan hóa và khám phá tri thức qua Web Dashboard

## 🏗️ Kiến trúc hệ thống

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React + D3.js)                │
│              Dashboard & Knowledge Graph Visualization       │
└─────────────────────────────────────────────────────────────┘
                              ↕
┌─────────────────────────────────────────────────────────────┐
│                    Backend API (FastAPI)                    │
│              RESTful APIs & Business Logic                  │
└─────────────────────────────────────────────────────────────┘
                              ↕
┌──────────────────────┬──────────────────────────────────────┐
│   NLP Engine         │      Neo4j Graph Database            │
│   - PhoBERT          │      - Knowledge Storage             │
│   - NER Module       │      - Cypher Queries                │
│   - RE Module        │      - Graph Analytics               │
└──────────────────────┴──────────────────────────────────────┘
```

## 📁 Cấu trúc thư mục

```
vietnamese-nlp-knowledge-graph/
├── backend/                    # Backend FastAPI
│   ├── app/
│   │   ├── api/               # API endpoints
│   │   ├── core/              # Core config
│   │   ├── models/            # Data models
│   │   ├── services/          # Business logic
│   │   │   ├── nlp/           # NLP processing
│   │   │   └── graph/         # Neo4j operations
│   │   └── utils/             # Utilities
│   ├── tests/                 # Unit tests
│   ├── requirements.txt
│   └── main.py
│
├── frontend/                   # Frontend React
│   ├── src/
│   │   ├── components/        # React components
│   │   ├── pages/             # Pages
│   │   ├── services/          # API services
│   │   ├── utils/             # Utilities
│   │   └── App.tsx
│   ├── package.json
│   └── tsconfig.json
│
├── nlp_models/                 # NLP models & data
│   ├── phobert/               # PhoBERT model
│   ├── ner/                   # NER model
│   ├── re/                    # Relation extraction
│   └── data/                  # Training data
│
├── notebooks/                  # Jupyter notebooks
│   ├── 01_data_exploration.ipynb
│   ├── 02_ner_training.ipynb
│   └── 03_re_training.ipynb
│
├── docker/                     # Docker configs
│   ├── backend.Dockerfile
│   ├── frontend.Dockerfile
│   └── docker-compose.yml
│
├── docs/                       # Documentation
│   ├── api_documentation.md
│   ├── setup_guide.md
│   └── user_manual.md
│
└── scripts/                    # Utility scripts
    ├── setup_env.sh
    ├── download_models.py
    └── init_neo4j.py
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Node.js 16+
- Neo4j 4.4+
- Docker & Docker Compose (optional)

### Installation

1. **Clone repository**
```bash
git clone <repository-url>
cd vietnamese-nlp-knowledge-graph
```

2. **Setup Backend**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. **Setup Frontend**
```bash
cd frontend
npm install
```

4. **Setup Neo4j**
```bash
# Using Docker
docker run -d \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password123 \
  neo4j:latest
```

5. **Download Models**
```bash
python scripts/download_models.py
```

### Running the Application

**Option 1: Using Docker Compose (Recommended)**
```bash
docker-compose up -d
```

**Option 2: Manual**
```bash
# Terminal 1 - Backend
cd backend
uvicorn main:app --reload --port 8000

# Terminal 2 - Frontend
cd frontend
npm start

# Terminal 3 - Neo4j (if not using Docker)
neo4j console
```

Access:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Neo4j Browser: http://localhost:7474

## 📚 Tính năng chính

### 1. NLP Processing
- ✅ Tiền xử lý văn bản tiếng Việt
- ✅ Tách từ với PhoBERT
- ✅ Nhận diện thực thể (NER): PERSON, ORG, LOCATION, DATE, EVENT
- ✅ Trích xuất quan hệ (RE): WORK_FOR, LOCATED_IN, PARTICIPATE_IN, etc.

### 2. Knowledge Graph
- ✅ Lưu trữ đồ thị tri thức trên Neo4j
- ✅ Truy vấn Cypher phức tạp
- ✅ Phân tích đồ thị (centrality, community detection)

### 3. Web Dashboard
- ✅ Upload và xử lý văn bản
- ✅ Hiển thị thực thể và quan hệ
- ✅ Trực quan hóa đồ thị với D3.js
- ✅ Tìm kiếm và khám phá tri thức

## 🔧 API Endpoints

### Text Processing
- `POST /api/v1/process-text` - Xử lý văn bản mới
- `POST /api/v1/batch-process` - Xử lý hàng loạt
- `GET /api/v1/processing-status/{job_id}` - Kiểm tra trạng thái

### Knowledge Graph
- `GET /api/v1/entities/{name}` - Tìm thực thể
- `GET /api/v1/relationships/{entity1}/{entity2}` - Tìm quan hệ
- `POST /api/v1/graph-query` - Truy vấn đồ thị
- `GET /api/v1/graph-stats` - Thống kê đồ thị

### System
- `GET /api/v1/health` - Health check
- `GET /api/v1/metrics` - Performance metrics

## 📊 Performance Metrics

| Metric | Target | Current |
|--------|--------|---------|
| NER F1-Score | ≥ 85% | TBD |
| RE F1-Score | ≥ 80% | TBD |
| Response Time | < 2s | TBD |
| Uptime | ≥ 99% | TBD |

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest tests/ -v

# Frontend tests
cd frontend
npm test

# Integration tests
pytest tests/integration/ -v
```

## 📖 Documentation

- [API Documentation](docs/api_documentation.md)
- [Setup Guide](docs/setup_guide.md)
- [User Manual](docs/user_manual.md)
- [Development Guide](docs/development_guide.md)

## 🛠️ Tech Stack

**Backend:**
- FastAPI - Web framework
- PhoBERT - Vietnamese NLP model
- Transformers - Hugging Face
- Neo4j - Graph database
- Redis - Caching

**Frontend:**
- React 18 - UI framework
- TypeScript - Type safety
- D3.js - Visualization
- Material-UI - Components
- Axios - HTTP client

**Infrastructure:**
- Docker - Containerization
- Nginx - Reverse proxy
- PostgreSQL - Metadata storage

## 👥 Contributors

- [Tên sinh viên] - Developer

## 📝 License

This project is for educational purposes (Graduation Thesis).

## 🙏 Acknowledgments

- PhoBERT team for Vietnamese pre-trained models
- Neo4j for graph database technology
- FastAPI and React communities
