# 🤖 Automation Hub API

> **Control Center complet pentru automatizarea testărilor Playwright, deployment-uri și monitorizare proiecte GitHub**

## 🎆 **Features**

### 🧪 **Testing Automation**
- **Rulare automată teste Playwright** pe orice repository GitHub
- **Suport multi-browser**: Chrome, Firefox, Safari
- **Teste paralele** și în background
- **Rapoarte detaliate** cu rezultate și capturi de ecran
- **Integrare cu ghidul Playwright** existent

### 📊 **Monitoring și Analytics**
- **Monitorizare site-uri live** cu verificare uptime
- **Metrici de performanță** (timp răspuns, disponibilitate)
- **Dashboard interactiv** cu statistici în timp real
- **Istoric complet** al turărilor de teste

### 🚀 **Deployment Automation**
- **Deploy automat** pe Vercel, Render, GitHub Pages
- **Build și deployment pipeline** configurat
- **Status tracking** pentru deployment-uri
- **Rollback capabilities**

### 🏠 **Ecosystem Integration**
- **Pre-configurat** cu toate repository-urile din GitHub Gzeu
- **API REST complet** documentat cu Swagger
- **Interfață web modernă** și responsivă
- **Containerizat** cu Docker pentru deployment ușor

## 🚀 **Quick Start**

### **Metoda 1: Docker (Recomandat)**

```bash
# Clonează repository-ul
git clone https://github.com/Gzeu/automation-hub-api
cd automation-hub-api

# Pornește cu docker-compose
docker-compose up -d

# Accesează interfața web
open http://localhost:8000
```

### **Metoda 2: Local Development**

```bash
# Clonează repository-ul
git clone https://github.com/Gzeu/automation-hub-api
cd automation-hub-api

# Instalează Python dependencies
pip install -r requirements.txt

# Instalează Playwright
playwright install

# Pornește serverul
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### **Metoda 3: Deploy pe Render (Production)**

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy)

## 💻 **Utilizare**

### **1. Interfața Web**

Accesează `http://localhost:8000` pentru dashboard-ul principal:

- **🧪 Testing Tab**: Rulează teste pe orice repository
- **📊 Monitoring Tab**: Monitorizează site-urile live
- **🚀 Deployment Tab**: Deploy proiecte pe platforme
- **📋 History Tab**: Vezi istoricul testelor

### **2. API Endpoints**

#### **Testing**
```bash
# Rulează teste
curl -X POST "http://localhost:8000/api/test/run" \
  -H "Content-Type: application/json" \
  -d '{
    "repository_url": "https://github.com/Gzeu/viralsafe-platform-free",
    "test_type": "playwright",
    "browser": "chromium",
    "headless": true
  }'

# Verifică status
curl "http://localhost:8000/api/test/status/{test_id}"

# Vezi istoric
curl "http://localhost:8000/api/test/history"
```

#### **Monitoring**
```bash
# Site-uri live
curl "http://localhost:8000/api/monitor/live-sites"

# Statistici
curl "http://localhost:8000/api/stats"
```

#### **Deployment**
```bash
# Deploy proiect
curl -X POST "http://localhost:8000/api/deploy" \
  -H "Content-Type: application/json" \
  -d '{
    "repository_url": "https://github.com/Gzeu/modern-retro-cyber",
    "platform": "vercel",
    "build_command": "npm run build"
  }'
```

### **3. Repository-uri Pre-configurate**

✅ **Live Applications (Prioritare)**
- [ViralSafe Platform](https://viralsafe-platform-free.vercel.app)
- [StardustEngine API](https://stardustengine-api.onrender.com)
- [Portfolio Personal](https://gzeu.github.io)

✅ **Development Projects**
- DevOps Audit Automation UI
- Modern Retro Cyber
- Blockchain Intelligence Suite
- MVX Portfolio Manager
- SmartFinance Android
- Crypto MCP Assistant

## 📊 **Architecture**

```
🤖 Automation Hub
├── 🏠 FastAPI Backend
│   ├── REST API Endpoints
│   ├── Background Task Processing
│   ├── SQLite Database
│   └── Playwright Integration
├── 🌈 Modern Web Interface
│   ├── Tailwind CSS Design
│   ├── Alpine.js Interactivity
│   └── Real-time Updates
├── 🐳 Docker Containerization
│   ├── Multi-stage Build
│   ├── Redis for Caching
│   └── Nginx Reverse Proxy
└── 📊 Monitoring Stack
    ├── Prometheus Metrics
    └── Grafana Dashboards
```

## 🔧 **API Documentation**

### **Endpoints Complete**

| Method | Endpoint | Descriere |
|--------|----------|----------|
| `GET` | `/` | Interfața web principală |
| `GET` | `/api/health` | Health check |
| `GET` | `/api/repositories` | Lista repository-urilor |
| `POST` | `/api/test/run` | Rulează teste |
| `GET` | `/api/test/status/{id}` | Status test |
| `GET` | `/api/test/history` | Istoric teste |
| `POST` | `/api/deploy` | Deploy proiect |
| `GET` | `/api/deploy/status/{id}` | Status deployment |
| `GET` | `/api/monitor/live-sites` | Monitorizează site-uri |
| `GET` | `/api/stats` | Statistici generale |
| `GET` | `/docs` | Swagger Documentation |
| `GET` | `/redoc` | ReDoc Documentation |

## 🚀 **Deployment Options**

### **1. Render (Recomandat pentru Production)**

```bash
# Deploy direct pe Render
# 1. Fork repository-ul
# 2. Conectează la Render
# 3. Deploy ca Web Service
# 4. Set build command: pip install -r requirements.txt && playwright install
# 5. Set start command: python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### **2. Local Docker**

```bash
# Build și run cu Docker
docker build -t automation-hub .
docker run -p 8000:8000 automation-hub
```

### **3. Docker Compose (Full Stack)**

```bash
# Stack complet cu Redis, Nginx, Monitoring
docker-compose up -d

# Acces la servicii:
# - App: http://localhost:8000
# - Prometheus: http://localhost:9090
# - Grafana: http://localhost:3000 (admin/admin123)
```

## 🔍 **Example Usage**

### **Rulare Test Complet**

```python
# Exemplu Python client
import requests
import time

# Start test
response = requests.post('http://localhost:8000/api/test/run', json={
    'repository_url': 'https://github.com/Gzeu/viralsafe-platform-free',
    'test_type': 'playwright',
    'browser': 'chromium',
    'headless': True
})

test_id = response.json()['test_id']
print(f"Test started: {test_id}")

# Poll for results
while True:
    status = requests.get(f'http://localhost:8000/api/test/status/{test_id}')
    result = status.json()
    
    print(f"Status: {result['status']}")
    
    if result['status'] in ['completed', 'failed']:
        print(f"Results: {result['passed']}/{result['total']} passed")
        break
    
    time.sleep(10)
```

### **Monitoring Batch**

```javascript
// JavaScript pentru monitoring continuu
const monitorSites = async () => {
    try {
        const response = await fetch('/api/monitor/live-sites');
        const data = await response.json();
        
        data.sites.forEach(site => {
            console.log(`${site.name}: ${site.status} (${site.response_time}ms)`);
        });
    } catch (error) {
        console.error('Monitoring error:', error);
    }
};

// Rulează la fiecare 30 secunde
setInterval(monitorSites, 30000);
```

## 🔒 **Configuration**

### **Environment Variables**

```env
# .env file
DATABASE_URL=sqlite:///./automation_hub.db
REDIS_URL=redis://localhost:6379
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=true
GITHUB_TOKEN=optional_github_token
VERCEL_TOKEN=optional_vercel_token
RENDER_API_KEY=optional_render_key
```

### **Custom Repository Configuration**

```python
# În app/main.py, adaugă repository-uri noi:
KNOWN_REPOSITORIES = {
    "your-new-repo": {
        "url": "https://github.com/Gzeu/your-new-repo",
        "framework": "react",  # react, python, html, etc.
        "port": 3000,
        "live_url": "https://your-app.vercel.app"  # optional
    }
}
```

## 🤝 **Contributing**

1. **Fork** repository-ul
2. **Creează** branch pentru feature: `git checkout -b feature/amazing-feature`
3. **Commit** schimbările: `git commit -m 'Add amazing feature'`
4. **Push** la branch: `git push origin feature/amazing-feature`
5. **Deschide** Pull Request

## 📞 **Support**

- **GitHub Issues**: Pentru bug reports și feature requests
- **Discussions**: Pentru întrebări și discuții
- **Email**: pricopgeorge@gmail.com

## 📄 **License**

**MIT License** - Vezi [LICENSE](LICENSE) pentru detalii complete.

---

**Creat cu ❤️ de George Pricop pentru ecosistemul GitHub Gzeu**

[![GitHub Stars](https://img.shields.io/github/stars/Gzeu/automation-hub-api?style=social)](https://github.com/Gzeu/automation-hub-api/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/Gzeu/automation-hub-api?style=social)](https://github.com/Gzeu/automation-hub-api/network/members)
[![GitHub Issues](https://img.shields.io/github/issues/Gzeu/automation-hub-api)](https://github.com/Gzeu/automation-hub-api/issues)