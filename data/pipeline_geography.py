"""
Geographic data for Enbridge US Liquids Pipeline operations
Simulated data representing major pipeline corridors
"""

# Major US Enbridge Liquids Pipeline Systems
# Coordinates are approximate representations of major pipeline corridors

# Pipeline Segments - Major liquids corridors across US
PIPELINE_SEGMENTS = [
    {
        "name": "Line 5 - Superior to Sarnia",
        "type": "Crude Oil",
        "diameter": 30,
        "capacity_bpd": 540000,
        "coordinates": [
            {"lat": 46.685, "lon": -92.058, "location": "Superior Terminal, WI"},
            {"lat": 46.545, "lon": -91.226, "location": "Ino Pump Station, WI"},
            {"lat": 46.486, "lon": -90.395, "location": "Saxon Pump Station, WI"},
            {"lat": 45.923, "lon": -86.974, "location": "Rapid River Station, MI"},
            {"lat": 46.076, "lon": -85.445, "location": "Naubinway Station, MI"},
            {"lat": 45.865, "lon": -84.735, "location": "St. Ignace Station, MI"},
            {"lat": 46.0, "lon": -84.7, "location": "Straits of Mackinac Crossing"},
            {"lat": 45.412, "lon": -84.614, "location": "Indian River Station, MI"},
            {"lat": 44.896, "lon": -84.305, "location": "Lewiston Station, MI"},
            {"lat": 42.912, "lon": -82.476, "location": "Marysville Terminal, MI"},
            {"lat": 42.946, "lon": -82.401, "location": "Sarnia Terminal, ON"}
        ]
    },
    {
        "name": "Lakehead System - Minnesota",
        "type": "Crude Oil",
        "diameter": 36,
        "capacity_bpd": 3000000,
        "coordinates": [
            {"lat": 48.7833, "lon": -95.3333, "location": "Neche, ND"},
            {"lat": 47.9200, "lon": -95.0000, "location": "Clearbrook, MN"},
            {"lat": 46.7207, "lon": -92.1041, "location": "Superior, WI"}
        ]
    },
    {
        "name": "Line 6B - Griffith to Sarnia",
        "type": "Crude Oil",
        "diameter": 30,
        "capacity_bpd": 500000,
        "coordinates": [
            {"lat": 41.5300, "lon": -87.4200, "location": "Griffith, IN"},
            {"lat": 42.2500, "lon": -84.4000, "location": "Stockbridge, MI"},
            {"lat": 43.0000, "lon": -82.4000, "location": "Sarnia, ON"}
        ]
    },
    {
        "name": "Southern Access Extension",
        "type": "Crude Oil",
        "diameter": 36,
        "capacity_bpd": 800000,
        "coordinates": [
            {"lat": 42.2500, "lon": -84.4000, "location": "Stockbridge, MI"},
            {"lat": 41.2500, "lon": -85.0000, "location": "Fort Wayne, IN"},
            {"lat": 39.8000, "lon": -86.1500, "location": "Indianapolis, IN"},
            {"lat": 38.7500, "lon": -87.5000, "location": "Flanagan, IL"},
            {"lat": 36.1500, "lon": -95.9900, "location": "Cushing, OK"}
        ]
    },
    {
        "name": "Line 61 - North Dakota System",
        "type": "Crude Oil",
        "diameter": 24,
        "capacity_bpd": 560000,
        "coordinates": [
            {"lat": 48.2000, "lon": -103.6000, "location": "Beaver Lodge, ND"},
            {"lat": 47.9200, "lon": -95.0000, "location": "Clearbrook, MN"}
        ]
    },
    {
        "name": "Ozark Pipeline",
        "type": "NGL",
        "diameter": 16,
        "capacity_bpd": 200000,
        "coordinates": [
            {"lat": 36.1500, "lon": -95.9900, "location": "Cushing, OK"},
            {"lat": 34.0000, "lon": -94.5000, "location": "Eastern OK"},
            {"lat": 32.7500, "lon": -96.8000, "location": "Dallas, TX"}
        ]
    },
    {
        "name": "Texas Eastern System",
        "type": "Crude Oil",
        "diameter": 20,
        "capacity_bpd": 300000,
        "coordinates": [
            {"lat": 32.7500, "lon": -96.8000, "location": "Dallas, TX"},
            {"lat": 30.2700, "lon": -97.7400, "location": "Austin, TX"},
            {"lat": 29.7600, "lon": -95.3700, "location": "Houston, TX"}
        ]
    }
]

# Major Facilities (Terminals, Pump Stations, Storage)
MAJOR_FACILITIES = [
    # Line 5 Pump Stations (Actual locations)
    {"name": "Superior Terminal", "lat": 46.685, "lon": -92.058, "type": "Terminal", "capacity_bbls": 5000000, "pipeline": "Line 5"},
    {"name": "Ino Pump Station", "lat": 46.545, "lon": -91.226, "type": "Pump Station", "capacity_bbls": 540000, "pipeline": "Line 5"},
    {"name": "Saxon Pump Station", "lat": 46.486, "lon": -90.395, "type": "Pump Station", "capacity_bbls": 540000, "pipeline": "Line 5"},
    {"name": "Rapid River Station", "lat": 45.923, "lon": -86.974, "type": "Pump Station", "capacity_bbls": 540000, "pipeline": "Line 5"},
    {"name": "Naubinway Station", "lat": 46.076, "lon": -85.445, "type": "Pump Station", "capacity_bbls": 540000, "pipeline": "Line 5"},
    {"name": "St. Ignace Station", "lat": 45.865, "lon": -84.735, "type": "Pump Station", "capacity_bbls": 540000, "pipeline": "Line 5"},
    {"name": "Indian River Station", "lat": 45.412, "lon": -84.614, "type": "Pump Station", "capacity_bbls": 540000, "pipeline": "Line 5"},
    {"name": "Lewiston Station", "lat": 44.896, "lon": -84.305, "type": "Pump Station", "capacity_bbls": 540000, "pipeline": "Line 5"},
    {"name": "Marysville Terminal", "lat": 42.912, "lon": -82.476, "type": "Terminal", "capacity_bbls": 2000000, "pipeline": "Line 5"},
    {"name": "Sarnia Terminal", "lat": 42.946, "lon": -82.401, "type": "Terminal", "capacity_bbls": 3000000, "pipeline": "Line 5"},
    
    # Other Major Facilities
    {"name": "Clearbrook Terminal", "lat": 47.9200, "lon": -95.0000, "type": "Terminal", "capacity_bbls": 3500000, "pipeline": "Lakehead"},
    {"name": "Cushing Hub", "lat": 36.1500, "lon": -95.9900, "type": "Terminal", "capacity_bbls": 8000000, "pipeline": "Southern Access"},
    {"name": "Griffith Pump Station", "lat": 41.5300, "lon": -87.4200, "type": "Pump Station", "capacity_bbls": 500000, "pipeline": "Line 6B"},
    {"name": "Flanagan Terminal", "lat": 38.7500, "lon": -87.5000, "type": "Terminal", "capacity_bbls": 2000000, "pipeline": "Southern Access"},
    {"name": "Houston Distribution", "lat": 29.7600, "lon": -95.3700, "type": "Terminal", "capacity_bbls": 4000000, "pipeline": "Texas Eastern"},
    {"name": "Stockbridge Junction", "lat": 42.2500, "lon": -84.4000, "type": "Junction", "capacity_bbls": 1000000, "pipeline": "Line 6B"},
    {"name": "Neche Entry Point", "lat": 48.7833, "lon": -95.3333, "type": "Entry Point", "capacity_bbls": 2500000, "pipeline": "Lakehead"}
]

# PM Records with Geographic Locations - US Operations Focus
PM_GEOGRAPHIC_DATA = [
    {
        "pm_number": "PM-100000",
        "lat": 44.896,
        "lon": -84.305,
        "facility": "Lewiston Station",
        "pipeline": "Line 5",
        "state": "MI"
    },
    {
        "pm_number": "PM-100001",
        "lat": 44.896,
        "lon": -84.305,
        "facility": "Lewiston Station",
        "pipeline": "Line 5",
        "state": "MI"
    },
    {
        "pm_number": "PM-100002",
        "lat": 44.896,
        "lon": -84.305,
        "facility": "Lewiston Station",
        "pipeline": "Line 5",
        "state": "MI"
    },
    {
        "pm_number": "PM-100003",
        "lat": 46.0,
        "lon": -84.7,
        "facility": "Straits of Mackinac Crossing",
        "pipeline": "Line 5",
        "state": "MI"
    },
    {
        "pm_number": "PM-100004",
        "lat": 42.2500,
        "lon": -84.4000,
        "facility": "Stockbridge Junction",
        "pipeline": "Line 6B",
        "state": "MI"
    },
    {
        "pm_number": "PM-100005",
        "lat": 39.8000,
        "lon": -86.1500,
        "facility": "Indianapolis Pump Station",
        "pipeline": "Southern Access",
        "state": "IN"
    },
    {
        "pm_number": "PM-100006",
        "lat": 36.1500,
        "lon": -95.9900,
        "facility": "Cushing Hub",
        "pipeline": "Southern Access",
        "state": "OK"
    },
    {
        "pm_number": "PM-100007",
        "lat": 38.7500,
        "lon": -87.5000,
        "facility": "Flanagan Terminal",
        "pipeline": "Southern Access",
        "state": "IL"
    },
    {
        "pm_number": "PM-100008",
        "lat": 29.7600,
        "lon": -95.3700,
        "facility": "Houston Distribution",
        "pipeline": "Texas Eastern",
        "state": "TX"
    },
    {
        "pm_number": "PM-100009",
        "lat": 32.7500,
        "lon": -96.8000,
        "facility": "Dallas Junction",
        "pipeline": "Ozark Pipeline",
        "state": "TX"
    },
    {
        "pm_number": "PM-100010",
        "lat": 48.2000,
        "lon": -103.6000,
        "facility": "Beaver Lodge Station",
        "pipeline": "Line 61",
        "state": "ND"
    },
    {
        "pm_number": "PM-100011",
        "lat": 48.7833,
        "lon": -95.3333,
        "facility": "Neche Entry Point",
        "pipeline": "Lakehead System",
        "state": "ND"
    }
]

# US States Coverage
US_STATES_COVERAGE = ["ND", "MN", "WI", "MI", "IN", "IL", "OK", "TX"]

# Map Center (Central US)
MAP_CENTER = {"lat": 41.8781, "lon": -93.0977}  # Center of US operations
MAP_ZOOM = 4

