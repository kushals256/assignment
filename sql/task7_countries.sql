-- Schema for Countries Dataset

CREATE TABLE countries (
    country_code CHAR(2) PRIMARY KEY, -- e.g., 'US', 'IN'
    name VARCHAR(100) NOT NULL,
    latitude DECIMAL(10, 6),
    longitude DECIMAL(10, 6)
);
