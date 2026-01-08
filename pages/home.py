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
                    html.Div("Configuration V2.0 - Context Matrix", className="d-inline-block fw-bold"),
                    html.Div([
                         dbc.Button("Load Preset", id="btn-open-load-modal", color="link", size="sm"),
                         dbc.Button("Save Preset", id="btn-open-save-modal", color="link", size="sm"),
                    ], className="float-end")
                ]),
                dbc.CardBody([
                    # Global Controls
                    dbc.Row([
                        dbc.Col([
                            html.Label("Main Topic", className="fw-bold"),
                            dbc.Input(id="config-topic", placeholder="e.g. Sustainability", value="Sustainability", className="mb-2"),
                        ], width=6),
                        dbc.Col([
                             html.Div([
                                dbc.Label("Simulation Mode", className="fw-bold me-2"),
                                dbc.Switch(id="simulation-mode-switch", value=False, className="d-inline-block"),
                            ], className="mt-4"),
                        ], width=6)
                    ], className="mb-4"),

                    html.Hr(),
                    html.H5("The 2x2 Context Matrix", className="text-center mb-4 text-primary"),

                    # Row 1: Technical
                    dbc.Row([
                        # Quadrant 1: Global Tech
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader("1. Global / Technical", className="bg-light fw-bold small"),
                                dbc.CardBody([
                                    dbc.Textarea(id="ctx-global-tech", placeholder="Emerging trends, academic papers...", style={"height": "100px"}, className="mb-2"),
                                    dcc.Upload(id='up-global-tech', children=html.Div(['Drop PDF/TXT']), style={'borderStyle': 'dashed', 'height': '40px', 'lineHeight': '40px', 'textAlign': 'center', 'fontSize': '12px'}),
                                    html.Div(id='out-global-tech', className="text-success small")
                                ], className="p-2")
                            ])
                        ], width=6),
                        
                        # Quadrant 2: Corning Tech
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader("2. Corning / Technical", className="bg-light fw-bold small"),
                                dbc.CardBody([
                                    dbc.Textarea(id="ctx-corning-tech", placeholder="Internal patents, capabilities...", style={"height": "100px"}, className="mb-2"),
                                    dcc.Upload(id='up-corning-tech', children=html.Div(['Drop PDF/TXT']), style={'borderStyle': 'dashed', 'height': '40px', 'lineHeight': '40px', 'textAlign': 'center', 'fontSize': '12px'}),
                                    html.Div(id='out-corning-tech', className="text-success small")
                                ], className="p-2")
                            ])
                        ], width=6),
                    ], className="mb-3"),

                    # Row 2: Business
                    dbc.Row([
                        # Quadrant 3: Global Biz
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader("3. Global / Business", className="bg-light fw-bold small"),
                                dbc.CardBody([
                                    dbc.Textarea(id="ctx-global-biz", placeholder="Market analysis, competitors...", style={"height": "100px"}, className="mb-2"),
                                    dcc.Upload(id='up-global-biz', children=html.Div(['Drop PDF/TXT']), style={'borderStyle': 'dashed', 'height': '40px', 'lineHeight': '40px', 'textAlign': 'center', 'fontSize': '12px'}),
                                    html.Div(id='out-global-biz', className="text-success small")
                                ], className="p-2")
                            ])
                        ], width=6),
                        
                        # Quadrant 4: Corning Biz
                        dbc.Col([
                            dbc.Card([
                                dbc.CardHeader("4. Corning / Business", className="bg-light fw-bold small"),
                                dbc.CardBody([
                                    dbc.Textarea(id="ctx-corning-biz", placeholder="Strategy, ROI targets...", style={"height": "100px"}, className="mb-2"),
                                    dcc.Upload(id='up-corning-biz', children=html.Div(['Drop PDF/TXT']), style={'borderStyle': 'dashed', 'height': '40px', 'lineHeight': '40px', 'textAlign': 'center', 'fontSize': '12px'}),
                                    html.Div(id='out-corning-biz', className="text-success small")
                                ], className="p-2")
                            ])
                        ], width=6),
                    ], className="mb-4"),
                    
                    dbc.Button("Start Brainstorming V2", id="btn-start", color="primary", size="lg", className="w-100")
                ])
            ], className="shadow-sm", style={"maxWidth": "1000px", "margin": "0 auto"})
        ], width=12)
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
    Output("session-store-v2", "data"),
    Output("url", "href"),
    Output("out-global-tech", "children"),
    Output("out-corning-tech", "children"),
    Output("out-global-biz", "children"),
    Output("out-corning-biz", "children"),
    Input("btn-start", "n_clicks"),
    Input("up-global-tech", "contents"), State("up-global-tech", "filename"),
    Input("up-corning-tech", "contents"), State("up-corning-tech", "filename"),
    Input("up-global-biz", "contents"), State("up-global-biz", "filename"),
    Input("up-corning-biz", "contents"), State("up-corning-biz", "filename"),
    State("config-topic", "value"),
    State("ctx-global-tech", "value"),
    State("ctx-corning-tech", "value"),
    State("ctx-global-biz", "value"),
    State("ctx-corning-biz", "value"),
    State("simulation-mode-switch", "value"),
    prevent_initial_call=True
)
def start_session_v2(n_clicks, 
                     ugt_c, ugt_f, uct_c, uct_f, ugb_c, ugb_f, ucb_c, ucb_f,
                     topic, cgt, cct, cgb, ccb, sim_mode):
    ctx = dash.callback_context
    if not ctx.triggered:
        raise PreventUpdate

    trigger_id = ctx.triggered[0]['prop_id'].split('.')[0]
    
    # Handle File Upload Displays
    if trigger_id == 'up-global-tech': return dash.no_update, dash.no_update, (f"Loaded: {ugt_f}" if ugt_f else ""), dash.no_update, dash.no_update, dash.no_update
    if trigger_id == 'up-corning-tech': return dash.no_update, dash.no_update, dash.no_update, (f"Loaded: {uct_f}" if uct_f else ""), dash.no_update, dash.no_update
    if trigger_id == 'up-global-biz': return dash.no_update, dash.no_update, dash.no_update, dash.no_update, (f"Loaded: {ugb_f}" if ugb_f else ""), dash.no_update
    if trigger_id == 'up-corning-biz': return dash.no_update, dash.no_update, dash.no_update, dash.no_update, dash.no_update, (f"Loaded: {ucb_f}" if ucb_f else "")

    # Handle Start Button
    if trigger_id == 'btn-start':
        if not n_clicks:
            raise PreventUpdate
        
        # Helper to process text + file
        def combine_context(text_val, file_content, file_name):
            final_text = text_val or ""
            if file_content:
                extracted = parse_uploaded_file(file_content, file_name)
                # Truncate
                if len(extracted) > 5000: extracted = extracted[:5000] + "..."
                final_text += f"\n\n[FILE: {file_name}]\n{extracted}"
            return final_text

        # Init session data with V2 Structure
        session_data = {
            "version": "2.0",
            "topic": topic,
            "simulation_mode": sim_mode,
            "inputs": {
                "global_tech": combine_context(cgt, ugt_c, ugt_f),
                "corning_tech": combine_context(cct, uct_c, uct_f),
                "global_biz": combine_context(cgb, ugb_c, ugb_f),
                "corning_biz": combine_context(ccb, ucb_c, ucb_f),
            },
            "themes": [] 
        }
        
        return session_data, "/themes", dash.no_update, dash.no_update, dash.no_update, dash.no_update
    
    return dash.no_update, dash.no_update, dash.no_update, dash.no_update, dash.no_update, dash.no_update
