#!/usr/bin/env python3
"""
Maui PACIOOS/Smith Lab Data Overlay Visualization
Overlays datasets on coral reef monitoring sites around Maui Island
Supports multiple data sources and generates interactive + static visualizations
"""

import pandas as pd
import numpy as np
import folium
from folium import plugins
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import warnings
import os
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import requests
from datetime import datetime

warnings.filterwarnings('ignore')


class MauiDataOverlay:
    """
    A robust tool for visualizing coral reef monitoring data around Maui Island
    """
    
    # Known Smith Lab monitoring sites around Maui (approximate coordinates from the map)
    MONITORING_SITES = {
        'Honolua Bay': {'lat': 21.0151, 'lon': -156.6389, 'included': True},
        'Kahekili': {'lat': 20.9442, 'lon': -156.6889, 'included': True},
        'Mala Wharf': {'lat': 20.8936, 'lon': -156.6836, 'included': True},
        'Olowalu': {'lat': 20.8122, 'lon': -156.6264, 'included': True},
        'Coral Gardens': {'lat': 20.7369, 'lon': -156.4458, 'included': True},
        'Molokini North': {'lat': 20.6333, 'lon': -156.4958, 'included': True},
        'Molokini Back': {'lat': 20.6264, 'lon': -156.4994, 'included': True},
        'Makena Landing': {'lat': 20.6450, 'lon': -156.4411, 'included': True},
        'Wailea Point': {'lat': 20.6850, 'lon': -156.4431, 'included': True},
        'McGregor Point': {'lat': 20.7922, 'lon': -156.5708, 'included': False},
        'Honokohau': {'lat': 21.0167, 'lon': -156.6000, 'included': False},
    }
    
    # Maui island center coordinates
    MAUI_CENTER = [20.8, -156.3]
    
    def __init__(self, output_dir: str = './outputs'):
        """Initialize the overlay visualization tool"""
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        self.datasets = []
        self.monitoring_df = self._create_monitoring_dataframe()
        
    def _create_monitoring_dataframe(self) -> pd.DataFrame:
        """Convert monitoring sites to DataFrame"""
        data = []
        for name, info in self.MONITORING_SITES.items():
            data.append({
                'site_name': name,
                'latitude': info['lat'],
                'longitude': info['lon'],
                'included_in_study': info['included']
            })
        return pd.DataFrame(data)
    
    def load_csv_data(self, filepath: str, lat_col: str = 'latitude', 
                      lon_col: str = 'longitude', name: str = None) -> None:
        """
        Load data from CSV file
        
        Args:
            filepath: Path to CSV file
            lat_col: Name of latitude column
            lon_col: Name of longitude column
            name: Dataset name (defaults to filename)
        """
        try:
            df = pd.read_csv(filepath)
            if lat_col not in df.columns or lon_col not in df.columns:
                raise ValueError(f"Columns {lat_col} and/or {lon_col} not found in {filepath}")
            
            dataset_name = name or Path(filepath).stem
            self.datasets.append({
                'name': dataset_name,
                'data': df,
                'lat_col': lat_col,
                'lon_col': lon_col,
                'source': 'csv'
            })
            print(f"✓ Loaded {len(df)} records from {filepath}")
        except Exception as e:
            print(f"✗ Error loading {filepath}: {str(e)}")
    
    def load_excel_data(self, filepath: str, sheet_name: int = 0, 
                       lat_col: str = 'latitude', lon_col: str = 'longitude',
                       name: str = None) -> None:
        """
        Load data from Excel file
        
        Args:
            filepath: Path to Excel file
            sheet_name: Sheet name or index
            lat_col: Name of latitude column
            lon_col: Name of longitude column
            name: Dataset name
        """
        try:
            df = pd.read_excel(filepath, sheet_name=sheet_name)
            if lat_col not in df.columns or lon_col not in df.columns:
                raise ValueError(f"Columns {lat_col} and/or {lon_col} not found")
            
            dataset_name = name or f"{Path(filepath).stem}_sheet{sheet_name}"
            self.datasets.append({
                'name': dataset_name,
                'data': df,
                'lat_col': lat_col,
                'lon_col': lon_col,
                'source': 'excel'
            })
            print(f"✓ Loaded {len(df)} records from {filepath} (sheet: {sheet_name})")
        except Exception as e:
            print(f"✗ Error loading {filepath}: {str(e)}")
    
    def load_dryad_data(self, doi: str = "10.5061/dryad.15dv41p6r") -> None:
        """
        Attempt to download data from Dryad repository
        
        Args:
            doi: Dryad DOI identifier
        """
        print(f"ℹ Attempting to fetch data from Dryad DOI: {doi}")
        print("  Note: Direct Dryad download requires API access or manual download")
        print(f"  Visit: https://doi.org/{doi} to download data files")
        print("  Then use load_csv_data() or load_excel_data() to load them")
    
    def add_custom_points(self, name: str, points: List[Dict[str, float]]) -> None:
        """
        Add custom data points
        
        Args:
            name: Dataset name
            points: List of dicts with 'lat' and 'lon' keys (and optional other fields)
        """
        df = pd.DataFrame(points)
        if 'lat' in df.columns:
            df.rename(columns={'lat': 'latitude'}, inplace=True)
        if 'lon' in df.columns:
            df.rename(columns={'lon': 'longitude'}, inplace=True)
            
        self.datasets.append({
            'name': name,
            'data': df,
            'lat_col': 'latitude',
            'lon_col': 'longitude',
            'source': 'custom'
        })
        print(f"✓ Added {len(df)} custom points for '{name}'")
    
    def create_interactive_map(self, filename: str = 'maui_interactive_map.html') -> str:
        """
        Create interactive HTML map using Folium
        
        Args:
            filename: Output filename
            
        Returns:
            Path to generated HTML file
        """
        # Create base map centered on Maui
        m = folium.Map(
            location=self.MAUI_CENTER,
            zoom_start=10,
            tiles='OpenStreetMap'
        )
        
        # Add tile layers
        folium.TileLayer(
            tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
            attr='Esri',
            name='Satellite',
            overlay=False,
            control=True
        ).add_to(m)
        folium.TileLayer('CartoDB positron').add_to(m)
        
        # Add monitoring sites
        monitoring_group = folium.FeatureGroup(name='Smith Lab Monitoring Sites', show=True)
        
        for _, site in self.monitoring_df.iterrows():
            color = '#9C27B0' if site['included_in_study'] else '#BDBDBD'
            icon_color = 'purple' if site['included_in_study'] else 'gray'
            
            popup_html = f"""
            <div style="font-family: Arial; min-width: 200px;">
                <h4 style="margin: 0 0 10px 0;">{site['site_name']}</h4>
                <table>
                    <tr><td><b>Latitude:</b></td><td>{site['latitude']:.4f}</td></tr>
                    <tr><td><b>Longitude:</b></td><td>{site['longitude']:.4f}</td></tr>
                    <tr><td><b>In Study:</b></td><td>{'Yes' if site['included_in_study'] else 'No'}</td></tr>
                </table>
            </div>
            """
            
            folium.CircleMarker(
                location=[site['latitude'], site['longitude']],
                radius=8,
                popup=folium.Popup(popup_html, max_width=300),
                color=color,
                fill=True,
                fillColor=color,
                fillOpacity=0.7,
                weight=2
            ).add_to(monitoring_group)
        
        monitoring_group.add_to(m)
        
        # Add datasets with different colors
        colors = ['red', 'blue', 'green', 'orange', 'darkred', 'lightred', 
                  'beige', 'darkblue', 'darkgreen', 'cadetblue']
        
        for idx, dataset in enumerate(self.datasets):
            color = colors[idx % len(colors)]
            group = folium.FeatureGroup(name=f"{dataset['name']}", show=True)
            
            data = dataset['data']
            lat_col = dataset['lat_col']
            lon_col = dataset['lon_col']
            
            for i, row in data.iterrows():
                try:
                    lat = float(row[lat_col])
                    lon = float(row[lon_col])
                    
                    # Create popup with all available data
                    popup_data = "<br>".join([f"<b>{k}:</b> {v}" for k, v in row.items() 
                                             if k not in [lat_col, lon_col]])
                    popup_html = f"""
                    <div style="font-family: Arial;">
                        <h4 style="margin: 0 0 10px 0;">{dataset['name']}</h4>
                        {popup_data}
                    </div>
                    """
                    
                    folium.Marker(
                        location=[lat, lon],
                        popup=folium.Popup(popup_html, max_width=300),
                        icon=folium.Icon(color=color, icon='info-sign')
                    ).add_to(group)
                except (ValueError, KeyError) as e:
                    continue
            
            group.add_to(m)
        
        # Add layer control
        folium.LayerControl(collapsed=False).add_to(m)
        
        # Add minimap
        minimap = plugins.MiniMap(toggle_display=True)
        m.add_child(minimap)
        
        # Add measure control
        plugins.MeasureControl(position='topleft', primary_length_unit='kilometers').add_to(m)
        
        # Add fullscreen option
        plugins.Fullscreen().add_to(m)
        
        # Save map
        output_path = self.output_dir / filename
        m.save(str(output_path))
        print(f"✓ Interactive map saved to: {output_path}")
        
        return str(output_path)
    
    def create_static_plot(self, filename: str = 'maui_static_map.png', 
                          dpi: int = 300, figsize: Tuple[int, int] = (14, 10)) -> str:
        """
        Create static matplotlib plot
        
        Args:
            filename: Output filename
            dpi: Resolution
            figsize: Figure size in inches
            
        Returns:
            Path to generated image file
        """
        fig, ax = plt.subplots(figsize=figsize, dpi=dpi)
        
        # Plot monitoring sites
        included = self.monitoring_df[self.monitoring_df['included_in_study']]
        not_included = self.monitoring_df[~self.monitoring_df['included_in_study']]
        
        ax.scatter(included['longitude'], included['latitude'], 
                  c='purple', s=200, marker='o', edgecolors='black', linewidth=1.5,
                  label='Monitoring Sites (Included)', zorder=5, alpha=0.8)
        
        ax.scatter(not_included['longitude'], not_included['latitude'], 
                  c='gray', s=200, marker='o', edgecolors='black', linewidth=1.5,
                  label='Monitoring Sites (Not Included)', zorder=5, alpha=0.6)
        
        # Annotate monitoring sites
        for _, site in self.monitoring_df.iterrows():
            ax.annotate(site['site_name'], 
                       xy=(site['longitude'], site['latitude']),
                       xytext=(5, 5), textcoords='offset points',
                       fontsize=8, fontweight='bold',
                       bbox=dict(boxstyle='round,pad=0.3', facecolor='white', alpha=0.7))
        
        # Plot datasets
        colors = plt.cm.Set1(np.linspace(0, 1, max(len(self.datasets), 1)))
        
        for idx, dataset in enumerate(self.datasets):
            data = dataset['data']
            lat_col = dataset['lat_col']
            lon_col = dataset['lon_col']
            
            valid_data = data[[lat_col, lon_col]].dropna()
            
            ax.scatter(valid_data[lon_col], valid_data[lat_col],
                      c=[colors[idx]], s=100, marker='^', edgecolors='black',
                      linewidth=0.5, label=dataset['name'], alpha=0.7, zorder=3)
        
        # Formatting
        ax.set_xlabel('Longitude', fontsize=12, fontweight='bold')
        ax.set_ylabel('Latitude', fontsize=12, fontweight='bold')
        ax.set_title('Maui Island - PACIOOS/Smith Lab Monitoring Sites\nData Overlay Visualization',
                    fontsize=14, fontweight='bold', pad=20)
        
        ax.grid(True, alpha=0.3, linestyle='--')
        ax.legend(loc='best', frameon=True, fancybox=True, shadow=True, fontsize=9)
        
        # Add compass rose
        ax.annotate('N', xy=(0.95, 0.95), xycoords='axes fraction',
                   fontsize=16, fontweight='bold', ha='center', va='center',
                   bbox=dict(boxstyle='circle', facecolor='white', edgecolor='black'))
        ax.annotate('↑', xy=(0.95, 0.92), xycoords='axes fraction',
                   fontsize=20, ha='center', va='center')
        
        # Add scale estimation
        ax.text(0.02, 0.02, f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M")}',
               transform=ax.transAxes, fontsize=8, verticalalignment='bottom',
               bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
        
        plt.tight_layout()
        
        # Save figure
        output_path = self.output_dir / filename
        plt.savefig(output_path, dpi=dpi, bbox_inches='tight')
        plt.close()
        
        print(f"✓ Static plot saved to: {output_path}")
        
        return str(output_path)
    
    def generate_summary_report(self) -> str:
        """Generate a text summary of loaded data"""
        report = []
        report.append("=" * 70)
        report.append("MAUI PACIOOS/SMITH LAB DATA OVERLAY SUMMARY")
        report.append("=" * 70)
        report.append(f"\nGenerated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # Monitoring sites summary
        report.append(f"MONITORING SITES: {len(self.monitoring_df)} total")
        report.append(f"  - Included in study: {self.monitoring_df['included_in_study'].sum()}")
        report.append(f"  - Not included: {(~self.monitoring_df['included_in_study']).sum()}\n")
        
        # Datasets summary
        report.append(f"LOADED DATASETS: {len(self.datasets)}")
        for idx, dataset in enumerate(self.datasets, 1):
            report.append(f"\n  {idx}. {dataset['name']}")
            report.append(f"     Source: {dataset['source']}")
            report.append(f"     Records: {len(dataset['data'])}")
            report.append(f"     Coordinates: {dataset['lat_col']}, {dataset['lon_col']}")
            
            # Show data bounds
            data = dataset['data']
            lat_col = dataset['lat_col']
            lon_col = dataset['lon_col']
            
            if len(data) > 0:
                lat_range = (data[lat_col].min(), data[lat_col].max())
                lon_range = (data[lon_col].min(), data[lon_col].max())
                report.append(f"     Lat range: {lat_range[0]:.4f} to {lat_range[1]:.4f}")
                report.append(f"     Lon range: {lon_range[0]:.4f} to {lon_range[1]:.4f}")
        
        report.append("\n" + "=" * 70)
        
        summary = "\n".join(report)
        
        # Save to file
        output_path = self.output_dir / 'summary_report.txt'
        with open(output_path, 'w') as f:
            f.write(summary)
        
        print(summary)
        print(f"\n✓ Summary report saved to: {output_path}")
        
        return summary
    
    def visualize_all(self) -> Dict[str, str]:
        """
        Generate all visualizations
        
        Returns:
            Dictionary with paths to all generated files
        """
        print("\n" + "=" * 70)
        print("GENERATING VISUALIZATIONS")
        print("=" * 70 + "\n")
        
        results = {}
        
        # Interactive map
        print("Creating interactive HTML map...")
        results['interactive_map'] = self.create_interactive_map()
        
        # Static plot (PNG)
        print("\nCreating static PNG plot...")
        results['static_png'] = self.create_static_plot('maui_static_map.png')
        
        # Static plot (PDF)
        print("\nCreating static PDF plot...")
        results['static_pdf'] = self.create_static_plot('maui_static_map.pdf')
        
        # Summary report
        print("\n" + "-" * 70)
        results['summary'] = self.output_dir / 'summary_report.txt'
        
        return results


def main():
    """Main execution function with example usage"""
    print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║   Maui PACIOOS/Smith Lab Data Overlay Visualization Tool      ║
    ║   Coral Reef Monitoring Sites around Maui Island              ║
    ╚════════════════════════════════════════════════════════════════╝
    """)
    
    # Initialize the overlay tool
    overlay = MauiDataOverlay(output_dir='./maui_visualizations')
    
    # Example 1: Load CSV data (uncomment and modify as needed)
    # overlay.load_csv_data('your_data.csv', lat_col='latitude', lon_col='longitude', name='My Dataset')
    
    # Example 2: Load Excel data (uncomment and modify as needed)
    # overlay.load_excel_data('your_data.xlsx', sheet_name=0, lat_col='lat', lon_col='lon')
    
    # Example 3: Add custom sample data points (for demonstration)
    sample_data = [
        {'lat': 20.9, 'lon': -156.5, 'type': 'Sample Point', 'value': 42.5},
        {'lat': 20.7, 'lon': -156.6, 'type': 'Sample Point', 'value': 38.2},
        {'lat': 20.8, 'lon': -156.4, 'type': 'Sample Point', 'value': 45.7},
    ]
    overlay.add_custom_points('Sample Dataset', sample_data)
    
    # Generate summary report
    overlay.generate_summary_report()
    
    # Create all visualizations
    results = overlay.visualize_all()
    
    print("\n" + "=" * 70)
    print("✓ ALL VISUALIZATIONS COMPLETE!")
    print("=" * 70)
    print("\nGenerated files:")
    for key, path in results.items():
        print(f"  • {key}: {path}")
    
    print("\n" + "=" * 70)
    print("USAGE INSTRUCTIONS:")
    print("=" * 70)
    print("""
1. To load your own CSV data:
   overlay.load_csv_data('path/to/file.csv', lat_col='latitude', lon_col='longitude')

2. To load Excel data:
   overlay.load_excel_data('path/to/file.xlsx', sheet_name=0)

3. To download Dryad data:
   - Visit: https://doi.org/10.5061/dryad.15dv41p6r
   - Download data files
   - Load them using load_csv_data() or load_excel_data()

4. To add custom points programmatically:
   points = [{'lat': 20.9, 'lon': -156.5, 'name': 'Site A'}]
   overlay.add_custom_points('My Data', points)

5. Generate visualizations:
   overlay.visualize_all()

For more information, see the Smith Lab Maui research:
https://seaweedecologylab.ucsd.edu/maui-research/
    """)
    
    print("=" * 70 + "\n")


if __name__ == '__main__':
    main()
