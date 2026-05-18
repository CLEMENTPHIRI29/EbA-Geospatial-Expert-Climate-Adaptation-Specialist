# ===========================================================
# COORDINATE PARSER FOR FFA ASSET DATA
# Handles DMS (deg-min-sec), DDM (deg-dec-min), and DD formats
# Required: pip install pandas geopandas shapely openpyxl
# ===========================================================
import re, pandas as pd, geopandas as gpd
from shapely.geometry import Point

def parse_coordinate(coord_str):
    """Convert GPS string to decimal degrees. Handles S/N/E/W prefix."""
    if not coord_str: return None
    s = str(coord_str).strip()
    neg = 'S' in s.upper() or 'W' in s.upper()
    nums = re.findall(r'[\d.]+', s)
    if not nums: return None
    if len(nums) == 1:                    # Already decimal degrees
        val = float(nums[0])
    elif len(nums) == 2:                  # Degrees + decimal minutes
        val = float(nums[0]) + float(nums[1]) / 60.0
    else:                                 # Degrees + minutes + seconds
        val = float(nums[0]) + float(nums[1])/60.0 + float(nums[2])/3600.0
    return -val if neg else val

# Load the FFA Excel spreadsheet
df = pd.read_excel('FFA_Assets_Information_for_AIMS_project.xlsx',
                   sheet_name='Location & asset information', skiprows=3)
df.columns = ['id','fla_number','region','sub_region','community',
              'lat_raw','lon_raw','activity','project_size','unit',
              'start_date','end_date','villages','outcomes',
              'impact_area','documentation',]

df['latitude']  = df['lat_raw'].apply(parse_coordinate)
df['longitude'] = df['lon_raw'].apply(parse_coordinate)

# Filter Blantyre sites only
blantyre = df[df['region']=='Blantyre'].dropna(subset=['latitude','longitude'])
geometry = [Point(r.longitude, r.latitude) for _, r in blantyre.iterrows()]
gdf = gpd.GeoDataFrame(blantyre, geometry=geometry, crs='EPSG:4326')

# Export for QGIS and other tools
gdf.to_file('ffa_sites_blantyre.gpkg', driver='GPKG')
gdf[['id','region','sub_region','community','activity',
     'latitude','longitude']].to_csv('ffa_sites_blantyre.csv', index=False)
print(f'Exported {len(gdf)} FFA intervention sites')
