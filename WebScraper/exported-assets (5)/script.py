
import os

# Create all PHASE-0 files
print("="*70)
print("PHASE-0: FOUNDATION - File Generation")
print("="*70)
print()

# ============================================================================
# 1. requirements.txt
# ============================================================================
requirements = """# ============================================
# IKTA Media Monitor - Dependencies
# PHASE-0 Foundation Setup
# ============================================

# Core Web Scraping
requests==2.31.0
beautifulsoup4==4.12.3
lxml==5.1.0
selenium==4.15.2
telethon==1.34.0

# Social Media Scraping
instaloader==4.10.3

# Data Processing
pandas==2.1.4
numpy==1.26.2

# AI/NLP Analysis
openai==1.6.1

# Configuration & Environment
python-dotenv==1.0.0
pyyaml==6.0.1

# Task Scheduling
schedule==1.2.1
APScheduler==3.10.4

# Visualization
matplotlib==3.8.2
seaborn==0.13.0
plotly==5.18.0

# Email
secure-smtplib==0.1.1

# Utilities
python-dateutil==2.8.2
pytz==2023.3.post1

# Testing
pytest==7.4.3
pytest-cov==4.1.0
pytest-mock==3.12.0

# Code Quality
black==23.12.1
flake8==6.1.0
mypy==1.7.1

# Logging
colorlog==6.8.0

# HTTP Client Enhancements
httpx==0.25.2
aiohttp==3.9.1

# Rate Limiting
ratelimit==2.2.1

# Data Validation
pydantic==2.5.3

# Browser Automation (for Selenium)
webdriver-manager==4.0.1
"""

with open('requirements.txt', 'w', encoding='utf-8') as f:
    f.write(requirements)
print("✓ requirements.txt created")

# ============================================================================
# 2. .env.template
# ============================================================================
env_template = """# ============================================
# IKTA Media Monitor - Environment Variables
# COPY THIS FILE TO .env AND FILL IN VALUES
# ============================================

# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-4o-mini
OPENAI_MAX_TOKENS=10
OPENAI_TEMPERATURE=0

# Email Configuration (Outlook/Office365)
EMAIL_SENDER=your_email@ikta.gov.az
EMAIL_PASSWORD=your_app_password_here
EMAIL_RECIPIENTS=recipient1@ikta.gov.az,recipient2@ikta.gov.az
EMAIL_SMTP_SERVER=smtp.office365.com
EMAIL_SMTP_PORT=587

# Telegram Configuration (for SC-TELE)
TELEGRAM_API_ID=your_api_id
TELEGRAM_API_HASH=your_api_hash
TELEGRAM_PHONE=+994xxxxxxxxx

# LinkedIn Configuration (if using API)
LINKEDIN_EMAIL=your_linkedin_email
LINKEDIN_PASSWORD=your_linkedin_password

# Twitter/X Configuration
TWITTER_BEARER_TOKEN=your_bearer_token_here
TWITTER_API_KEY=your_api_key
TWITTER_API_SECRET=your_api_secret

# Facebook Configuration
FACEBOOK_ACCESS_TOKEN=your_access_token_here

# Instagram Configuration
INSTAGRAM_USERNAME=your_username
INSTAGRAM_PASSWORD=your_password

# Database Configuration (Future)
DATABASE_PATH=data/processed/ikta_monitor.db

# Application Settings
APP_NAME=IKTA Media Monitor
APP_VERSION=1.0.0
ENVIRONMENT=development
DEBUG_MODE=True

# Logging Configuration
LOG_LEVEL=INFO
LOG_MAX_SIZE_MB=10
LOG_BACKUP_COUNT=5

# Scraping Configuration
SCRAPING_DELAY_SECONDS=2
MAX_RETRIES=3
REQUEST_TIMEOUT=30

# Data Storage
DATA_DIR=data
RAW_DATA_DIR=data/raw
PROCESSED_DATA_DIR=data/processed
ARCHIVE_DATA_DIR=data/archive
REPORTS_DIR=reports

# Scheduler Configuration
DAILY_RUN_TIME=08:00
TIMEZONE=Asia/Baku

# Rate Limiting
MAX_REQUESTS_PER_MINUTE=30
OPENAI_MAX_REQUESTS_PER_DAY=1000
"""

with open('.env.template', 'w', encoding='utf-8') as f:
    f.write(env_template)
print("✓ .env.template created")

# ============================================================================
# 3. .gitignore
# ============================================================================
gitignore = """# ============================================
# IKTA Media Monitor - Git Ignore
# ============================================

# Environment Variables (SENSITIVE)
.env
*.env
!.env.template

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
ENV/
env/

# IDEs
.vscode/
.idea/
*.swp
*.swo
*~

# Logs
logs/
*.log

# Data Files (may contain sensitive info)
data/raw/*
data/processed/*
data/archive/*
!data/raw/.gitkeep
!data/processed/.gitkeep
!data/archive/.gitkeep

# Reports
reports/daily/*
reports/visualizations/*
!reports/daily/.gitkeep
!reports/visualizations/.gitkeep

# Test Coverage
.coverage
htmlcov/
.pytest_cache/

# OS
.DS_Store
Thumbs.db
desktop.ini

# Temporary files
*.tmp
*.bak
*.cache

# Selenium
geckodriver.log
chromedriver.log

# Jupyter Notebooks (if used)
.ipynb_checkpoints/

# API Keys and Credentials
*_secrets.yaml
credentials.json
token.pickle

# SQLite databases (may contain data)
*.db
*.sqlite
*.sqlite3
"""

with open('.gitignore', 'w', encoding='utf-8') as f:
    f.write(gitignore)
print("✓ .gitignore created")

print("\nPHASE-0 files created successfully!")
print("Total files: 3")
