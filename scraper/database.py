"""
Database module for SQLite operations
"""
import sqlite3
import logging
import os
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


class VoterDB:
    def __init__(self, db_path: str = "data/voter_db.sqlite"):
        """Initialize SQLite connection"""
        self.db_path = db_path
        
        # Ensure data directory exists
        os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
        
        try:
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            self.conn.row_factory = sqlite3.Row  # Allow accessing columns by name
            self._create_tables()
            logger.info(f"Connected to SQLite: {db_path}")
        except Exception as e:
            logger.error(f"Failed to connect to SQLite: {e}")
            raise

    def _create_tables(self):
        """Create tables if they don't exist"""
        queries = [
            """
            CREATE TABLE IF NOT EXISTS locations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                state_id INTEGER,
                state_name TEXT,
                district_id INTEGER,
                district_name TEXT,
                local_level_id INTEGER,
                local_level_name TEXT,
                ward_no INTEGER,
                polling_center_id INTEGER UNIQUE,
                polling_center_name TEXT,
                UNIQUE(state_id, district_id, local_level_id, ward_no, polling_center_id)
            );
            """,
            """
            CREATE TABLE IF NOT EXISTS voters (
                id TEXT PRIMARY KEY,
                serial_no INTEGER,
                name_np TEXT,
                age INTEGER,
                gender TEXT,
                spouse_name TEXT,
                parent_name TEXT,
                polling_center_id INTEGER REFERENCES locations(polling_center_id),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_voters_polling_center ON voters(polling_center_id);
            """
        ]
        
        with self.conn:
            for query in queries:
                self.conn.execute(query)
        logger.info("Database tables verified")

    def save_location(self, location_data: Dict) -> bool:
        """Save or update location data"""
        query = """
        INSERT INTO locations (
            state_id, state_name, district_id, district_name,
            local_level_id, local_level_name, ward_no,
            polling_center_id, polling_center_name
        ) VALUES (
            :state_id, :state_name, :district_id, :district_name,
            :local_level_id, :local_level_name, :ward_no,
            :polling_center_id, :polling_center_name
        )
        ON CONFLICT(polling_center_id) DO UPDATE SET
            state_name = excluded.state_name,
            district_name = excluded.district_name,
            local_level_name = excluded.local_level_name,
            polling_center_name = excluded.polling_center_name;
        """
        try:
            with self.conn:
                self.conn.execute(query, location_data)
            return True
        except Exception as e:
            logger.error(f"Error saving location: {e}")
            return False

    def save_voter(self, voter_data: Dict) -> bool:
        """Save or update voter data"""
        query = """
        INSERT INTO voters (
            id, serial_no, name_np, age, gender,
            spouse_name, parent_name, polling_center_id
        ) VALUES (
            :id, :serial_no, :name_np, :age, :gender,
            :spouse_name, :parent_name, :polling_center_id
        )
        ON CONFLICT(id) DO UPDATE SET
            name_np = excluded.name_np,
            age = excluded.age,
            gender = excluded.gender,
            spouse_name = excluded.spouse_name,
            parent_name = excluded.parent_name;
        """
        try:
            with self.conn:
                self.conn.execute(query, voter_data)
            return True
        except Exception as e:
            logger.error(f"Error saving voter {voter_data.get('id')}: {e}")
            return False

    def save_voters_batch(self, voters: List[Dict]) -> int:
        """Save multiple voters in batch"""
        if not voters:
            return 0

        query = """
        INSERT INTO voters (
            id, serial_no, name_np, age, gender,
            spouse_name, parent_name, polling_center_id
        ) VALUES (
            :id, :serial_no, :name_np, :age, :gender,
            :spouse_name, :parent_name, :polling_center_id
        )
        ON CONFLICT(id) DO UPDATE SET
            name_np = excluded.name_np,
            age = excluded.age,
            gender = excluded.gender,
            spouse_name = excluded.spouse_name,
            parent_name = excluded.parent_name;
        """
        try:
            with self.conn:
                self.conn.executemany(query, voters)
            return len(voters)
        except Exception as e:
            logger.error(f"Error in batch save: {e}")
            return 0

    def location_exists(self, state_id: int, district_id: int, 
                       local_level_id: int, polling_center_id: int) -> bool:
        """Check if location already exists in DB"""
        query = """
        SELECT 1 FROM locations 
        WHERE state_id = ? AND district_id = ? 
        AND local_level_id = ? AND polling_center_id = ?
        """
        cursor = self.conn.cursor()
        cursor.execute(query, (state_id, district_id, local_level_id, polling_center_id))
        return cursor.fetchone() is not None

    def get_stats(self) -> Dict:
        """Get database statistics"""
        stats = {}
        cursor = self.conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM voters")
        stats['total_voters'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM locations")
        stats['total_locations'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT state_id) FROM locations")
        stats['states'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT district_id) FROM locations")
        stats['districts'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT local_level_id) FROM locations")
        stats['local_levels'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(DISTINCT polling_center_id) FROM locations")
        stats['polling_centers'] = cursor.fetchone()[0]
            
        return stats

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
