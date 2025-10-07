
# ============================================================================
# 9. PHASE-0 Setup Guide
# ============================================================================
setup_guide = """# PHASE-0 Setup Guide

## Objective
Establish the foundation for IKTA Media Monitor with configuration management, logging system, and project structure.

---

## Step-by-Step Instructions

### 1. Create Project Structure

Navigate to your desired location and run:

```cmd
create_project_structure.bat
```

This creates the `ikta_media_monitor/` folder with all subdirectories.

---

### 2. Copy PHASE-0 Files

Copy the following files to your project directory:

**Root Directory:**
- `requirements.txt`
- `.env.template`
- `.gitignore`
- `README.md`

**Source Files:**
- Create `src/` folder
- Create `src/__init__.py` (copy from `src__init__.py`)
- Create `src/utils/` folder
- Create `src/utils/__init__.py` (copy from `src_utils__init__.py`)
- Create `src/utils/config.py` (copy from `config.py`)
- Create `src/utils/logger.py` (copy from `logger.py`)

---

### 3. Create Virtual Environment

```cmd
cd ikta_media_monitor
python -m venv venv
```

Activate the virtual environment:

```cmd
venv\\Scripts\\activate
```

You should see `(venv)` in your command prompt.

---

### 4. Install Dependencies

```cmd
pip install --upgrade pip
pip install -r requirements.txt
```

This will install approximately 30 packages. It may take a few minutes.

---

### 5. Configure Environment Variables

1. Create your `.env` file:
   ```cmd
   copy .env.template .env
   ```

2. Edit `.env` with a text editor and fill in at minimum:
   - `OPENAI_API_KEY` - Get from https://platform.openai.com/api-keys
   - `EMAIL_SENDER` - Your IKTA email address
   - `EMAIL_PASSWORD` - Your Outlook app password
   - `EMAIL_RECIPIENTS` - Comma-separated list of recipient emails

**Note:** For testing, you can set `DEBUG_MODE=True` to skip validation of some credentials.

---

### 6. Test Configuration Module (UT-CONF)

Create a test file `test_config.py` in the root directory:

```python
from src.utils.config import Config

# Load configuration
config = Config()

# Create required directories
config.ensure_directories()

# Print configuration summary
print("Configuration loaded successfully!")
print("\\nConfiguration Summary:")
for key, value in config.get_config_summary().items():
    print(f"  {key}: {value}")

print(f"\\nOpenAI Model: {config.openai_model}")
print(f"Email Sender: {config.email_sender}")
print(f"Log Level: {config.log_level}")
print(f"Timezone: {config.timezone}")
```

Run the test:

```cmd
python test_config.py
```

**Expected Output:**
```
Configuration loaded successfully!

Configuration Summary:
  app_name: IKTA Media Monitor
  app_version: 1.0.0
  environment: development
  ...
```

---

### 7. Test Logging Module (UT-LOG)

Create a test file `test_logger.py`:

```python
from src.utils.logger import setup_logger, get_logger, LogContext

# Setup logging
setup_logger(log_level="DEBUG", log_dir="logs")

# Get logger
logger = get_logger(__name__)

# Test different log levels
logger.debug("This is a DEBUG message")
logger.info("This is an INFO message")
logger.warning("This is a WARNING message")
logger.error("This is an ERROR message")

# Test context manager
with LogContext(logger, "Testing PHASE-0 modules"):
    logger.info("Inside context manager - all systems operational")

print("\\nLogging test completed!")
print("Check logs/ directory for output files.")
```

Run the test:

```cmd
python test_logger.py
```

**Expected Output:**
- Color-coded messages in console
- Log files created in `logs/` directory
- Error log created in `logs/errors/`

---

### 8. Verify Directory Structure

Your project should now look like:

```
ikta_media_monitor/
├── venv/                        # Virtual environment
├── src/
│   ├── __init__.py
│   └── utils/
│       ├── __init__.py
│       ├── config.py            # UT-CONF
│       └── logger.py            # UT-LOG
├── logs/                        # Created by logger
│   ├── scrapers/
│   ├── errors/
│   └── sentiment/
├── data/                        # Created by config
│   ├── raw/
│   ├── processed/
│   └── archive/
├── reports/                     # Created by config
│   ├── daily/
│   └── visualizations/
├── requirements.txt
├── .env
├── .env.template
├── .gitignore
├── README.md
├── test_config.py
└── test_logger.py
```

---

## Troubleshooting

### Issue: "Module not found" error

**Solution:** Make sure you're in the correct directory and virtual environment is activated:
```cmd
cd ikta_media_monitor
venv\\Scripts\\activate
```

### Issue: "Missing required configuration" error

**Solution:** Make sure you've copied `.env.template` to `.env` and filled in required values. Or set `DEBUG_MODE=True` for testing.

### Issue: colorlog not working

**Solution:** Reinstall colorlog:
```cmd
pip install --upgrade colorlog
```

### Issue: Permission denied for creating directories

**Solution:** Run command prompt as Administrator or change the output directories in `.env`.

---

## PHASE-0 Completion Checklist

- [ ] Project structure created
- [ ] Virtual environment created and activated
- [ ] All dependencies installed
- [ ] `.env` file configured
- [ ] UT-CONF tested successfully
- [ ] UT-LOG tested successfully
- [ ] Log files generated
- [ ] Data directories created

---

## Next Steps

Once PHASE-0 is complete, communicate:

**"PHASE-0 complete. Ready to start PHASE-1.1 (SC-NEWS)"**

You'll then receive:
- News scraper module implementation
- Configuration for target news websites
- Testing procedures for SC-NEWS

---

**PHASE-0 Status:** ✅ COMPLETE  
**Next Phase:** PHASE-1.1 (News Scraper)
"""

with open('PHASE-0_SETUP_GUIDE.md', 'w', encoding='utf-8') as f:
    f.write(setup_guide)
print("✓ PHASE-0_SETUP_GUIDE.md created")
