from flask import Flask, render_template, request, jsonify
import sqlite3
import math
from utils.ethnicity import get_ethnicity

app = Flask(__name__)
DB_PATH = 'data/rupandehi_voters.sqlite'

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    conn = get_db_connection()
    # Get filters
    local_levels = conn.execute('SELECT DISTINCT local_level_name FROM locations ORDER BY local_level_name').fetchall()
    conn.close()
    return render_template('index.html', local_levels=local_levels)

@app.route('/api/voters')
def get_voters():
    page = int(request.args.get('page', 1))
    per_page = 20
    offset = (page - 1) * per_page
    
    # Filters
    name = request.args.get('name', '')
    local_level = request.args.get('local_level', '')
    ward = request.args.get('ward', '')
    
    conn = get_db_connection()
    
    # Build query
    query = """
        SELECT v.*, l.local_level_name, l.ward_no, l.polling_center_name 
        FROM voters v
        JOIN locations l ON v.polling_center_id = l.polling_center_id
        WHERE 1=1
    """
    params = []
    
    if name:
        query += " AND v.name_np LIKE ?"
        params.append(f'%{name}%')
    
    if local_level:
        query += " AND l.local_level_name = ?"
        params.append(local_level)
        
    if ward:
        query += " AND l.ward_no = ?"
        params.append(ward)
        
    # Count total
    count_query = f"SELECT COUNT(*) FROM ({query})"
    total = conn.execute(count_query, params).fetchone()[0]
    total_pages = math.ceil(total / per_page)
    
    # Get data
    query += " LIMIT ? OFFSET ?"
    params.extend([per_page, offset])
    
    voters = conn.execute(query, params).fetchall()
    conn.close()
    
    return jsonify({
        'voters': [dict(v) for v in voters],
        'total': total,
        'pages': total_pages,
        'current_page': page
    })

@app.route('/api/wards')
def get_wards():
    local_level = request.args.get('local_level')
    if not local_level:
        return jsonify([])
        
    conn = get_db_connection()
    wards = conn.execute(
        'SELECT DISTINCT ward_no FROM locations WHERE local_level_name = ? ORDER BY ward_no',
        (local_level,)
    ).fetchall()
    conn.close()
    
    return jsonify([w['ward_no'] for w in wards])

@app.route('/analytics/rupandehi-2')
def analytics_rup2():
    conn = get_db_connection()
    
    # Define the region criteria
    # Butwal: 1-13, Tilottama: 1-6, Sainamaina: 1-4
    
    # helper for the query
    # IMPORTANT: Wrapped in parens to ensure precedence when ANDing with other conditions
    where_clause = """
        (
            (local_level_name = 'बुटवल उपमहानगरपालिका' AND ward_no BETWEEN 1 AND 13) OR
            (local_level_name = 'तिलोत्तमा नगरपालिका' AND ward_no BETWEEN 1 AND 6) OR
            (local_level_name = 'सैनामैना नगरपालिका' AND ward_no BETWEEN 1 AND 4)
        )
    """
    
    # 1. Total Voters in Region
    total_query = f"""
        SELECT COUNT(*) as count 
        FROM voters v
        JOIN locations l ON v.polling_center_id = l.polling_center_id
        WHERE {where_clause}
    """
    total = conn.execute(total_query).fetchone()['count']
    
    # 2. Breakdown by Local Level
    breakdown_query = f"""
        SELECT local_level_name, COUNT(*) as count
        FROM voters v
        JOIN locations l ON v.polling_center_id = l.polling_center_id
        WHERE {where_clause}
        GROUP BY local_level_name
    """
    breakdown = conn.execute(breakdown_query).fetchall()
    
    # 3. Detailed Ward Breakdown
    ward_query = f"""
        SELECT local_level_name, ward_no, COUNT(*) as count
        FROM voters v
        JOIN locations l ON v.polling_center_id = l.polling_center_id
        WHERE {where_clause}
        GROUP BY local_level_name, ward_no
        ORDER BY local_level_name, ward_no
    """
    ward_stats = conn.execute(ward_query).fetchall()

    # 4. Gender Breakdown
    gender_query = f"""
        SELECT gender, COUNT(*) as count
        FROM voters v
        JOIN locations l ON v.polling_center_id = l.polling_center_id
        WHERE {where_clause}
        GROUP BY gender
    """
    gender_stats = conn.execute(gender_query).fetchall()

    # 5. Age Distribution (for Histogram)
    # We'll fetch ages and bin them in Python or JS, but for 130k rows, 
    # fetching raw ages is fine, or we can use SQL case.
    # Let's use SQL CASE for efficiency
    age_query = f"""
        SELECT 
            CASE 
                WHEN age BETWEEN 18 AND 22 THEN '18-22'
                WHEN age BETWEEN 23 AND 30 THEN '23-30'
                WHEN age BETWEEN 31 AND 40 THEN '31-40'
                WHEN age BETWEEN 41 AND 50 THEN '41-50'
                WHEN age BETWEEN 51 AND 60 THEN '51-60'
                WHEN age BETWEEN 61 AND 70 THEN '61-70'
                WHEN age > 70 THEN '70+'
                ELSE 'Unknown'
            END as age_group,
            COUNT(*) as count
        FROM voters v
        JOIN locations l ON v.polling_center_id = l.polling_center_id
        WHERE {where_clause}
        GROUP BY age_group
        ORDER BY min(age)
    """
    age_stats = conn.execute(age_query).fetchall()

    # 6. First Time/Young Voters (18-19)
    young_query = f"""
        SELECT COUNT(*) as count
        FROM voters v
        JOIN locations l ON v.polling_center_id = l.polling_center_id
        WHERE {where_clause} AND age <= 19
    """
    young_voters = conn.execute(young_query).fetchone()['count']
    
    conn.close()
    
    return render_template(
        'analytics_rup2.html', 
        total=total, 
        breakdown=breakdown,
        ward_stats=ward_stats,
        gender_stats=[dict(row) for row in gender_stats],
        age_stats=[dict(row) for row in age_stats],
        young_voters=young_voters
    )

@app.route('/analytics/advanced')
def analytics_advanced():
    conn = get_db_connection()
    
    # Target Region: Rupandehi 2
    # IMPORTANT: Wrapped in parens to ensure precedence
    where_clause = """
        (
            (local_level_name = 'बुटवल उपमहानगरपालिका' AND ward_no BETWEEN 1 AND 13) OR
            (local_level_name = 'तिलोत्तमा नगरपालिका' AND ward_no BETWEEN 1 AND 6) OR
            (local_level_name = 'सैनामैना नगरपालिका' AND ward_no BETWEEN 1 AND 4)
        )
    """
    
    # 1. Fetch all voters name & address for processing
    # Optimized: Only fetching necessary columns
    query = f"""
        SELECT name_np, local_level_name, ward_no, polling_center_name 
        FROM voters v
        JOIN locations l ON v.polling_center_id = l.polling_center_id
        WHERE {where_clause}
    """
    voters = conn.execute(query).fetchall()
    conn.close()
    
    # --- Processing Logic ---
    ethnicity_counts = {}
    household_map = {}
    
    for row in voters:
        name = row['name_np']
        ward = row['ward_no']
        poll = row['polling_center_name']
        
        # Ethnicity Inference
        eth = get_ethnicity(name)
        ethnicity_counts[eth] = ethnicity_counts.get(eth, 0) + 1
        
        # Household/Clout Clustering
        parts = name.strip().split()
        if parts:
            surname = parts[-1]
            # Key: Ward + Polling Center + Surname
            # We use a tuple for the key now to preserve raw data easily
            # Key: (Local Level, Ward, Polling Center, Surname)
            key = (row['local_level_name'], ward, row['polling_center_name'], surname)
            household_map[key] = household_map.get(key, 0) + 1

    # Sort Ethnicities
    sorted_eth = sorted(ethnicity_counts.items(), key=lambda x: x[1], reverse=True)
    
    # Top Influential Households (Largest blocks)
    sorted_households = sorted(household_map.items(), key=lambda x: x[1], reverse=True)[:50]
    
    influential_families = []
    for key, count in sorted_households:
        loc_name, ward, poll, surname = key
        influential_families.append({
            'local_level': loc_name,
            'ward': ward,
            'location_display': f"{loc_name} - Ward {ward}",
            'polling_center': poll,
            'surname': surname,
            'count': count
        })

    return render_template(
        'analytics_advanced.html',
        ethnicity_stats=sorted_eth,
        influential_families=influential_families
    )

if __name__ == '__main__':
    app.run(debug=True, port=5001)
