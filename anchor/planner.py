import os
from typing import List
import anthropic
from anchor.plan import Plan, Step

class Planner:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment or provided.")
        self.client = anthropic.Anthropic(api_key=self.api_key)

    def generate_plan(self, goal: str) -> Plan:
        prompt = f"""Generate a detailed, multi-step plan to achieve the goal: '{goal}'.
        Each step should have a description and an expected outcome. Provide the output as a JSON array of objects, where each object has 'description' and 'expected_outcome' fields.
        Example: [{ "description": "Step 1", "expected_outcome": "Outcome 1" }]
        """
        
        try:
            response = self.client.messages.create(
                model="claude-3-opus-20240229",  # Using Opus for planning as it's best for complex reasoning
                max_tokens=1000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            # Assuming the response content is a JSON string
            response_text = response.content[0].text.strip()
            
            # Clean up potential markdown or other formatting around the JSON
            if response_text.startswith('```json'):
                response_text = response_text[len('```json'):]
            if response_text.endswith('```'):
                response_text = response_text[:-len('```')]
            
            import json
            plan_data = json.loads(response_text)
            
            steps = []
            for item in plan_data:
                steps.append(Step(description=item["description"], expected_outcome=item["expected_outcome"]))
            
            return Plan(goal=goal, steps=steps)
        except Exception as e:
            print(f"Error generating plan: {e}")
            # Fallback to a simple plan if LLM call fails
            return Plan(goal=goal, steps=[Step(description="Error during plan generation", expected_outcome="Handle error gracefully")])

