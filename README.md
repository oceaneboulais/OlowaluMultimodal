# Maui PACIOOS/Smith Lab Data Overlay Visualization

A robust Python tool for visualizing coral reef monitoring data around Maui Island, overlaying custom datasets on known PACIOOS/Smith Lab monitoring sites.

## Features

✅ **Multiple Data Source Support**
- CSV files
- Excel spreadsheets (.xlsx, .xls)
- Custom data points (programmatic)
- Dryad repository integration (manual download + load)

✅ **Dual Visualization Modes**
- Interactive HTML maps with Folium (clickable markers, layers, zoom)
- Static high-res plots (PNG, PDF) with Matplotlib

✅ **Pre-loaded Monitoring Sites**
- 11 Smith Lab monitoring sites around Maui
- Sites from McCarthy et al. 2025 study
- Includes: Honolua Bay, Kahekili, Mala Wharf, Olowalu, Molokini, and more

✅ **Robust Error Handling**
- Graceful failure for missing files
- Data validation
- Clear error messages

## Quick Start

### 1. Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Or install individually:
pip install pandas numpy folium matplotlib openpyxl requests
```

### 2. Run with Sample Data

```bash
python maui_overlay_visualization.py
```

This generates demo visualizations with sample data points.

### 3. Use with Your Own Data

#### Option A: CSV Files

```python
from maui_overlay_visualization import MauiDataOverlay

overlay = MauiDataOverlay(output_dir='./my_outputs')

# Load your CSV (specify latitude and longitude column names)
overlay.load_csv_data('coral_data.csv', lat_col='latitude', lon_col='longitude', name='Coral Survey 2024')

# Generate visualizations
overlay.visualize_all()
```

#### Option B: Excel Files

```python
# Load Excel file
overlay.load_excel_data('reef_data.xlsx', sheet_name='Sheet1', lat_col='lat', lon_col='lon')
overlay.visualize_all()
```

#### Option C: Custom Points

```python
# Add points programmatically
custom_points = [
    {'lat': 20.9, 'lon': -156.5, 'site': 'North Site', 'depth': 10},
    {'lat': 20.7, 'lon': -156.6, 'site': 'South Site', 'depth': 15}
]
overlay.add_custom_points('Field Study 2024', custom_points)
overlay.visualize_all()
```

#### Option D: Multiple Datasets

```python
overlay = MauiDataOverlay()

# Load multiple sources
overlay.load_csv_data('benthic_2023.csv', lat_col='latitude', lon_col='longitude')
overlay.load_csv_data('benthic_2024.csv', lat_col='latitude', lon_col='longitude')
overlay.load_excel_data('rugosity_data.xlsx', sheet_name=0)

# All datasets will be overlaid with different colors
overlay.visualize_all()
```

## Expected Data Format

Your CSV/Excel files should have at minimum:
- **Latitude column** (e.g., 'latitude', 'lat', 'Latitude')
- **Longitude column** (e.g., 'longitude', 'lon', 'Longitude')

Example CSV:
```csv
latitude,longitude,coral_cover,rugosity,date
20.9442,-156.6889,35.2,1.45,2024-01-15
20.8122,-156.6264,28.7,1.32,2024-01-16
```

Additional columns are automatically included in the popup information.

## Output Files

The script generates:

1. **maui_interactive_map.html** - Interactive web map
   - Click markers for detailed popup info
   - Toggle layers on/off
   - Multiple basemap options
   - Minimap, fullscreen, measurement tools

2. **maui_static_map.png** - High-resolution static image (300 DPI)

3. **maui_static_map.pdf** - Vector format for publications

4. **summary_report.txt** - Text summary of all loaded data

## Monitoring Sites Included

The script includes these pre-loaded Smith Lab monitoring sites:

| Site Name | Latitude | Longitude | In Study |
|-----------|----------|-----------|----------|
| Honolua Bay | 21.0151 | -156.6389 | ✓ |
| Kahekili | 20.9442 | -156.6889 | ✓ |
| Mala Wharf | 20.8936 | -156.6836 | ✓ |
| Olowalu | 20.8122 | -156.6264 | ✓ |
| Coral Gardens | 20.7369 | -156.4458 | ✓ |
| Molokini North | 20.6333 | -156.4958 | ✓ |
| Molokini Back | 20.6264 | -156.4994 | ✓ |
| Makena Landing | 20.6450 | -156.4411 | ✓ |
| Wailea Point | 20.6850 | -156.4431 | ✓ |
| McGregor Point | 20.7922 | -156.5708 | - |
| Honokohau | 21.0167 | -156.6000 | - |

## Dryad Repository Data

To use data from the Smith Lab Dryad repository:

1. Visit https://doi.org/10.5061/dryad.15dv41p6r
2. Download the data files
3. Load them using the appropriate method:

```python
overlay.load_csv_data('downloaded_data.csv', lat_col='latitude', lon_col='longitude')
```

## Advanced Usage

### Customize Map Center and Zoom

```python
overlay.MAUI_CENTER = [20.8, -156.3]  # [lat, lon]
```

### Add Your Own Monitoring Sites

```python
overlay.MONITORING_SITES['New Site'] = {
    'lat': 20.95, 
    'lon': -156.62, 
    'included': True
}
overlay.monitoring_df = overlay._create_monitoring_dataframe()
```

### Generate Only One Visualization Type

```python
# Just interactive map
overlay.create_interactive_map('my_map.html')

# Just static plot
overlay.create_static_plot('my_plot.png', dpi=600, figsize=(20, 15))
```

## Troubleshooting

**Issue**: Coordinates not showing up
- Check that lat/lon column names match your specification
- Verify coordinates are in decimal degrees (not DMS format)
- Ensure coordinates are around Maui (lat: ~20-21, lon: ~-156 to -157)

**Issue**: "Module not found" error
- Run: `pip install -r requirements.txt`

**Issue**: Interactive map not opening
- The .html file needs to be opened in a web browser
- Default location: `./maui_visualizations/maui_interactive_map.html`

## Citation

If using Smith Lab data, please cite:
- McCarthy et al. 2025 (see https://seaweedecologylab.ucsd.edu/maui-research/)
- Data repository: https://doi.org/10.5061/dryad.15dv41p6r

## Contact

For Smith Lab data questions:
- Dr. Orion McCarthy: omccarth@ucsd.edu  
- Dr. Jennifer Smith: jes013@ucsd.edu

## License

This script is provided as-is for research and educational purposes.
