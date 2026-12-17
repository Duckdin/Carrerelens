import math
from datetime import datetime, timezone

# Making a dictionary that will be use for this project that takes the data of the api and then use the value of the data and then make a dictionary with our own key-value pair where the key is define by ourself 
def data_standardized_job(job):
    """
    Convert a raw JSearch job into the CareerLens format. This function can be modified in the future when a new api or a different api that is related to jobs finding
    """

    # converting the data from the API to a standard format used for this project
    standardized_job = {
        # our own key: the original value from the api data
        "job_id" : job.get("job_id"),
        "job_title" : job.get("job_title"),
        "company": job.get("employer_name"),
        "city" : job.get("job_city"),
        "employment_types" : job.get("job_employment_types"),
        "application_link" : job.get("job_apply_link"),
        "description" : job.get("job_description"),
        "country" : job.get("job_country"),
        "is_remote" : job.get("job_is_remote"),
        "min_salary" : job.get("job_min_salary"),
        "max_salary" : job.get("job_max_salary"),
        "salary_period" : job.get("job_salary_period"),
        "posted_at" : job.get("job_posted_at_datetime_utc"),
        "source" : "jsearch" # assigned directly, identifies the data provider
    }

    return standardized_job

def data_standardized_jobs(jobs):
    """
    Takes the list of jobs that was produce and then convert each of the job into the standardized format for the project into a list and then return that list that contains all the standardized format for the job. 

    params:
    jobs : a list of job 
    """

    # a list containing all the job that has been standardized
    standardized_jobs = []

    # loop all the jobs avaliable in the list and then standardized them into the the job format for the project
    for job in jobs:
        standardized_job = data_standardized_job(job) # calls the data_standardized_job to apply it to each of the job in the list
        standardized_jobs.append(standardized_job)

    return standardized_jobs


def clean_text(value):
    """Check if the value is a string or not and if it is then we remove all whitespace from it and then check if the string is a is empty or not and if it is not empty and we return the string value"""

    # 1. Check whether value is a string
    if isinstance(value, str):
         # 2. Remove unnecessary whitespace
        clean_whitespace_value = value.strip()

        # 3. Check whether the string is empty
        if not clean_whitespace_value:
            return None

        # 4. Return the cleaned value
        return clean_whitespace_value

def clean_number(value):
    """
    Check if the value is a boolean, wheater if it is a integer or a flot or that it is a negative or a finite value and if all of them is not satisfied then we can return None else return the number(value)
    """
    # if the value is a objecy boolean then return None
    if isinstance(value, bool):
        return None

    # if the value is not a int or a float then return None
    if not isinstance(value, (int, float)):
        return None

    # if the value is a negative or a non-finite then return none
    if value < 0 or not math.isfinite(value):
        return None

    # else return the value if all the other condition pass
    return value

def clean_boolean(value):
    """Check if the value is a boolean and if it is not then return None else return the boolean value"""

    # Check if the value a boolean or not and if not then return None
    if not isinstance(value, bool):
        return None

    return value    

def clean_country(value):
    """
    Check if the country code is empty or not after cleaning it and if it is then return none, if not then check if the code contains two ASCII letters and no number in the code and if it has one then return None else return the code
    """

    # 1. Clean the string using clean_text()
    clean_country_code = clean_text(value)

    # 2. Return None if the cleaned value is None
    if clean_country_code is None:
        return None

    # 3. Check whether it contains exactly two ASCII letters
    if len(clean_country_code) != 2 or not clean_country_code.isascii() or not clean_country_code.isalpha():
        # 5. Otherwise, return None
        return None

    # 4. Return the country code in lowercase if valid
    return clean_country_code.lower()

def clean_employment_types(values):
    # 1. Check whether values is a list
    if not isinstance(values, list):
        return []
    
    # 2. Create an empty list for cleaned values
    cleaned_values_list = []

    # 3. Iterate through each value
    for value in values:
        # 4. Clean the value using clean_text()
        cleaned_value = clean_text(value)

        # 5. Skip the value if it is None
        if cleaned_value is None:
            continue

        # 6. Convert it to uppercase
        cleaned_value_uppercase = cleaned_value.upper()

        # 7. Append it only if it is not already in the list
        if cleaned_value_uppercase not in cleaned_values_list:
            cleaned_values_list.append(cleaned_value_uppercase)

    # 8. Return the cleaned list
    return cleaned_values_list

def clean_date(value):
    """We get the original string of datetime from the api data and then clean the string by removing the whitespaces then convert the string into a datetime object then using that datetime object and normalize the date(change it into the local time of our area, following the devices time) the timezone, then we convert it back into a string for it to be use
    """

    # 1. Clean the string using clean_text()
    cleaned_date = clean_text(value)

    # 2. Return None if the cleaned value is None
    if cleaned_date is None:
        return None

    # 3. Try converting the string into a datetime object
    try:
        # "Z" means UTC, but older Python versions can't read it so swap it for "+00:00"
        if cleaned_date.endswith(("Z", "z")):
            cleaned_date = cleaned_date[:-1] + "+00:00" # swap the UTC with +00:00

        # converting the string into a datetime object
        date_time = datetime.fromisoformat(cleaned_date)

    # 7. Handle invalid dates
    except ValueError:
        return None

    # 4. Check whether timezone information is available
    if date_time.tzinfo is None:
        # no timezone given, return None
        return None

    # 5. Convert the datetime to UTC
    date_time_utc = date_time.astimezone(timezone.utc)

    # 6. Return the datetime as an ISO formatted string (converting the datetime object into a string again in ISO format)
    return date_time_utc.isoformat()


def clean_data_standardized_job(job):
    """Clean a standardized CareerLens job dictionary."""

    # the clean standardize jobs
    cleaned_standardized_job = {
        "job_id": clean_text(job.get("job_id")),
        "job_title": clean_text(job.get("job_title")),
        "company": clean_text(job.get("company")),
        "city": clean_text(job.get("city")),
        "employment_types": clean_employment_types(job.get("employment_types")),
        "application_link": clean_text(job.get("application_link")),
        "description": clean_text(job.get("description")),
        "country": clean_country(job.get("country")),
        "is_remote": clean_boolean(job.get("is_remote")),
        "min_salary": clean_number(job.get("min_salary")),
        "max_salary": clean_number(job.get("max_salary")),
        "salary_period": clean_text(job.get("salary_period")),
        "posted_at": clean_date(job.get("posted_at")),
        "source": clean_text(job.get("source")),
    }

    # Cross-field validation: the min salary cannot be higher than the max salary
    min_salary = cleaned_standardized_job["min_salary"]
    max_salary = cleaned_standardized_job["max_salary"]

    # only compare when both values exist (either one can be None after cleaning)
    if min_salary is not None and max_salary is not None and min_salary > max_salary:
        # the salary data can't be trusted, so discard both instead of guessing
        cleaned_standardized_job["min_salary"] = None
        cleaned_standardized_job["max_salary"] = None

    return cleaned_standardized_job


def clean_data_standardized_jobs(standardized_jobs):
    """Clean each job in the the standardized jobs list"""

    # a list containing all the job that has been standardized
    clean_standardized_jobs = [] 

    # loop all the jobs avaliable in the list and then standardized them into the the job format for the project
    for job in standardized_jobs:
        clean_standardized_job = clean_data_standardized_job(job) # calls the data_standardized_job to apply it to each of the job in the list
        clean_standardized_jobs.append(clean_standardized_job)

    return clean_standardized_jobs


def process_jobs(jobs):
    """Standardize the raw data from the api first and then put clean that stnadardized then return that clean version"""

    standardized_jobs = data_standardized_jobs(jobs)
    cleaned_jobs = clean_data_standardized_jobs(standardized_jobs)
    unique_jobs = remove_duplicate_jobs(cleaned_jobs)

    return unique_jobs


def remove_duplicate_jobs(jobs):
    """
    Track the clean standardize jobs and then remove all the jobs that are same by tracking the id and the api source 
    """

    seen_jobs = set() # set to keep track if the job has been process yet
    unique_jobs = [] # all the jobs

    for job in jobs:
        # 1. Retrieve the job ID and source 
        job_id = job.get("job_id")
        source = job.get("source")

        # 2. If either is missing, keep the job and continue to the next iteration
        if not job_id or not source:
            unique_jobs.append(job)
            continue

        # 3. Construct the composite key (source, job_id)
        composite_key = (source, job_id)

        # 4. Check whether the key is already in seen_jobs
        if composite_key not in seen_jobs:
            # 5. If it isn't, add the key to seen_jobs and append the job to unique_jobs
            seen_jobs.add(composite_key)
            unique_jobs.append(job)

    return unique_jobs
