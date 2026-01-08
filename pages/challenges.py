import dash
import dash_bootstrap_components as dbc
import dash_ag_grid as dag
from dash import html, dcc, callback, Input, Output, State
from backend.openai_client import OpenAIClient

dash.register_page(__name__, path='/challenges', name="Challenges")

layout = dbc.Container([
    html.H1("Step 3: Technical Challenges", className="display-4 text-primary mb-4"),
    html.P("Identify specific technical hurdles for your selected sub-themes.", className="lead"),
    
    dbc.Button("Generate Challenges", id="btn-gen-challenges", color="danger", size="lg", className="mb-4"),
    
    dbc.Spinner(
        dag.AgGrid(
            id="challenges-grid",
            columnDefs=[
                {"field": "Sub-Theme", "headerName": "Sub-Theme", "filter": True},
                {"field": "title", "headerName": "Challenge Title", "checkboxSelection": True, "headerCheckboxSelection": True, "width": 300},
                {"field": "description", "headerName": "Description", "flex": 1, "wrapText": True, "autoHeight": True},
                {"field": "score", "headerName": "Score", "width": 100, "sortable": True}
            ],
            dashGridOptions={"rowSelection": "multiple", "domLayout": "autoHeight"},
            defaultColDef={"resizable": True, "sortable": True, "filter": True},
            style={"height": None, "width": "100%"},
            rowData=[]
        ),
        color="primary"
    ),
    
    html.Hr(),
    dbc.Button("Proceed to Deep Dive (Step 4)", id="btn-to-deep-dive", color="dark", size="lg", className="float-end mt-3"),
    
], className="py-5")

@callback(
    Output("session-store-v2", "data", allow_duplicate=True),
    Output("url", "href", allow_duplicate=True),
    Input("btn-to-deep-dive", "n_clicks"),
    State("challenges-grid", "selectedRows"),
    State("session-store-v2", "data"),
    prevent_initial_call=True
)
def go_to_deep_dive(n, selected_rows, session_data):
    if not n or not selected_rows:
        return dash.no_update, dash.no_update
    
    if session_data:
        session_data["selected_challenges"] = selected_rows
        return session_data, "/deep-dive"
    return dash.no_update, dash.no_update

# SYNCHRONOUS callback - no background
@callback(
    Output("challenges-grid", "rowData"),
    Input("btn-gen-challenges", "n_clicks"),
    State("session-store-v2", "data"),
    prevent_initial_call=True
)
def generate_challenges_action(n_clicks, session_data):
    if not n_clicks or not session_data or "subthemes" not in session_data:
        return []
    
    selected_subthemes = [st for st in session_data["subthemes"] if st.get("selected")]
    all_challenges = []
    
    client = OpenAIClient(simulation_mode=session_data.get("simulation_mode", False))
    
    for st in selected_subthemes:
        challenges = client.generate_challenges(
            subtheme_title=st["title"],
            inputs=session_data.get("inputs", {})
        )
        for c in challenges:
            c["Sub-Theme"] = st["title"]
            all_challenges.append(c)
            
    return all_challenges
