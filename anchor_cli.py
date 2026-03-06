import click
import json
from anchor.anchor_session import AnchorSession
from anchor.plan import Plan, Step

# Global AnchorSession instance
# In a real-world scenario, this might be loaded from a persistent store
anchor_session = AnchorSession()

@click.group()
def cli():
    """ANCHOR: Reality-Grounded Long-Horizon Planning for AI Agents."""
    pass

def print_plan(plan: Plan):
    click.echo(f"\n--- Plan ID: {plan.id} ---")
    click.echo(f"Goal: {plan.goal}")
    click.echo(f"Created At: {plan.created_at.strftime('%Y-%m-%d %H:%M:%S')}")
    click.echo(f"Status: {plan.status}")
    click.echo("Steps:")
    for i, step in enumerate(plan.steps):
        actual_outcome_display = step.actual_outcome if step.actual_outcome else "N/A"
        drift_score_display = f"{step.drift_score:.2f}" if step.actual_outcome else "N/A"
        click.echo(f"  Step {i+1} (ID: {step.id[:8]}...)")
        click.echo(f"    Description: {step.description}")
        click.echo(f"    Expected: {step.expected_outcome}")
        click.echo(f"    Actual: {actual_outcome_display}")
        click.echo(f"    Status: {step.status}")
        click.echo(f"    Drift Score: {drift_score_display}")

@cli.command()
@click.option("--goal", required=True, help="The long-horizon goal for the AI agent.")
def new(goal: str):
    """Creates a new plan for a given goal."""
    click.echo(f"Creating new plan for goal: \"{goal}\"...\n")
    plan = anchor_session.new_plan(goal)
    print_plan(plan)
    click.echo(f"\nPlan ID: {plan.id}. Use this ID for status, complete, and replan commands.")

@cli.command()
@click.option("--plan-id", required=True, help="The ID of the plan to check status for.")
def status(plan_id: str):
    """Shows the current state of a plan."""
    plan = anchor_session.get_plan_status(plan_id)
    if not plan:
        click.echo(f"Error: Plan with ID {plan_id} not found.")
        return
    print_plan(plan)

@cli.command()
@click.option("--plan-id", required=True, help="The ID of the plan.")
@click.option("--step", required=True, type=int, help="The 1-indexed step number to mark complete.")
@click.option("--outcome", required=True, help="The actual outcome of the completed step.")
def complete(plan_id: str, step: int, outcome: str):
    """Marks a step as complete with its actual outcome."""
    plan = anchor_session.get_plan_status(plan_id)
    if not plan:
        click.echo(f"Error: Plan with ID {plan_id} not found.")
        return
    if step < 1 or step > len(plan.steps):
        click.echo(f"Error: Step number {step} is out of range. Plan has {len(plan.steps)} steps.")
        return
    
    step_id = plan.steps[step - 1].id
    click.echo(f"Marking step {step} of plan {plan_id} as complete with outcome: \"{outcome}\"...\n")
    updated_plan = anchor_session.mark_step_complete(plan_id, step_id, outcome)
    print_plan(updated_plan)

@cli.command()
@click.option("--plan-id", required=True, help="The ID of the plan.")
@click.option("--step", required=False, type=int, help="The 1-indexed step number to trigger replan from. If not provided, assumes replan from currently active/drifted step.")
@click.option("--motivation", default="Manual replan", help="Motivation for triggering the replan.")
def replan(plan_id: str, step: Optional[int], motivation: str):
    """Triggers a replan from a specific step due to unexpected reality."""
    plan = anchor_session.get_plan_status(plan_id)
    if not plan:
        click.echo(f"Error: Plan with ID {plan_id} not found.")
        return
    
    target_step_id = None
    if step:
        if step < 1 or step > len(plan.steps):
            click.echo(f"Error: Step number {step} is out of range. Plan has {len(plan.steps)} steps.")
            return
        target_step = plan.steps[step - 1]
        target_step_id = target_step.id
    else:
        # Find the first non-completed/non-failed step to replan from
        for s in plan.steps:
            if s.status not in ["COMPLETED", "FAILED"]:
                target_step_id = s.id
                break
        if not target_step_id:
            click.echo("Error: No active or drifted step found to replan from. All steps are completed or failed.")
            return

    click.echo(f"Triggering replan for plan {plan_id} from step {step} (ID: {target_step_id[:8]}...) with motivation: \"{motivation}\"...\n")
    updated_plan = anchor_session.trigger_replan(plan_id, target_step_id, motivation)
    print_plan(updated_plan)


if __name__ == '__main__':
    cli()
