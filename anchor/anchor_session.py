import uuid
from typing import Optional, Dict
from anchor.plan import Plan, Step
from anchor.planner import Planner
from anchor.executor import Executor
from anchor.drift_detector import DriftDetector
from anchor.replanner import Replanner

class AnchorSession:
    def __init__(self, api_key: Optional[str] = None, drift_threshold: float = 0.4):
        self.planner = Planner(api_key=api_key)
        self.drift_detector = DriftDetector(threshold=drift_threshold)
        self.replanner = Replanner(api_key=api_key)
        self.current_plan: Optional[Plan] = None
        self.executor: Optional[Executor] = None
        self.plans: Dict[str, Plan] = {} # Store multiple plans if needed

    def new_plan(self, goal: str) -> Plan:
        self.current_plan = self.planner.generate_plan(goal)
        self.executor = Executor(self.current_plan) # Initialize executor with the new plan
        self.plans[self.current_plan.id] = self.current_plan
        self.current_plan.status = "ACTIVE"
        return self.current_plan

    def get_plan_status(self, plan_id: str) -> Optional[Plan]:
        return self.plans.get(plan_id)

    def mark_step_complete(self, plan_id: str, step_id: str, actual_outcome: str) -> Plan:
        plan = self.plans.get(plan_id)
        if not plan:
            raise ValueError(f"Plan with ID {plan_id} not found.")
        
        # Ensure executor is up-to-date with this plan
        if self.executor is None or self.executor.plan.id != plan_id:
            self.executor = Executor(plan) # Re-initialize if current executor is for another plan

        self.executor.mark_complete(step_id, actual_outcome)
        step = self.executor.step_map[step_id]
        step.drift_score = self.drift_detector.calculate_drift(step.expected_outcome, actual_outcome)

        if self.drift_detector.detect_drift(step.expected_outcome, actual_outcome):
            print(f"Drift detected for step {step_id}! Score: {step.drift_score:.2f}. Replanning...")
            # Trigger replan directly, motivation can be adjusted
            self.current_plan = self.replanner.replan(plan, step_id, "Drift detected after step completion.")
            # Update executor with the re-planned plan
            self.executor = Executor(self.current_plan)
        
        # Check if all active steps are completed to mark plan as completed
        if all(s.status in ["COMPLETED", "FAILED"] for s in plan.steps):
            plan.status = "COMPLETED"

        return plan

    def mark_step_failed(self, plan_id: str, step_id: str, error: str) -> Plan:
        plan = self.plans.get(plan_id)
        if not plan:
            raise ValueError(f"Plan with ID {plan_id} not found.")

        if self.executor is None or self.executor.plan.id != plan_id:
            self.executor = Executor(plan)

        self.executor.mark_failed(step_id, error)
        plan.status = "FAILED" # If a step fails, the plan fails
        return plan

    def trigger_replan(self, plan_id: str, step_id: str, motivation: str = "Manual replan trigger.") -> Plan:
        plan = self.plans.get(plan_id)
        if not plan:
            raise ValueError(f"Plan with ID {plan_id} not found.")
        
        print(f"Manual replan triggered for plan {plan_id}, step {step_id}. Motivation: {motivation}")
        self.current_plan = self.replanner.replan(plan, step_id, motivation)
        self.executor = Executor(self.current_plan) # Update executor with the re-planned plan
        return plan
