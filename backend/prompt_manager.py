import json
import os

PROMPTS_FILE = "saved_prompts.json"

class PromptManager:
    def __init__(self):
        self.filepath = PROMPTS_FILE
        self._ensure_file_exists()

    def _ensure_file_exists(self):
        if not os.path.exists(self.filepath):
            # Default presets
            defaults = {
                "Default - Sustainability": {
                    "topic": "Sustainability",
                    "persona": "I am an engineer working for Corning for 15 years.",
                    "context": "Looking for new sustainability subjects that Corning can work on."
                },
                "Optical Fiber R&D": {
                    "topic": "Optical Fiber Manufacturing",
                    "persona": "Senior R&D Scientist specializing in silica glass and waveguiding.",
                    "context": "Brainstorming next-generation loss reduction techniques."
                }
            }
            self.save_all(defaults)

    def load_all(self):
        """Returns a dictionary of all saved prompts."""
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception:
            return {}

    def save_all(self, data):
        """Saves the dictionary of prompts to file."""
        with open(self.filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)

    def save_prompt(self, name, topic, persona, context):
        """Saves or updates a single prompt."""
        data = self.load_all()
        data[name] = {
            "topic": topic,
            "persona": persona,
            "context": context
        }
        self.save_all(data)
