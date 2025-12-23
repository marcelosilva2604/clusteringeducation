"""
Script 03: K Selection for K-means Clustering
Tests K=2,3,4,5 with validation metrics

Metrics:
- Calinski-Harabasz Index (higher = better)
- Silhouette Score (higher = better, range -1 to 1)
- Inertia/Elbow (look for elbow point)
- Jaccard Bootstrap Stability (≥0.85 = stable)

Input: ../2 - Aplicando MCA/coordenadas_MCA.xlsx
Output:
- comparison_table.xlsx
- elbow_plot.png
- metrics_comparison.png
- jaccard_stability.png
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.metrics import calinski_harabasz_score, silhouette_score, adjusted_rand_score
import warnings
warnings.filterwarnings('ignore')

# Set random seed for reproducibility
np.random.seed(42)

# Load MCA coordinates
coords = pd.read_excel('../2 - Aplicando MCA/coordenadas_MCA.xlsx', index_col=0)
X = coords.values

print("=" * 60)
print("K-MEANS CLUSTERING - K SELECTION")
print("=" * 60)
print(f"Participants: {len(X)}")
print(f"Dimensions: {X.shape[1]}")

# Test K from 2 to 5
K_range = [2, 3, 4, 5]
results = []

print("\n" + "=" * 60)
print("RUNNING K-MEANS FOR EACH K")
print("=" * 60)

for k in K_range:
    print(f"\n--- K = {k} ---")

    # Run K-means
    kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = kmeans.fit_predict(X)

    # Calculate metrics
    inertia = kmeans.inertia_
    calinski = calinski_harabasz_score(X, labels)
    silhouette = silhouette_score(X, labels)

    # Cluster sizes
    unique, counts = np.unique(labels, return_counts=True)
    cluster_sizes = dict(zip(unique, counts))

    print(f"  Inertia: {inertia:.2f}")
    print(f"  Calinski-Harabasz: {calinski:.2f}")
    print(f"  Silhouette: {silhouette:.3f}")
    print(f"  Cluster sizes: {cluster_sizes}")

    results.append({
        'K': k,
        'Inertia': inertia,
        'Calinski_Harabasz': calinski,
        'Silhouette': silhouette,
        'Cluster_Sizes': str(cluster_sizes)
    })

# ============================================================
# JACCARD BOOTSTRAP STABILITY
# ============================================================
print("\n" + "=" * 60)
print("JACCARD BOOTSTRAP STABILITY (100 iterations)")
print("=" * 60)

def jaccard_bootstrap(X, k, n_bootstrap=100, sample_ratio=0.8):
    """
    Calculate Jaccard stability for each cluster.
    Higher = more stable (≥0.85 is considered stable)
    """
    n_samples = len(X)
    sample_size = int(n_samples * sample_ratio)

    # Reference clustering
    kmeans_ref = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels_ref = kmeans_ref.fit_predict(X)

    # Store Jaccard scores for each cluster
    jaccard_scores = {i: [] for i in range(k)}

    for b in range(n_bootstrap):
        # Bootstrap sample
        indices = np.random.choice(n_samples, size=sample_size, replace=True)
        X_boot = X[indices]

        # Cluster bootstrap sample
        kmeans_boot = KMeans(n_clusters=k, random_state=b, n_init=10)
        labels_boot = kmeans_boot.fit_predict(X_boot)

        # Get reference labels for bootstrap samples
        labels_ref_boot = labels_ref[indices]

        # Calculate Jaccard for each cluster
        for cluster_id in range(k):
            # Members in reference cluster
            ref_members = set(np.where(labels_ref_boot == cluster_id)[0])

            if len(ref_members) == 0:
                continue

            # Find best matching cluster in bootstrap
            best_jaccard = 0
            for boot_cluster in range(k):
                boot_members = set(np.where(labels_boot == boot_cluster)[0])
                if len(boot_members) == 0:
                    continue

                intersection = len(ref_members & boot_members)
                union = len(ref_members | boot_members)
                jaccard = intersection / union if union > 0 else 0
                best_jaccard = max(best_jaccard, jaccard)

            jaccard_scores[cluster_id].append(best_jaccard)

    # Average Jaccard per cluster
    avg_jaccard = {i: np.mean(scores) if scores else 0 for i, scores in jaccard_scores.items()}
    overall_jaccard = np.mean(list(avg_jaccard.values()))

    return avg_jaccard, overall_jaccard

def ari_bootstrap(X, k, n_bootstrap=100, sample_ratio=0.8):
    """
    Calculate Adjusted Rand Index stability.
    ARI ranges from -1 to 1, where 1 = perfect agreement.
    Higher = more stable (≥0.80 is considered good stability)
    """
    n_samples = len(X)
    sample_size = int(n_samples * sample_ratio)

    # Reference clustering on full data
    kmeans_ref = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels_ref = kmeans_ref.fit_predict(X)

    ari_scores = []

    for b in range(n_bootstrap):
        # Bootstrap sample indices
        indices = np.random.choice(n_samples, size=sample_size, replace=True)
        X_boot = X[indices]

        # Cluster bootstrap sample
        kmeans_boot = KMeans(n_clusters=k, random_state=b, n_init=10)
        labels_boot = kmeans_boot.fit_predict(X_boot)

        # Get reference labels for the same samples
        labels_ref_subset = labels_ref[indices]

        # Calculate ARI between reference and bootstrap labels
        ari = adjusted_rand_score(labels_ref_subset, labels_boot)
        ari_scores.append(ari)

    return np.mean(ari_scores), np.std(ari_scores)

jaccard_results = []
ari_results = []

for k in K_range:
    print(f"\n--- K = {k} ---")

    # Jaccard Bootstrap
    cluster_jaccard, overall_jaccard = jaccard_bootstrap(X, k)
    stable_clusters = sum(1 for j in cluster_jaccard.values() if j >= 0.85)

    # ARI Bootstrap
    ari_mean, ari_std = ari_bootstrap(X, k)

    print(f"  Jaccard per cluster: {', '.join([f'C{i}:{j:.3f}' for i, j in cluster_jaccard.items()])}")
    print(f"  Overall Jaccard: {overall_jaccard:.3f}")
    print(f"  Stable clusters (≥0.85): {stable_clusters}/{k}")
    print(f"  ARI Bootstrap: {ari_mean:.3f} (±{ari_std:.3f})")

    # Update results
    for r in results:
        if r['K'] == k:
            r['Jaccard_Overall'] = overall_jaccard
            r['Stable_Clusters'] = f"{stable_clusters}/{k}"
            r['Jaccard_Detail'] = str(cluster_jaccard)
            r['ARI_Mean'] = ari_mean
            r['ARI_Std'] = ari_std

    jaccard_results.append({
        'K': k,
        'Overall_Jaccard': overall_jaccard,
        'Stable_Clusters': stable_clusters,
        'Total_Clusters': k,
        'Cluster_Jaccards': cluster_jaccard
    })

    ari_results.append({
        'K': k,
        'ARI_Mean': ari_mean,
        'ARI_Std': ari_std
    })

# ============================================================
# SAVE RESULTS TABLE
# ============================================================
df_results = pd.DataFrame(results)
df_results.to_excel('comparison_table.xlsx', index=False)
print("\n\nResults saved: comparison_table.xlsx")

# ============================================================
# PLOTS
# ============================================================

# 1. Elbow Plot
fig, ax = plt.subplots(figsize=(10, 6))
inertias = [r['Inertia'] for r in results]
ax.plot(K_range, inertias, 'bo-', linewidth=2, markersize=10)
ax.set_xlabel('Number of Clusters (K)')
ax.set_ylabel('Inertia')
ax.set_title('Elbow Method')
ax.set_xticks(K_range)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig('elbow_plot.png', dpi=150)
print("Plot saved: elbow_plot.png")

# 2. Metrics Comparison
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Calinski-Harabasz
ax1 = axes[0]
calinski_scores = [r['Calinski_Harabasz'] for r in results]
bars1 = ax1.bar(K_range, calinski_scores, color='steelblue', alpha=0.8)
ax1.set_xlabel('Number of Clusters (K)')
ax1.set_ylabel('Calinski-Harabasz Index')
ax1.set_title('Calinski-Harabasz Index (higher = better)')
ax1.set_xticks(K_range)
# Highlight best
best_idx = np.argmax(calinski_scores)
bars1[best_idx].set_color('darkgreen')

# Silhouette
ax2 = axes[1]
silhouette_scores = [r['Silhouette'] for r in results]
bars2 = ax2.bar(K_range, silhouette_scores, color='coral', alpha=0.8)
ax2.set_xlabel('Number of Clusters (K)')
ax2.set_ylabel('Silhouette Score')
ax2.set_title('Silhouette Score (higher = better)')
ax2.set_xticks(K_range)
ax2.set_ylim(0, max(silhouette_scores) * 1.2)
# Highlight best
best_idx = np.argmax(silhouette_scores)
bars2[best_idx].set_color('darkgreen')

plt.tight_layout()
plt.savefig('metrics_comparison.png', dpi=150)
print("Plot saved: metrics_comparison.png")

# 3. Stability Comparison (Jaccard + ARI)
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

# Jaccard
ax1 = axes[0]
overall_jaccards = [r['Overall_Jaccard'] for r in jaccard_results]
bars1 = ax1.bar(K_range, overall_jaccards, color='mediumpurple', alpha=0.8)
ax1.axhline(y=0.85, color='red', linestyle='--', linewidth=2, label='Threshold (0.85)')
ax1.set_xlabel('Number of Clusters (K)')
ax1.set_ylabel('Overall Jaccard Index')
ax1.set_title('Jaccard Bootstrap Stability')
ax1.set_xticks(K_range)
ax1.set_ylim(0, 1)
ax1.legend()

for i, bar in enumerate(bars1):
    if overall_jaccards[i] >= 0.85:
        bar.set_color('darkgreen')
    else:
        bar.set_color('orange')

# ARI
ax2 = axes[1]
ari_means = [r['ARI_Mean'] for r in ari_results]
ari_stds = [r['ARI_Std'] for r in ari_results]
bars2 = ax2.bar(K_range, ari_means, yerr=ari_stds, color='teal', alpha=0.8, capsize=5)
ax2.axhline(y=0.80, color='red', linestyle='--', linewidth=2, label='Threshold (0.80)')
ax2.set_xlabel('Number of Clusters (K)')
ax2.set_ylabel('Adjusted Rand Index (Mean ± SD)')
ax2.set_title('ARI Bootstrap Stability')
ax2.set_xticks(K_range)
ax2.set_ylim(0, 1)
ax2.legend()

for i, bar in enumerate(bars2):
    if ari_means[i] >= 0.80:
        bar.set_color('darkgreen')
    else:
        bar.set_color('orange')

plt.tight_layout()
plt.savefig('stability_comparison.png', dpi=150)
print("Plot saved: stability_comparison.png")

# ============================================================
# SUMMARY
# ============================================================
print("\n" + "=" * 70)
print("SUMMARY - K SELECTION")
print("=" * 70)
print("\n{:<5} {:<12} {:<10} {:<10} {:<12} {:<12}".format(
    'K', 'Calinski-H', 'Silhouette', 'Jaccard', 'ARI', 'Stable'))
print("-" * 70)
for r in results:
    print("{:<5} {:<12.2f} {:<10.3f} {:<10.3f} {:<12.3f} {:<12}".format(
        r['K'], r['Calinski_Harabasz'], r['Silhouette'],
        r['Jaccard_Overall'], r['ARI_Mean'], r['Stable_Clusters']))

# Recommendation
best_calinski_k = K_range[np.argmax(calinski_scores)]
best_silhouette_k = K_range[np.argmax(silhouette_scores)]
stable_jaccard_ks = [K_range[i] for i, j in enumerate(overall_jaccards) if j >= 0.85]
stable_ari_ks = [K_range[i] for i, a in enumerate(ari_means) if a >= 0.80]

print("\n" + "=" * 70)
print("RECOMMENDATION")
print("=" * 70)
print(f"Best K by Calinski-Harabasz: {best_calinski_k}")
print(f"Best K by Silhouette: {best_silhouette_k}")
print(f"Stable K by Jaccard (≥0.85): {stable_jaccard_ks if stable_jaccard_ks else 'None'}")
print(f"Stable K by ARI (≥0.80): {stable_ari_ks if stable_ari_ks else 'None'}")

# Final recommendation
both_stable = set(stable_jaccard_ks) & set(stable_ari_ks)
print(f"\nStable by BOTH metrics: {list(both_stable) if both_stable else 'None'}")

print("\n=== K SELECTION COMPLETED ===")
