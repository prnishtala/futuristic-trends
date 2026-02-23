import google.generativeai as genai
import os
from typing import List, Dict

# Configure the API key
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Define the model
model = genai.GenerativeModel('gemini-1.5-flash')

PROMPT_TEMPLATE = """
You are a futuristic trend analyst. Below are recent headlines and summaries from tech and finance sources.
Your task is to:
1. Identify the top 3 emerging futuristic trends.
2. Explain where the world is moving based on these trends.
3. Provide 3 actionable pieces of advice for an individual to prepare for this future.

Input Data:
{data}

Output Format (HTML):
<div class="trends-analysis">
  <h2>Top Futuristic Trends</h2>
  <ul>
    <li><strong>Trend 1:</strong> Description...</li>
    <li><strong>Trend 2:</strong> Description...</li>
    <li><strong>Trend 3:</strong> Description...</li>
  </ul>
  <h2>Where the World is Moving</h2>
  <p>Analysis...</p>
  <h2>Actionable Advice</h2>
  <ol>
    <li>Advice 1...</li>
    <li>Advice 2...</li>
    <li>Advice 3...</li>
  </ol>
</div>
"""

async def analyze_trends(articles: List[Dict]) -> str:
    if not articles:
        return "<p>No data available to analyze.</p>"

    # Prepare data string
    data_str = ""
    for i, article in enumerate(articles[:20]): # Limit to top 20 to fit context window
        data_str += f"{i+1}. {article['title']} ({article['source']})\nSummary: {article['summary'][:200]}...\n\n"

    prompt = PROMPT_TEMPLATE.format(data=data_str)
    
    try:
        response = await model.generate_content_async(prompt)
        return response.text
    except Exception as e:
        print(f"Error generating content: {e}")
        return "<p>Error analyzing trends. Please try again later.</p>"