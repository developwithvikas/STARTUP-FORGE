"""
utils/prompts.py
------------------
Centralized prompt templates for every AI-generated module. Keeping these in
one place makes it easy to tune output quality without touching page logic.
"""


def _base_context(project):
    return (
        f"Startup Name: {project.get('name')}\n"
        f"Idea Description: {project.get('idea')}\n"
        f"Industry: {project.get('industry')}\n"
        f"Country/Market: {project.get('country')}\n"
        f"Target Customers: {project.get('target_customers')}\n"
        f"Budget: {project.get('budget')}\n"
        f"Business Stage: {project.get('stage')}\n"
    )


def blueprint_prompt(project):
    return f"""You are a world-class startup advisor and business strategist.
Given the startup details below, produce a complete business blueprint.

{_base_context(project)}

Return a JSON object with EXACTLY these keys (all string values, 2-6 sentences
or short bullet-style text separated by "; " where a list makes more sense):
- executive_summary
- problem
- solution
- unique_value_proposition
- target_market
- customer_persona
- revenue_model
- marketing_sales_strategy
- tech_stack
- roadmap
- growth_strategy
- risks
- opportunities
- success_metrics

Be specific to the given industry, country and budget. Avoid generic filler."""


def market_research_prompt(project):
    return f"""You are a senior market research analyst.
Given the startup details below, produce a market research report.

{_base_context(project)}

Return a JSON object with EXACTLY these keys:
- market_size (a short string estimate with reasoning, e.g. "$4.2B TAM in India by 2027, growing at 18% CAGR because...")
- growth_rate (short string, e.g. "18% CAGR 2024-2029")
- key_trends (a list of 4-6 short strings)
- competitors (a list of 3-5 objects, each with "name" and "notes" keys)
- pain_points (a list of 4-6 short strings describing customer pain points)
- opportunities (a list of 3-5 short strings)
- risks (a list of 3-5 short strings)

Be specific to the given industry and country."""


def bmc_prompt(project):
    return f"""You are a business model expert using the Business Model Canvas framework.
Given the startup details below, fill out a complete Business Model Canvas.

{_base_context(project)}

Return a JSON object with EXACTLY these keys, each a list of 3-5 short bullet strings:
- customer_segments
- value_propositions
- channels
- customer_relationships
- revenue_streams
- key_activities
- key_resources
- key_partners
- cost_structure"""


def swot_prompt(project):
    return f"""You are a strategic business consultant.
Given the startup details below, produce a SWOT analysis.

{_base_context(project)}

Return a JSON object with EXACTLY these keys, each a list of 4-6 short bullet strings:
- strengths
- weaknesses
- opportunities
- threats"""


def financials_prompt(project):
    return f"""You are a startup financial planning expert.
Given the startup details below, produce a realistic first-year financial plan
using the currency appropriate to the country given (state the currency).

{_base_context(project)}

Return a JSON object with EXACTLY these keys:
- currency (e.g. "INR", "USD")
- startup_cost (number, one-time setup cost)
- monthly_expenses (number, recurring monthly operating cost)
- expected_revenue (number, expected monthly revenue by month 6-12)
- break_even_months (number, estimated months to break even)
- funding_suggestions (a list of 3-5 short strings, e.g. "Bootstrap first 6 months", "Angel round of $50K")
- roi_percent (number, estimated first-year ROI percentage)
- cost_breakdown (an object mapping 4-6 category names, e.g. "Product Development", "Marketing", "Operations",
  "Legal & Compliance", to numeric monthly amounts that sum close to monthly_expenses)

All numeric fields must be plain numbers (no currency symbols, no commas)."""


def pitch_deck_prompt(project):
    return f"""You are a pitch deck consultant who has helped startups raise venture funding.
Given the startup details below, write concise pitch deck slide content.

{_base_context(project)}

Return a JSON object with EXACTLY these keys (each 2-5 punchy sentences or bullet points
separated by "; ", written as slide narration, not headers):
- vision
- problem
- solution
- market
- business_model
- competition
- go_to_market
- financials"""
