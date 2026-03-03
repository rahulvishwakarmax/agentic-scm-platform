import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.evaluation.experiment_runner import ExperimentRunner

if __name__ == "__main__":
    runner = ExperimentRunner(runs=10)
    results = runner.run_baseline()

    print("\nBaseline Policy Results")
    print("----------------------------------")
    print(
        f"Avg Service Level: "
        f"{results['avg_service_level']:.3f} "
        f"± {results['std_service_level']:.3f}"
    )
    print(
        f"Avg Total Cost: "
        f"{results['avg_total_cost']:.2f} "
        f"± {results['std_total_cost']:.2f}"
    )