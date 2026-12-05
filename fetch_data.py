"""
fetch_data.py - Week 8: get data from an API and save it as DATA/raw.csv.

Run it:  python fetch_data.py
"""

from pathlib import Path

import pandas as pd
import requests


URL = "https://api.github.com/orgs/python/repos"
PARAMS = {"per_page": 100}
RECORDS_KEY = None                # the key that holds the list of records (None if the reply is already a list)

RENAME = {}                       # ugly column name -> short column name
KEEP = ["name", "language", "stargazers_count", "forks_count", "open_issues_count", "size", "created_at"]      # the wanted columns
MUST_HAVE = ["language"]                  # drop any row that is empty in these columns
NUMBER_COLUMNS = ["stargazers_count", "forks_count", "open_issues_count", "size"] #columns that should be treated as numbers

RAW_FILE = Path(__file__).parent / "DATA" / "raw.csv"

class DataFetcher:
    """Blueprint for fetching data from GitHub API, turning the data into a dataframe, cleaning the table and then save it in a csv file,
    plus uses a fallback to previous data if something fails """

    def __init__(self, url, params, records_key, rename, keep, must_have, raw_file, number_columns, timeout = 15):
        """Store the settings on the object so that every method can use them"""
        self.url = url
        self.params = params 
        self.records_key = records_key
        self.rename = rename
        self.keep = keep
        self.must_have = must_have
        self.raw_file = Path(raw_file) #Path() is a safety net just in case someone passes in a path that is written as string, it will then turn it into a path 
        self.number_columns = number_columns
        self.timeout = timeout
        

    def get_data(self):
        """Ask the API for data. Returns the JSON reply, or None if something went wrong."""
        try:
            response = requests.get(self.url, params=self.params, timeout=self.timeout)
            if response.status_code == 403: #informing user about the github 60 request per hour without key limit
                print("GitHub rate limit reached, wait an hour.")
                return None
            response.raise_for_status()          # turns 404, 500 ... into an error
            return response.json()
        except (requests.RequestException, ValueError) as error: #ValueError for bad json
            print("Could not get the data:", error)
            return None


    def make_table(self, data):
        """Turn the JSON reply into a pandas table."""
        try:
            records = data[self.records_key] if self.records_key else data
        except (KeyError, TypeError): #catches error if the key doesnt exist or if the value of data is of the wrong data type
            print(f"Could not find the records in the reply (records_key = {self.records_key})")
            return None
        if not records: #if records is an empty list
            print("The reply contains no records")   
            return None
        return pd.json_normalize(records, sep="_")      # nested {"a": {"b": 1}} becomes column a_b


    def tidy_data(self, df):
        """Rename, checks for missing columns, keep and clean the columns.
        Changes the number columns data to numbers
        Creates 2 new columns for created year and language group
        Returns the dataframe"""

        df = df.rename(columns=self.rename)
        missing_names = [c for c in self.keep if c not in df.columns] #checking df columns and keeping a list of missing names that should be kept
        if missing_names: #returns None if there are missing names
            print(f"These columns are missing from the data: {missing_names}")
            return None
        df = df[self.keep]
        for col in self.number_columns: #converting each columns in number_columns to columns containing numbers
            df[col] = pd.to_numeric(df[col], errors="coerce") #errors="coerce" forces the value into NaN when it cannot be converted
        df = df.dropna(subset=self.must_have)
        df = df.drop_duplicates(subset=["name"]) #dropping repos that are the same

        df["created_year"] = pd.to_datetime(df["created_at"], errors="coerce").dt.year #created a new column to the df for the year repo was created
        df["language_group"] = df["language"].where(df["language"] == "Python", "Other") #grouped the languages into 2('python' or 'other' if not python)
        return df


    def save_data(self, df):
        """Save the table as a CSV file."""
        self.raw_file.parent.mkdir(exist_ok=True)
        df.to_csv(self.raw_file, index=False)
        print(f"Saved {len(df)} rows to {self.raw_file}")

    def load_saved(self):
        """Read the last saved CSV. Returns the table, or None if there is no saved file. """
        if self.raw_file.exists():
            table = pd.read_csv(self.raw_file)
            return table
        else:
            return None

    def run(self):
        """Runs every step and if any step fails, fall back to using the previously saved file"""
        data = self.get_data()
        if data is None: #fallback
            print("No fresh data, using the last saved file")
            return self.load_saved()
        
        table = self.make_table(data)
        if table is None: #fallback
            print("No fresh data, using the last saved file")
            return self.load_saved()
        
        table = self.tidy_data(table)
        if table is None: #fallback
            print("No fresh data, using the last saved file")
            return self.load_saved()
        self.save_data(table) #saving the table to a csv file
        return table
        
if __name__ == "__main__":
    fetcher = DataFetcher(URL, PARAMS, RECORDS_KEY, RENAME, KEEP, MUST_HAVE, RAW_FILE, NUMBER_COLUMNS)
    table = fetcher.run() #calling run to get the steps to get the table
    if table is None: #if None that means couldnt get any data at all
        print("No data at all, check your internet")
    else:
        print(table.head())
    
    
