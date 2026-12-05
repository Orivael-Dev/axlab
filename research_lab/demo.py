"""Offline demo: python -m research_lab.demo --db /tmp/orivael-research.sqlite"""
import argparse
import json
from .core import Budget, ResearchStore, run_one

def toy_math(topic, hypothesis):
    # A bounded, deterministic toy simulation; not a proof or LLM inference.
    values = [n*n - n for n in range(1, 101)]
    return {"simulation": "n^2-n parity for n=1..100",
            "tested": len(values), "counterexamples": sum(v % 2 != 0 for v in values),
            "note": "Finite checks do not prove a universal mathematical statement."}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--db", default="research-lab.sqlite")
    parser.add_argument("--seconds", type=float, default=60)
    parser.add_argument("--tokens", type=int, default=10000)
    parser.add_argument("--dollars", type=float, default=1)
    parser.add_argument("--experiments", type=int, default=3)
    args = parser.parse_args()
    budget = Budget(max_seconds=args.seconds, max_tokens=args.tokens,
                    max_dollars=args.dollars, max_experiments=args.experiments)
    store = ResearchStore(args.db)
    if not store.report():
        store.enqueue("toy mathematics", "n^2-n is even for positive integers")
    while run_one(store, budget, toy_math):
        pass
    print(json.dumps({"jobs": store.report(), "experiment_count": budget.used_experiments}, indent=2))

if __name__ == "__main__":
    main()
