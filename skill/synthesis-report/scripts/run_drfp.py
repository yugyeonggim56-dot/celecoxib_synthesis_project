#!/usr/bin/env python
"""Train the DRFP/AstraZeneca baseline and score reaction steps as diagnostics."""
import argparse
import gzip
import hashlib
import json
import pickle
from importlib.metadata import version
from pathlib import Path

import numpy as np
from drfp import DrfpEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--route", required=True, type=Path, help="route_reactions.json")
    parser.add_argument("--dataset", required=True, type=Path, help="drfp/data/az/az-2048-3-true.pkl.gz")
    parser.add_argument("--raw", required=True, type=Path, help="results/<name>/raw")
    args = parser.parse_args()
    with gzip.open(args.dataset, "rb") as stream:
        splits = pickle.load(stream)
    split = splits[0]
    x_train = np.concatenate([split["train"]["X"], split["valid"]["X"]]).astype(np.float32)
    y_train = np.concatenate([split["train"]["y"], split["valid"]["y"]]).astype(np.float32)
    x_test, y_test = split["test"]["X"].astype(np.float32), split["test"]["y"].astype(np.float32)
    model = RandomForestRegressor(n_estimators=1000, random_state=42, n_jobs=-1)
    model.fit(x_train, y_train)
    test_predictions = model.predict(x_test)
    baseline = np.full_like(y_test, float(y_train.mean()))
    mae = float(mean_absolute_error(y_test, test_predictions))
    r2 = float(r2_score(y_test, test_predictions))
    baseline_mae = float(mean_absolute_error(y_test, baseline))
    dataset_hash = hashlib.sha256(args.dataset.read_bytes()).hexdigest()

    metrics = {
        "dataset": "AstraZeneca ELN yield data bundled with reymond-group/drfp",
        "dataset_path": str(args.dataset), "dataset_sha256": dataset_hash,
        "official_split_index": 0, "train_plus_validation_samples": int(len(y_train)),
        "test_samples": int(len(y_test)), "fingerprint_dimensions": 2048,
        "random_forest_trees": 1000,
        "mean_baseline_prediction_percent": float(y_train.mean()),
        "mean_baseline_mae_percentage_points": baseline_mae,
        "drfp_random_forest_mae_percentage_points": mae,
        "drfp_random_forest_r2": r2,
        "python": __import__("platform").python_version(),
        "drfp": version("drfp"), "scikit_learn": version("scikit-learn"),
    }
    args.raw.mkdir(parents=True, exist_ok=True)
    (args.raw / "drfp_heldout_metrics.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    results = []
    for step in json.loads(args.route.read_text(encoding="utf-8-sig")):
        reaction = step["forward_reaction_smiles"]
        fingerprint = np.asarray(DrfpEncoder.encode(
            [reaction], n_folded_length=2048, radius=3, rings=True,
            include_hydrogens=True,
        ), dtype=np.float32)
        tree_predictions = np.asarray([tree.predict(fingerprint)[0] for tree in model.estimators_])
        results.append({
            "forward_reaction_smiles": reaction,
            "model_input_reaction_smiles": reaction,
            "model_input_variant": "structure_only_original",
            "reaction_class": step.get("supported_reaction_class"),
            "route_occurrences": [{"route": "target", "step_id": step["unique_reaction_id"]}],
            "unique_step_id": step["unique_reaction_id"],
            "raw_model_output_percent": float(tree_predictions.mean()),
            "tree_prediction_standard_deviation_percentage_points": float(tree_predictions.std()),
            "conditions_present_in_route_input": False,
            "applicable_as_yield_prediction": False,
            "applicability_reason": "The model expects reaction inputs containing reactants, solvent, and base. This input contains only reactants and product; applicability also requires the reaction class to match its training domain. Treat the numeric output as diagnostic only.",
        })
    out = {
        "model": "DRFP 2048/radius-3/H-explicit + random forest",
        "model_role": "raw out-of-domain diagnostic only",
        "dataset": metrics["dataset"], "dataset_path": metrics["dataset_path"],
        "dataset_sha256": dataset_hash, "official_split_index": 0,
        "encoding": {"n_folded_length": 2048, "radius": 3, "rings": True,
                     "include_hydrogens": True},
        "random_forest": {"trees": 1000, "random_state": 42},
        "held_out_control": {"samples": len(y_test),
                              "mae_percentage_points": mae, "r2": r2},
        "applicable_route_step_count": 0, "route_ranking_permitted": False,
        "versions": {"python": metrics["python"], "drfp": metrics["drfp"],
                     "scikit_learn": metrics["scikit_learn"]},
        "route_step_results": results,
    }
    (args.raw / "drfp_route_results.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print("DRFP diagnostic outputs written to", args.raw)


if __name__ == "__main__":
    main()
