from typing import Dict
from anchor.plan import Plan, Step

class Executor:
    def __init__(self, plan: Plan):
        self.plan = plan
        self.step_map: Dict[str, Step] = {step.id: step for step in plan.steps}

    def mark_complete(self, step_id: str, actual_outcome: str):
        if step_id not in self.step_map:
            raise ValueError(f"Step with ID {step_id} not found in plan.")
        step = self.step_map[step_id]
        step.actual_outcome = actual_outcome
        step.status = "COMPLETED"

    def mark_failed(self, step_id: str, error: str):
        if step_id not in self.step_map:
            raise ValueError(f"Step with ID {step_id} not found in plan.")
        step = self.step_map[step_id]
        step.actual_outcome = f"FAILED: {error}"
        step.status = "FAILED"
        self.plan.status = "FAILED" # Mark the entire plan as failed if a step fails
