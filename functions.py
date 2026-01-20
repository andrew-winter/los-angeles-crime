import os
import requests
import pandas as pd

# %%
# Constants
app_token = os.environ.get("LA_NIBRS_CRIME_DATA_TOKEN")
data_2010_2019 = "https://data.lacity.org/resource/63jg-8b9z"
data_2020_present = "https://data.lacity.org/resource/2nrs-mtv8"
headers = {"X-Auth-Token": app_token}

# %%
# Function create_endpoint()
def create_endpoint(
    dataset: str,
    limit: int = 500,
    offset: int = 0,
    *,
    order: str = "",
    desc: bool = False,
    form: str = "json",
    query: str = ""
) -> str:
    """Creates an API endpoint to access the city of Los Angeles' open data.

    Limit n records. "Page" through results by offsetting and choosing
    a column to order by. Specify format. Add a query.
    """
    resource = f"{dataset}.{form}"
    params = []
    if limit > 0:
        params.append(f"$limit={limit}")
    if offset >= 0:
        params.append(f"$offset={offset}")
    if order:
        # Ascending by default
        if desc:
            params.append(f"$order={order} DESC")
        else:
            params.append(f"$order={order} ASC")
    if query:
        params.append(query)

    # Combine the optional params with "&".
    if params:
        params_string = "&".join(params)
        resource += f"?{params_string}"
    return resource

# %%
# Function request_endpoint()
def request_endpoint(url: str):
    """Fetches data from a given endpoint.

    Expect to return a list of dictionaries.
    """
    try:
        response = requests.get(url, headers=headers)
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data from {url}: {e}")
        response = None
    return response

# %%
# Function frame_response()
def frame_response(response: requests.Response):
    """Converts response into a pandas DataFrame.
    
    json and pandas modules have simple methods.
    """
    try:
        json = response.json()
        df = pd.DataFrame(json)
    except requests.exceptions.JSONDecodeError as e:
        print(f"Error decoding JSON:\n{e}")
        df = pd.DataFrame()
    return df

# %%
# Function iterate_responses()
def iterate_responses(dataset, limit, loops, order):
    """Iterate responses and convert to a dataframe.
    
    Set a limit per response, number of iterations, ordered by a specific column
    """
    df_concat = pd.DataFrame()
    rows_max = limit*loops
    print(f"Records requested:\t\t{rows_max}")
    for end in range(0, rows_max, limit):
        endpoints = create_endpoint(dataset=dataset, limit=limit, offset=end, order=order, desc=False, form="json")
        responses = request_endpoint(endpoints)
        
        # Confirm there are responses left
        if len(responses.json()) >= 1:
            dfs = frame_response(responses)
            df_concat = pd.concat([df_concat, dfs], ignore_index=True)
            # Log things here
            rows_actual = len(df_concat.index)
            rows_percent = round((len(df_concat.index)*100)/rows_max, ndigits=4)
            print(f"Records received:\t\t{rows_actual}\t{rows_percent}%")
        else:
            break
    
    rows_unique = len(set(df_concat[order]))
    print(f"Records with distinct '{order}':\t{rows_unique}")
    return df_concat

# %%
# LA NIBRS Crime data historic example
endpoint_example = create_endpoint(data_2010_2019, limit=100, offset=0, form="json")
response_example = request_endpoint(endpoint_example)
df_example = frame_response(response_example)
# Loop example
dfs_example = iterate_responses(data_2010_2019, limit=100, loops=5, order="dr_no")

# %%


# %%


# %%

