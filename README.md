# ☀️ Solar Smart Home Advisor

An AI-powered web application built with **Streamlit** and **Gemini RAG** that helps homeowners calculate their connected load, PV solar array size, inverter capacity, and battery backup requirements; with practical, context-aware guidance.

## Features
- **Appliances Manager:** Editable table to input home appliances, wattage, daily usage hours, duty factor, and critical backup flags.
- **Solar Sizing Results:** Automated calculation of connected load, daily/monthly energy consumption, PV size, nominal battery capacity, and recommended inverter size.
- **AI Solar Advisor (RAG):** Ask natural-language questions about your calculated solar plan and get tailored advice backed by a local knowledge base (`knowledge.txt`).

## Tech Stack
- Python
- Streamlit
- Google Gemini API (RAG)

## Local Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/MT513-Web/solar-smart-home-advisor.git
   cd solar-smart-home-advisor
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Add your Gemini API key in a `.env` file:**
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

4. **Run the app:**
   ```bash
   streamlit run app.py
   ```