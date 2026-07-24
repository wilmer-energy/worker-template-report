# Payroll GraphQL Batch Exporter & Excel Reporter

A Python script designed to extract large volumes of payroll data via GraphQL queries and export them into a unified Excel report.

## 📌 Overview

To generate the final report, data must be fetched individually for each employer. Given that there are **over 1,000 employers**, making standard sequential requests is inefficient and prone to failure.

This project solves this by implementing an efficient extraction flow:
* **Concurrent Execution in Batches:** Requests are executed in parallel in batches of **10 employers** at a time, with a **3-second delay** between batches to prevent triggering API rate limits.
* **Fault Tolerance & State Persistence:** The raw query results for each batch are saved directly as `.json` files. If the execution fails midway, it can be resumed without re-fetching already completed data.
* **Data Transformation:** Once all JSON files are generated, a separate mapper parses and converts them into the final structured `.xlsx` spreadsheet.

---

## 🚀 Prerequisites

Make sure you have Python 3.8+ installed on your system.

---

## 🛠️ Setup & Installation

Follow these steps to set up and run the project locally:

### 1. Install Dependencies

First, create and activate a virtual environment (recommended):

```bash
# On Linux/macOS
python3 -m venv venv
source venv/bin/activate

# On Windows
python -m venv venv
venv\Scripts\activate
```

Then, install the required packages:

```bash
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create a `.env` file in the root directory and provide your GraphQL API credentials:

```env
GRAPHQL_TOKEN=your_graphql_token_here
GRAPHQL_URL=https://your-payroll-api-endpoint.com/graphql
```

### 3. Configure Employers List

Rename the example employers configuration file to `employers.py`:

```bash
cp employers_example.py employers.py
```

Open `employers.py` and add the IDs of the employers you want to include in the report.

---

## 🏃 Execution Steps

Running the process is split into two distinct steps:

### Step 1: Fetch GraphQL Data (Generates JSON files)
Run the main script to start fetching payroll data in parallel batches. This process will create multiple `.json` files saving the responses incrementally.

```bash
python main.py
```

> **Note:** If the script stops or fails unexpectedly, simply run `python main.py` again. It will skip already processed employers.

### Step 2: Generate the Excel Report
Once all JSON files have been generated, run the mapper script to parse the data and create the final Excel file:

```bash
python excel_mapper.py
```

The generated `.xlsx` report will be available in the output directory.