CREATE TABLE IF NOT EXISTS listings (
 id TEXT PRIMARY KEY, source TEXT NOT NULL, listing_id TEXT, source_url TEXT,
 first_seen TEXT NOT NULL, last_seen TEXT NOT NULL, data_origin TEXT NOT NULL,
 data_license TEXT, emirate TEXT, community TEXT, subcommunity TEXT,
 building_or_project TEXT, property_type TEXT, price_aed REAL, bedrooms INTEGER,
 bathrooms INTEGER, area_sqft REAL, completion_status TEXT, title TEXT, description TEXT,
 record TEXT NOT NULL, UNIQUE(source,listing_id)
);
CREATE TABLE IF NOT EXISTS images (
 listing_key TEXT REFERENCES listings(id) ON DELETE CASCADE,
 kind TEXT NOT NULL, position INTEGER NOT NULL, is_cover INTEGER NOT NULL,
 original_url TEXT, original_path TEXT, optimized_path TEXT, thumbnail_path TEXT,
 sha256 TEXT, width INTEGER, height INTEGER, source TEXT, usage_status TEXT,
 license TEXT, attribution TEXT, redistribution_license TEXT, placeholder INTEGER,
 PRIMARY KEY(listing_key,kind,position)
);
CREATE INDEX IF NOT EXISTS image_hash ON images(sha256);
CREATE TABLE IF NOT EXISTS checkpoint (singleton INTEGER PRIMARY KEY, offset INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS idx_emirate ON listings(emirate COLLATE NOCASE);
CREATE INDEX IF NOT EXISTS idx_community ON listings(community COLLATE NOCASE);
CREATE INDEX IF NOT EXISTS idx_subcommunity ON listings(subcommunity COLLATE NOCASE);
CREATE INDEX IF NOT EXISTS idx_building_or_project ON listings(building_or_project COLLATE NOCASE);
CREATE INDEX IF NOT EXISTS idx_property_type ON listings(property_type COLLATE NOCASE);
CREATE INDEX IF NOT EXISTS idx_price_aed ON listings(price_aed);
CREATE INDEX IF NOT EXISTS idx_bedrooms ON listings(bedrooms);
CREATE INDEX IF NOT EXISTS idx_bathrooms ON listings(bathrooms);
CREATE INDEX IF NOT EXISTS idx_area_sqft ON listings(area_sqft);
CREATE INDEX IF NOT EXISTS idx_completion_status ON listings(completion_status);
