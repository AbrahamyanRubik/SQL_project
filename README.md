# Amazon Analytics & ETL Data Warehouse

A complete, end-to-end Data Engineering and Analytics project that extracts, transforms, and loads (ETL) a large Amazon product and review dataset into a local MySQL database using Python, Pandas, and Docker.

---

## Part 1: Project Overview & Key Ideas

This project was built to handle, clean, and analyze millions of Amazon product reviews and product metadata. Because processing this much data locally can crash a standard machine, the pipeline is engineered for memory efficiency.

**The dataset is available on Kaggle:**  
https://www.kaggle.com/datasets/karkavelrajaj/amazon-sales-dataset

### Core Engineering Concepts

- **Memory Optimization (Chunking):** Instead of loading millions of review rows into RAM all at once, the Python orchestrator streams the data in chunks of 200,000 rows. It processes the chunk, pushes it to MySQL, dumps the memory, and grabs the next one.
- **Representative Sampling:** A deterministic 15% random sample is applied to the massive reviews file, reducing it to a manageable size for local processing without losing statistical integrity.
- **The Snowflake Schema:** A fully normalized relational database architecture is used. A central Fact table holds review transactions, surrounded by Dimension tables (products, customers, categories), and a Many-to-Many Bridge table connects products to their multiple sub-categories.
- **JSON Lines Parsing:** Messy `JSONL` metadata is unpacked from arrays and mapped properly to SQL bridge tables.

### The 10 Analytical Questions We Answer

Using advanced SQL features like Window Functions (`NTILE`, `RANK`, `ROW_NUMBER`), CTEs, and multi-table Joins, the `queries.sql` file answers these core business questions:

1. **The Category Synergy Matrix:** Which combination of sub-categories co-occurs most in customer histories, and does it drive a higher positive ratio?
2. **The Shopper Tier Breakdown:** Divided into 4 quartiles by total orders, how does sentiment and verified-purchase rate differ?
3. **Fake Review Suspect Detection:** Identifying suspicious accounts with high positivity, no verified purchases, and near-zero helpful votes.
4. **The Prime Premium Analysis:** Do Prime-eligible products command higher prices per category and release year?
5. **Hype vs. Durability Curve:** How does a product's positive ratio shift from Launch Month to 1+ year later?
6. **The Noise Review Detector:** Which categories generate the highest ratio of reviews that nobody found helpful?
7. **The Discount Chaser Behavior:** Do customers who mainly buy discounted products leave more positive reviews than full-price buyers?
8. **The Sleeper Product Curve:** Identifying products where Year-2 reviews completely doubled Year-1, indicating late viral discovery.
9. **Reviewer Burnout:** Do power reviewers (10+ reviews) become more critical over time?
10. **The Pandemic Shopping Surge:** Which product categories went viral during the peak of the 2020–2021 pandemic with 80%+ positive sentiment?

---

## Part 2: How to Install & Run Locally

Follow these steps to spin the project up on your own machine.

### Prerequisites

- **Python 3.9+** installed.
- **Git** installed.
- **MySQL Server** running locally (either via Docker or natively).

### Step 1: Clone the Repository

```bash
git clone https://github.com/YourOrganizationName/amazon_etl.git
cd amazon_etl
```

### Step 2: Configure Database Credentials

Open `app_python/load.py` and update the connection settings to match your environment:

```python
DB_USER     = 'your_mysql_username'
DB_PASSWORD = 'your_actual_password'
DB_HOST     = 'localhost'
DB_PORT     = '3306'
DB_NAME     = 'AmazonAnalytics'
```

### Step 3: Install Dependencies & Build Schema

Install the required Python libraries:

```bash
pip install pandas sqlalchemy pymysql
```

Then open your MySQL client, connect to your server, and run `sql/schema.sql` to create the empty database and tables.

### Step 4: Run the ETL Pipeline

Fire the main orchestrator from the `app_python/` directory:

```bash
cd app_python
python main.py
```

This will extract the raw files, clean them, and stream all sampled rows straight into your MySQL database.

### Step 5: Run the Analytics

Once the terminal prints **PIPELINE COMPLETE**, open `sql/queries.sql` in your MySQL client. Uncomment any block and run it to explore the analytical results.

---

## Part 3: Project Structure

```
amazon_etl/
│
├── app_python/
│   ├── extract.py      # Reads raw CSV and JSONL source files
│   ├── transform.py    # Cleans, filters, samples and shapes data
│   ├── load.py         # Pushes DataFrames to MySQL via SQLAlchemy
│   └── main.py         # Pipeline orchestrator (run this)
│
├── sql/
│   ├── schema.sql      # CREATE DATABASE + CREATE TABLE statements
│   └── queries.sql     # 10 analytical queries (all commented out)
│
├── data/
│   └── archive/        # Place your downloaded Kaggle CSV/JSONL files here
│
├── .gitignore
└── README.md
```

---

## Part 4: Expected Data Files

Place these files inside `data/archive/` before running the pipeline:

| File | Description |
|------|-------------|
| `products.csv` | Core product catalogue with price, rating, Prime flag |
| `product_details.jsonl` | JSON Lines file with nested category arrays per product |
| `customers.csv` | Customer profiles with order and review counts |
| `reviews.csv` | Raw review rows (review_id, rating, date, helpful votes) |
