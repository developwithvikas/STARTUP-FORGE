# StartupForge

StartupForge is an AI-powered startup planning assistant built with Python and Streamlit. It helps founders transform a simple idea into a complete, investor-ready business package by generating:

- a business blueprint
- market research insights
- a business model canvas
- SWOT analysis
- financial planning outputs
- pitch deck content
- consolidated PDF reports

The app uses IBM Watsonx.ai to create structured business content and stores project history locally in JSON files.

## Features

- Generate a complete startup blueprint from a short idea prompt
- Research market size, trends, competitors, and pain points
- Create a 9-block Business Model Canvas
- Build SWOT analysis for strategic decision-making
- Plan costs, revenue, break-even, and ROI
- Generate investor-ready pitch content and export PDF reports
- Save and revisit previous projects from the built-in history view
- Configure Watsonx credentials through the Settings page

## Tech Stack

- Python
- Streamlit
- Plotly
- ReportLab
- IBM Watsonx.ai

## Project Structure

```text
StartupForge/
├── app.py
├── pages/
├── components/
├── utils/
├── services/
├── data/
└── assets/
```

## Installation

1. Clone the repository
2. Create and activate a virtual environment
3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Copy the example environment file and update credentials if needed:

```bash
copy .env.example .env
```

5. Run the app:

```bash
streamlit run app.py
```

## Configuration

Set up your IBM Watsonx.ai credentials in the Settings page or in the `.env` file:

- IBM_API_KEY
- IBM_PROJECT_ID
- IBM_URL
- IBM_MODEL_ID

## Deployment

The app can be deployed on Streamlit Community Cloud, IBM Cloud Code Engine, or any environment that supports Python and Streamlit.

## License

This project is open-source and available for learning and experimentation.
