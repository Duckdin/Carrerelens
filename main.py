from cli import get_non_empty_input, get_country_code, display_jobs, get_num_pages, get_max_pages
from job_api import search_jobs
from data_processing import process_jobs

def main():
    print("====== Welcome to CareerLens ======")

    # 1. Get user input (validated)
    user_job_title = get_non_empty_input("Enter the job title: ")
    user_job_city = get_non_empty_input("Enter your preferred city: ")
    user_country_choice = get_country_code("Enter the country code (e.g. au): ")
    user_num_of_pages = get_num_pages(f"Enter the number of pages you want to retrieve (1-{get_max_pages()}): ")

    # 2. Construct the search query
    user_job_query = f"{user_job_title} in {user_job_city}"

    try:        
        # 3. Retrieve jobs
        jobs = search_jobs(user_job_query, user_country_choice, user_num_of_pages)

    # When the search_job function raise the TimeoutError,ConnectionError, or RuntimeError then print the error message
    except (TimeoutError, ConnectionError, RuntimeError) as e:
        print(f"Error: {e}")

    # if no exception then display the jobs available
    else:
        # 4. Standardize and clean the raw job data
        processed_jobs = process_jobs(jobs)

        # 5. Display processed jobs
        display_jobs(processed_jobs)

    
if __name__ == "__main__":
    main()