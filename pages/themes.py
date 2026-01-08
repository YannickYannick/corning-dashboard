import dash
import dash_bootstrap_components as dbc
from dash import html, dcc, callback, Input, Output, State, ALL
from dash.exceptions import PreventUpdate
from backend.openai_client import OpenAIClient

dash.register_page(__name__, path='/themes', name="Themes")

layout = dbc.Container([
    dcc.Store(id="themes-data-store"),  # Local store for the generated themes
    
    dbc.Row([
        dbc.Col([
            html.H2("Step 1: Generate Themes", className="text-primary"),
            html.P("Our AI is brainstorming high-level themes based on your criteria.", className="text-muted"),
            dbc.Button("Generate Themes", id="btn-generate-themes", color="success", className="mb-4"),
            dbc.Spinner(html.Div(id="themes-container"), color="primary"),
        ])
    ]),
    
    dbc.Row([
        dbc.Col([
            dbc.Button("Next: Select Sub-Themes", id="btn-next-subthemes", color="primary", className="mt-4", disabled=True)
        ], className="text-end")
    ])
], className="py-5")

@callback(
    Output("themes-container", "children"),
    Output("themes-data-store", "data"),
    Input("btn-generate-themes", "n_clicks"),
    State("session-store", "data"),
    prevent_initial_call=True
)
def generate_themes(n_clicks, session_data):
    if not session_data:
        return dbc.Alert("No session data found. Please go back to Home.", color="danger"), None

    client = OpenAIClient(simulation_mode=session_data.get("simulation_mode", False))
    themes = client.generate_themes(
        topic=session_data.get("topic"),
        persona=session_data.get("persona"),
        context_business=session_data.get("context")
    )
    
    if not themes:
        return dbc.Alert("Failed to generate themes. Please try again.", color="warning"), None
    
    # Create Cards for each theme
    cards = []
    for theme in themes:
        card = dbc.Col([
            dbc.Card([
                dbc.CardHeader(
                    dbc.Checkbox(
                        id={"type": "theme-checkbox", "index": theme["id"]},
                        label=theme["title"],
                        value=True, # Selected by default
                        className="fw-bold"
                    )
                ),
                dbc.CardBody(
                    html.P(theme["description"], className="card-text small")
                )
            ], className="h-100 shadow-sm")
        ], width=4, className="mb-4")
        cards.append(card)
        
    return dbc.Row(cards), themes


@callback(
    Output("btn-next-subthemes", "disabled"),
    Input({"type": "theme-checkbox", "index": ALL}, "value")
)
def enable_next_button(selected_values):
    # Enable button if at least one theme is selected
    if not selected_values:
        return True
    return not any(selected_values) # Returns False (Disabled=False) if any is True

@callback(
    Output("session-store", "data", allow_duplicate=True),
    Output("url", "href", allow_duplicate=True),
    Input("btn-next-subthemes", "n_clicks"),
    State("themes-data-store", "data"),
    State({"type": "theme-checkbox", "index": ALL}, "value"),
    State({"type": "theme-checkbox", "index": ALL}, "id"),
    State("session-store", "data"),
    prevent_initial_call=True
)
def go_to_subthemes(n_clicks, all_themes, checklist_values, checklist_ids, session_data):
    if not n_clicks:
        raise PreventUpdate
        
    # Filter only selected themes
    selected_themes = []
    for i, is_selected in enumerate(checklist_values):
        if is_selected:
            # Match the checkbox index to the theme ID basically by order or ID lookup
            # Since we generated them in order, we can map them back if careful.
            # Ideally we match by ID.
            theme_id = checklist_ids[i]['index']
            # Find the full theme object
            theme_obj = next((t for t in all_themes if t["id"] == theme_id), None)
            if theme_obj:
                selected_themes.append(theme_obj)
    
    # Update session
    session_data["themes"] = selected_themes
    
    # Navigate to next page (Subthemes - to be built)
    return session_data, "/subthemes" # For now this page doesn't exist, we will loop back or crash unless we build it.
