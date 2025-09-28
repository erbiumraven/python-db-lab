# Python DB Lab

Project for working with MongoDB and PostgreSQL, comparing data between databases, and exporting to CSV / analyzing with
Pandas.

## Prerequisites

Before running the project, make sure the following are installed on your system:

- Python 3.11 or higher
- pip (Python package manager)
- Docker with Docker Compose support

## Python Environment Setup

It is recommended to use a **Python virtual environment** to isolate project dependencies:

```bash
# Create a virtual environment
python -m venv venv

# Activate the virtual environment (Linux / macOS)
source venv/bin/activate

# Activate the virtual environment (Windows)
venv\Scripts\activate
```

Once the environment is activated, you can install the project dependencies:

```bash
pip install -r requirements.txt
```

## Preparing Test Data

The project requires test data to work.

By default, preloaded data is available in the file: [customers.json](assets/customers.json)

If you want to work with different data, you can replace `customers.json` with your own file.

Additionally, you can generate a new test data using a script [generate_customers](src/scripts/generate_customers.py)
if needed. This allows you to create a fresh array of test data programmatically. Simply run the script, and it will
automatically create a new set of test data and save it to the `customers.json` file.

**Example:**

```bash
python src/scripts/generate_customers.py
```

**Important:**

- The data must conform to the schema defined in [schemas](src/schema/schemas.py).
- This step can be skipped if the default test data is sufficient.

## Running Databases in Containers

The project uses **MongoDB** and **PostgreSQL** for storing customer data.  
Both databases run in Docker containers using **Docker Compose**.

### Starting the Databases

From the project root directory, run:

```bash
docker-compose up -d
```

This command:

- Starts MongoDB and PostgreSQL containers.
- Creates necessary volumes for data persistence.
- Automatically loads the default test data from `customers.json` into the databases on the first container startup.

### Data Persistence and Reloading

After the first startup, the data is stored in the `data` folder in the project root and persists between container
restarts.

To reload the databases with fresh data (for example, if you modified customers.json):

- Stop the containers:

```bash
docker-compose down -v
```

- Delete the `data` folder in the project root.

- Start the containers again:

```bash
docker-compose up -d
```

The databases will automatically load the updated `customers.json` data on first startup after the `data` folder is
removed.

## Running the Application

Once the databases are running and test data is loaded, you can run the application to compare data between MongoDB and
PostgreSQL and perform any analysis.

From the project root directory, run the main script that performs the data comparison:

```bash
python src/main.py
```

This will:

- Fetch customer data from MongoDB and PostgreSQL.
- Count the number of rows in the inner join of all three tables in PostgreSQL and, correspondingly, the number of
  documents in the MongoDB collection.
- Perform a SELECT in PostgreSQL and a find in MongoDB using at least one condition, returning matching results in their
  respective structures.
- Compare customers, orders, and shipments, printing mismatches including differences in names and dates.
- Store the results of the SELECT query and find function in a Pandas DataFrame for further analysis.
- export Pandas DataFrame to CSV files.

**Important:** Note that venv should be already be activated at this stage.