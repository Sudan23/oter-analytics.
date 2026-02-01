# MongoDB Setup Options

I'm having trouble starting MongoDB via Docker - the Docker commands are hanging.

## Options to Proceed:

### Option 1: MongoDB Atlas (Recommended - Easiest)
- Free cloud-hosted MongoDB
- No local installation needed
- Steps:
  1. Sign up at https://www.mongodb.com/atlas
  2. Create a free cluster
  3. Get connection string
  4. Run: `python scrape_rupandehi.py --mongodb-uri "your-connection-string"`

### Option 2: Local MongoDB Installation
```bash
brew install mongodb-community
brew services start mongodb-community
python scrape_rupandehi.py
```

### Option 3: Troubleshoot Docker
- Check if Docker Desktop is running
- Try: `docker ps` to verify Docker is responsive
- Restart Docker Desktop if needed

## Current Status
- Scraper code is ready: `scrape_rupandehi.py`
- Targets: लुम्बिनी प्रदेश > रूपन्देही
- Just need MongoDB running

Please let me know which option you'd like to use!
