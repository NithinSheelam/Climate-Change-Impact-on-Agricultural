try:
    import cartopy
    print("cartopy is installed")
except ImportError:
    print("cartopy is not installed")

try:
    import geopandas
    print("geopandas is installed")
except ImportError:
    print("geopandas is not installed")

try:
    import plotly
    print("plotly is installed")
except ImportError:
    print("plotly is not installed")

try:
    import folium
    print("folium is installed")
except ImportError:
    print("folium is not installed")

try:
    import mpl_toolkits.basemap
    print("basemap is installed")
except ImportError:
    print("basemap is not installed")
