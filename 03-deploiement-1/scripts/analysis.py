# ============================================================================
# ANALYSE ET COMPARAISON DES PIPELINES (lit results/*.json, écrit figures/*.png et results/summary.csv)
# ============================================================================
import os, json
import numpy as np, pandas as pd
import matplotlib.pyplot as plt

RESULTS_DIR, FIG_DIR = "results", "figures"
os.makedirs(FIG_DIR, exist_ok=True)

MAIN = ["cpu1_openvino", "cpu2_compile", "gpu1_tensorrt_fp32", "gpu2_compile"]
EXTRA = ["cpu_eager", "cpu_eager_nb02", "cpu2_torchscript", "cpu1_openvino_default",
         "gpu_eager", "gpu_eager_nb04", "gpu2_torchscript", "gpu1_tensorrt_fp16"]
LABEL = {
    "cpu_eager": "PyTorch eager\n(session nb 01)", "cpu1_openvino": "CPU1\nONNX→OpenVINO\n(FP32)",
    "cpu1_openvino_default": "CPU1 variante\nOpenVINO\n(précision défaut)",
    "cpu_eager_nb02": "PyTorch eager\n(session nb 02)", "cpu2_torchscript": "CPU2 variante\nTorchScript",
    "cpu2_compile": "CPU2\ntorch.compile",
    "gpu_eager": "PyTorch eager\n(session nb 03)", "gpu1_tensorrt_fp32": "GPU1\nONNX→TensorRT\n(FP32)",
    "gpu1_tensorrt_fp16": "GPU1 variante\nTensorRT FP16",
    "gpu_eager_nb04": "PyTorch eager\n(session nb 04)", "gpu2_torchscript": "GPU2 variante\nTorchScript",
    "gpu2_compile": "GPU2\ntorch.compile",
}
ORDER = ["cpu_eager", "cpu1_openvino", "cpu1_openvino_default", "cpu_eager_nb02", "cpu2_torchscript", "cpu2_compile",
         "gpu_eager", "gpu1_tensorrt_fp32", "gpu1_tensorrt_fp16", "gpu_eager_nb04", "gpu2_torchscript", "gpu2_compile"]
# Chaque pipeline est comparé à la référence PyTorch eager mesurée dans SA PROPRE session Colab
# (les machines Colab varient d'une session à l'autre : comparer à l'eager d'une autre session fausse le facteur d'accélération).
REF = {"cpu1_openvino": "cpu_eager", "cpu1_openvino_default": "cpu_eager",
       "cpu2_compile": "cpu_eager_nb02", "cpu2_torchscript": "cpu_eager_nb02",
       "gpu1_tensorrt_fp32": "gpu_eager", "gpu1_tensorrt_fp16": "gpu_eager",
       "gpu2_compile": "gpu_eager_nb04", "gpu2_torchscript": "gpu_eager_nb04"}
def short(n): return LABEL[n].replace("\n", " ")

def load_results():
    R = {}
    for n in ORDER:
        p = f"{RESULTS_DIR}/{n}.json"
        if os.path.exists(p): R[n] = json.load(open(p))
    return R

def device(n): return "CPU" if n.startswith("cpu") else "GPU"
def color(n):
    base = "#1f77b4" if device(n) == "CPU" else "#2ca02c"
    return base if n in MAIN else ("#aec7e8" if device(n) == "CPU" else "#98df8a")

def summary_table(R):
    rows = []
    for n, r in R.items():
        s, e = r["stats"], r.get("energy")
        row = dict(pipeline=n, device=device(n), principal=n in MAIN, top1_pct=100 * r["top1_acc"],
                   agree_eager_pct=100 * r["agree_cifar_vs_eager"] if "agree_cifar_vs_eager" in r else np.nan,
                   max_logit_diff=r.get("max_abs_logit_diff_vs_eager", np.nan), setup_s=r.get("setup_s"))
        for k in ["throughput", "lat_img_ms", "lat_batch_ms", "total_s"]:
            for m in ["mean", "std", "min", "max"]: row[f"{k}_{m}"] = s[k][m]
        row["throughput_cv_pct"] = s["throughput"]["cv_pct"]
        if e:
            row["J_per_img"] = np.mean([x["J_per_img"] for x in e]); row["J_per_img_std"] = np.std([x["J_per_img"] for x in e], ddof=1)
            row["power_W"] = np.mean([x["avg_power_W"] for x in e]); row["power_W_std"] = np.std([x["avg_power_W"] for x in e], ddof=1)
        rows.append(row)
    df = pd.DataFrame(rows).set_index("pipeline")
    df.to_csv(f"{RESULTS_DIR}/summary.csv")
    return df

def _bars(ax, names, vals, errs, ylabel, title, fmt="{:.1f}"):
    x = np.arange(len(names))
    for i, n in enumerate(names):
        ax.bar(i, vals[i], yerr=errs[i] if errs is not None else None, capsize=5, color=color(n), edgecolor="black",
               hatch="" if n in MAIN else "//")
        top = vals[i] + (errs[i] if errs is not None else 0)
        ax.text(i, top, fmt.format(vals[i]), ha="center", va="bottom", fontsize=8)
    ax.set_xticks(x); ax.set_xticklabels([LABEL[n] for n in names], fontsize=7.5)
    ax.set_ylabel(ylabel); ax.set_title(title, fontsize=10); ax.grid(axis="y", alpha=.3)

def two_panels(df, col, err, ylabel, title, fname, fmt="{:.1f}"):
    groups = [g for g in ("CPU", "GPU") if (df.device == g).any()]
    fig, axes = plt.subplots(1, len(groups), figsize=(6.2 * len(groups), 4.4), squeeze=False)
    for ax, g in zip(axes[0], groups):
        names = [n for n in ORDER if n in df.index and device(n) == g]
        _bars(ax, names, df.loc[names, col].values, df.loc[names, err].values if err else None, ylabel, f"{title} — {g}", fmt)
    fig.text(0.5, -0.02, "Barres pleines = 4 pipelines du TP ; hachurées = références / variantes. Barres d'erreur = écart-type (10 exécutions).",
             ha="center", fontsize=8)
    plt.tight_layout(); plt.savefig(f"{FIG_DIR}/{fname}.png", dpi=130, bbox_inches="tight"); plt.show(); plt.close()

def fig_accuracy(df):
    names = [n for n in ORDER if n in df.index]
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.4))
    _bars(axes[0], names, df.loc[names, "top1_pct"].values, None, "Top-1 (%) sur 50 images", "Précision Top-1", "{:.0f}")
    ag = df.loc[names, "agree_eager_pct"].fillna(100).values
    _bars(axes[1], names, ag, None, "% de prédictions identiques à PyTorch eager", "Accord avec la référence eager", "{:.0f}")
    axes[1].set_ylim(0, 105)
    plt.tight_layout(); plt.savefig(f"{FIG_DIR}/precision_top1.png", dpi=130, bbox_inches="tight"); plt.show(); plt.close()

def fig_variability(R, df):
    names = [n for n in ORDER if n in R]
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.4))
    data = [np.array([r["throughput"] for r in R[n]["runs"]]) for n in names]
    axes[0].boxplot([d / d.mean() for d in data], showmeans=True)   # (pas de 'labels=' : renommé selon la version de Matplotlib)
    axes[0].set_xticklabels([LABEL[n].replace("\n", " ") for n in names])
    axes[0].set_ylabel("débit / débit moyen"); axes[0].set_title("Dispersion du débit entre les 10 exécutions (normalisée)", fontsize=10)
    axes[0].tick_params(axis="x", rotation=60, labelsize=7); axes[0].grid(alpha=.3)
    _bars(axes[1], names, df.loc[names, "throughput_cv_pct"].values, None, "coefficient de variation (%)", "Stabilité : CV = écart-type / moyenne", "{:.1f}")
    plt.tight_layout(); plt.savefig(f"{FIG_DIR}/variabilite.png", dpi=130, bbox_inches="tight"); plt.show(); plt.close()

def fig_agreement(R):
    names = [n for n in ORDER if n in R]
    M = np.array([[np.mean(np.array(R[a]["preds_cifar"]) == np.array(R[b]["preds_cifar"])) * 100 for b in names] for a in names])
    fig, ax = plt.subplots(figsize=(7.5, 6))
    im = ax.imshow(M, vmin=80, vmax=100, cmap="Greens")
    ax.set_xticks(range(len(names))); ax.set_yticks(range(len(names)))
    ax.set_xticklabels([LABEL[n].replace("\n", " ") for n in names], rotation=60, ha="right", fontsize=7)
    ax.set_yticklabels([LABEL[n].replace("\n", " ") for n in names], fontsize=7)
    for i in range(len(names)):
        for j in range(len(names)): ax.text(j, i, f"{M[i, j]:.0f}", ha="center", va="center", fontsize=7)
    ax.set_title("Accord (%) des prédictions CIFAR-10 entre pipelines", fontsize=10); plt.colorbar(im)
    plt.tight_layout(); plt.savefig(f"{FIG_DIR}/accord_predictions.png", dpi=130, bbox_inches="tight"); plt.show(); plt.close()

def fig_energy(df):
    if "J_per_img" not in df.columns or df["J_per_img"].notna().sum() == 0:
        print("Aucune mesure d'énergie disponible (compteur RAPL / NVML absent) : graphique non produit."); return False
    d = df[df["J_per_img"].notna()]
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.4))
    names = [n for n in ORDER if n in d.index]
    _bars(axes[0], names, d.loc[names, "J_per_img"].values * 1000, d.loc[names, "J_per_img_std"].values * 1000, "mJ / image", "Énergie par image", "{:.1f}")
    _bars(axes[1], names, d.loc[names, "power_W"].values, d.loc[names, "power_W_std"].values, "W", "Puissance moyenne (statique incluse)", "{:.0f}")
    plt.tight_layout(); plt.savefig(f"{FIG_DIR}/energie.png", dpi=130, bbox_inches="tight"); plt.show(); plt.close()
    return True

def ref_of(n, df):
    r = REF.get(n)
    if r in df.index: return r
    b = f"{device(n).lower()}_eager"
    return b if b in df.index else None

def commentary(R, df):
    """Commentaires calculés à partir des mesures (aucun chiffre écrit à la main)."""
    out = []
    for g in ("CPU", "GPU"):
        sub = df[df.device == g]
        main = [n for n in sub.index if n in MAIN]
        for n in main:
            d, ref = sub.loc[n], ref_of(n, df)
            t = f"{short(n)} : {d.throughput_mean:.1f} ± {d.throughput_std:.1f} images/s ({d.lat_img_ms_mean:.2f} ms/image)"
            if ref: t += f", soit x{d.throughput_mean / df.loc[ref].throughput_mean:.2f} par rapport à PyTorch eager mesuré dans la même session ({df.loc[ref].throughput_mean:.1f} images/s)"
            out.append(t + ".")
        if main:
            best = sub.loc[main].throughput_mean.idxmax()
            out.append(f"Sur {g}, le pipeline principal le plus rapide est {short(best)}.")
    for g in ("cpu", "gpu"):
        names = [n for n in df.index if n.startswith(f"{g}_eager")]
        if len(names) > 1:
            v = df.loc[names].throughput_mean
            out.append(f"Sessions : le même PyTorch eager ({g.upper()}) mesuré dans {len(names)} sessions Colab donne de {v.min():.1f} à {v.max():.1f} images/s "
                       f"(facteur {v.max() / v.min():.2f}). Les sessions ne sont pas directement comparables : chaque pipeline est comparé à la référence eager de sa propre session.")
    cv = df.throughput_cv_pct
    out.append(f"Stabilité : le coefficient de variation du débit va de {cv.min():.1f} % ({cv.idxmin()}) à {cv.max():.1f} % ({cv.idxmax()}). "
               + ("Toutes les configurations sont stables (CV < 5 %)." if cv.max() < 5 else
                  f"Les configurations au-dessus de 5 % ({', '.join(cv[cv >= 5].index)}) présentent une variabilité notable entre exécutions."))
    acc = df.top1_pct
    out.append(f"Précision : Top-1 entre {acc.min():.0f} % et {acc.max():.0f} % sur 50 images (1 image = 2 points). "
               f"Écart maximal des logits vs eager : {df.max_logit_diff.max():.2e}.")
    diff = df[(df.agree_eager_pct < 100)]
    out.append("Les pipelines FP32 reproduisent exactement les prédictions de PyTorch eager." if diff.empty else
               "Prédictions différentes de eager pour : " + ", ".join(f"{n} ({df.loc[n].agree_eager_pct:.0f} % d'accord)" for n in diff.index) + ".")
    return out

def run_all():
    R = load_results(); assert R, "Aucun résultat dans results/"
    df = summary_table(R)
    print("Pipelines trouvés :", list(R))
    missing = [n for n in MAIN if n not in R]
    if missing: print("ATTENTION — pipelines principaux sans résultats :", missing)
    two_panels(df, "throughput_mean", "throughput_std", "images / s", "Débit (throughput)", "debit")
    two_panels(df, "total_s_mean", "total_s_std", "secondes pour 50 images", "Temps d'inférence (50 images)", "temps_inference", "{:.2f}")
    two_panels(df, "lat_batch_ms_mean", "lat_batch_ms_std", "ms par batch de 10 images", "Latence par batch", "latence_batch", "{:.1f}")
    fig_accuracy(df); fig_variability(R, df); fig_agreement(R)
    has_energy = fig_energy(df)
    for t in commentary(R, df): print("-", t)
    return R, df, has_energy

if __name__ == "__main__":
    run_all()
