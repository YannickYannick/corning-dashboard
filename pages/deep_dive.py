import dash
import dash_bootstrap_components as dbc
from dash import html, dcc, callback, Input, Output, State
from backend.openai_client import OpenAIClient
from backend.export_manager import ExportManager
import time

dash.register_page(__name__, path='/deep-dive', name="Deep Dive")

layout = dbc.Container([
    html.H1("Step 4: The Deep Dive", className="display-4 text-primary mb-4"),
    html.P("Dual-Core Analysis (CTO vs Strategy) for your selected challenges.", className="lead"),
    
    dbc.Row([
        dbc.Col(dbc.Button("Run Deep Dive Analysis", id="btn-run-deep-dive", color="success", size="lg", className="w-100"), width=8),
        dbc.Col(dbc.Button("Download ZIP Report", id="btn-download-export", color="dark", size="lg", className="w-100", disabled=True), width=4),
    ], className="mb-4"),
    
    dcc.Download(id="download-zip"),
    dbc.Spinner(html.Div(id="deep-dive-results"), color="primary"),
    
], className="py-5")

# SYNCHRONOUS callback - no background
@callback(
    Output("deep-dive-results", "children"),
    Output("btn-download-export", "disabled"),
    Output("session-store-v2", "data", allow_duplicate=True),
    Input("btn-run-deep-dive", "n_clicks"),
    State("session-store-v2", "data"),
    prevent_initial_call=True
)
def run_deep_dive_logic(n, session_data):
    if not n or not session_data:
        return html.Div("No session data.", className="text-muted"), True, dash.no_update
    
    selected_challenges = session_data.get("selected_challenges", []) 
    if not selected_challenges:
        return dbc.Alert("No challenges selected in Step 3!", color="warning"), True, dash.no_update

    client = OpenAIClient(simulation_mode=session_data.get("simulation_mode", False))
    deep_dive_data = []
    results_html = []

    for chall in selected_challenges:
        analysis = client.generate_deep_dive(chall, session_data.get("inputs", {}))
        
        deep_dive_data.append({
            "challenge": chall,
            "analysis": analysis
        })
        
        # Build UI
        card = dbc.Card([
            dbc.CardHeader(html.H3(chall['title'], className="m-0")),
            dbc.CardBody([
                dbc.Row([
                    dbc.Col([
                        html.H5("🛠️ CTO Analysis", className="text-danger"),
                        html.P(html.B(analysis['tech_analysis']['summary'])),
                        html.Hr(),
                        dcc.Markdown(analysis['tech_analysis']['short_version']),
                        dbc.Badge(f"Tech Score: {analysis['tech_analysis']['score']}/10", color="danger", className="p-2")
                    ], width=6, style={"borderRight": "1px solid #ddd"}),
                    
                    dbc.Col([
                        html.H5("💼 Strategy Analysis", className="text-success"),
                        html.P(html.B(analysis['biz_analysis']['summary'])),
                        html.Hr(),
                        dcc.Markdown(analysis['biz_analysis']['short_version']),
                        dbc.Badge(f"Biz Score: {analysis['biz_analysis']['score']}/10", color="success", className="p-2")
                    ], width=6),
                ]),
                html.Hr(),
                dbc.Accordion([
                    dbc.AccordionItem(analysis['tech_analysis']['extended_version'], title="See CTO's Full Report"),
                    dbc.AccordionItem(analysis['biz_analysis']['extended_version'], title="See PM's Full Report"),
                ], start_collapsed=True)
            ])
        ], className="mb-5 shadow")
        
        results_html.append(card)
    
    # Save to session for export
    session_data["deep_dive_results"] = deep_dive_data
    
    return results_html, False, session_data

@callback(
    Output("download-zip", "data"),
    Input("btn-download-export", "n_clicks"),
    State("session-store-v2", "data"),
    prevent_initial_call=True
)
def download_report(n, session_data):
    if not n or not session_data:
        return dash.no_update
        
    exporter = ExportManager()
    zip_buf = exporter.generate_zip_buffer(session_data)
    
    import base64
    timestamp = time.strftime("%Y%m%d-%H%M%S")
    content_base64 = base64.b64encode(zip_buf.getvalue()).decode('ascii')
    return dict(content=content_base64, filename=f"Corning_Brainstorm_Report_{timestamp}.zip", type="application/zip", base64=True)
