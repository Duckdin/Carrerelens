import sqlite3
from datetime import datetime, timezone
import json

DATABASE_NAME = "careerlens.db"
SCHEMA_FILE = "schema.sql"

def initialize_database():
    """Initialize the CareerLens SQLite database."""

    # 1. Read the schema.sql file
    with open(SCHEMA_FILE, "r", encoding="utf-8") as file:
        schema = file.read()

    # 2. Establish a connection to the database
    database_connection = sqlite3.connect(DATABASE_NAME)

    try:
        cursor = database_connection.cursor()

        # 3. Execute the SQL schema
        cursor.executescript(schema)

        # 4. Commit the changes
        database_connection.commit()

    except sqlite3.Error as e:
        print(f"An error occurred: {e}")

    finally:
        # 5. Close the connection
        database_connection.close()


def insert_jobs(cleaned_jobs):
    """Inserting the API data into the database"""

    if not cleaned_jobs:
        return 

    # Establish a connection to the database
    connection = sqlite3.connect(DATABASE_NAME)

    try:
        cursor = connection.cursor()

        # creating the shape of the query and the values needed to add
        query = """
        INSERT INTO JOB (
        jobID, 
        jobTitle, 
        company, 
        city, 
        employmentTypes, 
        applicationLink, 
        description, 
        country, 
        isRemote, 
        minSalary, 
        maxSalary, 
        salaryPeriod,
        postedAt,
        source,
        collectedAt
        )

        VALUES (
        :job_id, 
        :job_title, 
        :company, 
        :city, 
        :employment_types, 
        :application_link, 
        :description , 
        :country, 
        :is_remote, 
        :min_salary, 
        :max_salary, 
        :salary_period, 
        :posted_at, 
        :source, 
        :collected_at
        )

        ON CONFLICT (source, jobID) DO NOTHING;
        """

        # array that stores the clean dictionary values from the job
        job_records = []

        # gettint the currentt time
        collected_at = datetime.now(timezone.utc).isoformat()

        for job in cleaned_jobs:
            # 1. Create a copy of the job dictionary
            record = job.copy()

            # 2. Convert employment_types into JSON text
            employment_types_json = json.dumps(job["employment_types"])
            record["employment_types"] = employment_types_json # replace the list with the JSON text

            # 3. Add collected_at to the dictionary
            record["collected_at"] = collected_at

            # 4. Append the dictionary to job_records
            job_records.append(record)

        # execute many for the query we define using the data from the job_records list which stores all the dictionary job
        cursor.executemany(query, job_records)

        # add the new query into the database
        connection.commit()

    except sqlite3.Error as e:
        connection.rollback()
        print(f"An error occurred: {e}")
        raise

    finally:
        connection.close()


def retrieve_jobs():
    """Retrieve stored jobs in the CareerLens format."""

    connection = sqlite3.connect(DATABASE_NAME)
    connection.row_factory = sqlite3.Row

    try:
        cursor = connection.cursor()

        # 1. Define the SELECT query using aliases
        retrieve_query = """
        SELECT 
        jobID AS job_id,
        jobTitle AS job_title,
        company, 
        city,
        employmentTypes AS employment_types,
        applicationLink AS application_link,
        description,
        country,
        isRemote AS is_remote,
        minSalary AS min_salary,
        maxSalary AS max_salary,
        salaryPeriod AS salary_period,
        postedAt AS posted_at,
        source,
        collectedAt AS collected_at
        FROM JOB;
        """

        # 2. Execute the query
        cursor.execute(retrieve_query)

        # 3. Retrieve all rows using fetchall()
        rows = cursor.fetchall() # gets all matching rows 

        # 4. Create an empty list for jobs
        jobs = []

        # 5. Loop through the rows
        for job in rows:

            # Convert the row into a dictionary
            dict_job = dict(job) # Converts sqlite3.Row to a standard Python dictionary

            # Convert employment types back into a list
            if dict_job["employment_types"]:
                dict_job["employment_types"] = json.loads(dict_job["employment_types"])

            else:
                dict_job["employment_types"] = []

            # Convert is_remote back into a Boolean (1 -> True, 0 -> False)
            if dict_job["is_remote"] is not None:
                dict_job["is_remote"] = bool(dict_job["is_remote"])

            # Append the dictionary to the list
            jobs.append(dict_job)

        # 6. Return the list of jobs
        return jobs

    finally:
        connection.close()


# temp
if __name__ == "__main__":
    initialize_database()