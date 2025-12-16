-- Stored Procedure: Calculate Growth Segment
-- Classifies startups based on their growth score
CREATE OR REPLACE FUNCTION calculate_growth_segment(score INTEGER) 
RETURNS VARCHAR AS $$
BEGIN
    IF score >= 1000 THEN
        RETURN 'Hyper Growth';
    ELSIF score >= 500 THEN
        RETURN 'High Growth';
    ELSE
        RETURN 'Steady Growth';
    END IF;
END;
$$ LANGUAGE plpgsql;

-- Stored Procedure: Refresh Materialized View
-- Can be called by the ETL pipeline after loading data
CREATE OR REPLACE PROCEDURE refresh_startups_mv()
LANGUAGE plpgsql
AS $$
BEGIN
    REFRESH MATERIALIZED VIEW mv_city_funding;
END;
$$;
