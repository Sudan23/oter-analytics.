#!/usr/bin/env python3
"""
Main entry point for the voter scraper (SQLite)
"""
import argparse
import logging
from scraper import VoterDB, VoterScraper

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description='Nepal Election Commission Voter List Scraper')
    parser.add_argument(
        '--db-path',
        default='data/voter_db.sqlite',
        help='Path to SQLite database file (default: data/voter_db.sqlite)'
    )
    parser.add_argument(
        '--delay',
        type=float,
        default=0.5,
        help='Delay between requests in seconds (default: 0.5)'
    )
    parser.add_argument(
        '--stats',
        action='store_true',
        help='Show database statistics and exit'
    )
    
    args = parser.parse_args()
    
    # Initialize database
    logger.info(f"Using SQLite database: {args.db_path}")
    try:
        db = VoterDB(args.db_path)
    except Exception as e:
        logger.error(f"Error opening database: {e}")
        return
    
    if args.stats:
        # Show stats and exit
        try:
            stats = db.get_stats()
            print("\n=== Database Statistics ===")
            print(f"Total Voters: {stats['total_voters']:,}")
            print(f"Total Locations: {stats['total_locations']:,}")
            print(f"States: {stats['states']}")
            print(f"Districts: {stats['districts']}")
            print(f"Local Levels: {stats['local_levels']}")
            print(f"Polling Centers: {stats['polling_centers']}")
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
        
        db.close()
        return
    
    # Start scraping
    logger.info("Initializing scraper...")
    scraper = VoterScraper(db, delay=args.delay)
    
    try:
        scraper.scrape_all()
    except KeyboardInterrupt:
        logger.info("\nScraping interrupted by user")
    except Exception as e:
        logger.error(f"Scraping failed: {e}", exc_info=True)
    finally:
        db.close()
        logger.info("Database connection closed")


if __name__ == '__main__':
    main()
