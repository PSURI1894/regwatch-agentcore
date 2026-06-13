"""Run the agent over the labeled dataset and print accuracy metrics.

    python eval/run_eval.py

Runs fully locally (works in DRY_RUN). The commented block at the bottom shows how
to push the same dataset + evaluators to LangSmith once you have a key.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from regwatch.graph import build_graph  # noqa: E402
from evaluators import finding_accuracy, retrieval_recall  # noqa: E402


def load_dataset(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    dataset = load_dataset(Path(__file__).with_name("dataset.jsonl"))
    graph = build_graph()

    recalls, accuracies = [], []
    print(f"Evaluating {len(dataset)} examples...\n")
    for i, ex in enumerate(dataset, 1):
        result = graph.invoke({"regulation": ex["regulation"]})
        r = retrieval_recall(result, ex["expected_policies"])
        a = finding_accuracy(result, ex["expected_policies"])
        recalls.append(r)
        accuracies.append(a)
        print(f"  [{i}] recall={r:.2f}  finding_acc={a:.2f}  :: {ex['regulation'][:60]}...")

    print("\n=== Aggregate ===")
    print(f"  retrieval_recall : {sum(recalls)/len(recalls):.3f}")
    print(f"  finding_accuracy : {sum(accuracies)/len(accuracies):.3f}")


if __name__ == "__main__":
    main()


# ---------------------------------------------------------------------------
# Upgrade to LangSmith (cloud dataset + tracked experiments):
#
#   from langsmith import Client
#   from langsmith.evaluation import evaluate
#
#   client = Client()
#   # 1) create a dataset once from dataset.jsonl (client.create_dataset / create_examples)
#   # 2) wrap the graph as the target:
#   def target(inputs): return build_graph().invoke({"regulation": inputs["regulation"]})
#   # 3) adapt the evaluators above to LangSmith's (run, example) signature and:
#   evaluate(target, data="regwatch-eval", evaluators=[...])
#
# The bundled `langsmith-evaluator` / `langsmith-dataset` skills walk through this.
# ---------------------------------------------------------------------------
