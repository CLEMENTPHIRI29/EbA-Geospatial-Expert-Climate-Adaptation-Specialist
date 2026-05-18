# ===========================================================
# SPATIAL INFORMATION MANAGEMENT SYSTEM (SIMS)
# WFP Integrated Resilience Programme - Blantyre Rural
# Required: pip install geopandas folium pandas
# ===========================================================
import geopandas as gpd
import pandas as pd
import folium
import os
from folium.plugins import MarkerCluster

class FFA_SIMS:
    """Centralised geospatial database for FFA Asset Tracking."""
    def __init__(self, gpkg='ffa_sites_blantyre.gpkg'):
        self.sites = gpd.read_file(gpkg).to_crs('EPSG:4326')
        print(f'SIMS loaded: {len(self.sites)} FFA intervention sites')

    def generate_interactive_map(self, out='ffa_sims_map.html'):
        """Generate interactive web map for sharing with stakeholders."""
        c = self.sites.geometry.unary_union.centroid
        m = folium.Map(location=[c.y, c.x], zoom_start=11)
        colors = {'Somba':'blue','Undi':'red','Lunguzi':'green',
                  'Mkumba':'purple','Maloya':'orange','Makata':'darkblue',
                  'Fred':'cadetblue','Mtotera':'darkgreen',
                  'Chilipa':'pink','Chimbiya':'gray','Masaka':'lightred'}
        cluster = MarkerCluster(name='FFA Sites').add_to(m)
        
        for _, row in self.sites.iterrows():
            if row.geometry is None: continue
            color = colors.get(str(row.get('sub_region','')), 'blue')
            popup = folium.Popup(
                f"<b>{row.get('community','')}</b><br>"
                f"TA: {row.get('sub_region','')}<br>"
                f"Activities: {str(row.get('activity',''))[:120]}",
                max_width=300)
            folium.CircleMarker(
                location=[row.geometry.y, row.geometry.x],
                radius=8, color=color, fill=True, fill_opacity=0.75,
                popup=popup, tooltip=str(row.get('community',''))
            ).add_to(cluster)
        
        folium.LayerControl().add_to(m)
        m.save(out)
        print(f'Interactive SIMS map saved: {out}')

    def activity_summary(self):
        """Print count of each activity type across all sites."""
        acts = ['Swales','Checkdam','Woodlot','Riverbank protection',
                'Shallow Well','Deep Trench','Forest Enrichment',
                'Vegetable Garden','Community Access Road','Nursery']
        print('--- FFA Activity Summary ---')
        for act in acts:
            n = self.sites['activity'].str.contains(act,case=False,na=False).sum()
            print(f'  {act:<30}: {n} sites')

    def export_all_formats(self, out_dir='sims_exports'):
        os.makedirs(out_dir, exist_ok=True)
        self.sites.to_file(f'{out_dir}/ffa_sites.gpkg', driver='GPKG')
        self.sites.to_file(f'{out_dir}/ffa_sites.geojson', driver='GeoJSON')
        self.sites.drop(columns='geometry').to_csv(f'{out_dir}/ffa_table.csv', index=False)
        print(f'Exported to {out_dir}/')

if __name__ == '__main__':
    sims = FFA_SIMS()
    sims.generate_interactive_map()
    sims.activity_summary()
    sims.export_all_formats()