-- Clean up existing tables (Development Only - Use Limit/Offset in Prod)
DROP TABLE IF EXISTS bookings CASCADE;
DROP TABLE IF EXISTS tickets CASCADE;
DROP TABLE IF EXISTS passengers CASCADE;
DROP TABLE IF EXISTS ports CASCADE;

-- 1. Lookup Table for Ports
-- Standardizes the 'Embarked' column (C, Q, S)
CREATE TABLE ports (
    port_id CHAR(1) PRIMARY KEY, -- 'C', 'Q', 'S'
    port_name VARCHAR(50) NOT NULL
);

-- 2. Passengers Entity
-- Normalized Person data
CREATE TABLE passengers (
    passenger_id INTEGER PRIMARY KEY, -- from original dataset
    name VARCHAR(255) NOT NULL,
    sex VARCHAR(10) CHECK (sex IN ('male', 'female')),
    age FLOAT, -- can be null, float for fractional ages (infants)
    siblings_spouses INTEGER DEFAULT 0,
    parents_children INTEGER DEFAULT 0
);

-- 3. Tickets Entity
-- Represents the contract/purchase. Note: Use ticket_number as identifier.
CREATE TABLE tickets (
    ticket_number VARCHAR(50) PRIMARY KEY,
    fare DECIMAL(10, 4), -- High precision for currency
    class_id INTEGER CHECK (class_id IN (1, 2, 3)),
    cabin VARCHAR(50), -- Nullable, high missing rate
    port_id CHAR(1) REFERENCES ports(port_id)
);

-- 4. Bookings (Join Table)
-- Connects Passengers to Tickets (N:M relationship logic, though often 1:1)
-- Also stores the outcome (Survival) which is specific to this person on this trip.
CREATE TABLE bookings (
    booking_id SERIAL PRIMARY KEY,
    passenger_id INTEGER REFERENCES passengers(passenger_id),
    ticket_number VARCHAR(50) REFERENCES tickets(ticket_number),
    is_survived BOOLEAN NOT NULL,
    
    -- Constraint: A passenger can't have the same ticket twice
    UNIQUE(passenger_id, ticket_number)
);

-- Indexes for Optimization
CREATE INDEX idx_passengers_name ON passengers(name);
CREATE INDEX idx_tickets_fare ON tickets(fare);
CREATE INDEX idx_bookings_ticket ON bookings(ticket_number);
