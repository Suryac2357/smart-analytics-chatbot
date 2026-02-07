import requests
from llm.prompt_templates import insight_prompt

class InsightGenerator:
    def __init__(self, model="phi"):
        self.model = model
        self.url = "http://localhost:11434/api/generate"

    def generate_insights(self, analysis_summary: dict):
        if not analysis_summary:
            return "⚠️ No analysis data available to generate insights."

        prompt = insight_prompt(analysis_summary)

        try:
            response = requests.post(
                self.url,
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False
                },
                timeout=120
            )

            # ❌ Ollama server error
            if response.status_code != 200:
                return f"❌ Ollama error ({response.status_code}): {response.text}"

            data = response.json()

            # ❌ Model response missing
            if "response" not in data:
                return f"❌ Invalid LLM response format: {data}"

            return data["response"].strip()

        except requests.exceptions.ConnectionError:
            return "❌ Ollama is not running. Please start Ollama."

        except requests.exceptions.Timeout:
            return "⏳ AI model is taking too long to respond. Try a smaller model."

        except Exception as e:
            return f"❌ AI generation failed: {str(e)}"
