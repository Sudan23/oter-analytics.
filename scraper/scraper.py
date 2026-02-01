"""
Main scraper module for Nepal Election Commission voter list
"""
import requests
import time
import logging
from typing import Dict, List, Optional
from .parser import parse_options, parse_voter_table, extract_location_info
from .database import VoterDB

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class VoterScraper:
    BASE_URL = "https://voterlist.election.gov.np"
    INDEX_PROCESS_URL = f"{BASE_URL}/index_process.php"
    VIEW_WARD_URL = f"{BASE_URL}/view_ward.php"
    
    def __init__(self, db: VoterDB, delay: float = 0.5):
        """
        Initialize scraper
        
        Args:
            db: VoterDB instance
            delay: Delay between requests in seconds (default 0.5)
        """
        self.db = db
        self.delay = delay
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
            "Origin": self.BASE_URL,
            "Referer": f"{self.BASE_URL}/",
            "X-Requested-With": "XMLHttpRequest"
        })
    
    def _request_with_retry(self, method: str, url: str, **kwargs) -> Optional[requests.Response]:
        """Make request with retry logic"""
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = self.session.request(method, url, timeout=30, **kwargs)
                response.raise_for_status()
                time.sleep(self.delay)
                return response
            except Exception as e:
                logger.warning(f"Request failed (attempt {attempt + 1}/{max_retries}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    logger.error(f"Request failed after {max_retries} attempts")
                    return None
    
    def fetch_dropdown_options(self, payload: Dict) -> List[Dict[str, str]]:
        """Fetch dropdown options from index_process.php"""
        response = self._request_with_retry("POST", self.INDEX_PROCESS_URL, data=payload)
        if not response:
            return []
        
        try:
            data = response.json()
            if data.get('status') == '1':
                return parse_options(data['result'])
            else:
                logger.error(f"API returned error: {data}")
                return []
        except Exception as e:
            logger.error(f"Error parsing response: {e}")
            return []
    
    def fetch_voter_list(self, state_id: int, district_id: int, 
                        local_level_id: int, ward_no: int, 
                        polling_center_id: int) -> Optional[str]:
        """Fetch voter list HTML for a polling center"""
        payload = {
            'state': state_id,
            'district': district_id,
            'vdc_mun': local_level_id,
            'ward': ward_no,
            'reg_centre': polling_center_id
        }
        
        headers = self.session.headers.copy()
        headers.pop('X-Requested-With', None)  # Regular form POST
        
        response = self._request_with_retry("POST", self.VIEW_WARD_URL, 
                                           data=payload, headers=headers)
        return response.text if response else None
    
    def scrape_polling_center(self, state_id: int, state_name: str,
                             district_id: int, district_name: str,
                             local_level_id: int, local_level_name: str,
                             ward_no: int, polling_center_id: int,
                             polling_center_name: str) -> int:
        """
        Scrape voters from a single polling center
        Returns number of voters saved
        """
        # Check if already scraped
        # Note: location_exists now uses SQL query
        if self.db.location_exists(state_id, district_id, local_level_id, polling_center_id):
            logger.info(f"Skipping already scraped: {polling_center_name}")
            return 0
        
        logger.info(f"Scraping: {state_name} > {district_name} > {local_level_name} > Ward {ward_no} > {polling_center_name}")
        
        html = self.fetch_voter_list(state_id, district_id, local_level_id, 
                                     ward_no, polling_center_id)
        if not html:
            logger.error("Failed to fetch voter list")
            return 0
        
        voters_data = parse_voter_table(html)
        if not voters_data:
            logger.warning("No voters found in table")
            return 0
        
        # Save location
        location_doc = {
            "state_id": state_id,
            "state_name": state_name,
            "district_id": district_id,
            "district_name": district_name,
            "local_level_id": local_level_id,
            "local_level_name": local_level_name,
            "ward_no": ward_no,
            "polling_center_id": polling_center_id,
            "polling_center_name": polling_center_name
        }
        self.db.save_location(location_doc)
        
        # Prepare voter documents - flattened structure for Postgres
        voter_docs = []
        for voter in voters_data:
            try:
                # Map parser keys to database columns
                voter_doc = {
                    "id": voter['voter_id'], # Maps to 'id' column
                    "serial_no": int(voter['serial_no']) if voter['serial_no'].isdigit() else 0,
                    "name_np": voter['name'],
                    "age": int(voter['age']) if voter['age'].isdigit() else 0,
                    "gender": voter['gender'],
                    "spouse_name": voter['spouse_name'],
                    "parent_name": voter['parent_name'],
                    "polling_center_id": polling_center_id
                }
                voter_docs.append(voter_doc)
            except Exception as e:
                logger.error(f"Error preparing voter doc: {e}")
        
        # Save voters in batch
        saved = self.db.save_voters_batch(voter_docs)
        logger.info(f"Saved {saved} voters from {polling_center_name}")
        return saved
    
    def scrape_all(self):
        """Scrape all voter data"""
        logger.info("Starting full scrape...")
        
        # Fetch states
        states = self.fetch_dropdown_options({'list_type': 'state'})
        if not states:
            # States are hardcoded in the HTML, fetch them manually
            states = [
                {'value': '1', 'text': 'कोशी प्रदेश'},
                {'value': '2', 'text': 'मधेश प्रदेश'},
                {'value': '3', 'text': 'बागमती प्रदेश'},
                {'value': '4', 'text': 'गण्डकी प्रदेश'},
                {'value': '5', 'text': 'लुम्बिनी प्रदेश'},
                {'value': '6', 'text': 'कर्णाली प्रदेश'},
                {'value': '7', 'text': 'सुदूरपश्चिम प्रदेश'}
            ]
        
        total_voters = 0
        
        for state in states:
            state_id = int(state['value'])
            state_name = state['text']
            logger.info(f"Processing state: {state_name}")
            
            # Fetch districts
            districts = self.fetch_dropdown_options({
                'state': state_id,
                'list_type': 'district'
            })
            
            for district in districts:
                district_id = int(district['value'])
                district_name = district['text']
                logger.info(f"  Processing district: {district_name}")
                
                # Fetch local levels
                local_levels = self.fetch_dropdown_options({
                    'district': district_id,
                    'list_type': 'vdc'
                })
                
                for local_level in local_levels:
                    local_level_id = int(local_level['value'])
                    local_level_name = local_level['text']
                    logger.info(f"    Processing local level: {local_level_name}")
                    
                    # Fetch wards
                    wards = self.fetch_dropdown_options({
                        'vdc': local_level_id,
                        'list_type': 'ward'
                    })
                    
                    for ward in wards:
                        ward_no = int(ward['value'])
                        logger.info(f"      Processing ward: {ward_no}")
                        
                        # Fetch polling centers
                        polling_centers = self.fetch_dropdown_options({
                            'vdc': local_level_id,
                            'ward': ward_no,
                            'list_type': 'reg_centre'
                        })
                        
                        for center in polling_centers:
                            center_id = int(center['value'])
                            center_name = center['text']
                            
                            voters_saved = self.scrape_polling_center(
                                state_id, state_name,
                                district_id, district_name,
                                local_level_id, local_level_name,
                                ward_no, center_id, center_name
                            )
                            total_voters += voters_saved
        
        logger.info(f"Scraping complete! Total voters saved: {total_voters}")
        stats = self.db.get_stats()
        logger.info(f"Database stats: {stats}")
