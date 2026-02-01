#!/usr/bin/env python3
"""
Targeted scraper for Lumbini Province, Rupandehi District (SQLite)
"""
import logging
from scraper import VoterDB, VoterScraper

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def scrape_rupandehi():
    """Scrape only Lumbini Province > Rupandehi District"""
    
    # Initialize database - SQLite File
    db_path = "data/rupandehi_voters.sqlite"
    logger.info(f"Using SQLite database: {db_path}")
    db = VoterDB(db_path)
    
    # Initialize scraper
    scraper = VoterScraper(db, delay=0.5)
    
    # Target: Lumbini Province (State ID: 5), Rupandehi District
    state_id = 5
    state_name = "लुम्बिनी प्रदेश"
    
    logger.info(f"Starting scrape for {state_name}")
    
    try:
        # Fetch districts for Lumbini Province
        districts = scraper.fetch_dropdown_options({
            'state': state_id,
            'list_type': 'district'
        })
        
        # Find Rupandehi district
        rupandehi = None
        for district in districts:
            if 'रूपन्देही' in district['text']:
                rupandehi = district
                break
        
        if not rupandehi:
            logger.error("Rupandehi district not found!")
            logger.info(f"Available districts: {[d['text'] for d in districts]}")
            return
        
        district_id = int(rupandehi['value'])
        district_name = rupandehi['text']
        logger.info(f"Found district: {district_name} (ID: {district_id})")
        
        total_voters = 0
        
        # Fetch local levels in Rupandehi
        local_levels = scraper.fetch_dropdown_options({
            'district': district_id,
            'list_type': 'vdc'
        })
        
        logger.info(f"Found {len(local_levels)} local levels in {district_name}")
        
        for local_level in local_levels:
            local_level_id = int(local_level['value'])
            local_level_name = local_level['text']
            logger.info(f"  Processing: {local_level_name}")
            
            # Fetch wards
            wards = scraper.fetch_dropdown_options({
                'vdc': local_level_id,
                'list_type': 'ward'
            })
            
            for ward in wards:
                ward_no = int(ward['value'])
                logger.info(f"    Ward {ward_no}")
                
                # Fetch polling centers
                polling_centers = scraper.fetch_dropdown_options({
                    'vdc': local_level_id,
                    'ward': ward_no,
                    'list_type': 'reg_centre'
                })
                
                logger.info(f"      Found {len(polling_centers)} polling centers")
                
                for center in polling_centers:
                    center_id = int(center['value'])
                    center_name = center['text']
                    
                    voters_saved = scraper.scrape_polling_center(
                        state_id, state_name,
                        district_id, district_name,
                        local_level_id, local_level_name,
                        ward_no, center_id, center_name
                    )
                    total_voters += voters_saved
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Scraping complete for {district_name}!")
        logger.info(f"Total voters saved: {total_voters:,}")
        logger.info(f"{'='*60}\n")
        
        # Show final stats
        stats = db.get_stats()
        logger.info("Database Statistics:")
        logger.info(f"  Total Voters: {stats['total_voters']:,}")
        logger.info(f"  Total Locations: {stats['total_locations']:,}")
        logger.info(f"  Polling Centers: {stats['polling_centers']}")
        
    except KeyboardInterrupt:
        logger.info("\nScraping interrupted by user")
    except Exception as e:
        logger.error(f"Scraping failed: {e}", exc_info=True)
    finally:
        db.close()
        logger.info("Database connection closed")


if __name__ == '__main__':
    scrape_rupandehi()
