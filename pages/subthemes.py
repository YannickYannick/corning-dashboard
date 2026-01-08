import dash
import dash_bootstrap_components as dbc
from dash import html, dcc, callback, Input, Output, State, ALL
from dash.exceptions import PreventUpdate
from backend.openai_client import OpenAIClient

dash.register_page(__name__, path='/subthemes', name="Sub-Themes")

layout = dbc.Container([
    dcc.Store(id="subthemes-data-store"),
    
    dbc.Row([
        dbc.Col([
            html.H2("Step 2: Define Sub-Themes", className="text-primary"),
            html.P("We are now digging deeper into your selected themes.", className="text-muted"),
            dbc.Button("Generate Sub-Themes", id="btn-generate-subthemes", color="success", className="mb-4"),
            
            dbc.Spinner(html.Div(id="subthemes-container"), color="primary"),
        ])
    ]),
    
    dbc.Row([
        dbc.Col([
            dbc.Button("Next: Identify Challenges", id="btn-next-challenges", color="primary", className="mt-4", disabled=True)
        ], className="text-end")
    ])
], className="py-5")

# SYNCHRONOUS callback - no more background processing
@callback(
    Output("subthemes-container", "children"),
    Output("subthemes-data-store", "data"),
    Input("btn-generate-subthemes", "n_clicks"),
    State("session-store-v2", "data"),
    prevent_initial_call=True
)
def generate_subthemes(n_clicks, session_data):
    if not session_data or not session_data.get("themes"):
        return dbc.Alert("No themes selected. Please go back.", color="danger"), None

    client = OpenAIClient(simulation_mode=session_data.get("simulation_mode", False))
    selected_themes = session_data.get("themes", [])
    
    all_subthemes = []
    accordion_items = []
    
    for theme in selected_themes:
        subthemes = client.generate_subthemes(
            theme_title=theme["title"],
            inputs=session_data.get("inputs", {})
        )
        
        # Add parent context
        for st in subthemes:
            st["parent_theme"] = theme["title"]
            st["parent_theme_id"] = theme["id"]
        
        all_subthemes.extend(subthemes)
        
        # Build UI
        subtheme_checks = [
            dbc.Checkbox(
                id={"type": "subtheme-checkbox", "index": f"{theme['id']}-{st['id']}"},
                label=f"{st['title']} - {st['description']}",
                value=True,
                className="mb-2"
            ) for st in subthemes
        ]
        
        accordion_items.append(
            dbc.AccordionItem(
                html.Div(subtheme_checks),
                title=f"{theme['title']} ({len(subthemes)} ideas)"
            )
        )
    
    return dbc.Accordion(accordion_items, start_collapsed=False), all_subthemes

@callback(
    Output("session-store-v2", "data", allow_duplicate=True),
    Output("url", "href", allow_duplicate=True),
    Input("btn-next-challenges", "n_clicks"),
    State("subthemes-data-store", "data"),
    State({"type": "subtheme-checkbox", "index": ALL}, "value"),
    State("session-store-v2", "data"),
    prevent_initial_call=True
)
def go_to_challenges(n_clicks, all_loaded_subthemes, checklist_values, session_data):
    if not n_clicks:
        raise PreventUpdate
    
    selected_subthemes_list = []
    
    for i, is_selected in enumerate(checklist_values):
        if is_selected and i < len(all_loaded_subthemes):
            st = all_loaded_subthemes[i].copy()
            st["selected"] = True
            selected_subthemes_list.append(st)
    
    session_data["subthemes"] = selected_subthemes_list
    return session_data, "/challenges"

@callback(
    Output("btn-next-challenges", "disabled"),
    Input("subthemes-container", "children")
)
def enable_button(children):
    return False if children else True
