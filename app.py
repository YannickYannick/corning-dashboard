import dash
import dash_bootstrap_components as dbc
from dash import html, dcc, DiskcacheManager
import config
from backend.extensions import background_callback_manager

# Initialize Dash App
app = dash.Dash(
    __name__,
    use_pages=True,  # Enables multi-page support
    external_stylesheets=[dbc.themes.LUX], # Premium theme
    suppress_callback_exceptions=True,
    background_callback_manager=background_callback_manager
)
app.title = config.APP_TITLE

# Main Layout
app.layout = html.Div([
    # URL Location component for navigation
    dcc.Location(id='url', refresh=True),

    # Store for global session data
    dcc.Store(id='session-store-v2', storage_type='session'),
    
    # Navbar
    dbc.NavbarSimple(
        brand=config.APP_TITLE,
        brand_href="/",
        color="primary",
        dark=True,
    ),
    
    # Page Content
    dbc.Container(
        dash.page_container,
        fluid=True,
        className="py-3"
    )
])

if __name__ == "__main__":
    app.run(debug=config.DEBUG)
