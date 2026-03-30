# 🚀 Hướng dẫn Bắt đầu

## Yêu cầu hệ thống

### Phần mềm cần thiết
- **Python 3.8+** - Ngôn ngữ backend
- **Node.js 16+** - Frontend development
- **Docker & Docker Compose** - Containerization (khuyến nghị)
- **Neo4j 4.4+** - Graph database
- **Git** - Version control

### Phần cứng khuyến nghị
- **RAM:** 8GB+ (16GB khuyến nghị)
- **CPU:** 4 cores+
- **Disk:** 10GB+ free space
- **GPU:** Optional (tăng tốc xử lý NLP)

---

## Cài đặt nhanh với Docker (Khuyến nghị)

### Bước 1: Clone repository
```bash
git clone <repository-url>
cd vietnamese-nlp-knowledge-graph
```

### Bước 2: Chạy setup script
```bash
chmod +x scripts/setup_env.sh
./scripts/setup_env.sh
```

### Bước 3: Download models
```bash
cd backend
source venv/bin/activate
python ../scripts/download_models.py
```

### Bước 4: Start services với Docker Compose
```bash
docker-compose up -d
```

### Bước 5: Kiểm tra services
```bash
# Check all services
docker-compose ps

# View logs
docker-compose logs -f backend
```

### Truy cập ứng dụng
- **Frontend:** http://localhost:3000
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **Neo4j Browser:** http://localhost:7474 (user: neo4j, pass: password123)

---

## Cài đặt thủ công (Development)

### 1. Setup Backend

```bash
cd backend

# Tạo virtual environment
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy và config .env
cp .env.example .env
# Chỉnh sửa .env với settings của bạn

# Download models
python ../scripts/download_models.py
```

### 2. Setup Neo4j

**Option A: Docker**
```bash
docker run -d \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password123 \
  neo4j:latest
```

**Option B: Local installation**
- Download từ https://neo4j.com/download/
- Install và start Neo4j
- Truy cập http://localhost:7474
- Đổi password mặc định

### 3. Setup Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

### 4. Start Backend

```bash
cd backend
source venv/bin/activate
python main.py
```

---

## Sử dụng cơ bản

### 1. Xử lý văn bản đầu tiên

**Qua Web UI:**
1. Mở http://localhost:3000
2. Vào trang "Process Text"
3. Nhập văn bản tiếng Việt
4. Click "Process"
5. Xem kết quả entities và relations

**Qua API:**
```bash
curl -X POST "http://localhost:8000/api/v1/nlp/process-text" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Nguyễn Văn A làm việc tại Công ty ABC ở Hà Nội.",
    "extract_entities": true,
    "extract_relations": true,
    "save_to_graph": true
  }'
```

### 2. Xem đồ thị tri thức

1. Vào trang "Graph Visualization"
2. Tìm kiếm entity
3. Xem đồ thị tương tác
4. Khám phá các mối quan hệ

### 3. Xem thống kê

1. Vào trang "Statistics"
2. Xem số lượng nodes và edges
3. Xem phân bố entity types
4. Xem metrics hệ thống

---

## API Documentation

### Xử lý văn bản

**POST /api/v1/nlp/process-text**
```json
{
  "text": "Văn bản tiếng Việt cần xử lý",
  "extract_entities": true,
  "extract_relations": true,
  "save_to_graph": true
}
```

**Response:**
```json
{
  "success": true,
  "text": "văn bản đã xử lý",
  "entities": [...],
  "relations": [...],
  "triplets": [...],
  "processing_time": 1.23
}
```

### Truy vấn đồ thị

**GET /api/v1/graph/entities/{entity_name}**
- Tìm thông tin entity

**GET /api/v1/graph/relationships/{entity1}/{entity2}**
- Tìm quan hệ giữa 2 entities

**GET /api/v1/graph/graph-stats**
- Lấy thống kê đồ thị

### System

**GET /api/v1/health**
- Health check

**GET /api/v1/metrics**
- System metrics

---

## Testing

### Backend tests
```bash
cd backend
pytest tests/ -v
```

### Frontend tests
```bash
cd frontend
npm test
```

### Integration tests
```bash
pytest tests/integration/ -v
```

---

## Troubleshooting

### Neo4j không kết nối được
```bash
# Check Neo4j status
docker ps | grep neo4j

# View Neo4j logs
docker logs neo4j

# Restart Neo4j
docker restart neo4j
```

### Backend lỗi import
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Check Python version
python --version  # Should be 3.8+
```

### Frontend không start
```bash
# Clear cache
rm -rf node_modules package-lock.json
npm install

# Check Node version
node --version  # Should be 16+
```

### Models không download được
```bash
# Check internet connection
# Try manual download
cd nlp_models/phobert
git clone https://huggingface.co/vinai/phobert-base .
```

---

## Development Tips

### Hot reload
- Backend: `uvicorn main:app --reload`
- Frontend: `npm start` (auto reload)

### Debug mode
```bash
# Backend
export DEBUG=True
python main.py

# View detailed logs
tail -f backend/logs/app.log
```

### Database management
```bash
# Clear Neo4j database
curl -X DELETE http://localhost:8000/api/v1/graph/clear-graph

# Backup Neo4j
docker exec neo4j neo4j-admin dump --database=neo4j --to=/backups/backup.dump
```

---

## Next Steps

1. **Thu thập dữ liệu:** Chuẩn bị dataset tin tức tiếng Việt
2. **Fine-tune models:** Huấn luyện NER và RE models
3. **Tối ưu hóa:** Cải thiện accuracy và performance
4. **Mở rộng:** Thêm features mới
5. **Deploy:** Production deployment

---

## Tài liệu tham khảo

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Neo4j Documentation](https://neo4j.com/docs/)
- [PhoBERT Paper](https://arxiv.org/abs/2003.00744)
- [React Documentation](https://react.dev/)
- [D3.js Documentation](https://d3js.org/)

---

## Hỗ trợ

Nếu gặp vấn đề:
1. Check logs: `docker-compose logs -f`
2. Check health: `curl http://localhost:8000/api/v1/health`
3. Xem API docs: http://localhost:8000/docs
4. Tạo issue trên GitHub

---

**Chúc bạn thành công với đồ án! 🎓🚀**
