# Google Custom Search Engine Setup Guide

## Step 1: Create a Google Custom Search Engine

### 1.1 Go to Google Programmable Search
- Visit: https://programmablesearchengine.google.com/
- Sign in with your Google account

### 1.2 Create New Search Engine
Click "Add" or "Create a new search engine"

### 1.3 Configure Search Engine

**Option A: Search Specific Sites (Recommended for Start)**
```
Sites to search:
  trend.az
  apa.az
  report.az
  *.gov.az
  icta.az
  azercell.com
  nar.az
  bakcell.az
```

**Option B: Search Entire Web (Most Comprehensive)**
- Select "Search the entire web"
- Enable "Restrict pages using Schema.org Types" (optional)
- Language: Azerbaijani

### 1.4 Name Your Search Engine
```
Name: IKTA Telecom Monitor
Description: Monitors Azerbaijani web for telecom and IKTA-related content
```

### 1.5 Get Your Search Engine ID
After creation, you'll see a **Search engine ID** like:
```
0123456789abcdefg:hijklmnop 270340ac11b764e03
```
**Copy this!** You'll need it for the .env file.

## Step 2: Get Google API Key

### 2.1 Go to Google Cloud Console
- Visit: https://console.cloud.google.com/
- Sign in with your Google account

### 2.2 Create a New Project (if needed)
- Click "Select a project" → "New Project"
- Name: "IKTA Media Monitor"
- Click "Create"

### 2.3 Enable Custom Search API
- Go to: https://console.cloud.google.com/apis/library
- Search for "Custom Search API"
- Click on it
- Click "Enable"

### 2.4 Create API Key
- Go to: https://console.cloud.google.com/apis/credentials
- Click "Create Credentials" → "API Key"
- Your API key will be shown: `AIzaSyAaBbCcDdEeFf...`
- **Copy this!**

### 2.5 (Optional) Restrict API Key
For security, restrict the key:
- Click on the key name
- Under "API restrictions" → "Restrict key"
- Select "Custom Search API"
- Save

## Step 3: Configure Your Application

### 3.1 Add to .env File
Add these lines to your `.env` file:

```env
# Google Custom Search Configuration
GOOGLE_API_KEY=AIzaSyAaBbCcDdEeFfGgHhIiJjKkLlMmNnOoPp
GOOGLE_SEARCH_ENGINE_ID=0123456789abcdefg:hijklmnop
```

### 3.2 Update config.py
Ensure your `src/utils/config.py` includes:

```python
# Google Custom Search
self.google_api_key = os.getenv('GOOGLE_API_KEY')
self.google_search_engine_id = os.getenv('GOOGLE_SEARCH_ENGINE_ID')
```

## Step 4: API Quota and Pricing

### Free Tier
- **100 search queries per day** - FREE
- Perfect for testing and small-scale monitoring

### Paid Tier
- **$5 per 1,000 queries**
- Up to 10,000 queries per day
- For 20 queries/day: ~$3/month
- For 100 queries/day: ~$15/month

### Quota Management
To stay within free tier (100/day):
- Run once per day with 20 queries = 7 days per week
- Or run 5 times per day with 20 queries each = 100/day exactly

## Step 5: Test Your Setup

Run the test script:
```bash
python test_web_search.py
```

Expected output:
```
Found 47 results from 7 topics
✓ Saved to: data/raw/web_search_results_20251008_200500.csv
```

## Troubleshooting

### Error: "API key not valid"
- Check that you copied the entire API key
- Ensure Custom Search API is enabled in Google Cloud Console
- Wait 2-3 minutes after enabling the API

### Error: "Invalid search engine ID"
- Check the format: should be like `abc123:def456`
- Get it from https://programmablesearchengine.google.com/
- Click on your search engine → Setup → Basics

### Error: "Quota exceeded"
- You've used 100 searches today (free tier limit)
- Wait until tomorrow or upgrade to paid tier
- Check quota: https://console.cloud.google.com/apis/api/customsearch.googleapis.com/quotas

### No results found
- Check your search queries in the YAML file
- Try broader queries first
- Verify your search engine covers .az domains

## Advanced Configuration

### Search Only News Sites
In `web_search_queries.yaml`, set domains:
```yaml
domains:
  include:
    - "trend.az"
    - "apa.az"
    - "report.az"
```

### Search Entire Azerbaijani Web
Leave domains empty:
```yaml
domains:
  include: []
```

### Adjust Date Range
In `web_search_queries.yaml`:
```yaml
settings:
  date_restrict: "d7"  # Last 7 days
  # OR
  date_restrict: "m1"  # Last month
  # OR
  date_restrict: "y1"  # Last year
```

### Limit Queries Per Run
To manage API quota:
```yaml
api:
  queries_per_run: 20  # Execute only 20 queries per run
```

## Best Practices

1. **Start with free tier** - 100 queries/day is plenty for testing
2. **Run daily** - 20 queries/day = 140 results/day
3. **Monitor quota** - Check usage in Google Cloud Console
4. **Refine queries** - Better queries = better results
5. **Cache results** - Don't re-search the same content

## Cost Estimation for IKTA

### Conservative Approach (Free)
- 20 queries/day × 7 days = 140 queries/week = **FREE**
- ~200-300 results per week
- Cost: **$0/month**

### Moderate Approach
- 50 queries/day × 30 days = 1,500 queries/month
- After 100 free: 1,400 paid queries
- Cost: **$7/month**

### Comprehensive Approach
- 100 queries/day × 30 days = 3,000 queries/month
- After 100 free daily: 2,900 paid queries
- Cost: **$14.50/month**

**Recommendation**: Start with free tier (20 queries/day), evaluate results, then upgrade if needed.
