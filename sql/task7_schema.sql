-- Normalized Schema for Startups Dataset

-- 1. Locations Lookup
CREATE TABLE locations (
    location_id SERIAL PRIMARY KEY,
    location_name VARCHAR(100) UNIQUE NOT NULL
);

-- 2. Stages Lookup
CREATE TABLE stages (
    stage_id SERIAL PRIMARY KEY,
    stage_name VARCHAR(50) UNIQUE NOT NULL
);

-- 3. Startups Fact Table
CREATE TABLE startups (
    startup_id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    growth_score INTEGER,
    total_funding_usd BIGINT, -- Storing as pure number (cleaned from $1.4B)
    last_funding_date DATE,
    location_id INTEGER REFERENCES locations(location_id),
    stage_id INTEGER REFERENCES stages(stage_id),
    UNIQUE(name) -- Assume startup names are unique for this list
);

-- 4. Materialized View: Funding by Location
-- Pre-calculates the total funding per city for fast dashboarding
CREATE MATERIALIZED VIEW mv_city_funding AS
SELECT 
    l.location_name,
    COUNT(s.startup_id) as startup_count,
    SUM(s.total_funding_usd) as total_funding
FROM startups s
JOIN locations l ON s.location_id = l.location_id
GROUP BY l.location_name
ORDER BY total_funding DESC;

-- Index for the MV to make lookups even faster
CREATE INDEX idx_mv_city_funding_name ON mv_city_funding(location_name);
