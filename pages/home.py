import dash
import dash_bootstrap_components as dbc
from dash import html, dcc, callback, Input, Output, State
from dash.exceptions import PreventUpdate

dash.register_page(__name__, path='/', name="Configuration")

layout = dbc.Container([
    dbc.Row([
        dbc.Col([
            html.H1("Innovation Brainstorming", className="display-4 text-primary"),
            html.P("Configure your session to start generating ideas.", className="lead"),
            html.Hr(),
        ], width=12)
    ]),
    
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardHeader([
                    html.Div("Session Context", className="d-inline-block"),
                    html.Div([
                         dbc.Button("Load Preset", id="btn-open-load-modal", color="link", size="sm"),
                         dbc.Button("Save Preset", id="btn-open-save-modal", color="link", size="sm"),
                    ], className="float-end")
                ]),
                dbc.CardBody([
                    html.Div([
                        dbc.Label("Simulation Mode (No API)", html_for="simulation-mode-switch", className="fw-bold me-2"),
                        dbc.Switch(id="simulation-mode-switch", value=False, className="d-inline-block"),
                    ], className="mb-3 p-2 bg-light rounded d-flex align-items-center"),

                    html.Label("Main Topic", className="fw-bold"),
                    dbc.Input(id="config-topic", placeholder="e.g. Sustainability, Optical Fiber...", value="Sustainability", className="mb-3"),
                    
                    html.Label("Persona / Role", className="fw-bold"),
                    dbc.Textarea(id="config-persona", placeholder="Describe the AI's role...", value="I am an engineer working for Corning for 15 years.", className="mb-3", style={"height": "100px"}),
                    
                    html.Label("Business Context", className="fw-bold"),
                    dbc.Textarea(id="config-context", placeholder="Why are we doing this?", value="Looking for new sustainability subjects that Corning can work on.", className="mb-3"),
                    
                    html.Label("Upload Context Documents (PDF/TXT)", className="fw-bold"),
                    dcc.Upload(
                        id='upload-data',
                        children=html.Div([
                            'Drag and Drop or ',
                            html.A('Select Files')
                        ]),
                        style={
                            'width': '100%',
                            'height': '60px',
                            'lineHeight': '60px',
                            'borderWidth': '1px',
                            'borderStyle': 'dashed',
                            'borderRadius': '5px',
                            'textAlign': 'center',
                            'marginBottom': '20px'
                        },
                        multiple=False # Single file for simplicity first
                    ),
                    html.Div(id='output-file-upload', className="mb-3 text-success small"),
                    
                    html.Hr(),
                    
                    dbc.Button("Start Brainstorming", id="btn-start", color="primary", size="lg", className="w-100")
                ])
            ], className="shadow-sm")
        ], width={"size": 6, "offset": 3})
    ]),
    
    # Save Modal
    dbc.Modal([
        dbc.ModalHeader("Save Current Configuration"),
        dbc.ModalBody([
            dbc.Label("Name"),
            dbc.Input(id="input-save-name", placeholder="e.g. My Custom Scenario"),
        ]),
        dbc.ModalFooter([
            dbc.Button("Cancel", id="btn-cancel-save", className="ms-auto", n_clicks=0),
            dbc.Button("Save", id="btn-confirm-save", color="primary", n_clicks=0),
        ])
    ], id="modal-save", is_open=False),

    # Load Modal
    dbc.Modal([
        dbc.ModalHeader("Load Configuration"),
        dbc.ModalBody([
            dbc.Label("Select a Preset"),
            dcc.Dropdown(id="dropdown-load-prompt", placeholder="Select a preset..."),
        ]),
        dbc.ModalFooter([
            dbc.Button("Cancel", id="btn-cancel-load", className="ms-auto", n_clicks=0),
            dbc.Button("Load", id="btn-confirm-load", color="primary", n_clicks=0),
        ])
    ], id="modal-load", is_open=False),
    
], className="py-5")

from backend.utils import parse_uploaded_file
from backend.prompt_manager import PromptManager

# Callbacks for Modals
@callback(
    Output("modal-save", "is_open"),
    Input("btn-open-save-modal", "n_clicks"),
    Input("btn-cancel-save", "n_clicks"),
    Input("btn-confirm-save", "n_clicks"),
    State("modal-save", "is_open"),
    prevent_initial_call=True
)
def toggle_save_modal(n1, n2, n3, is_open):
    return not is_open

@callback(
    Output("modal-load", "is_open"),
    Input("btn-open-load-modal", "n_clicks"),
    Input("btn-cancel-load", "n_clicks"),
    Input("btn-confirm-load", "n_clicks"),
    State("modal-load", "is_open"),
    prevent_initial_call=True
)
def toggle_load_modal(n1, n2, n3, is_open):
    return not is_open

# Callback to Load Options
@callback(
    Output("dropdown-load-prompt", "options"),
    Input("btn-open-load-modal", "n_clicks"),
    prevent_initial_call=True
)
def update_load_options(n):
    pm = PromptManager()
    prompts = pm.load_all()
    return [{"label": k, "value": k} for k in prompts.keys()]

# Callback to Save
@callback(
    Output("input-save-name", "value"), # Clear input
    Input("btn-confirm-save", "n_clicks"),
    State("input-save-name", "value"),
    State("config-topic", "value"),
    State("config-persona", "value"),
    State("config-context", "value"),
    prevent_initial_call=True
)
def save_prompt(n, name, topic, persona, context):
    if n and name:
        pm = PromptManager()
        pm.save_prompt(name, topic, persona, context)
    return ""

# Callback to Load
@callback(
    Output("config-topic", "value"),
    Output("config-persona", "value"),
    Output("config-context", "value"),
    Input("btn-confirm-load", "n_clicks"),
    State("dropdown-load-prompt", "value"),
    prevent_initial_call=True
)
def load_prompt(n, selected_name):
    if n and selected_name:
        pm = PromptManager()
        prompts = pm.load_all()
        data = prompts.get(selected_name, {})
        return data.get("topic", ""), data.get("persona", ""), data.get("context", "")
    return dash.no_update, dash.no_update, dash.no_update

@callback(
    Output("session-store", "data"),
    Output("url", "href"),
    Output("output-file-upload", "children"),
    Input("btn-start", "n_clicks"),
    Input("upload-data", "contents"),
    State("upload-data", "filename"),
    State("config-topic", "value"),
    State("config-persona", "value"),
    State("config-context", "value"),
    State("simulation-mode-switch", "value"),
    prevent_initial_call=True
)
def start_session_or_upload(n_clicks, upload_contents, upload_filename, topic, persona, context, sim_mode):
    ctx = dash.callback_context
    if not ctx.triggered:
        raise PreventUpdate

    trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    # Handle File Upload Display
    if trigger_id == 'upload-data':
        if upload_filename:
            return dash.no_update, dash.no_update, f"File loaded: {upload_filename}"
        return dash.no_update, dash.no_update, ""

    # Handle Start Button
    if trigger_id == 'btn-start':
        if not n_clicks:
            raise PreventUpdate
        
        # Process file if exists
        extra_context = ""
        if upload_contents:
            extra_context = parse_uploaded_file(upload_contents, upload_filename)
            # Truncate if too long to avoid token limit issues in prototype
            if len(extra_context) > 10000: 
                extra_context = extra_context[:10000] + "...(truncated)"
        
        # Init session data
        session_data = {
            "topic": topic,
            "persona": persona,
            "context": context + f"\n\n[Additional Document Context]:\n{extra_context}",
            "simulation_mode": sim_mode,
            "themes": [] 
        }
        
        return session_data, "/themes", dash.no_update
    
    return dash.no_update, dash.no_update, dash.no_update
