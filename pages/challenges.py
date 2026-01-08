import dash
import dash_bootstrap_components as dbc
from dash import html, dcc, callback, Input, Output, State, dash_table
from dash.exceptions import PreventUpdate
import pandas as pd
from backend.openai_client import OpenAIClient

dash.register_page(__name__, path='/challenges', name="Challenges")

layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            html.H2("Step 3: Define Technical Challenges", className="text-primary"),
            html.P("Identifying specific technical hurdles for your selected sub-themes.", className="text-muted"),
            dbc.Button("Generate Challenges", id="btn-generate-challenges", color="success", className="mb-4"),
            
            html.Div([
                html.Label("Generation Progress:", className="mb-1"),
                dbc.Progress(id="challenges-progress", value=0, striped=True, animated=True, className="mb-3"),
            ], id="challenges-progress-container", style={"display": "none"}),
            
            dbc.Spinner(html.Div(id="challenges-container"), color="primary"),
        ])
    ])
], className="py-5")

@callback(
    Output("challenges-container", "children"),
    Input("btn-generate-challenges", "n_clicks"),
    State("session-store", "data"),
    background=True,
    running=[
        (Output("btn-generate-challenges", "disabled"), True, False),
        (Output("challenges-progress-container", "style"), {"display": "block"}, {"display": "none"}),
    ],
    progress=[Output("challenges-progress", "value"), Output("challenges-progress", "label")],
    prevent_initial_call=True
)
def generate_challenges(set_progress, n_clicks, session_data):
    if not session_data or not session_data.get("subthemes"):
        return dbc.Alert("No sub-themes selected. Please go back.", color="danger")

    client = OpenAIClient(simulation_mode=session_data.get("simulation_mode", False))
    selected_subthemes = session_data.get("subthemes", [])
    total = len(selected_subthemes)
    
    all_challenges = []
    
    for i, st in enumerate(selected_subthemes):
        # Update progress
        progress_val = int((i / total) * 100)
        set_progress((str(progress_val), f"Processing sub-theme {i+1}/{total}: {st['title']}"))
        
        challenges = client.generate_challenges(
            subtheme_title=st["title"],
            subtheme_description=st["description"]
        )
        for c in challenges:
            c["Sub-Theme"] = st["title"]
            all_challenges.append(c)
            
    set_progress(("100", "Completed!"))
            
    if not all_challenges:
         return dbc.Alert("No challenges generated.", color="warning")

    # Create a nice DataTable
    df = pd.DataFrame(all_challenges)
    
    # Reorder columns for display
    if "title" in df.columns:
        cols = ["Sub-Theme", "title", "description", "score"]
        df = df[cols]
    
    table = dash_table.DataTable(
        data=df.to_dict('records'),
        columns=[{"name": i, "id": i} for i in df.columns],
        style_cell={'textAlign': 'left', 'padding': '10px'},
        style_header={
            'backgroundColor': 'rgb(230, 230, 230)',
            'fontWeight': 'bold'
        },
        style_data={
            'whiteSpace': 'normal',
            'height': 'auto',
        },
        sort_action="native",
        export_format="xlsx",
    )
    
    return html.Div([
        html.H4(f"Generated {len(all_challenges)} Challenges", className="mb-3"),
        table
    ])
