#!/usr/bin/env python3
"""Creation working point and weights header for a T3 DNN trained by train_T3_DNN.py.

The T3 creation cut (t3dnn::runInference) is one per-bin table on 1 - P(fake): pass = 1 - P(fake) > kWp[pt][eta],
pt bin = (radius * k2Rinv1GeVf * 2 > 5 GeV), eta bin = 0.25-wide on |eta| of the first anchor hit (last bin open).
A table with retention r keeps the fraction r of the matched T3s (particle pT > 0.9 GeV) per bin, derived on the
held-out (val + test) events of the reference sample of the training split. The retention is chosen on the deployed
efficiency / fake / duplicate rates and time; the kept fractions printed here orient only.
--export writes <out>_T3NeuralNetworkWeights.h and <out>_kWp.h; install both with install_T3_WP.py.
  python3 wp_T3_DNN.py --model models/t3dnn_sel.pt --out wp/sel.json --export 0.995
"""
import argparse
import importlib.util
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


t3, wp5 = load("train_T3_DNN"), load("wp_T5_DNN")
VXY_BANDS = [(1.0, 5.0), (5.0, 25.0), (25.0, 1e9)]
MIN_PT = 0.9  # the efficiency denominator


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--retention", type=float, nargs="+", default=[0.98, 0.99, 0.995, 0.997, 0.998, 0.999])
    ap.add_argument("--export", type=float, help="write the weights header + the kWp table for this retention")
    ap.add_argument("--out", required=True)
    ap.add_argument("--md", help="also write a markdown record of all tables and kept fractions")
    a = ap.parse_args()
    import torch
    ck = torch.load(a.model, map_location="cpu", weights_only=False)
    targs, names = ck["args"], ck["feature_names"]
    mu, sd = np.array(ck["mean"]), np.array(ck["std"])
    rng = np.random.default_rng(targs["seed"])
    model = torch.nn.Sequential(torch.nn.Linear(len(names), ck["arch"][1]), torch.nn.ReLU(),
                                torch.nn.Linear(ck["arch"][1], ck["arch"][2]), torch.nn.ReLU(),
                                torch.nn.Linear(ck["arch"][2], 3))
    model.load_state_dict(ck["state_dict"])
    model.eval()
    res, tabs = dict(model=a.model, retention=a.retention, samples={}), {}
    for nm, pat in (x.split("=", 1) for x in targs["lab"]):  # same order and rng draws as the training split
        H, f, evt, _ = t3.load_sample(pat)
        ev = np.unique(evt)
        perm = rng.permutation(ev)
        if nm != targs["ref"] and nm != "jet":
            continue
        X = t3.build_features(H, f)
        Xm = np.stack([X[n] for n in names], axis=1)
        g = np.isin(evt, perm[int(0.6 * len(ev)):]) & np.isfinite(Xm).all(axis=1)
        with torch.no_grad():
            p = torch.softmax(model(torch.tensor(np.ascontiguousarray(((Xm[g] - mu) / sd).astype(np.float32)))), dim=1)
        score = 1.0 - np.array(p[:, 0].tolist())
        ptb, eb = wp5.bins(f["t3_pt"][g], H[(0, "eta")][g])
        vxy, fake, sig = f["t3_sim_vxy"][g], f["t3_isFake"][g] == 1, f["t3_sim_pt"][g] > MIN_PT
        if nm == targs["ref"]:
            for r in a.retention:
                tabs[r] = dict(zip(("wp", "n"), wp5.table(score, ~fake & sig, ptb, eb, r)))
        classes = {"fake": fake, "prompt": ~fake & sig & (vxy < targs["vxy_split"])}
        classes.update({f"disp{lo:g}-{hi:g}": ~fake & sig & (vxy >= lo) & (vxy < hi) for lo, hi in VXY_BANDS})
        passes = {f"new_{r}": score > tabs[r]["wp"][ptb, eb] for r in a.retention}
        R = {k: {c: [int((ps & m).sum()), int(m.sum())] for c, m in classes.items()} for k, ps in passes.items()}
        res["samples"][nm] = R
        print(f"== {nm} held-out T3s {g.sum()}: kept fraction")
        print(f"{'':12s}" + "".join(f"{c:>14s}" for c in classes))
        for k, d in R.items():
            print(f"{k:12s}" + "".join(f"{d[c][0] / max(d[c][1], 1):14.4f}" for c in classes))
    res["tables"] = {str(k): {kk: np.asarray(vv).tolist() for kk, vv in v.items()} for k, v in tabs.items()}
    json.dump(res, open(a.out, "w"), indent=1)
    print("wrote", a.out)
    if a.md:
        wp5.write_md(res, a.md, "T3 DNN working points",
                     "Cut: pass = 1 - P(fake) > kWp[pt][eta]; a table with retention r keeps the fraction r of the "
                     "matched T3s of particles above 0.9 GeV per bin.", [str(float(r)) for r in a.retention])
        print("wrote", a.md)
    if a.export:
        base = os.path.splitext(a.out)[0]
        wp5.write_header(ck, base + "_T3NeuralNetworkWeights.h", "T3")
        rows = ",\n          ".join("{" + ", ".join(f"{x:.4f}f" for x in r) + "}" for r in tabs[a.export]["wp"])
        open(base + "_kWp.h", "w").write(
            f"      // keeps {a.export} of the matched T3s per bin\n"
            f"      HOST_DEVICE_CONSTANT float kWp[kPtBins][kEtaBins] = {{\n          {rows}}};\n")
        print("wrote", base + "_T3NeuralNetworkWeights.h and", base + "_kWp.h; inputs in order:", names)


if __name__ == "__main__":
    main()
