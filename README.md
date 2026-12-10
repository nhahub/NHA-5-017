# Fake Price Radar

Detecting fake discounts on Amazon Egypt.

![Fake Price Radar](assets/fake-price-radar-hero.gif)

A shopper sees a product page at one moment. An inflated "old price" next to the current price makes a discount look real when the product was never sold at that old price. Fake Price Radar keeps the price history of each product and scores every snapshot against that history, so a discount can be checked instead of assumed.

[![The Fake Price Radar dashboard](assets/dashboard.png)](assets/dashboard.png)

*The dashboard, with its parts numbered as in Section 7 of the project documentation.*

## Contents

- [Problem](#problem)
- [Solution](#solution)
- [How It Works](#how-it-works)
- [Architecture](#architecture)
- [Project at a Glance](#project-at-a-glance)
- [Tech Stack](#tech-stack)
- [Repository Layout](#repository-layout)
- [How to Run](#how-to-run)
- [Documentation](#documentation)
- [Team](#team)

## Problem

Amazon Egypt listings show a current price, an old price and a discount percentage. The old price is set by the seller and is often higher than any price the product was ever sold at. Seen once, a 40% discount cannot be checked: the page does not say what the price was last week or last month, and following a product by hand is slow and easy to get wrong.

The project answers one question per product: does the recorded price history support the discount that is shown?

## Solution

Every product is tracked over time. Each snapshot is scored against the product's own price history, and the product gets one verdict with the reasons behind it.

| Verdict | What it means |
| --- | --- |
| Normal | The recorded prices do not show a suspicious pattern. |
| Watch | The price history shows some unusual signs. The chart and the reasons are worth a look before the discount is trusted. |
| Suspicious | The price history looks like a fake discount, for example the price was raised shortly before the discount appeared. |
| Not enough history | The product has too few recorded prices to judge. The system gives no verdict instead of a guess. |

The dashboard shows the verdict, a score from 0 to 100, the reasons behind the verdict, the price history chart with the flagged snapshots marked, and the list of flagged products.

In the current dataset, 71 snapshots across 7 products were scored as suspicious.

## How It Works

1. **Collect.** A price collector records the price, old price, discount, keyword, search position and seller of Amazon Egypt products, one snapshot per product per day.
2. **Store.** The snapshots are appended to SQL Server, in `dbo.PriceSnapshots`, with seller details in `dbo.Sellers`.
3. **Score.** A Jupyter notebook cleans the data, builds seven price-history features, scores every snapshot with an XGBoost classifier and an Isolation Forest, applies three detection rules, and writes `scored_prices.csv`.
4. **Show.** The Streamlit dashboard reads the scored file and the database and presents one product at a time: verdict, score, reasons, chart and flagged products.

## Architecture

The system is a batch pipeline followed by a read-only dashboard. Scores are computed ahead of time, because a verdict needs the whole price history of a product; the app only reads the results.

```mermaid
flowchart TD
    subgraph batch["Batch, run when new data is collected"]
        A["Amazon Egypt<br/>product pages"] --> B["Price collector"]
        B --> C[("SQL Server<br/>dbo.PriceSnapshots<br/>dbo.Sellers")]
        C --> D["amazon.ipynb<br/>clean the data and build seven features"]
        D --> E["Scoring<br/>XGBoost + Isolation Forest<br/>+ three rules"]
        E --> F["scored_prices.csv"]
    end
    F --> G["Dashboard, read-only<br/>detector.py analyze_price(asin)"]
    G --> H["app.py<br/>Streamlit dashboard<br/>reads SQL Server and scored_prices.csv"]
    H --> I["Shopper"]
```

The dashboard reads the snapshots from SQL Server and the scores from `scored_prices.csv`.

## Project at a Glance

[![Fake Price Radar at a glance](assets/infographic22.png)](assets/infographic22.png)

*Project summary: data, method, detection signals and results.*

## Tech Stack

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?logo=scikitlearn&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-1F3864)
![SQL Server](https://img.shields.io/badge/SQL_Server-CC2927?logo=microsoftsqlserver&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?logo=jupyter&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-3F4F75?logo=plotly&logoColor=white)

| Area | Technology | Used for |
| --- | --- | --- |
| Language | Python | Notebook, detector and dashboard |
| Database | SQL Server | Stores `dbo.PriceSnapshots` and `dbo.Sellers` |
| Data processing | pandas | Cleaning and feature building |
| Machine learning | scikit-learn, XGBoost | Isolation Forest; XGBoost classifier (`binary:logistic`) |
| Model storage | joblib | Saves and loads the trained models |
| Notebook | Jupyter Notebook | Runs cleaning, features and scoring |
| Database access | pyodbc with ODBC Driver 17 | Connects Python to SQL Server |
| Dashboard | Streamlit | The web interface |
| Charts | Plotly | The price history chart |

## Repository Layout

```
NHA-5-017/
├── Database/
│   └── schema.sql
├── Documents/
│   ├── Fake Price Radar5.pptx
│   ├── Proposal.pdf
│   ├── Literature-Review.pdf
│   ├── Requirements_Gathering.pdf
│   ├── Infographic.pdf
│   └── Fake-Price-Radar-Documentation.pdf
├── dashboard-app/
│   ├── app.py
│   ├── db_connection.py
│   ├── detector.py
│   ├── requirements.txt
│   ├── scored_prices.csv
│   └── test_connection.py
├── scraper/
│   └── amazon_daily_collector.ipynb
├── price-detection-model/
│   ├── amazon.ipynb
│   ├── detector.py
│   ├── fake_price_model.joblib
│   ├── price_snapshots.csv
│   ├── scored_prices.csv
│   ├── test_detector.py
│   └── README.md
├── assets/
│   ├── fake-price-radar-hero.gif
│   ├── dashboard.png
│   └── infographic.png
└── README.md
```

`detector.py` and `scored_prices.csv` are kept in both folders with the same content: the model folder needs them to run its tests on their own, and the dashboard needs them at run time.

## How to Run

The app runs on Windows, with Python, SQL Server and ODBC Driver 17.

```bash
git clone https://github.com/nhahub/NHA-5-017.git
cd dashboard-app
pip install -r requirements.txt
python test_connection.py
streamlit run app.py
```

Before the first run:

1. Create the database by running `Database/schema.sql` in SQL Server Management Studio. It creates `AmazonEgPrices`, the two tables and the indexes, without data.
2. Set the SQL Server instance name in `dashboard-app/db_connection.py`. The connection uses Windows authentication.
3. Keep `scored_prices.csv` in `dashboard-app/`, next to `detector.py`.

The full procedure, including how to refresh the scores from the notebook and how to run the detector tests, is in Section 5.6 of the project documentation.

## Documentation

- [Full project documentation](Documents/Documentation.pdf) covers planning and management, literature review, requirements, system analysis and design, implementation, testing and the user manual.
- [Proposal](Documents/Proposal.pdf)
- [Literature review](Documents/Literature-Review.pdf)
- [Requirements gathering](Documents/Requirements_Gathering.pdf)
- [Infographic](Documents/Infographic.pdf)

## Team

DEPI Round 5, Data Engineering track. Group ALX5_AIS5_G1.

- [Eng. Moaz Abdelsamad Rezq Mohamed](https://www.linkedin.com/in/moaz-abdelsamad-758b01267), Team Leader
- [Eng. Mohamed Zoher Mohamed Ibrahim](https://www.linkedin.com/in/mohamed-zoher-391712286)
- [Eng. Abdelrahman Ali Mohamed Ali](https://www.linkedin.com/in/abdelrahman-ali-hmeda-54596420a)
- [Eng. Amr Ibrahim Mohamed Ali Ahmed](https://www.linkedin.com/in/amr-ibrahim-3845b5347/)

Instructor: [Eng. Mohammed Hamed](https://www.linkedin.com/in/mohammed-hamed-b81064195)

## Acknowledgements

This project was completed as the final project of the [Digital Egypt Pioneers Initiative (DEPI)](https://depi.gov.eg/), Round 5, in the Data Engineering track. The team thanks DEPI for the training and the opportunity to build it, and Eng. Mohammed Hamed for his guidance and supervision throughout the project.
