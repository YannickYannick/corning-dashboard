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

    def generate_themes(self, topic, persona, context_business):
        """
        Generates a list of themes based on the user's configuration.
        Returns a Python list of dictionaries.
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
        You are {persona}.
        Your goal is to generate innovative themes for: {topic}.
        Context: {context_business}.

        Generate 10 distinct high-level innovation themes.
        For each theme, provide a title and a short description.

        IMPORTANT: You must output valid JSON.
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

    def generate_subthemes(self, theme_title, theme_description):
        """
        Generates subthemes for a specific theme.
        """
        if self.simulation_mode:
            time.sleep(1)
            return [
                 {"id": 1, "title": f"Advanced {theme_title} Coating", "description": "Nanotech coatings for durability."},
                 {"id": 2, "title": f"{theme_title} Process Optimization", "description": "AI-driven manufacturing adjustments."},
                 {"id": 3, "title": "Sustainable Raw Materials", "description": "Replacing rare earth elements."}
            ]

        prompt = f"""
        We are exploring the innovation theme: "{theme_title}".
        Description: {theme_description}

        Generate 5 specific technical sub-themes or research areas within this theme.
        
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

    def generate_challenges(self, subtheme_title, subtheme_description):
        """
        Generates specific technical challenges for a subtheme.
        """
        if self.simulation_mode:
            time.sleep(1)
            return [
                {"id": 1, "title": "Thermal Shock Resistance", "description": "Material cracks under rapid cooling cycles.", "score": 9.2},
                {"id": 2, "title": "Cost of Production", "description": "Current precursors are too expensive for mass market.", "score": 8.5},
                {"id": 3, "title": "Scalability Issues", "description": "Process works in lab but fails at ton-scale.", "score": 7.8}
            ]

        prompt = f"""
        Focus on the sub-theme: "{subtheme_title}".
        Description: {subtheme_description}

        Identify 3 specific, non-generic technical challenges that an engineer would face in this area.
        
        IMPORTANT: Output valid JSON.
        Structure:
        {{
            "challenges": [
                {{"id": 1, "title": "Challenge Title", "description": "Detailed technical problem description", "score": 8.5}},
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
            print(f"Error generating challenges: {e}")
            return []
