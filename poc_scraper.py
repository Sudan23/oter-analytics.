import requests
from bs4 import BeautifulSoup

BASE_URL = "https://voterlist.election.gov.np"
INDEX_PROCESS_URL = f"{BASE_URL}/index_process.php"
VIEW_WARD_URL = f"{BASE_URL}/view_ward.php"

headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.114 Safari/537.36",
    "Origin": BASE_URL,
    "Referer": f"{BASE_URL}/",
    "X-Requested-With": "XMLHttpRequest"
}

def get_options(payload):
    try:
        response = requests.post(INDEX_PROCESS_URL, data=payload, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        if data['status'] != '1':
            print(f"Error for payload {payload}: {data}")
            return []
        soup = BeautifulSoup(data['result'], 'html.parser')
        options = []
        for opt in soup.find_all('option'):
            val = opt.get('value')
            if val:
                options.append({'value': val, 'text': opt.text.strip()})
        return options
    except Exception as e:
        print(f"Request failed: {e}")
        return []

def main():
    print("Fetching Districts for State 1...")
    districts = get_options({'state': 1, 'list_type': 'district'})
    if not districts: 
        print("No districts found")
        return
    
    first_district = districts[0]
    print(f"Selected District: {first_district}")
    
    print("Fetching VDCs...")
    vdcs = get_options({'district': first_district['value'], 'list_type': 'vdc'})
    if not vdcs: 
        print("No VDCs found")
        return
    first_vdc = vdcs[0]
    print(f"Selected VDC: {first_vdc}")
    
    print("Fetching Wards...")
    wards = get_options({'vdc': first_vdc['value'], 'list_type': 'ward'})
    if not wards: 
        print("No wards found")
        return
    first_ward = wards[0]
    print(f"Selected Ward: {first_ward}")
    
    print("Fetching Polling Centers...")
    # NOTE: The JS uses 'list_type': 'reg_centre', and sends 'vdc' and 'ward'
    centers = get_options({'vdc': first_vdc['value'], 'ward': first_ward['value'], 'list_type': 'reg_centre'})
    if not centers: 
        print("No centers found")
        return
    first_center = centers[0]
    print(f"Selected Center: {first_center}")
    
    print("Fetching Voter List...")
    payload = {
        'state': 1,
        'district': first_district['value'],
        'vdc_mun': first_vdc['value'],
        'ward': first_ward['value'],
        'reg_centre': first_center['value']
    }
    # view_ward.php is a standard form POST, not AJAX
    submit_headers = headers.copy()
    del submit_headers['X-Requested-With']
    
    response = requests.post(VIEW_WARD_URL, data=payload, headers=submit_headers)
    print(f"Response Status: {response.status_code}")
    
    if response.status_code == 200:
        with open("voter_list_response.html", "w", encoding="utf-8") as f:
            f.write(response.text)
        print("Saved response to voter_list_response.html")
        # Check if table exists
        if "क.स." in response.text or "serial_no" in response.text:
             print("SUCCESS: Voter list table found in response.")
        else:
             print("WARNING: Voter list table NOT found.")

if __name__ == "__main__":
    main()
