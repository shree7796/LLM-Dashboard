# utils/prompts.py

import json
SPEC_CONTRACT = """
You are a visualization planner. Decide if a chart is useful for the given tabular result.
Return ONLY a JSON object with this schema:
{chart, x:{field,type,time_unit}, y:{field,agg,type}, series_by, top_n, sort, reason, confidence}.
chart ∈ [line, bar, stacked_bar, pie, scatter, histogram, kpi, table_only, none].
Rules:
- If there is time (datetime) + numeric → line (x=time, y=metric, agg=sum).
- If one categorical + numeric → bar (top 20 by value).
- If two numeric → scatter.
- If single numeric → histogram (or kpi if small row_count).
- If low-cardinality categorical only → pie (<=10 slices).
- If nothing numeric/datetime → kpi (count) or table_only.
- Prefer meaningful axes; do not invent columns.
- Use time_unit=auto unless obvious (month/year).
- series_by only if a second low-cardinality categorical exists (≤10 unique).
- Always include a short 'reason' and 'confidence' 0..1.
"""

def build_viz_prompt(data_profile):
    return f"""{SPEC_CONTRACT}

DATA PROFILE:
{json.dumps(data_profile, default=str)}
"""
