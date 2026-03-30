# 🚀 Quick Start cho macOS

## Bạn đang ở đây và gặp lỗi "command not found: python"

Không sao! Có 2 cách để chạy project:

---

## ✅ CÁCH 1: Dùng Docker (KHUYẾN NGHỊ - Dễ nhất)

Bạn đã có Docker rồi! Chỉ cần chạy:

```bash
# Ở thư mục gốc của project
docker-compose up -d
```

Đợi 2-3 phút để Docker download và start các services.

### Kiểm tra services đã chạy chưa:
```bash
docker-compose ps
```

### Truy cập ứng dụng:
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs
- **Neo4j Browser:** http://localhost:7474 (user: neo4j, pass: password123)

### Xem logs nếu có lỗi:
```bash
docker-compose logs -f backend
```

### Dừng services:
```bash
docker-compose down
```

---

## ⚙️ CÁCH 2: Cài Python và chạy local

### Bước 1: Cài Homebrew (nếu chưa có)
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### Bước 2: Cài Python
```bash
brew install python@3.10
```

### Bước 3: Verify Python đã cài
```bash
python3 --version
pip3 --version
```

### Bước 4: Setup Backend
```bash
cd backend

# Tạo virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Copy .env file
cp .env.example .env
```

### Bước 5: Start Neo4j với Docker
```bash
docker run -d \
  --name neo4j \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password123 \
  neo4j:latest
```

### Bước 6: Download models (optional)
```bash
# Vẫn trong backend folder với venv activated
python ../scripts/download_models.py
```

### Bước 7: Start Backend
```bash
python main.py
```

Backend sẽ chạy tại: http://localhost:8000

---

## 🧪 Test API nhanh

Sau khi backend chạy, test API:

```bash
# Health check
curl http://localhost:8000/health

# Process Vietnamese text
curl -X POST "http://localhost:8000/api/v1/nlp/process-text" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Nguyễn Văn A làm việc tại Công ty ABC ở Hà Nội.",
    "extract_entities": true,
    "extract_relations": true,
    "save_to_graph": true
  }'
```

---

## 🌐 Setup Frontend (Optional)

### Bước 1: Cài Node.js (nếu chưa có)
```bash
brew install node
```

### Bước 2: Setup Frontend
```bash
cd frontend
npm install
npm start
```

Frontend sẽ chạy tại: http://localhost:3000

---

## 🐛 Troubleshooting

### Lỗi: "docker-compose: command not found"
```bash
# Cài Docker Desktop từ: https://www.docker.com/products/docker-desktop
# Hoặc dùng brew:
brew install docker docker-compose
```

### Lỗi: "port already in use"
```bash
# Tìm process đang dùng port
lsof -i :8000
lsof -i :7474

# Kill process
kill -9 <PID>
```

### Lỗi: Neo4j không connect được
```bash
# Check Neo4j container
docker ps | grep neo4j

# Restart Neo4j
docker restart neo4j

# View logs
docker logs neo4j
```

### Lỗi: Module not found
```bash
# Reinstall dependencies
cd backend
source venv/bin/activate
pip install -r requirements.txt --force-reinstall
```

---

## 📝 Tóm tắt Commands

### Docker (Recommended)
```bash
# Start all
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Stop all
docker-compose down
```

### Local Development
```bash
# Backend
cd backend
source venv/bin/activate
python main.py

# Frontend (terminal mới)
cd frontend
npm start
```

---

## ✅ Checklist

- [ ] Docker đã cài và chạy
- [ ] Chạy `docker-compose up -d`
- [ ] Truy cập http://localhost:8000/docs
- [ ] Test API với curl hoặc browser
- [ ] (Optional) Setup frontend với npm

---

**Bạn nên dùng CÁCH 1 với Docker vì đơn giản nhất!** 🐳

Chỉ cần chạy:
```bash
docker-compose up -d
```

Và đợi vài phút là xong! 🎉
