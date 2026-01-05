"""
This module is used to read the database
database could be json file
"""

import json
import os
import pandas as pd


class JsonDatabaseManager(object):

    def __init__(self):
        self.__json_filename = "JSON_DATABASE.json"
        self.json_data = {
            "id": [0],
            "project": ["Project1"],
            "task_desc": ["Task1 for project1"],
            "start_date": ["dd-mm-yyyy"],
            "end_date": ["dd-mm-yyyy"]
        }

        # create an empty database file if it does not exist
        repo_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.json_file = os.path.join(repo_dir, "database", self.__json_filename)
        if not os.path.exists(self.json_file):
            with open(self.json_file, "w") as fid:
                json.dump(self.json_data, fid)

    def read_json_data(self):
        # read the json database into memory
        return pd.read_json(self.json_file)

    def read_json_as_txt(self):
        with open(self.json_file) as fid:
            data = json.load(fid)
        return data


if __name__ == "__main__":
    json_database = JsonDatabaseManager()
