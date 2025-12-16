-- View 1: v_passenger_details
-- A flat, denormalized view suitable for Reporting/Dashboards
CREATE OR REPLACE VIEW v_passenger_details AS
SELECT 
    p.passenger_id,
    p.name,
    p.sex,
    p.age,
    t.class_id,
    t.fare,
    t.cabin,
    prt.port_name,
    b.is_survived
FROM passengers p
JOIN bookings b ON p.passenger_id = b.passenger_id
JOIN tickets t ON b.ticket_number = t.ticket_number
LEFT JOIN ports prt ON t.port_id = prt.port_id;

-- View 2: v_survival_stats
-- Pre-aggregated statistics by variable categories
CREATE OR REPLACE VIEW v_survival_stats AS
SELECT 
    t.class_id,
    p.sex,
    COUNT(*) as total,
    SUM(CASE WHEN b.is_survived THEN 1 ELSE 0 END) as survived,
    ROUND(AVG(CASE WHEN b.is_survived THEN 100.0 ELSE 0.0 END), 2) as survival_pct
FROM bookings b
JOIN passengers p ON b.passenger_id = p.passenger_id
JOIN tickets t ON b.ticket_number = t.ticket_number
GROUP BY t.class_id, p.sex;
