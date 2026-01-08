import os
import json
import httpx
import ssl
from openai import AzureOpenAI
import config
import time

class OpenAIClient:
    def __init__(self, simulation_mode=False):
        self.simulation_mode = simulation_mode
        self.model = config.AZURE_OPENAI_MODEL
        
        if not self.simulation_mode:
            # Handle SSL context for corporate environments
            context = ssl.create_default_context()
            context.load_default_certs(ssl.Purpose.SERVER_AUTH)
            verify = context
            
            http_client = httpx.Client(http2=True, verify=verify)
            
            self.client = AzureOpenAI(
                api_key=config.AZURE_OPENAI_KEY,
                base_url=f"{config.AZURE_OPENAI_BASE}/openai",
                api_version=config.AZURE_OPENAI_API_VERSION,
                http_client=http_client
            )

    def generate_themes(self, topic, inputs):
        """
        Generates innovation themes using the 2x2 Context Matrix.
        inputs: dict containing 'global_tech', 'corning_tech', 'global_biz', 'corning_biz'
        """
        if self.simulation_mode:
            time.sleep(1) # Simulate network delay
            return [
                {"id": 1, "title": "Circular Economy in Glass", "description": "Developing fully recyclable glass lifecycles."},
                {"id": 2, "title": "Low-Energy Melting", "description": "New furnace technologies to reduce energy by 50%."},
                {"id": 3, "title": "Bio-Inspired Materials", "description": "Mimicking nature for stronger, lighter ceramics."},
                {"id": 4, "title": "Smart Surfaces", "description": "Glass that reacts to environmental changes automatically."},
                {"id": 5, "title": "Carbon Capture Integration", "description": "Direct air capture integrated into manufacturing plants."}
            ]

        prompt = f"""
        # INSTRUCTION
        Identify 10 innovation themes where Corning's expertise can solve emerging global problems related to: "{topic}".
        
        # CONTEXT MATRIX
        1. GLOBAL TECH TRENDS:
        {inputs.get('global_tech', 'N/A')}
        
        2. CORNING TECH CAPABILITIES:
        {inputs.get('corning_tech', 'N/A')}
        
        3. GLOBAL MARKET TRENDS:
        {inputs.get('global_biz', 'N/A')}
        
        4. CORNING BUSINESS STRATEGY:
        {inputs.get('corning_biz', 'N/A')}

        # TASK
        Synthesize these 4 inputs. Look for intersections between Global Trends and Corning Capabilities.
        
        IMPORTANT: Output valid JSON.
        Structure:
        {{
            "themes": [
                {{"id": 1, "title": "Theme Title", "description": "Theme Description"}},
                ...
            ]
        }}
        """

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful innovation assistant designed to output JSON."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.7
            )
            
            raw_content = response.choices[0].message.content
            data = json.loads(raw_content)
            return data.get("themes", [])
            
        except Exception as e:
            print(f"Error generating themes: {e}")
            return []

    def generate_subthemes(self, theme_title, inputs):
        """
        Generates subthemes focusing on Technology Clusters.
        Uses Theme + Global Tech + Corning Tech.
        """
        if self.simulation_mode:
            time.sleep(1)
            return [
                 {"id": 1, "title": f"Advanced {theme_title} Coating", "description": "Nanotech coatings for durability."},
                 {"id": 2, "title": f"{theme_title} Process Optimization", "description": "AI-driven manufacturing adjustments."},
                 {"id": 3, "title": "Sustainable Raw Materials", "description": "Replacing rare earth elements."}
            ]

        prompt = f"""
        # INSTRUCTION
        Drill down into the innovation theme: "{theme_title}".
        Identify 5 specific technology clusters or research areas.

        # TECHNICAL CONTEXT
        - Global Tech: {inputs.get('global_tech', 'N/A')}
        - Corning Tech: {inputs.get('corning_tech', 'N/A')}
        
        IMPORTANT: Output valid JSON.
        Structure:
        {{
            "subthemes": [
                {{"id": 1, "title": "Subtheme Title", "description": "Technical Description"}},
                ...
            ]
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a technical expert designed to output JSON."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.7
            )
            
            raw_content = response.choices[0].message.content
            data = json.loads(raw_content)
            return data.get("subthemes", [])
        except Exception as e:
            print(f"Error generating subthemes: {e}")
            return []

    def generate_challenges(self, subtheme_title, inputs):
        """
        Generates specific technical challenges.
        Uses Subtheme + Global Tech + Corning Tech.
        """
        if self.simulation_mode:
            time.sleep(1)
            return [
                {"id": 1, "title": "Thermal Shock Resistance", "description": "Material cracks under rapid cooling cycles.", "score": 9.2},
                {"id": 2, "title": "Cost of Production", "description": "Current precursors are too expensive for mass market.", "score": 8.5},
                {"id": 3, "title": "Scalability Issues", "description": "Process works in lab but fails at ton-scale.", "score": 7.8}
            ]

        prompt = f"""
        # INSTRUCTION
        Focus on the sub-theme: "{subtheme_title}".
        Identify 3 specific technical hurdles or "Problematics".

        # TECHNICAL CONTEXT
        - Global Tech: {inputs.get('global_tech', 'N/A')}
        - Corning Tech: {inputs.get('corning_tech', 'N/A')}

        For each challenge, assign a 'score' (0-10) based on its potential impact and feasibility.
        CRITICAL INSTRUCTION ON SCORING:
        - Do NOT just give high scores. Be critical.
        - Use the full range (<5, 5-7, >8).
        
        IMPORTANT: Output valid JSON.
        Structure:
        {{
            "challenges": [
                {{"id": 1, "title": "Challenge Title", "description": "Detailed technical problem description", "score": 4.5}},
                ...
            ]
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a senior engineer designed to output JSON."},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.7
            )
            
            raw_content = response.choices[0].message.content
            data = json.loads(raw_content)
            return data.get("challenges", [])
        except Exception as e:
            return []

    def generate_deep_dive(self, challenge, inputs):
        """
        Performs the 'Deep Dive' analysis (Step 4).
        Executes TWO parallel prompts:
        1. CTO Analysis (Global Tech + Corning Tech)
        2. PM Analysis (Global Biz + Corning Biz)
        """
        if self.simulation_mode:
            time.sleep(2)
            return {
                "tech_analysis": {
                    "summary": f"Technically viable solution for {challenge['title']}.",
                    "short_version": "- High mechanical strength\n- Process compatible with fusion draw",
                    "extended_version": "Detailed physics simulation suggests that...",
                    "score": 8
                },
                "biz_analysis": {
                    "summary": "Strong market fit for automotive sector.",
                    "short_version": "- ROI < 3 years\n- Competitors are lagging",
                    "extended_version": "Market analysis shows a CAGR of 12%...",
                    "score": 9
                }
            }

        # Prompt A: CTO
        prompt_cto = f"""
        ROLE: You are the CTO of Corning. You are skeptical, rigorous, and physics-obsessed.
        TASK: Analyze this technical challenge: "{challenge['title']}" - "{challenge['description']}".
        
        CONTEXT:
        {inputs.get('global_tech', '')}
        {inputs.get('corning_tech', '')}
        
        OUTPUT: JSON string matching 'AnalysisBlock' model:
        {{
            "summary": "One punchy sentence",
            "short_version": "Bulleted points",
            "extended_version": "Deep dive paragraph",
            "score": Integer 0-10
        }}
        """

        # Prompt B: PM
        prompt_pm = f"""
        ROLE: You are the VP of Strategy. You care about ROI, Market Share, and Competition.
        TASK: Analyze this technical challenge: "{challenge['title']}" - "{challenge['description']}".
        
        CONTEXT:
        {inputs.get('global_biz', '')}
        {inputs.get('corning_biz', '')}
        
        OUTPUT: JSON string matching 'AnalysisBlock' model (same structure):
        {{
            "summary": "One punchy sentence",
            "short_version": "Bulleted points",
            "extended_version": "Deep dive paragraph",
            "score": Integer 0-10
        }}
        """
        
        # In a real async environment, we would run these in parallel.
        # For this synchronous implementation, we run them sequentially.
        
        tech_res = self._call_openai(prompt_cto)
        biz_res = self._call_openai(prompt_pm)
        
        return {
            "tech_analysis": tech_res,
            "biz_analysis": biz_res
        }
