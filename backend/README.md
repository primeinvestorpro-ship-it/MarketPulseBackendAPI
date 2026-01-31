# MarketPulse Backend API

FastAPI backend for the MarketPulse mobile trading application. Provides REST API services for market data, order block detection, paper trading, and alerts.

## 🚀 Features

- **Market Data**: Real-time stock quotes, historical data, and market metrics
- **Order Block Detection**: LuxAlgo-style order block detection with signal strength
- **Paper Trading**: Simulated trading with P&L tracking and portfolio management
- **Alerts**: Price and indicator alerts with push notifications
- **Market Scanner**: Top gainers, losers, and most active stocks
- **Authentication**: Firebase-based user authentication
- **Push Notifications**: FCM integration for mobile alerts

## 📋 Technology Stack

- **FastAPI**: Modern Python web framework
- **PostgreSQL**: Production database
- **Redis**: Caching layer
- **SQLAlchemy**: Database ORM
- **Firebase Admin**: Authentication and push notifications
- **NumPy/Pandas**: Data analysis for order blocks
- **HTTPX**: Async HTTP client for external APIs

## 🏗️ Project Structure

```
backend/
├── main.py                 # FastAPI application entry
├── config.py              # Configuration and settings
├── database.py            # Database connection
├── models.py              # SQLAlchemy models
├── requirements.txt       # Python dependencies
├── Dockerfile            # Container configuration
├── api/                  # API route handlers
│   ├── auth.py           # Authentication endpoints
│   ├── market_data.py    # Market data endpoints
│   ├── order_blocks.py   # Order block endpoints
│   ├── paper_trading.py  # Paper trading endpoints
│   ├── alerts.py         # Alert endpoints
│   └── scanner.py        # Market scanner endpoints
├── services/             # Business logic
│   ├── market_provider.py        # Market data provider
│   ├── order_block_detector.py   # Order block detection
│   ├── paper_trading_engine.py   # Trading engine
│   └── notification_service.py   # Push notifications
└── utils/                # Utility functions
    ├── constants.py      # Application constants
    ├── helpers.py        # Helper functions
    └── validators.py     # Data validation
```

## 🔧 Installation

### Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Redis 7+
- Firebase project with Admin SDK credentials

### Local Development

1. **Clone the repository**
```bash
git clone <repository-url>
cd backend
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. **Initialize database**
```bash
# Create PostgreSQL database
createdb marketpulse

# Run migrations
alembic upgrade head
```

6. **Start development server**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

API documentation: `http://localhost:8000/api/docs`

## 🐳 Docker Deployment

### Build and run with Docker

```bash
# Build image
docker build -t marketpulse-api .

# Run container
docker run -d \
  -p 8000:8000 \
  -e DATABASE_URL="postgresql://user:pass@host/db" \
  -e REDIS_URL="redis://host:6379" \
  -e FIREBASE_PROJECT_ID="your-project-id" \
  --name marketpulse-api \
  marketpulse-api
```

### Docker Compose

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
      - FIREBASE_PROJECT_ID=marketpulse-4b43d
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
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

## 🔌 API Endpoints

### Authentication
```
POST   /api/v1/auth/firebase/token    # Verify Firebase token
GET    /api/v1/auth/me                # Get current user
PUT    /api/v1/auth/fcm-token         # Update FCM token
```

### Market Data
```
GET    /api/v1/market/metrics         # Market metrics (VIX, PCR, A/D)
GET    /api/v1/market/indices         # Major indices
GET    /api/v1/market/stock/{symbol}  # Stock quote
GET    /api/v1/market/historical/{symbol}  # Historical data
GET    /api/v1/market/search          # Search stocks
```

### Order Blocks
```
GET    /api/v1/order-blocks/{symbol}  # Get order blocks
POST   /api/v1/order-blocks/analyze   # Analyze symbol
POST   /api/v1/order-blocks/scan      # Scan multiple symbols
GET    /api/v1/order-blocks/top-opportunities  # Top opportunities
```

### Paper Trading
```
GET    /api/v1/paper-trades           # Get trades
POST   /api/v1/paper-trades           # Create trade
POST   /api/v1/paper-trades/{id}/close  # Close trade
DELETE /api/v1/paper-trades/{id}      # Cancel trade
GET    /api/v1/paper-trades/portfolio/summary  # Portfolio summary
```

### Alerts
```
GET    /api/v1/alerts                 # Get alerts
POST   /api/v1/alerts                 # Create alert
PUT    /api/v1/alerts/{id}/toggle     # Toggle alert
DELETE /api/v1/alerts/{id}            # Delete alert
```

### Market Scanner
```
POST   /api/v1/scanner/scan           # Custom scan
GET    /api/v1/scanner/top-gainers    # Top gainers
GET    /api/v1/scanner/top-losers     # Top losers
GET    /api/v1/scanner/most-active    # Most active
GET    /api/v1/scanner/watchlist      # User watchlist
POST   /api/v1/scanner/watchlist      # Add to watchlist
DELETE /api/v1/scanner/watchlist/{id} # Remove from watchlist
```

## 🔐 Environment Variables

Create a `.env` file with the following variables:

```env
# Application
APP_NAME=MarketPulse API
DEBUG=False
ENVIRONMENT=production

# Database
DATABASE_URL=postgresql://user:password@localhost/marketpulse
DATABASE_POOL_SIZE=10
DATABASE_MAX_OVERFLOW=20

# Redis
REDIS_URL=redis://localhost:6379
CACHE_TTL=300

# Firebase
FIREBASE_PROJECT_ID=marketpulse-4b43d
FIREBASE_CREDENTIALS_PATH=/path/to/firebase-credentials.json

# Market Data APIs
ALPHA_VANTAGE_API_KEY=your_key_here
YAHOO_FINANCE_API_KEY=your_key_here
FINANCIAL_MODELING_API_KEY=your_key_here

# Security
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
CORS_ORIGINS=["http://localhost:3000","https://marketpulse.app"]

# Push Notifications
FCM_SERVER_KEY=your_fcm_server_key

# Trading
INITIAL_PAPER_BALANCE=100000.0
MAX_POSITION_SIZE=0.1
```

## 🧪 Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_api.py
```

## 📊 Order Block Detection Algorithm

The order block detector uses a multi-factor analysis:

1. **Volume Analysis**: Identifies abnormal volume spikes (95th percentile)
2. **Momentum Analysis**: RSI, moving averages, and trend direction
3. **Support/Resistance**: Dynamic level calculation
4. **Signal Strength**: Composite score (0.0 to 1.0) based on:
   - Volume strength (30%)
   - Momentum alignment (30%)
   - RSI confirmation (20%)
   - S/R proximity (20%)

## 🚀 Deployment

### Render.com

1. Create new Web Service
2. Connect your repository
3. Set build command: `pip install -r requirements.txt`
4. Set start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables
6. Deploy

### Heroku

```bash
# Login to Heroku
heroku login

# Create app
heroku create marketpulse-api

# Add PostgreSQL
heroku addons:create heroku-postgresql:hobby-dev

# Add Redis
heroku addons:create heroku-redis:hobby-dev

# Set environment variables
heroku config:set FIREBASE_PROJECT_ID=your-project-id

# Deploy
git push heroku main
```

### AWS EC2

1. Launch EC2 instance (Ubuntu 22.04)
2. Install Docker
3. Clone repository
4. Build and run with Docker
5. Configure security groups (port 8000)
6. Set up Nginx reverse proxy
7. Configure SSL with Let's Encrypt

## 📝 API Documentation

Interactive API documentation is available at:
- Swagger UI: `http://localhost:8000/api/docs`
- ReDoc: `http://localhost:8000/api/redoc`
- OpenAPI JSON: `http://localhost:8000/api/openapi.json`

## 🔒 Security

- Firebase authentication for all endpoints
- Rate limiting (60 requests/minute per user)
- Input validation with Pydantic
- SQL injection protection via SQLAlchemy ORM
- CORS configuration
- Environment-based secrets

## 📈 Performance

- Redis caching for market data
- Database connection pooling
- Async HTTP requests
- GZip compression for responses
- Efficient database queries with indexes

## 🐛 Troubleshooting

### Database connection errors
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Test connection
psql -U postgres -d marketpulse
```

### Redis connection errors
```bash
# Check Redis is running
redis-cli ping

# Should return: PONG
```

### Firebase authentication errors
- Verify Firebase credentials file path
- Check Firebase project ID
- Ensure Firebase Admin SDK is initialized

## 📄 License

MIT License - see LICENSE file for details

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📧 Support

For issues and questions:
- GitHub Issues: [repository-url]/issues
- Email: support@marketpulse.app

---

**Built with ❤️ for mobile traders**
