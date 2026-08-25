from typing import Any
import pickle
import json
import yaml

def read_json(path:str) -> dict:
    file = open(path, "r")
    data = json.load(file)
    file.close()
    return data

def write_json(path:str, data:dict):
    file = open(path, "w")
    json.dump(data, file)
    file.close()

def read_yaml(path:str) -> object:
    file = open(path, "r")
    data = yaml.load(file, yaml.FullLoader)
    file.close()
    return data

def write_yaml(path:str, data:dict):
    file = open(path, "w")
    yaml.dump(data, file)
    file.close()

def save_pickle(path:str, object:Any):
    file = open(path, "w+b")
    pickle.dump(object, file)
    file.close()

def load_pickle(path:str) -> object:
    file = open(path, "r+b")
    object = pickle.load(file)
    file.close()
    return object

