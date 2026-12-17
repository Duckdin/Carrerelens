import os
from dotenv import load_dotenv # import the function for loading the .env file
import requests

load_dotenv() # load values from the .env file

api_key = os.getenv("JSEARCH_API_KEY") # get the api key from the .env file

# Check if the api key load before continuining
if not api_key:
    raise ValueError("API key not found! Check the .env file")

# the base url and the endpoint for the api
base_url = "https://api.openwebninja.com/jsearch"
endpoint_search_job = "/search-v2" 

# When the code wants to request data from the API, creates a HTTP request (the shipping label on the outside of the package(request))
headers = {
    "x-api-key": api_key # carries the api key 
}

def search_jobs(query, country, num_pages=1, date_posted="all"):
    # the url containing the base and the endpoint (the full url for searching jobs)
    url = base_url + endpoint_search_job
    
    # 1. Construct query parameters
    # Search filter (Getting the data we want only using the parameter given in the API)
    params = {
        "query": query,
        "num_pages": num_pages,
        "country": country,
        "date_posted": date_posted,
        }

    try:
        # 2. Send HTTP GET request
        response = requests.get(
        url, # the location of the request
        headers=headers, # who is making the request
        params=params, # infomation that we want from the request
        timeout=30
        )

        # 3. Check response status
        if response.status_code == 200:
            # 4. Convert JSON into a dictionary
            # getting the JSON data from the API
            job_search_data = response.json()

            # 5. Return the list of jobs
            # getting the list of jobs available 
            jobs = job_search_data["data"]["jobs"]

            # Validate the job list
            if not isinstance(jobs, list):
                raise RuntimeError("The API returned an invalid job list.")

            # Validate individual job entries
            if not all(isinstance(job, dict) for job in jobs):
                raise RuntimeError("The API returned invalid job entries.")
            
            return jobs

        else:
            raise RuntimeError(f"Request failed: {response.status_code}")

    # Timeout 
    except requests.exceptions.Timeout:
        # Raise an error explaining that the request timed out
        raise TimeoutError(f"Request to {url} timed out")
    
    # Connection issuse to the url api
    except requests.exceptions.ConnectionError:
        # Raise an error explaining that the connection failed
        raise ConnectionError(f"Unable to reach the {url}. Check your internet connection.")

    # The API replied with something that isn't valid JSON
    except requests.exceptions.JSONDecodeError:
        raise RuntimeError("The API returned an invalid JSON response.")

    # The JSON is valid but "data" or "jobs" key is missing (or has an unexpected structure)
    except (KeyError, TypeError):
        raise RuntimeError("The API response is missing expected data ('data' -> 'jobs').")