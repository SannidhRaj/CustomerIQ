<div align="center">

<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" width="64" height="64" fill="none">
  <rect width="64" height="64" rx="16" fill="#EEF2FF"/>
  <path d="M32 13 A19 19 0 0 1 50.1 26.1" stroke="#6366F1" stroke-width="6.5" stroke-linecap="round"/>
  <path d="M50.1 34.0 A19 19 0 0 1 38.1 49.9" stroke="#0EA5E9" stroke-width="6.5" stroke-linecap="round"/>
  <path d="M30.0 50.9 A19 19 0 0 1 14.6 39.8" stroke="#D97706" stroke-width="6.5" stroke-linecap="round"/>
  <path d="M13.1 32 A19 19 0 0 1 19.1 18.0" stroke="#10B981" stroke-width="6.5" stroke-linecap="round"/>
  <path d="M24.9 14.4 A19 19 0 0 1 29.0 13.2" stroke="#EC4899" stroke-width="6.5" stroke-linecap="round"/>
  <circle cx="32" cy="32" r="6" fill="#4F46E5"/>
</svg>

<h1>CustomerIQ</h1>

<p><strong>Unsupervised Customer Segmentation, Cluster Profiling, and Interactive Analytics Dashboard</strong></p>

<p>
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Scikit--Learn-Clustering%20%26%20PCA-F7931E?style=flat-square&logo=scikit-learn&logoColor=white" alt="Scikit-Learn" />
  <img src="https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=flat-square&logo=streamlit&logoColor=white" alt="Streamlit" />
  <img src="https://img.shields.io/badge/Plotly-Interactive%20Charts-3F4F75?style=flat-square&logo=plotly&logoColor=white" alt="Plotly" />
  <img src="https://img.shields.io/badge/Pandas-Data%20Pipeline-150458?style=flat-square&logo=pandas&logoColor=white" alt="Pandas" />
  <img src="https://img.shields.io/badge/License-MIT-10B981?style=flat-square" alt="MIT License" />
</p>

<p>
  <a href="#overview">Overview</a> &middot;
  <a href="#machine-learning-workflow">Workflow</a> &middot;
  <a href="#the-five-customer-segments">Segments</a> &middot;
  <a href="#visualizations">Visualizations</a> &middot;
  <a href="#running-locally">Setup</a>
</p>

</div>

---

## Overview

**CustomerIQ** is an end-to-end unsupervised machine learning project that groups retail customers into distinct behavioral and demographic segments without predefined labels. Starting from **2,240** raw customer records and **22** features, the pipeline cleans the data to **2,236** customers, engineers **15** core behavioral features, reduces dimensionality via **3D PCA**, and compares **K-Means** against **Ward-linkage Agglomerative Clustering**.

The final five clusters are exported to `Report/cluster_profile.csv` and served through a light-theme **Streamlit** analytics dashboard (`dashboard/app.py`) with interactive Plotly charts, cohort filtering, and real-time segment assignment using a **15-NN** classifier in 3D PCA space.

### Key Highlights

| Cleaned Cohort | Discovered Segments | 3D PCA Variance | Ward Silhouette (K=5) | Peak Campaign Response |
| :---: | :---: | :---: | :---: | :---: |
| **2,236 Customers** | **5 Clusters** | **44.95%** | **0.3639** | **32.0% (Cluster 3)** |

### Why I Built This

Customers differ sharply in income, family size, preferred purchase channels, and campaign responsiveness. Some spend heavily with minimal prompting, others wait for deals, and many browse the website frequently without converting. Because the dataset contains no pre-existing segment labels, unsupervised clustering reveals natural customer groups and turns them into concrete marketing actions.

<details>
<summary><strong>Project Structure (click to expand full repository tree)</strong></summary>

```text
CustomerIQ/
├── .gitignore
├── LICENSE
├── Notebook.ipynb
├── Model.ipynb
├── .streamlit/
│   └── config.toml
├── dashboard/
│   ├── app.py
│   └── requirements.txt
├── Data/
│   ├── customer_segmentation.csv
│   └── processed_data.csv
└── Report/
    ├── Final_Report.md
    ├── cluster_profile.csv
    └── figure/
        ├── workflow.svg
        ├── EDA/
        │   ├── Correlation Matrix Heatmap.png
        │   └── Customer Features - Pairwise Relationships.png
        └── model/
            ├── Customer Segmentation - 2D PCA Visualization.png
            ├── Customer Segmentation - 3D PCA Visualization.png
            ├── Elbow_Method.png
            ├── silhouette_score.png
            ├── combined_elbow_silhouette.png
            ├── kmeans_3d_clusters.png
            ├── agglomerative_3d_clusters.png
            ├── model_comparison.png
            ├── income_vs_spending_clusters.png
            └── cluster_profile_heatmap.png
```

</details>

---

## Machine Learning Workflow

![ML Workflow](figure/workflow.svg)

<details>
<summary><strong>Interactive Mermaid Diagram (renders on GitHub)</strong></summary>

```mermaid
flowchart TD
    A["Data Ingestion - 2,240 x 22"]:::ingest --> B["Cleaning - Median Income Impute and 4 Outliers Removed"]:::prep
    B --> C["Feature Engineering - 15 Core Features"]:::prep
    C --> D["One-Hot Encoding and StandardScaler - 18 Features"]:::prep
    D --> E["3D PCA - 44.95% Cumulative Variance"]:::model
    E --> F["Cluster Optimization - Elbow K=4 and Silhouette K=2..10 to K=5"]:::model
    F --> G["Model Comparison - K-Means 0.4000 vs Ward Agglomerative 0.3639"]:::model
    G --> H["Cluster Profiling - Report/cluster_profile.csv"]:::deploy
    H --> I["Streamlit Dashboard and 15-NN Segment Predictor"]:::deploy

    classDef ingest fill:#EEF2FF,stroke:#6366F1,color:#1E1B4B,stroke-width:1.5px
    classDef prep fill:#E0F2FE,stroke:#0EA5E9,color:#0C4A6E,stroke-width:1.5px
    classDef model fill:#FEF3C7,stroke:#D97706,color:#78350F,stroke-width:1.5px
    classDef deploy fill:#D1FAE5,stroke:#10B981,color:#064E3B,stroke-width:1.5px
```

</details>

* **`Notebook.ipynb`**: Loads `Data/customer_segmentation.csv`, imputes missing income, removes extreme outliers, engineers core features, generates EDA plots, applies `OneHotEncoder` and `StandardScaler`, runs 2D/3D PCA, and exports `Data/processed_data.csv`.
* **`Model.ipynb`**: Executes `Notebook.ipynb` via `%run ./Notebook.ipynb`, evaluates `K = 1..10` using WCSS (`KneeLocator`) and Silhouette Score, compares `KMeans` and `AgglomerativeClustering` at `k = 5`, exports `Report/cluster_profile.csv`, and saves all model and profiling charts.
* **`dashboard/app.py`**: Loads `Data/processed_data.csv`, runs the identical `pd.get_dummies` → `StandardScaler` → `PCA(n_components=3, random_state=42)` → `AgglomerativeClustering(n_clusters=5, linkage="ward")` pipeline, fits `KNeighborsClassifier(n_neighbors=15)` for live prediction, and serves the four-page light-theme Plotly + Streamlit app.

---

## Dataset, Cleaning & EDA

* **Raw Dataset:** `Data/customer_segmentation.csv` (`2,240` rows × `22` columns) covering customer enrollment dates from **July 30, 2012, to June 29, 2014**.
* **Missing Values:** Only `Income` had missing values (`24` rows), imputed with the median income of **$51,381.50**.
* **Outlier Removal (`4` rows):** Dropped `3` customers aged 90 or older (`2026 - Year_Birth`) and `1` customer with `Income = $666,666`.
* **Cleaned Snapshot (`2,236` customers in `Data/processed_data.csv`):**
  * **Age:** `30`–`86` years
  * **Income:** `$1,730`–`$162,397` (mean: `$51,952.61`)
  * **Total Spending:** `$5`–`$2,525` (mean: `$605.99`)

### Key EDA Takeaways

* **Income drives spending:** `Income` and `Total_Spending` correlate strongly (**+0.79**).
* **High spenders use catalogs and stores:** `Total_Spending` correlates with `NumCatalogPurchases` (**+0.78**) and `NumStorePurchases` (**+0.68**); `Income` correlates with catalog (**+0.69**) and store purchases (**+0.63**).
* **Web visits do not equal revenue:** `NumWebVisitsMonth` correlates negatively with `Income` (**-0.65**), `NumCatalogPurchases` (**-0.52**), and `Total_Spending` (**-0.50**).
* **Children lower discretionary spend:** `Total_Children` vs. `Total_Spending` is **-0.50**, while correlating positively with `NumDealsPurchases` (**+0.44**) and `NumWebVisitsMonth` (**+0.42**).
* **Recency vs. campaign acceptance:** Slightly negative (**-0.20**), meaning more recent buyers are modestly more likely to respond.

<details>
<summary><strong>Feature Engineering & Preprocessing Details (15 core features → 18 encoded → 3D PCA)</strong></summary>

| Feature | Transformation / Definition | Output Summary |
| :--- | :--- | :--- |
| **`Age`** | `2026 - Year_Birth` | `30`–`86` years after outlier removal |
| **`Customer_Tenure_Days`** | `(max(Dt_Customer) - Dt_Customer).dt.days` | `0`–`699` days relative to `2014-06-29` |
| **`Total_Spending`** | Sum of `MntWines`, `MntFruits`, `MntMeatProducts`, `MntFishProducts`, `MntSweetProducts`, `MntGoldProds` | `$5`–`$2,525` overall monetary spend |
| **`Total_Children`** | `Kidhome + Teenhome` | `0`–`3` dependents at home |
| **`Education`** | `Basic`, `2n Cycle` → `Undergraduate` (`257`); `Graduation` → `Graduate` (`1,127`); `Master`, `PhD` → `PostGraduate` (`856`) | 3 ordered tiers *(counts before outlier removal)* |
| **`Living_With`** | `Married`, `Together` → `Partner` (`1,444`); `Single`, `Divorced`, `Widow`, `Alone`, `Absurd`, `YOLO` → `Alone` (`796`) | 2 household tiers *(counts before outlier removal)* |

* **Dropped Columns (`12`):** `ID`, `Year_Birth`, `Marital_Status`, `Kidhome`, `Teenhome`, `Dt_Customer`, and the 6 individual `Mnt*` columns.
* **Encoding & Scaling:** `OneHotEncoder` expands `Education` (`3`) and `Living_With` (`2`) into **18** numeric columns, scaled via `StandardScaler`.
* **PCA Variance Explained:**
  * **2D PCA:** `34.55%` (`PC1`: `23.16%`, `PC2`: `11.39%`)
  * **3D PCA:** `44.95%` (`PC1`: `23.16%`, `PC2`: `11.39%`, `PC3`: `10.41%`) — used as the clustering input space.

</details>

---

## Model Evaluation & Optimal Cluster Selection

* **Elbow Method (`KneeLocator` on WCSS for `K = 1..10`):** Identified **`K = 4`** as the mathematical elbow.
* **Silhouette Score (`K = 2..10`):** Peaked at **`K = 8` (`0.405`)**, with a sharp jump from `K = 4` (`0.358`) to **`K = 5` (`0.400`)** before plateauing. **`K = 5`** was chosen as the best balance between separation and business interpretability.

<details>
<summary><strong>Full Silhouette Score Sweep (K = 2 to K = 10)</strong></summary>

| Number of Clusters (K) | Silhouette Score (K-Means) |
| :---: | :---: |
| `2` | `0.372` |
| `3` | `0.308` |
| `4` | `0.358` |
| **`5` (Selected)** | **`0.400`** |
| `6` | `0.399` |
| `7` | `0.403` |
| `8` (Peak) | `0.405` |
| `9` | `0.401` |
| `10` | `0.403` |

</details>

### K-Means vs. Ward Agglomerative Clustering (`k = 5`)

| Metric | K-Means (`random_state=42`) | Agglomerative (`linkage='ward'`) |
| :--- | :---: | :---: |
| **Silhouette Score** | **0.4000** | `0.3639` |
| **Cluster Sizes** | `563, 522, 353, 365, 433` | `534, 571, 444, 353, 334` |
| **Used for Final Profiles** | No | **Yes** (`Report/cluster_profile.csv`) |

*(Note: Only WCSS and Silhouette Score were calculated; Davies-Bouldin Index and Calinski-Harabasz Score were not computed.)*

**New Customer Prediction Helper:** Because `AgglomerativeClustering` does not provide a `.predict()` method for unseen observations, `dashboard/app.py` fits `KNeighborsClassifier(n_neighbors=15)` on the 3D PCA embeddings and Agglomerative cluster labels. User inputs run through the exact same encoding, scaling, and 3D PCA pipeline before matching against the 15 nearest historical customers.

---

## The Five Customer Segments

| Cluster | Segment Profile | Size | Avg. Income | Avg. Spend | Avg. Kids | Web Visits/Mo | Deal Purchases | Campaign Response |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0** | High spenders, with partner | `534` (`23.88%`) | `$72,808` | `$1,237` | `0.51` | `3.58` | `1.96` | `17%` |
| **1** | Budget, with partner | `571` (`25.54%`) | `$38,327` | `$214` | `1.14` | `6.13` | `2.21` | **`4%`** |
| **2** | Budget, living alone | `444` (`19.86%`) | `$36,960` | `$166` | `1.27` | `6.66` | `2.59` | `14%` |
| **3** | High spenders, living alone | `353` (`15.79%`) | `$70,723` | `$1,190` | `0.46` | `3.73` | `1.86` | **`32%`** |
| **4** | Budget postgraduates, with partner | `334` (`14.94%`) | `$41,995` | `$236` | **`1.42`** | `6.61` | **`3.26`** | `14%` |

* **Cluster 0 (High spenders, with partner):** Highest income and spending, 100% partnered, heavy store (`8.66`) and catalog (`5.50`) buyers. *Strategy:* Offer premium bundles and loyalty rewards.
* **Cluster 1 (Budget, with partner):** Largest segment, 100% partnered and mostly graduates (`77.41%`), frequent web visitors (`6.13/mo`) with the lowest campaign response (`4%`). *Strategy:* Test low-cost offers before allocating heavy campaign spend.
* **Cluster 2 (Budget, living alone):** `99.32%` living alone, lowest income and spending, highest monthly web visits (`6.66/mo`). *Strategy:* Target with compact single-person packs and digital promos.
* **Cluster 3 (High spenders, living alone):** 100% living alone, affluent, top web buyers (`5.79`), longest tenure (`376` days), and highest campaign response (`32%`). *Strategy:* Prioritize for new campaign launches and early-access offers.
* **Cluster 4 (Budget postgraduates, with partner):** `87.13%` postgraduates, 100% partnered, most children at home (`1.42`), lowest recency (`45.64` days), zero complaints, and highest deal purchases (`3.26`). *Strategy:* Promote family value packs and discount-led offers.

---

## Visualizations

### Exploratory Data Analysis (`Report/figure/EDA/`)

<table>
  <tr>
    <td align="center" width="50%">
      <img src="figure/EDA/Customer%20Features%20-%20Pairwise%20Relationships.png" alt="Pairwise Feature Relationships" width="100%" /><br/>
      <sub><b>Pairwise Relationships:</b> Distributions and scatter plots before outlier removal, exposing the $666,666 income and &gt;120 age outliers.</sub>
    </td>
    <td align="center" width="50%">
      <img src="figure/EDA/Correlation%20Matrix%20Heatmap.png" alt="Correlation Matrix Heatmap" width="100%" /><br/>
      <sub><b>Correlation Matrix Heatmap:</b> Pearson correlations across cleaned numeric features (<code>n = 2,236</code>), showing income-spending (<code>+0.79</code>) and web-visit (<code>-0.65</code>) links.</sub>
    </td>
  </tr>
</table>

### PCA & Optimal Cluster Selection (`Report/figure/model/`)

<table>
  <tr>
    <td align="center" width="50%">
      <img src="figure/model/Customer%20Segmentation%20-%202D%20PCA%20Visualization.png" alt="2D PCA Visualization" width="100%" /><br/>
      <sub><b>2D PCA Projection (34.55% Variance):</b> Clear separation into two bands along PC2 driven largely by <code>Living_With</code>.</sub>
    </td>
    <td align="center" width="50%">
      <img src="figure/model/Customer%20Segmentation%20-%203D%20PCA%20Visualization.png" alt="3D PCA Visualization" width="100%" /><br/>
      <sub><b>3D PCA Projection (44.95% Variance):</b> Three-dimensional feature embedding passed directly into clustering.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="figure/model/Elbow_Method.png" alt="Elbow Method" width="100%" /><br/>
      <sub><b>Elbow Method (WCSS):</b> K-Means inertia across <code>K = 1..10</code>, with steep reductions through <code>K = 4–5</code>.</sub>
    </td>
    <td align="center" width="50%">
      <img src="figure/model/silhouette_score.png" alt="Silhouette Score vs K" width="100%" /><br/>
      <sub><b>Silhouette Score vs. K:</b> Sharp rise from <code>0.358</code> (<code>K=4</code>) to <code>0.400</code> (<code>K=5</code>), peaking at <code>0.405</code> (<code>K=8</code>).</sub>
    </td>
  </tr>
  <tr>
    <td align="center" colspan="2">
      <img src="figure/model/combined_elbow_silhouette.png" alt="Combined Elbow and Silhouette" width="68%" /><br/>
      <sub><b>Combined Elbow &amp; Silhouette View:</b> Dual-axis summary highlighting the selected <code>K = 5</code> (<code>Silhouette = 0.400</code>).</sub>
    </td>
  </tr>
</table>

### Model Results & Cluster Profiling (`Report/figure/model/`)

<table>
  <tr>
    <td align="center" width="50%">
      <img src="figure/model/kmeans_3d_clusters.png" alt="K-Means 3D Clusters" width="100%" /><br/>
      <sub><b>K-Means 3D Clusters (k = 5):</b> Cluster assignments (<code>563, 522, 353, 365, 433</code>) with black star centroids.</sub>
    </td>
    <td align="center" width="50%">
      <img src="figure/model/agglomerative_3d_clusters.png" alt="Agglomerative 3D Clusters" width="100%" /><br/>
      <sub><b>Agglomerative 3D Clusters (k = 5):</b> Ward-linkage cluster assignments (<code>534, 571, 444, 353, 334</code>) used for final profiling.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="figure/model/model_comparison.png" alt="Model Comparison" width="100%" /><br/>
      <sub><b>Model Comparison:</b> Silhouette Scores (<code>0.4000</code> vs. <code>0.3639</code>) and cluster size distributions for both algorithms.</sub>
    </td>
    <td align="center" width="50%">
      <img src="figure/model/income_vs_spending_clusters.png" alt="Income vs Total Spending Clusters" width="100%" /><br/>
      <sub><b>Income vs. Total Spending:</b> Clusters <code>0</code> and <code>3</code> occupy the high-value tier while Clusters <code>1</code>, <code>2</code>, and <code>4</code> form the budget tier.</sub>
    </td>
  </tr>
  <tr>
    <td align="center" colspan="2">
      <img src="figure/model/cluster_profile_heatmap.png" alt="Cluster Profile Heatmap" width="72%" /><br/>
      <sub><b>Cluster Profile Heatmap:</b> Exact feature means per cluster shaded by Z-score, highlighting Cluster <code>3</code>'s <code>32%</code> response rate and Cluster <code>4</code>'s deal affinity (<code>3.26</code>).</sub>
    </td>
  </tr>
</table>

---

## Dashboard Pages & Tech Stack

* **Tech Stack:** Python 3.x, Pandas, NumPy, Matplotlib, Seaborn, Scikit-learn, Kneed, Plotly, Streamlit, Jupyter Notebook.
* **Dashboard Pages (`dashboard/app.py` — Light Theme + Floating Top Navbar):**
  * **Overview:** Inline cohort filters (`Segments`, `Education`, `Living with`, `Reset filters`), 5 KPI cards, segment distribution donut, Total/Average spending toggle bar, income brackets, income vs. spending scatter, demographic Education/Living-with toggle, channel/response comparison, and 3D PCA view.
  * **Customer Segments:** 5 cluster profile cards, segment count bar, dual-axis income & spending benchmark, normalized radar chart, Z-score heatmap / demographic composition toggle, and interactive feature boxplot.
  * **Predict:** 3-section customer intake form with validation notes, predicted segment card with PCA coordinates, entered-vs-cluster benchmark table, 15-NN neighbor vote share bar, and market position scatter pin.
  * **Dataset Explorer:** 4 dataset overview KPIs, **Data preview & export** tab (text search, row cap, formatted table, `segments.csv` download), and **Column information** descriptive stats tab.

---

## Limitations & Future Improvements

**Limitations:**
* **3D PCA Variance:** 3 components retain **44.95%** of total variance, leaving ~55% of variance unused during clustering.
* **Mixed-Data Scaling:** Standardizing one-hot-encoded categorical features (`Education`, `Living_With`) gives binary indicators strong Euclidean leverage in PCA, causing `Living_With` to dominate PC2.
* **Hardcoded Reference Year:** `Age` is computed as `2026 - Year_Birth` while `Dt_Customer` spans `2012`–`2014`.
* **Combined Plot Slice:** In `Model.ipynb` Cell 8, `wcss[:len(k_range)]` slices `K = 1..9` WCSS values against `K = 2..10` on `combined_elbow_silhouette.png` (`Elbow_Method.png` plots `K = 1..10` properly).
* **In-Memory Fitting:** `dashboard/app.py` fits the scaler, PCA, Agglomerative model, and 15-NN classifier on startup via `@st.cache_resource` rather than loading serialized artifacts.

**Future Improvements:**
* Evaluate mixed-data clustering methods (K-Prototypes, Gower distance) alongside GMM or HDBSCAN.
* Add Davies-Bouldin Index and Calinski-Harabasz Score validation and test higher PCA variance thresholds.
* Incorporate product-category spend shares (`MntWines`, `MntMeatProducts`, etc.) and serialize trained pipeline artifacts with `joblib`.
* Fix the `wcss` slice in `Model.ipynb` Cell 8 and parameterize the reference year for `Age`.

---

## Running Locally

```bash
git clone https://github.com/SannidhRaj/CustomerIQ.git
cd CustomerIQ

python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate

# Install dashboard dependencies
pip install -r dashboard/requirements.txt

# Launch the Streamlit app
streamlit run dashboard/app.py
```

To re-run the analysis notebooks and regenerate `Data/processed_data.csv`, `Report/cluster_profile.csv`, or the saved figures, install the notebook dependencies (`pip install numpy matplotlib seaborn kneed jupyter`) and execute `Notebook.ipynb` followed by `Model.ipynb` from the repository root.
