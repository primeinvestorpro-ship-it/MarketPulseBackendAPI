# MarketPulse Backend - Quick Start Guide

Get the MarketPulse backend API running in 5 minutes!

## 🚀 Quick Start (Local Development)

### 1. Install Dependencies

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Set Up Environment

```bash
cp .env.example .env
```

Edit `.env` and set minimum required variables:
```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/marketpulse
REDIS_URL=redis://localhost:6379
FIREBASE_PROJECT_ID=your-firebase-project-id
```

### 3. Start Services

**PostgreSQL:**
```bash
# macOS
brew services start postgresql

# Linux
sudo systemctl start postgresql

# Windows
# Start PostgreSQL service from Services app
```

**Redis:**
```bash
# macOS
brew services start redis

# Linux
sudo systemctl start redis

# Windows
# Download and run Redis from https://redis.io/download
```

### 4. Create Database

```bash
createdb marketpulse
```

### 5. Run the API

```bash
uvicorn main:app --reload
```

API is now running at: **http://localhost:8000**

API Docs: **http://localhost:8000/api/docs**

## 🐳 Quick Start (Docker)

### 1. Build and Run

```bash
cd backend
docker build -t marketpulse-api .
docker run -p 8000:8000 marketpulse-api
```

### 2. With Docker Compose (Recommended)

Create `docker-compose.yml`:

```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/marketpulse
      - REDIS_URL=redis://redis:6379
    depends_on:
      - db
      - redis

  db:
    image: postgres:14
    environment:
      - POSTGRES_DB=marketpulse
      - POSTGRES_PASSWORD=password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine

volumes:
  postgres_data:
```

Run:
```bash
docker-compose up
```

## 🧪 Test the API

### Health Check
```bash
curl http://localhost:8000/health
```

### Get Market Metrics (requires auth)
```bash
curl -H "Authorization: Bearer YOUR_FIREBASE_TOKEN" \
     http://localhost:8000/api/v1/market/metrics
```

### View API Documentation
Open browser: http://localhost:8000/api/docs

## 📱 Connect Flutter App

In your Flutter app, set the API base URL:

```dart
const String API_BASE_URL = "http://localhost:8000";
// or for Android emulator:
const String API_BASE_URL = "http://10.0.2.2:8000";
```

## 🔑 Firebase Setup

1. Go to [Firebase Console](https://console.firebase.google.com)
2. Create/select your project
3. Go to Project Settings > Service Accounts
4. Generate new private key
5. Save as `firebase-credentials.json` in backend folder
6. Update `.env`:
   ```env
   FIREBASE_CREDENTIALS_PATH=./firebase-credentials.json
   ```

## 🎯 Next Steps

1. **Add Market Data API Keys** - Get free keys from:
   - [Alpha Vantage](https://www.alphavantage.co/support/#api-key)
   - [Yahoo Finance API](https://www.yahoofinanceapi.com/)

2. **Configure CORS** - Add your Flutter app URL to `.env`:
   ```env
   CORS_ORIGINS=["http://localhost:3000","http://10.0.2.2:8000"]
   ```

3. **Test Endpoints** - Use the interactive docs at `/api/docs`

4. **Deploy** - See [README.md](README.md) for deployment options

## 🐛 Common Issues

### Port 8000 already in use
```bash
# Find and kill process
lsof -ti:8000 | xargs kill -9

# Or use different port
uvicorn main:app --port 8001
```

### Database connection failed
```bash
# Check PostgreSQL is running
pg_isready

# Check connection string in .env
```

### Redis connection failed
```bash
# Check Redis is running
redis-cli ping
# Should return: PONG
```

### Import errors
```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## 📚 Resources

- [Full Documentation](README.md)
- [API Reference](http://localhost:8000/api/docs)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [SQLAlchemy Docs](https://docs.sqlalchemy.org/)

## 💡 Tips

- Use `--reload` flag during development for auto-restart
- Check logs for detailed error messages
- Use `/api/docs` for interactive API testing
- Enable DEBUG mode in `.env` for detailed logs

---

**Happy coding! 🚀**
