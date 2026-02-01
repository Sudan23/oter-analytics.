# Nepal Election Commission Voter List Scraper

A Python scraper to extract voter list data from the Nepal Election Commission website and store it in MongoDB.

## Features

- **Hierarchical scraping**: Traverses State → District → Local Level → Ward → Polling Center → Voters
- **MongoDB storage**: Stores data in a flexible document database
- **Resumability**: Skips already-scraped polling centers
- **Rate limiting**: Configurable delays between requests
- **Batch operations**: Efficient bulk inserts for voters
- **Error handling**: Retry logic with exponential backoff

## Prerequisites

1. **Python 3.7+**
2. **MongoDB**: Choose one option:
   - **Local MongoDB**: Install and run `mongod`
   - **Docker**: `docker run -d -p 27017:27017 --name mongodb mongo:latest`
   - **MongoDB Atlas**: Free cloud-hosted MongoDB

## Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

## Usage

### Start scraping

```bash
# Using local MongoDB (default)
python main.py

# Using custom MongoDB URI
python main.py --mongodb-uri "mongodb://localhost:27017/"

# Using MongoDB Atlas
python main.py --mongodb-uri "mongodb+srv://user:pass@cluster.mongodb.net/"

# Adjust delay between requests (default 0.5s)
python main.py --delay 1.0
```

### View statistics

```bash
python main.py --stats
```

## Database Schema

### Collections

**voters** - Main collection with voter details:
```json
{
  "_id": "08008177",
  "serial_no": 1,
  "name_np": "अगम सिंह लिम्बु",
  "age": 77,
  "gender": "पुरुष",
  "spouse_name": "टिका माया",
  "parent_name": "राज बहादुर/ धन माया",
  "location": {
    "state": "कोशी प्रदेश",
    "state_id": 1,
    "district": "इलाम",
    "district_id": 3,
    "local_level": "इलाम नगरपालिका",
    "local_level_id": 5018,
    "ward_no": 1,
    "polling_center": "जनता आ.वि. विद्यालय, साखेजुङ्ग",
    "polling_center_id": 1492
  }
}
```

**locations** - Reference data for locations:
```json
{
  "_id": ObjectId(),
  "state_id": 1,
  "state_name": "कोशी प्रदेश",
  "district_id": 3,
  "district_name": "इलाम",
  "local_level_id": 5018,
  "local_level_name": "इलाम नगरपालिका",
  "ward_no": 1,
  "polling_center_id": 1492,
  "polling_center_name": "जनता आ.वि. विद्यालय, साखेजुङ्ग"
}
```

## Project Structure

```
voter-db-scraper/
├── main.py                 # Entry point
├── requirements.txt        # Python dependencies
├── scraper/
│   ├── __init__.py
│   ├── database.py        # MongoDB operations
│   ├── parser.py          # HTML parsing
│   └── scraper.py         # Main scraper logic
└── README.md
```

## Notes

- The scraper is resumable - you can stop and restart it anytime
- Already-scraped polling centers will be skipped automatically
- Adjust `--delay` if you encounter rate limiting
- Use `Ctrl+C` to gracefully stop the scraper

## License

MIT
