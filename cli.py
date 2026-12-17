MAX_PAGES = 10 # reasonable upper limit so we don't spam the API


def get_max_pages():
    """Return the number of pages allowed"""
    return MAX_PAGES


def get_non_empty_input(prompt):
    """Keep asking until the user enters something that isn't blank."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Input cannot be empty. Please try again.")


def get_country_code(prompt):
    """Keep asking until the user enters a 2-letter country code (AU, au, aU all work)."""
    while True:
        value = input(prompt).strip().lower() # lowercase so AU / au / aU all match
        if len(value) == 2 and value.isalpha():
            return value
        print("Invalid country code. Use the 2-letter code, e.g. 'au' (not 'Australia').")


def get_num_pages(prompt):
    """Keep asking until the user enters a whole number between 1 and MAX_PAGES."""
    while True:
        value = input(prompt).strip()
        try:
            pages = int(value)
        except ValueError:
            print("Please enter a whole number, e.g. 2.")
            continue
        if 1 <= pages <= MAX_PAGES:
            return pages
        print(f"Number of pages must be between 1 and {MAX_PAGES}.")


def display_jobs(jobs):
    """
    Function that deal with output the the Job infomation relating to the infomation that that user puts in
    """

    # getting the list of jobs available 
    print("Number of jobs found:", len(jobs))
    print("---------------------------------------") # temporary

    for job in jobs:
        print("---------------------------------------") # temporary

        job_title = job.get("job_title") or "Unknown"
        employer_name = job.get("company") or "Unknown"
        job_city = job.get("city") or "Unknown"
        job_employment_types = job.get("employment_types") or []
        job_apply_link = job.get("application_link") or "Unknown"

        print(f"Job Title: {job_title}")
        print(f"Employer name: {employer_name}")
        print(f"City: {job_city}")
        print(f"Employment Type: {job_employment_types}")
        print(f"Application Link: {job_apply_link}")

        print("---------------------------------------") # temporary

    print("---------------------------------------") # temporary