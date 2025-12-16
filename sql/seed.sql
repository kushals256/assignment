-- Seed Data for Ports
INSERT INTO ports (port_id, port_name) VALUES
    ('C', 'Cherbourg'),
    ('Q', 'Queenstown'),
    ('S', 'Southampton')
ON CONFLICT (port_id) DO NOTHING;
