-- EcoTrack sample data (DEMONSTRATION ONLY).
-- These collection centres are fictional examples. They are not verified
-- locations and are not officially authorised e-waste facilities.

PRAGMA foreign_keys = ON;

INSERT OR IGNORE INTO categories (name) VALUES
    ('Mobile Phones'),
    ('Laptops'),
    ('Batteries'),
    ('Chargers'),
    ('Computers'),
    ('Other Electronics');

INSERT OR IGNORE INTO collection_centres
    (name, address, contact_number, opening_hours, is_demo)
VALUES
    ('GreenLoop E-Waste Drop-off (demo)',
     '14 Industrial Avenue, Sector 5, Pune 411057',
     '+91 20 4000 1122',
     'Mon-Sat, 9:00 AM - 6:00 PM', 1),

    ('RecycleRight Collection Hub (demo)',
     '22 Market Road, Near City Bus Depot, Nagpur 440012',
     '+91 712 244 8890',
     'Mon-Sat, 10:00 AM - 5:00 PM', 1),

    ('EcoSankalp Recycling Point (demo)',
     'Plot 7, MIDC Phase II, Nashik 422010',
     '+91 253 611 4455',
     'Mon-Fri, 9:30 AM - 7:00 PM', 1),

    ('SafeCell Battery Drop (demo)',
     '5 Chemist Lane, Andheri East, Mumbai 400069',
     '+91 22 4890 7733',
     'Tue-Sun, 11:00 AM - 8:00 PM', 1),

    ('Campus Green Bin - CSE Block (demo)',
     'Block C, College Campus, Ring Road, Bengaluru 560045',
     '+91 80 4567 2299',
     'Mon-Sat, 8:00 AM - 8:00 PM', 1);

INSERT OR IGNORE INTO centre_categories (centre_id, category_id)
SELECT c.id, cat.id
FROM collection_centres c, categories cat
WHERE (c.name LIKE 'GreenLoop%' AND cat.name IN ('Mobile Phones', 'Laptops', 'Chargers', 'Computers'))
   OR (c.name LIKE 'RecycleRight%' AND cat.name IN ('Batteries', 'Chargers', 'Other Electronics'))
   OR (c.name LIKE 'EcoSankalp%' AND cat.name IN ('Laptops', 'Computers', 'Mobile Phones', 'Other Electronics'))
   OR (c.name LIKE 'SafeCell%' AND cat.name IN ('Batteries', 'Other Electronics'))
   OR (c.name LIKE 'Campus Green Bin%' AND cat.name IN ('Mobile Phones', 'Laptops', 'Chargers'));
