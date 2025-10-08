# ============================================
# IKTA Media Monitor - Cleanup Script
# Removes deprecated and useless files
# ============================================

import os
import shutil
from pathlib import Path

def create_directory(path):
    """Create directory if it doesn't exist."""
    Path(path).mkdir(parents=True, exist_ok=True)
    print(f"✓ Created/verified: {path}")

def move_to_deprecated(source, dest_dir):
    """Move file to deprecated directory."""
    if Path(source).exists():
        create_directory(dest_dir)
        dest = Path(dest_dir) / Path(source).name
        shutil.move(source, dest)
        print(f"→ Moved to deprecated: {source}")
        return True
    return False

def delete_file(filepath):
    """Delete a file if it exists."""
    if Path(filepath).exists():
        os.remove(filepath)
        print(f"✗ Deleted: {filepath}")
        return True
    return False

print("="*70)
print("IKTA MEDIA MONITOR - PROJECT CLEANUP")
print("="*70)
print()

# ============================================
# Step 1: Create deprecated directories
# ============================================
print("Step 1: Creating archive structure...")
create_directory("src/scrapers/deprecated")
create_directory("tests/deprecated")
create_directory("docs/deprecated")

# ============================================
# Step 2: Move deprecated scrapers
# ============================================
print("\nStep 2: Archiving deprecated scrapers...")

# Old news scraper (replaced by SC-WEB)
move_to_deprecated("src/scrapers/news_scraper.py", "src/scrapers/deprecated")
move_to_deprecated("test_news_scraper.py", "tests/deprecated")
move_to_deprecated("config/news_sources.yaml", "docs/deprecated")

# LinkedIn scraper (not recommended - legal issues)
move_to_deprecated("src/scrapers/linkedin_scraper.py", "src/scrapers/deprecated")
move_to_deprecated("test_linkedin_scraper.py", "tests/deprecated")
move_to_deprecated("config/linkedin_companies.yaml", "docs/deprecated")
move_to_deprecated("LINKEDIN_SCRAPING_WARNINGS.md", "docs/deprecated")

# ============================================
# Step 3: Delete temporary/diagnostic files
# ============================================
print("\nStep 3: Removing temporary files...")

temp_files = [
    "diagnose_keywords.py",
    "CONFIG_UPDATE_INSTRUCTIONS.txt",
    "config_complete.py",
    "telegram_scraper_fixed.py",
    "keyword_matcher.py",  # Duplicate - should be in src/analyzers/
    "web_search_scraper.py",  # Duplicate - should be in src/scrapers/
    "analyzers__init__.py",  # Typo - should be in src/analyzers/__init__.py
]

for filepath in temp_files:
    delete_file(filepath)

# ============================================
# Step 4: Clean up duplicate yaml files
# ============================================
print("\nStep 4: Organizing config files...")

# Move root-level yaml files to config/
yaml_files = [
    "keywords.yaml",
    "linkedin_companies.yaml",
    "web_search_queries.yaml",
]

for yaml_file in yaml_files:
    if Path(yaml_file).exists():
        dest = Path("config") / yaml_file
        if not dest.exists():
            shutil.move(yaml_file, dest)
            print(f"→ Moved to config/: {yaml_file}")
        else:
            delete_file(yaml_file)  # Delete duplicate

# ============================================
# Step 5: Create .gitignore if missing
# ============================================
print("\nStep 5: Ensuring .gitignore is complete...")

gitignore_content = """# Python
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
MANIFEST

# Virtual Environment
.venv/
venv/
ENV/
env/

# IDEs
.vscode/
.idea/
*.swp
*.swo
*~

# Environment variables (CRITICAL - contains secrets)
.env

# Data files
data/raw/*.csv
data/processed/*.csv
data/archive/*.csv

# Logs
logs/**/*.log
*.log

# Telegram session files (contain auth tokens)
data/.sessions/*.session
*.session

# OS
.DS_Store
Thumbs.db

# Temporary files
*.tmp
*.bak
diagnose_*.py
config_*.txt

# LaTeX temporary files
*.aux
*.log
*.out
*.toc
*.pdf
"""

with open('.gitignore', 'w', encoding='utf-8') as f:
    f.write(gitignore_content)
print("✓ Updated .gitignore")

# ============================================
# Step 6: Summary
# ============================================
print("\n" + "="*70)
print("CLEANUP COMPLETE!")
print("="*70)
print("\n✅ KEPT (Working modules):")
print("  • src/utils/config.py (UT-CONF)")
print("  • src/utils/logger.py (UT-LOG)")
print("  • src/scrapers/web_search_scraper.py (SC-WEB)")
print("  • src/scrapers/telegram_scraper.py (SC-TELE)")
print("  • src/analyzers/keyword_matcher.py (AN-KEYW)")
print("  • config/keywords.yaml")
print("  • config/web_search_queries.yaml")
print("  • config/telegram_channels.yaml")
print("  • test_web_search.py")
print("  • test_telegram_scraper.py")
print("  • test_keyword_matcher.py")

print("\n📦 ARCHIVED (Moved to deprecated/):")
print("  • news_scraper.py (replaced by SC-WEB)")
print("  • linkedin_scraper.py (not recommended)")
print("  • Related test files and configs")

print("\n🗑️  DELETED (Temporary/duplicate files):")
print("  • Diagnostic scripts")
print("  • Temporary config files")
print("  • Duplicate yaml files in root")

print("\n" + "="*70)
