
# ============================================================================
# 8. README.md
# ============================================================================
readme = """# IKTA Media Monitoring System

**Version:** 1.0.0  
**Organization:** Information Communication Technologies Agency (IKTA), Azerbaijan  
**Purpose:** Automated monitoring of Azerbaijani digital media for mentions of IKTA and regulated telecom entities

---

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Development Phases](#development-phases)
- [Module Reference](#module-reference)
- [Contributing](#contributing)

---

## 🎯 Overview

The IKTA Media Monitoring System is an automated Python application that:

1. **Scrapes** Azerbaijani-language content from news websites, LinkedIn, Facebook, Instagram, Telegram, and Twitter/X
2. **Filters** content for mentions of IKTA, telecom operators (Nar, Azercell, Bakcell), ISPs, and postal services
3. **Analyzes** sentiment using OpenAI API
4. **Stores** results in CSV format (scalable to SQLite)
5. **Visualizes** trends and distributions
6. **Emails** daily reports to IKTA management via Outlook

---

## ✨ Features

- **Multi-Platform Scraping**: News sites, LinkedIn, Facebook, Instagram, Telegram, Twitter/X
- **Azerbaijani Language Focus**: Targeted keyword detection in Azerbaijani
- **AI-Powered Sentiment Analysis**: OpenAI GPT-4o-mini classification
- **Daily Automation**: Scheduled execution on Windows VM via Task Scheduler
- **Email Reporting**: Automated HTML email reports with visualizations
- **Modular Architecture**: 16 independent modules following best practices
- **Comprehensive Logging**: Color-coded console output and rotating file logs
- **Error Handling**: Retry logic, graceful degradation, and email alerts

---

## 🏗️ Architecture

### Data Flow

```
[Scrapers] → [Keyword Filter] → [Sentiment Analysis] → [CSV Storage] → [Visualization] → [Email]
```

### Module Categories

| Code | Module | Purpose |
|------|--------|---------|
| **SC-\*** | Scrapers | Data collection from various platforms |
| **AN-\*** | Analyzers | Keyword matching and sentiment analysis |
| **ST-\*** | Storage | CSV handling and future SQLite migration |
| **VZ-\*** | Visualization | Chart and table generation |
| **NT-\*** | Notifications | Email reporting system |
| **UT-\*** | Utilities | Configuration, logging, scheduling |
| **MAIN** | Orchestrator | Coordinates all modules |

---

## 🚀 Installation

### Prerequisites

- **Python 3.9+** (recommended: Python 3.11)
- **Windows 10/11** or Windows Server (for production VM)
- **Git** (optional, for version control)

### Step 1: Create Project Structure

Run the batch script to create the folder structure:

```cmd
create_project_structure.bat
```

### Step 2: Create Virtual Environment

```cmd
cd ikta_media_monitor
python -m venv venv
venv\\Scripts\\activate
```

### Step 3: Install Dependencies

```cmd
pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Configure Environment

1. Copy `.env.template` to `.env`:
   ```cmd
   copy .env.template .env
   ```

2. Edit `.env` and fill in your credentials:
   - OpenAI API key
   - Email credentials (Outlook)
   - Social media API tokens
   - Configuration settings

---

## ⚙️ Configuration

### Environment Variables

Edit the `.env` file with your settings:

```env
# OpenAI Configuration
OPENAI_API_KEY=sk-your-key-here
OPENAI_MODEL=gpt-4o-mini

# Email Configuration
EMAIL_SENDER=your_email@ikta.gov.az
EMAIL_PASSWORD=your_app_password
EMAIL_RECIPIENTS=manager1@ikta.gov.az,manager2@ikta.gov.az

# Telegram Configuration
TELEGRAM_API_ID=your_api_id
TELEGRAM_API_HASH=your_api_hash

# See .env.template for complete list
```

### Monitored Entities

The system monitors mentions of:

- **IKTA** (İKTA, İnformasiya İKT Agentliyi)
- **Mobile Operators**: Nar, Azercell, Bakcell
- **ISPs**: Aztelekom, Delta Telecom, Ultel, AzerOnline
- **Postal**: Azerpocht

### Keywords (Azerbaijani)

- Quality: internet sürəti, keyfiyyət, siqnal
- Complaints: şikayət, problem, nasazlıq
- Pricing: tarif, qiymət, ödəniş
- Regulation: tənzimləmə, lisenziya
- Service: xidmət, dəstək, müştəri
- Coverage: əhatə, zona, şəbəkə

---

## 💻 Usage

### Running the System

Once all phases are implemented:

```cmd
# Activate virtual environment
venv\\Scripts\\activate

# Run main script
python main.py
```

### Testing Individual Modules

```python
# Test configuration
python -m src.utils.config

# Test logging
python -m src.utils.logger

# Test specific scraper
python -m src.scrapers.news_scraper
```

### Viewing Logs

Logs are stored in the `logs/` directory:

- `logs/scrapers/` - Individual scraper logs
- `logs/sentiment/` - Sentiment analysis logs
- `logs/errors/` - Consolidated error logs

---

## 📊 Development Phases

### PHASE-0: Foundation ✅
- [x] Project structure
- [x] Configuration management (UT-CONF)
- [x] Logging system (UT-LOG)
- [x] Environment setup

### PHASE-1: Data Collection (In Progress)
- [ ] SC-NEWS - News website scraper
- [ ] SC-TELE - Telegram scraper
- [ ] SC-FB - Facebook scraper
- [ ] SC-IG - Instagram scraper
- [ ] SC-LNKD - LinkedIn scraper
- [ ] SC-TWTR - Twitter/X scraper

### PHASE-2: Analysis Pipeline
- [ ] AN-KEYW - Keyword matcher
- [ ] AN-SENT - Sentiment analyzer

### PHASE-3: Storage Management
- [ ] ST-CSV - CSV handler

### PHASE-4: Reporting & Visualization
- [ ] VZ-CHART - Visualization engine

### PHASE-5: Notifications
- [ ] NT-EMAIL - Email notifier

### PHASE-6: Orchestration
- [ ] MAIN - Main orchestrator
- [ ] UT-SCHED - Windows Task Scheduler

### PHASE-7: Deployment
- [ ] VM deployment
- [ ] Documentation
- [ ] Maintenance procedures

---

## 📚 Module Reference

### UT-CONF (Configuration Manager)

```python
from src.utils.config import Config

config = Config()
api_key = config.openai_api_key
recipients = config.email_recipients
```

### UT-LOG (Logging System)

```python
from src.utils.logger import get_logger, LogContext

logger = get_logger(__name__)
logger.info("Starting operation")

with LogContext(logger, "Scraping news"):
    # Your code here
    pass
```

---

## 🤝 Contributing

This is an internal IKTA project. For questions or suggestions, contact:

- **IKTA Statistics Unit**
- **Email**: statistics@ikta.gov.az

---

## 📄 License

Internal use only - IKTA, Azerbaijan

---

## 🔗 Useful Links

- [Communication Protocol (LaTeX)](./IKTA_Communication_Protocol.tex)
- [Requirements](./requirements.txt)
- [Configuration Template](./.env.template)

---

**Last Updated:** October 2025  
**Status:** PHASE-0 Complete, PHASE-1 In Development
"""

with open('README.md', 'w', encoding='utf-8') as f:
    f.write(readme)
print("✓ README.md created")
