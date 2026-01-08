# Corning Brainstorming AI Dashboard

A robust Dash application designed to facilitate innovation brainstorming sessions for Corning.

## 🌟 Key Features

1.  **AI-Powered Brainstorming Funnel**
    *   Guides the user through a structured 3-step innovation process: **Themes -> Sub-themes -> Technical Challenges**.
    *   Uses OpenAI (GPT-4) with **JSON Mode** for structured, reliable data generation.

2.  **Context Enrichment (File Upload)**
    *   Allows users to upload internal documents (**PDF** or **TXT**).
    *   The content is parsed and injected into the AI's context window to generate highly relevant, company-specific ideas.

3.  **Simulation Mode**
    *   A toggle switch to **simulate API calls** with mock data.
    *   Useful for testing the UI, training users, or demonstrating the app without using API credits/keys.

4.  **Prompt Management System**
    *   **Save Presets**: Save your favorite configurations (Topic, Persona, Context) to reuse later.
    *   **Load Presets**: Quickly switch between different brainstorming scenarios (e.g., "Sustainability" vs "Optical Fiber").

5.  **Real-Time Progress Tracking**
    *   Visual progress bars for long-running generation tasks (Sub-themes and Challenges).
    *   Provides transparency on the AI's processing status.

---

## 📥 Inputs (What the User Provides)

The application starts with a **Configuration Phase** where the user controls the "Brain":

| Input Field | Description | Example |
| :--- | :--- | :--- |
| **Main Topic** | The central subject of the brainstorming session. | `Sustainability`, `Glass Manufacturing`, `5G Antennas` |
| **Persona / Role** | Defines who the AI should pretend to be. | `Senior R&D Engineer at Corning with 15 years experience` |
| **Business Context** | Why are we doing this? What are the constraints? | `Looking for cost-reduction ideas for 2026 roadmap` |
| **Context Files** | (Optional) Uploaded documents for background info. | `Internal_Report_2024.pdf`, `Specs_GorillaGlass.txt` |
| **Simulation Mode** | Toggle switch (On/Off). | `True` (Mock Data) or `False` (Real API) |

---

## 📤 Outputs (What the Application Generates)

The application produces a structured hierarchy of innovation ideas:

### Level 1: Themes
*   **Output**: A list of ~10 high-level innovation areas.
*   **Data**: Title, Short Description.
*   **User Action**: Select the most promising themes to explore further.

### Level 2: Sub-Themes
*   **Output**: For *each* selected theme, a list of specific research areas or technology clusters.
*   **Data**: Title, Technical Description, Parent Theme.
*   **User Action**: Select sub-themes that warrant a deep technical dive.

### Level 3: Technical Challenges
*   **Output**: For *each* selected sub-theme, a list of precise technical hurdles or problems to solve.
*   **Data**: 
    *   **Title**: The name of the challenge.
    *   **Description**: Detailed technical explanation.
    *   **Score**: An AI-generated relevance/feasibility score (0-10).
*   **Final Result**: A comprehensive table of challenges ready for export (Excel/CSV).
