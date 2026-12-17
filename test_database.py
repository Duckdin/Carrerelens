import database
from data_processing import process_jobs

# Use a separate database for testing
database.DATABASE_NAME = "test_careerlens.db"

sample_jobs = [
    {
        "job_id": "101",
        "job_title": "Data Scientist",
        "employer_name": "Amazon",
        "job_city": "Melbourne",
        "job_country": "AU",
        "job_employment_types": ["FULLTIME", "INTERN"],
        "job_is_remote": False,
        "job_min_salary": 60000,
        "job_max_salary": 80000,
        "job_description": "Experience with Python and SQL."
    },
    {
        "job_id": "102",
        "job_title": "AI Engineer",
        "employer_name": "Google",
        "job_city": "Sydney",
        "job_country": "AU",
        "job_employment_types": ["FULLTIME"],
        "job_is_remote": True,
        "job_description": "Experience with machine learning."
    }
]

database.initialize_database()

cleaned_jobs = process_jobs(sample_jobs)

database.insert_jobs(cleaned_jobs)


import sqlite3

connection = sqlite3.connect(database.DATABASE_NAME)

cursor = connection.cursor()

cursor.execute("SELECT * FROM JOB")

rows = cursor.fetchall()

for row in rows:
    print(row)

connection.close()


retrieved_jobs = database.retrieve_jobs()

for job in retrieved_jobs:
    print(job)


assert len(retrieved_jobs) == 2

jobs_by_id = {
    job["job_id"]: job for job in retrieved_jobs
}

assert jobs_by_id["101"]["employment_types"] == ["FULLTIME", "INTERN"]

assert jobs_by_id["101"]["is_remote"] is False

assert jobs_by_id["102"]["is_remote"] is True

assert jobs_by_id["101"]["min_salary"] == 60000

assert jobs_by_id["102"]["min_salary"] is None

print("All database retrieval tests passed!")