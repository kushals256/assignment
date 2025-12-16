-- 1. Aggregations: Overall Survival Rate
SELECT 
    COUNT(*) as total_passengers,
    SUM(CASE WHEN is_survived THEN 1 ELSE 0 END) as survived_count,
    ROUND(AVG(CASE WHEN is_survived THEN 100.0 ELSE 0.0 END), 2) as survival_rate_percentage
FROM bookings;

-- 2. Aggregations: Survival Rate by Passenger Class
-- Demonstrates JOIN with Tickets and GROUP BY
SELECT 
    t.class_id,
    COUNT(b.passenger_id) as total_passengers,
    SUM(CASE WHEN b.is_survived THEN 1 ELSE 0 END) as survivors,
    ROUND(AVG(CASE WHEN b.is_survived THEN 100.0 ELSE 0.0 END), 2) as survival_rate
FROM bookings b
JOIN tickets t ON b.ticket_number = t.ticket_number
GROUP BY t.class_id
ORDER BY t.class_id;

-- 3. JOIN-Heavy: Full Passenger Manifest (The "Big Join")
-- Joins all 4 tables: Passengers -> Bookings -> Tickets -> Ports
SELECT 
    p.name,
    p.sex,
    p.age,
    t.class_id,
    t.fare,
    prt.port_name as embarked_at,
    CASE WHEN b.is_survived THEN 'Yes' ELSE 'No' END as survived
FROM passengers p
JOIN bookings b ON p.passenger_id = b.passenger_id
JOIN tickets t ON b.ticket_number = t.ticket_number
JOIN ports prt ON t.port_id = prt.port_id
LIMIT 20;

-- 4. Shared Tickets (Detecting Families/Groups)
-- Finds tickets used by more than 1 person
SELECT 
    t.ticket_number,
    COUNT(b.passenger_id) as passenger_count,
    STRING_AGG(p.name, '; ') as passengers_on_ticket
FROM tickets t
JOIN bookings b ON t.ticket_number = b.ticket_number
JOIN passengers p ON b.passenger_id = p.passenger_id
GROUP BY t.ticket_number
HAVING COUNT(b.passenger_id) > 1
ORDER BY passenger_count DESC
LIMIT 10;
