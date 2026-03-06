import os
import anthropic
from typing import List, Optional
from anchor.plan import Plan, Step
from anchor.drift_detector import DriftDetector

class Replanner:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not found in environment or provided.")
        self.client = anthropic.Anthropic(api_key=self.api_key)
        self.drift_detector = DriftDetector()

    def replan(self, current_plan: Plan, drifted_step_id: str, motivation: str) -> Plan:
        drifted_step_index = -1
        for i, step in enumerate(current_plan.steps):
            if step.id == drifted_step_id:
                drifted_step_index = i
                break

        if drifted_step_index == -1:
            raise ValueError(f"Drifted step with ID {drifted_step_id} not found in current plan.")

        # Context for replanning
        completed_steps = [s for s in current_plan.steps[:drifted_step_index] if s.status == "COMPLETED"]
        remaining_steps = current_plan.steps[drifted_step_index:]
        drifted_step = current_plan.steps[drifted_step_index]

        context_prompt = ""
        if completed_steps:
            context_prompt += "Completed steps:\n"
            for s in completed_steps:
                context_prompt += f"- Desc: {s.description}, Actual Outcome: {s.actual_outcome}\n"
        
        context_prompt += f"\nCurrent situation: The step \'{drifted_step.description}\' with expected outcome \'{drifted_step.expected_outcome}\' resulted in \'{drifted_step.actual_outcome}\'. This caused a drift. Motivation for replan: {motivation}.\n"
        context_prompt += "Please generate a new continuation plan to achieve the overall goal considering the current state. Focus on the remaining or new steps needed. Provide the output as a JSON array of objects, where each object has 'description' and 'expected_outcome' fields.\n"
        context_prompt += f"Overall goal: {current_plan.goal}\n"

        prompt = f"""{context_prompt}
        """

        try:
            response = self.client.messages.create(
                model="claude-3-opus-20240229",
                max_tokens=1500,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            response_text = response.content[0].text.strip()
            if response_text.startswith('```json'):
                response_text = response_text[len('```json'):]
            if response_text.endswith('```'):
                response_text = response_text[:-len('```')]
            
            import json
            new_plan_data = json.loads(response_text)
            
            new_steps = []
            for item in new_plan_data:
                new_steps.append(Step(description=item["description"], expected_outcome=item["expected_outcome"]))

            # Combine completed steps, the (modified) drifted step, and new steps
            updated_steps = completed_steps + [drifted_step] + new_steps
            current_plan.steps = updated_steps
            current_plan.status = "ACTIVE" # Re-activate plan after replan
            return current_plan

        except Exception as e:
            print(f"Error replanning: {e}")
            # Fallback to a simple plan if LLM call fails
            current_plan.steps.insert(drifted_step_index + 1, Step(description="Error during replanning", expected_outcome="Review and adjust manually"))
            current_plan.status = "FAILED"
            return current_plan
