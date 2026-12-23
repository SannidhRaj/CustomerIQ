<div align="center">

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="56" height="56" fill="none">
  <rect width="64" height="64" rx="16" fill="#EEF2FF"/>
  <path d="M32 13 A19 19 0 0 1 50.1 26.1" stroke="#6366F1" stroke-width="6.5" stroke-linecap="round"/>
  <path d="M50.1 34.0 A19 19 0 0 1 38.1 49.9" stroke="#0EA5E9" stroke-width="6.5" stroke-linecap="round"/>
  <path d="M30.0 50.9 A19 19 0 0 1 14.6 39.8" stroke="#D97706" stroke-width="6.5" stroke-linecap="round"/>
  <path d="M13.1 32 A19 19 0 0 1 19.1 18.0" stroke="#10B981" stroke-width="6.5" stroke-linecap="round"/>
  <path d="M24.9 14.4 A19 19 0 0 1 29.0 13.2" stroke="#EC4899" stroke-width="6.5" stroke-linecap="round"/>
  <circle cx="32" cy="32" r="6" fill="#4F46E5"/>
</svg>

<h1>CustomerIQ</h1>

<p><strong>Unsupervised customer segmentation and interactive Streamlit analytics dashboard</strong></p>

<p>
  <a href="https://customer-iq.streamlit.app">
    <img src="https://img.shields.io/badge/Launch%20Live%20App-CustomerIQ%20%C2%B7%20Streamlit-4F46E5?style=for-the-badge&logo=streamlit&logoColor=white" alt="CustomerIQ — Customer Analytics · Streamlit" />
  </a>
</p>

<p><strong>Live Dashboard:</strong> <a href="https://customer-iq.streamlit.app">CustomerIQ — Customer Analytics · Streamlit</a></p>

<p>
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Scikit--learn-Clustering%20%26%20PCA-F7931E?style=flat-square&logo=scikit-learn&logoColor=white" alt="Scikit-learn" />
  <img src="https://img.shields.io/badge/Streamlit-App-FF4B4B?style=flat-square&logo=streamlit&logoColor=white" alt="Streamlit" />
  <img src="https://img.shields.io/badge/Plotly-Visualizations-3F4F75?style=flat-square&logo=plotly&logoColor=white" alt="Plotly" />
  <img src="https://img.shields.io/badge/License-MIT-10B981?style=flat-square" alt="MIT License" />
</p>

</div>

---

## Overview & Workflow

Customers shop differently—some spend heavily with minimal prompting, others wait for discounts, and many browse without converting. Starting from **2,240** raw retail customer records, CustomerIQ cleans the dataset to **2,236** customers, engineers **15** behavioral features, and projects **18** standardized features into **3D PCA** (`44.95%` variance explained). After comparing K-Means (`0.4000` Silhouette) against **Ward-linkage Agglomerative Clustering (`k = 5`, `0.3639` Silhouette)**, the pipeline uses the five Agglomerative clusters for customer profiling and pairs them with a **15-NN** helper in [dashboard/app.py](dashboard/app.py) for live segment prediction.

![ML Workflow](Report/figure/workflow.svg)

---

## Customer Segments

| Cluster | Segment | Size (Share) | Avg. Income | Avg. Spend | Response | Marketing Takeaway |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| **0** | High spenders, with partner | `534` (`23.88%`) | `$72,808` | `$1,237` | `17%` | Offer premium product bundles and tiered loyalty rewards. |
| **1** | Budget, with partner | `571` (`25.54%`) | `$38,327` | `$214` | `4%` | Test low-cost offers before allocating heavy campaign spend. |
| **2** | Budget, living alone | `444` (`19.86%`) | `$36,960` | `$166` | `14%` | Target with compact single-person packs and digital promos. |
| **3** | High spenders, living alone | `353` (`15.79%`) | `$70,723` | `$1,190` | `32%` | Prioritize for new campaign launches and early-access offers. |
| **4** | Budget postgraduates, with partner | `334` (`14.94%`) | `$41,995` | `$236` | `14%` | Promote family value packs and discount-led offers. |

---

## Key Visualizations

<table>
  <tr>
    <td align="center" width="50%">
      <img src="Report/figure/model/combined_elbow_silhouette.png" alt="Optimal K Selection" width="100%" /><br/>
      <sub><b>Optimal K Selection:</b> Elbow (WCSS) &amp; Silhouette scores across <code>K = 2..10</code>, balancing separation and interpretability at <code>K = 5</code>.</sub>
    </td>
    <td align="center" width="50%">
      <img src="Report/figure/model/model_comparison.png" alt="K-Means vs Agglomerative" width="100%" /><br/>
      <sub><b>K-Means vs. Agglomerative:</b> Silhouette comparison (<code>0.4000</code> vs. <code>0.3639</code>) and cluster size balance at <code>k = 5</code>.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="Report/figure/model/income_vs_spending_clusters.png" alt="Cluster Separation" width="100%" /><br/>
      <sub><b>Cluster Separation:</b> Income vs. total spending tiers separating high-value segments (<code>C0</code>, <code>C3</code>) from budget cohorts.</sub>
    </td>
    <td align="center" width="50%">
      <img src="Report/figure/model/cluster_profile_heatmap.png" alt="Segment Behavioral Profile" width="100%" /><br/>
      <sub><b>Segment Behavioral Profile:</b> Mean feature values per cluster shaded by Z-score across demographics, channels, and response.</sub>
    </td>
  </tr>
</table>

---

## Run Locally

```bash
git clone https://github.com/SannidhRaj/CustomerIQ.git
cd CustomerIQ
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

[Read the full technical report](Report/Final_Report.md)
