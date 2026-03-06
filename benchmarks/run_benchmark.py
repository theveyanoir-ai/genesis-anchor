import json
import os
from anchor.anchor_session import AnchorSession
from anchor.plan import Plan

def run_benchmark(api_key: str, tasks_file: str, results_template_file: str) -> dict:
    session = AnchorSession(api_key=api_key)
    
    with open(tasks_file, 'r') as f:
        tasks = json.load(f)

    results = {}
    for i, task in enumerate(tasks):
        goal = task["goal"]
        ground_truth_plan_data = task["ground_truth_plan"]
        
        print(f"\n--- Running benchmark for task {i+1}/{len(tasks)}: {goal} ---")
        
        # 1. Generate plan
        print("Generating plan...")
        generated_plan = session.new_plan(goal)
        print(f"Generated plan with {len(generated_plan.steps)} steps.")

        # For simplicity, we'll just compare against the ground truth plan here. 
        # A more robust benchmark would execute steps and detect drift.

        # Calculate plan quality (simple overlap of descriptions for now)
        generated_descriptions = {s.description.lower() for s in generated_plan.steps}
        ground_truth_descriptions = {s["description"].lower() for s in ground_truth_plan_data}

        common_descriptions = len(generated_descriptions.intersection(ground_truth_descriptions))
        all_descriptions = len(generated_descriptions.union(ground_truth_descriptions))

        plan_quality = common_descriptions / all_descriptions if all_descriptions > 0 else 0.0
        print(f"Plan Quality (Description Overlap): {plan_quality:.2f}")

        # Simulate execution and drift detection (very basic for MVP benchmark)
        drift_incidents = 0
        for j, step_data in enumerate(ground_truth_plan_data):
            if j < len(generated_plan.steps):
                # Simulate executing the generated step with actual outcome from ground truth
                # This is a simplification; ideally, the agent would *actually* execute.
                generated_step = generated_plan.steps[j]
                simulated_actual_outcome = step_data["expected_outcome"] # Assume ideal outcome for now

                # Introduce artificial drift for some steps to test drift detection
                if j % 3 == 0 and len(ground_truth_plan_data[j]["expected_outcome"]) > 10: # Every 3rd step, if outcome is substantial
                    simulated_actual_outcome = "Something completely different happened than expected."
                    print(f"  Simulating drift for step {j+1}: {generated_step.description}")

                session.mark_step_complete(generated_plan.id, generated_step.id, simulated_actual_outcome)
                updated_step = session.get_plan_status(generated_plan.id).steps[j]

                if updated_step.drift_score > session.drift_detector.threshold:
                    drift_incidents += 1
                    print(f"    Drift detected (score: {updated_step.drift_score:.2f}) at step {j+1}.")

        results[goal] = {
            "plan_quality": plan_quality,
            "drift_incidents": drift_incidents,
            "generated_plan_steps": len(generated_plan.steps),
            "ground_truth_plan_steps": len(ground_truth_plan_data),
            "final_plan_status": generated_plan.status,
            # "generated_plan": [{"description": s.description, "expected_outcome": s.expected_outcome} for s in generated_plan.steps]
        }
    
    # Load results template and populate
    with open(results_template_file, 'r') as f:
        final_results = json.load(f)
    
    final_results["benchmark_results"] = results
    final_results["overall_summary"] = {
        "avg_plan_quality": sum(r["plan_quality"] for r in results.values()) / len(results),
        "total_drift_incidents": sum(r["drift_incidents"] for r in results.values())
    }
    
    output_path = "benchmark_results.json"
    with open(output_path, 'w') as f:
        json.dump(final_results, f, indent=4)
    
    print(f"\nBenchmark complete. Results saved to {output_path}")
    return final_results


if __name__ == "__main__":
    # ANTHROPIC_API_KEY environment variable must be set
    anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")
    if not anthropic_api_key:
        print("Error: ANTHROPIC_API_KEY environment variable not set.")
    else:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        run_benchmark(
            api_key=anthropic_api_key,
            tasks_file=os.path.join(current_dir, "tasks.json"),
            results_template_file=os.path.join(current_dir, "results_template.json")
        )
