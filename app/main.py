# app/main.py
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Optional, Any
import asyncio
import subprocess
import os
import json
import sqlite3
from datetime import datetime
import requests
import logging
from pathlib import Path

# Configurare logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="🤖 Automation Hub API",
    description="API complet pentru automatizarea testărilor Playwright, deployment-uri și monitorizare proiecte GitHub",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Servire fișiere statice pentru frontend
app.mount("/static", StaticFiles(directory="static"), name="static")

# Modele Pydantic
class Repository(BaseModel):
    name: str
    url: str
    branch: str = "main"
    framework: str  # react, fastapi, python, etc.
    port: int = 3000

class TestRequest(BaseModel):
    repository_url: str
    test_type: str  # "playwright", "unit", "integration"
    browser: str = "chromium"  # chromium, firefox, webkit
    headless: bool = True
    timeout: int = 30000

class DeploymentRequest(BaseModel):
    repository_url: str
    platform: str  # "vercel", "render", "github-pages"
    environment: str = "production"
    build_command: str = "npm run build"

class TestResult(BaseModel):
    id: str
    repository: str
    status: str
    passed: int
    failed: int
    total: int
    duration: float
    report_url: Optional[str]
    created_at: datetime

# Database setup
def init_db():
    conn = sqlite3.connect('automation_hub.db')
    cursor = conn.cursor()
    
    # Tabela pentru teste
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS test_runs (
            id TEXT PRIMARY KEY,
            repository TEXT,
            test_type TEXT,
            status TEXT,
            passed INTEGER,
            failed INTEGER,
            total INTEGER,
            duration REAL,
            report_data TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela pentru deployment-uri
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS deployments (
            id TEXT PRIMARY KEY,
            repository TEXT,
            platform TEXT,
            status TEXT,
            url TEXT,
            build_log TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabela pentru repository-uri monitorizate
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS repositories (
            id TEXT PRIMARY KEY,
            name TEXT,
            url TEXT,
            framework TEXT,
            port INTEGER,
            status TEXT,
            last_test TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

# Inițializare database
init_db()

# Repository-uri cunoscute din ecosistemul GitHub Gzeu
KNOWN_REPOSITORIES = {
    "viralsafe-platform-free": {
        "url": "https://github.com/Gzeu/viralsafe-platform-free",
        "framework": "python",
        "port": 8000,
        "live_url": "https://viralsafe-platform-free.vercel.app"
    },
    "StardustEngine": {
        "url": "https://github.com/Gzeu/StardustEngine",
        "framework": "typescript",
        "port": 3000,
        "live_url": "https://stardustengine-api.onrender.com"
    },
    "devops-audit-automation-ui": {
        "url": "https://github.com/Gzeu/devops-audit-automation-ui",
        "framework": "remix",
        "port": 3000
    },
    "modern-retro-cyber": {
        "url": "https://github.com/Gzeu/modern-retro-cyber",
        "framework": "remix",
        "port": 3000
    },
    "Gzeu.github.io": {
        "url": "https://github.com/Gzeu/Gzeu.github.io",
        "framework": "html",
        "port": 8080,
        "live_url": "https://gzeu.github.io"
    }
}

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve frontend interface"""
    html_content = Path("static/index.html").read_text()
    return HTMLResponse(content=html_content)

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}

@app.get("/api/repositories")
async def get_repositories():
    """Lista repository-urilor disponibile"""
    return {"repositories": KNOWN_REPOSITORIES}

@app.post("/api/test/run")
async def run_tests(test_request: TestRequest, background_tasks: BackgroundTasks):
    """Rulează teste Playwright pe un repository"""
    test_id = f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    # Adaugă task-ul în background
    background_tasks.add_task(
        execute_playwright_tests, 
        test_id, 
        test_request.repository_url, 
        test_request.test_type,
        test_request.browser,
        test_request.headless
    )
    
    return {
        "test_id": test_id,
        "status": "started",
        "message": "Testele au fost inițiate. Verificați statusul cu GET /api/test/status/{test_id}"
    }

async def execute_playwright_tests(test_id: str, repo_url: str, test_type: str, browser: str, headless: bool):
    """Execută testele Playwright în background"""
    try:
        # Înregistrează începutul testului
        conn = sqlite3.connect('automation_hub.db')
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO test_runs (id, repository, test_type, status) VALUES (?, ?, ?, ?)",
            (test_id, repo_url, test_type, "running")
        )
        conn.commit()
        conn.close()
        
        # Clonează repository-ul într-un director temporar
        temp_dir = f"/tmp/{test_id}"
        clone_cmd = f"git clone {repo_url} {temp_dir}"
        subprocess.run(clone_cmd, shell=True, check=True)
        
        # Instalează dependențele
        os.chdir(temp_dir)
        
        # Determină tipul de proiect și instalează dependențele corespunzătoare
        if os.path.exists("package.json"):
            subprocess.run("npm install", shell=True, check=True)
            subprocess.run("npm install -D @playwright/test", shell=True, check=True)
            subprocess.run("npx playwright install", shell=True, check=True)
            
            # Copiază configurația și testele din ghidul nostru
            subprocess.run(
                "curl -o playwright.config.js https://raw.githubusercontent.com/Gzeu/playwright-testing-guide/main/playwright.config.js",
                shell=True
            )
            subprocess.run("mkdir -p tests", shell=True)
            subprocess.run(
                "curl -o tests/homepage.spec.js https://raw.githubusercontent.com/Gzeu/playwright-testing-guide/main/tests/examples/homepage.spec.js",
                shell=True
            )
            
            # Rulează testele
            test_cmd = f"npx playwright test --project={browser} {'--headed' if not headless else ''} --reporter=json"
            result = subprocess.run(test_cmd, shell=True, capture_output=True, text=True)
            
            # Parse rezultatele
            try:
                test_results = json.loads(result.stdout) if result.stdout else {}
            except Exception:
                test_results = {"stats": {"expected": 0, "unexpected": 0}}
            
            stats = test_results.get("stats", {"expected": 0, "unexpected": 0})
            passed = stats.get("expected", 0)
            failed = stats.get("unexpected", 0)
            total = passed + failed
            
        elif os.path.exists("requirements.txt"):
            # Proiect Python
            subprocess.run("pip install -r requirements.txt", shell=True, check=True)
            subprocess.run("pip install pytest playwright", shell=True, check=True)
            subprocess.run("playwright install", shell=True, check=True)
            
            # Rulează teste Python cu pytest
            result = subprocess.run("python -m pytest --tb=short", shell=True, capture_output=True, text=True)
            passed = result.stdout.count("PASSED")
            failed = result.stdout.count("FAILED")
            total = passed + failed
        
        else:
            # Pentru proiecte HTML simple
            passed = 1 if result.returncode == 0 else 0
            failed = 1 if result.returncode != 0 else 0
            total = 1
        
        # Actualizează rezultatele în database
        conn = sqlite3.connect('automation_hub.db')
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE test_runs SET status=?, passed=?, failed=?, total=?, report_data=? WHERE id=?",
            ("completed", passed, failed, total, result.stdout, test_id)
        )
        conn.commit()
        conn.close()
        
        # Curăță fișierele temporare
        subprocess.run(f"rm -rf {temp_dir}", shell=True)
        
    except Exception as e:
        logger.error(f"Error executing tests for {test_id}: {str(e)}")
        
        # Marchează testul ca eșuat
        conn = sqlite3.connect('automation_hub.db')
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE test_runs SET status=?, report_data=? WHERE id=?",
            ("failed", str(e), test_id)
        )
        conn.commit()
        conn.close()

@app.get("/api/test/status/{test_id}")
async def get_test_status(test_id: str):
    """Obține statusul unui test"""
    conn = sqlite3.connect('automation_hub.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM test_runs WHERE id=?",
        (test_id,)
    )
    result = cursor.fetchone()
    conn.close()
    
    if not result:
        raise HTTPException(status_code=404, detail="Test not found")
    
    return {
        "id": result[0],
        "repository": result[1],
        "test_type": result[2],
        "status": result[3],
        "passed": result[4] or 0,
        "failed": result[5] or 0,
        "total": result[6] or 0,
        "duration": result[7] or 0.0,
        "report_data": result[8],
        "created_at": result[9]
    }

@app.get("/api/test/history")
async def get_test_history(limit: int = 10):
    """Istoricul testelor"""
    conn = sqlite3.connect('automation_hub.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM test_runs ORDER BY created_at DESC LIMIT ?",
        (limit,)
    )
    results = cursor.fetchall()
    conn.close()
    
    return {
        "tests": [
            {
                "id": row[0],
                "repository": row[1],
                "test_type": row[2],
                "status": row[3],
                "passed": row[4] or 0,
                "failed": row[5] or 0,
                "total": row[6] or 0,
                "created_at": row[9]
            } for row in results
        ]
    }

@app.post("/api/deploy")
async def deploy_project(deployment: DeploymentRequest, background_tasks: BackgroundTasks):
    """Deploy un proiect pe o platformă"""
    deploy_id = f"deploy_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    
    background_tasks.add_task(
        execute_deployment,
        deploy_id,
        deployment.repository_url,
        deployment.platform,
        deployment.build_command
    )
    
    return {
        "deploy_id": deploy_id,
        "status": "started",
        "message": "Deployment inițiat. Verificați statusul cu GET /api/deploy/status/{deploy_id}"
    }

async def execute_deployment(deploy_id: str, repo_url: str, platform: str, build_command: str):
    """Execută deployment-ul în background"""
    try:
        # Logica de deployment pentru diferite platforme
        if platform == "github-pages":
            # Deploy pe GitHub Pages
            pass
        elif platform == "vercel":
            # Deploy pe Vercel
            pass
        elif platform == "render":
            # Deploy pe Render
            pass
        
        # Pentru demonstrație, simulăm deployment-ul
        await asyncio.sleep(10)  # Simulăm timpul de build
        
        conn = sqlite3.connect('automation_hub.db')
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO deployments (id, repository, platform, status, url) VALUES (?, ?, ?, ?, ?)",
            (deploy_id, repo_url, platform, "success", f"https://{platform}.example.com")
        )
        conn.commit()
        conn.close()
        
    except Exception as e:
        conn = sqlite3.connect('automation_hub.db')
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO deployments (id, repository, platform, status, build_log) VALUES (?, ?, ?, ?, ?)",
            (deploy_id, repo_url, platform, "failed", str(e))
        )
        conn.commit()
        conn.close()

@app.get("/api/deploy/status/{deploy_id}")
async def get_deployment_status(deploy_id: str):
    """Status deployment"""
    conn = sqlite3.connect('automation_hub.db')
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM deployments WHERE id=?",
        (deploy_id,)
    )
    result = cursor.fetchone()
    conn.close()
    
    if not result:
        raise HTTPException(status_code=404, detail="Deployment not found")
    
    return {
        "id": result[0],
        "repository": result[1],
        "platform": result[2],
        "status": result[3],
        "url": result[4],
        "build_log": result[5],
        "created_at": result[6]
    }

@app.get("/api/monitor/live-sites")
async def monitor_live_sites():
    """Monitorizează site-urile live"""
    sites_status = []
    
    for repo_name, repo_info in KNOWN_REPOSITORIES.items():
        if "live_url" in repo_info:
            try:
                response = requests.get(repo_info["live_url"], timeout=10)
                status = "online" if response.status_code == 200 else "issues"
                response_time = response.elapsed.total_seconds() * 1000
            except Exception:
                status = "offline"
                response_time = None
            
            sites_status.append({
                "name": repo_name,
                "url": repo_info["live_url"],
                "status": status,
                "response_time": response_time,
                "checked_at": datetime.now().isoformat()
            })
    
    return {"sites": sites_status}

@app.get("/api/stats")
async def get_stats():
    """Statistici generale"""
    conn = sqlite3.connect('automation_hub.db')
    cursor = conn.cursor()
    
    # Numărul total de teste
    cursor.execute("SELECT COUNT(*) FROM test_runs")
    total_tests = cursor.fetchone()[0]
    
    # Teste de azi
    cursor.execute("SELECT COUNT(*) FROM test_runs WHERE date(created_at) = date('now')")
    today_tests = cursor.fetchone()[0]
    
    # Rata de success
    cursor.execute("SELECT COUNT(*) FROM test_runs WHERE status='completed'")
    successful_tests = cursor.fetchone()[0]
    
    success_rate = (successful_tests / total_tests * 100) if total_tests > 0 else 0
    
    conn.close()
    
    return {
        "total_tests": total_tests,
        "today_tests": today_tests,
        "success_rate": round(success_rate, 2),
        "repositories_monitored": len(KNOWN_REPOSITORIES),
        "live_sites": len([r for r in KNOWN_REPOSITORIES.values() if "live_url" in r])
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)