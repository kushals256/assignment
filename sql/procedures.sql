-- Procedure: get_survival_rate_by_class
-- Returns the survival percentage for a given class ID
CREATE OR REPLACE FUNCTION get_survival_prob(p_class_id INT, p_sex VARCHAR) 
RETURNS FLOAT AS $$
DECLARE
    v_rate FLOAT;
BEGIN
    SELECT 
        AVG(CASE WHEN b.is_survived THEN 1.0 ELSE 0.0 END) INTO v_rate
    FROM bookings b
    JOIN tickets t ON b.ticket_number = t.ticket_number
    JOIN passengers p ON b.passenger_id = p.passenger_id
    WHERE t.class_id = p_class_id AND p.sex = p_sex;
    
    RETURN COALESCE(v_rate, 0.0);
END;
$$ LANGUAGE plpgsql;
