import pandas as pd
import zipfile
import io
import os
from datetime import datetime

class ExportManager:
    def generate_zip_buffer(self, session_data):
        """
        Generates a ZIP file in memory containing:
        1. Corning_Analysis_Report.xlsx
        2. Source_Files/ (simulated or real if paths existed)
        """
        # 1. Prepare Data for Excel
        results_rows = []
        
        # We need to traverse the challenges that have "deep dive" analysis
        # Assuming session_data["selected_challenges"] contains the analysis results
        # NOTE: In reality, we need to store the Deep Dive results back into session_data.
        # Currently page/deep_dive.py just displays them. We should probably update deep_dive.py
        # to store results first. For now, let's assume session_data has a "deep_dive_results" key.
        
        deep_dive_results = session_data.get("deep_dive_results", [])
        
        for item in deep_dive_results:
            # Flatten structure
            # Challenge info
            c = item.get("challenge", {})
            tech = item.get("analysis", {}).get("tech_analysis", {})
            biz = item.get("analysis", {}).get("biz_analysis", {})
            
            row = {
                "ID": c.get("id"),
                "Theme": c.get("Theme", "N/A"), # Assuming we carried this over
                "Sub-theme": c.get("Sub-Theme", "N/A"),
                "Problematic": c.get("title"),
                "Description Problematic": c.get("description"),
                
                # Tech
                "Tech - What for Corning? (Summary)": tech.get("summary"),
                "Tech - What for Corning? (Short Version)": tech.get("short_version"),
                "Tech - What for Corning? (Extended Version)": tech.get("extended_version"),
                "Tech - Technical Score": tech.get("score"),
                
                # Biz
                "Biz - What for Corning? (Summary)": biz.get("summary"),
                "Biz - What for Corning? (Short Version)": biz.get("short_version"),
                "Biz - What for Corning? (Extended Version)": biz.get("extended_version"),
                "Biz - Business Score": biz.get("score")
            }
            results_rows.append(row)
            
        df = pd.DataFrame(results_rows)
        
        # 2. Create Excel in Memory
        excel_buffer = io.BytesIO()
        with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Deep Dive Analysis')
        excel_buffer.seek(0)
        
        # 3. Create ZIP in Memory
        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            # Add Excel
            zip_file.writestr('Corning_Analysis_Report.xlsx', excel_buffer.getvalue())
            
            # Add Source Context Files (Text content as .txt since we don't have original paths perfectly preserved for read access in this env)
            inputs = session_data.get("inputs", {})
            zip_file.writestr('Source_Files/1_Global_Tech.txt', inputs.get("global_tech", ""))
            zip_file.writestr('Source_Files/2_Corning_Tech.txt', inputs.get("corning_tech", ""))
            zip_file.writestr('Source_Files/3_Global_Biz.txt', inputs.get("global_biz", ""))
            zip_file.writestr('Source_Files/4_Corning_Biz.txt', inputs.get("corning_biz", ""))
            
        zip_buffer.seek(0)
        return zip_buffer
