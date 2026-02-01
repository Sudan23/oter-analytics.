"""
HTML Parser module for extracting voter data from HTML tables
"""
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


def parse_options(html: str) -> List[Dict[str, str]]:
    """
    Parse HTML select options
    Returns list of {value: str, text: str}
    """
    soup = BeautifulSoup(html, 'html.parser')
    options = []
    
    for opt in soup.find_all('option'):
        value = opt.get('value', '').strip()
        text = opt.get_text().strip()
        if value:  # Skip empty values
            options.append({'value': value, 'text': text})
    
    return options


def parse_voter_table(html: str) -> List[Dict[str, str]]:
    """
    Parse voter list HTML table
    Returns list of voter dictionaries
    """
    soup = BeautifulSoup(html, 'html.parser')
    voters = []
    
    # Find the main data table
    table = soup.find('table', {'id': 'tbl_data'})
    if not table:
        logger.warning("No table with id 'tbl_data' found")
        return voters
    
    tbody = table.find('tbody')
    if not tbody:
        logger.warning("No tbody found in table")
        return voters
    
    rows = tbody.find_all('tr')
    logger.info(f"Found {len(rows)} voter rows")
    
    for row in rows:
        cols = row.find_all('td')
        if len(cols) < 7:
            continue
        
        try:
            voter = {
                'serial_no': cols[0].get_text().strip(),
                'voter_id': cols[1].get_text().strip(),
                'name': cols[2].get_text().strip(),
                'age': cols[3].get_text().strip(),
                'gender': cols[4].get_text().strip(),
                'spouse_name': cols[5].get_text().strip(),
                'parent_name': cols[6].get_text().strip()
            }
            
            # Clean up dash placeholders
            if voter['spouse_name'] == '-':
                voter['spouse_name'] = ''
            
            voters.append(voter)
        except Exception as e:
            logger.error(f"Error parsing voter row: {e}")
            continue
    
    return voters


def extract_location_info(html: str) -> Optional[Dict[str, str]]:
    """
    Extract location information from the voter list page
    Returns dict with state, district, local_level, ward, polling_center
    """
    soup = BeautifulSoup(html, 'html.parser')
    location = {}
    
    try:
        # Find all cards with location info
        cards = soup.find_all('div', class_='card-body')
        
        for card in cards:
            text = card.get_text().strip()
            
            if 'प्रदेश' in text:
                # Extract state name
                span = card.find('span', class_='card-text')
                if span:
                    location['state'] = span.get_text().strip()
            
            elif 'जिल्ला' in text:
                span = card.find('span', class_='card-text')
                if span:
                    location['district'] = span.get_text().strip()
            
            elif 'गा.पा./न.पा.' in text or 'नगरपालिका' in text:
                span = card.find('span', class_='card-text')
                if span:
                    location['local_level'] = span.get_text().strip()
            
            elif 'वडा नं' in text:
                span = card.find('span', class_='card-text')
                if span:
                    location['ward_no'] = span.get_text().strip()
        
        # Extract polling center
        polling_card = soup.find('h5', string=lambda t: t and 'मतदान केन्द्र' in t)
        if polling_card:
            span = polling_card.find('span', class_='card-text')
            if span:
                location['polling_center'] = span.get_text().strip()
        
        return location if location else None
        
    except Exception as e:
        logger.error(f"Error extracting location info: {e}")
        return None
