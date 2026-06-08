import plotly.graph_objects as go
import io
try:
    fig = go.Figure(go.Scattergeo())
    img_bytes = fig.to_image(format="png")
    print("KALEIDO_WORKING")
except Exception as e:
    print(f"KALEIDO_ERROR: {e}")
