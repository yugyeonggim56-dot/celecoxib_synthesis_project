#!/usr/bin/env python
"""Run reproducible default and bounded AiZynthFinder searches for input.json."""
import argparse
import hashlib
import json
import time
from importlib.metadata import version
from pathlib import Path

from aizynthfinder.aizynthfinder import AiZynthFinder
from aizynthfinder.chem import Molecule
from rdkit import rdBase


def search(input_data, config, policy, stock, limits=None):
    finder = AiZynthFinder(configfile=str(config))
    finder.expansion_policy.select(policy)
    finder.stock.select(stock)
    if limits:
        finder.config.search.iteration_limit = limits["iterations"]
        finder.config.search.time_limit = limits["seconds"]
        finder.config.search.max_transforms = limits["max_transforms"]
    finder.target_smiles = input_data["smiles"]
    started = time.monotonic()
    finder.tree_search(show_progress=False)
    finder.build_routes()
    elapsed = time.monotonic() - started
    statistics = finder.extract_statistics()
    routes = finder.routes.reaction_trees
    route = routes[0].to_dict(include_metadata=True) if routes else {
        "type": "mol", "smiles": input_data["smiles"], "children": []
    }
    return finder, routes, statistics, route, elapsed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="results/<name>/input.json")
    parser.add_argument("--config", required=True, type=Path, help="AiZynthFinder config.yml")
    parser.add_argument("--out", required=True, type=Path, help="results/<name>/raw")
    parser.add_argument("--policy", default="uspto")
    parser.add_argument("--stock", default="zinc")
    parser.add_argument("--iterations", type=int, default=300)
    parser.add_argument("--seconds", type=int, default=60)
    parser.add_argument("--max-transforms", type=int, default=5)
    args = parser.parse_args()
    input_data = json.loads(args.input.read_text(encoding="utf-8-sig"))
    args.out.mkdir(parents=True, exist_ok=True)
    config_hash = hashlib.sha256(args.config.read_bytes()).hexdigest()

    plain_finder, plain_routes, plain_stats, _, plain_elapsed = search(
        input_data, args.config, args.policy, args.stock
    )
    plain = {
        "label": input_data["name"], "target_smiles": input_data["smiles"],
        "selected_expansion_policy": args.policy, "selected_stock": args.stock,
        "limits": {
            "iteration_limit": plain_finder.config.search.iteration_limit,
            "time_limit_seconds": plain_finder.config.search.time_limit,
            "max_transforms": plain_finder.config.search.max_transforms,
        },
        "elapsed_seconds": plain_elapsed, "statistics": plain_stats,
        "multistep_solved_route_indices": [
            i for i, route in enumerate(plain_routes)
            if route.is_solved and sum(1 for _ in route.reactions()) > 1
        ],
        "config_sha256": config_hash,
    }
    (args.out / "aizynth_plain_summary.json").write_text(
        json.dumps(plain, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    finder, routes, stats, route, elapsed = search(
        input_data, args.config, args.policy, args.stock,
        {"iterations": args.iterations, "seconds": args.seconds,
         "max_transforms": args.max_transforms},
    )
    summary = {
        "label": input_data["name"], "target_smiles": input_data["smiles"],
        "target_in_original_stock": bool(Molecule(smiles=input_data["smiles"]) in finder.stock),
        "policy": args.policy, "aizynthfinder_version": version("aizynthfinder"),
        "rdkit_version": rdBase.rdkitVersion,
        "search_limits": {"iterations": args.iterations, "seconds": args.seconds,
                          "max_transforms": args.max_transforms, "seed": None},
        "elapsed_seconds": elapsed, "statistics": stats,
        "route_count": len(routes),
        "stock_solved_multistep_route_count": sum(
            1 for r in routes if r.is_solved and sum(1 for _ in r.reactions()) > 1
        ),
        "selected_route_index": 0 if routes else None,
        "selected_stock_sources": [args.stock], "catalog_entry_count": 0,
        "config_sha256": config_hash,
    }
    (args.out / "aizynth_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    (args.out / "aizynth_route.json").write_text(
        json.dumps(route, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print("AiZynthFinder raw outputs written to", args.out)


if __name__ == "__main__":
    main()
