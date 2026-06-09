import json
import sys
import xmlrpc.client as xmlrpclib

from src.settings import ROOT_DIR

JOBS_PATH = ROOT_DIR / "neos_tasks_access.json"

def get_neos_client(server_url):
    neos = xmlrpclib.ServerProxy(server_url)
    if neos.ping() != "NeosServer is alive\n":
        sys.stderr.write("Ошибка: Не удалось подключиться к серверу NEOS\n")
        sys.exit(1)
    return neos

def save(jobs: dict):
    with open(JOBS_PATH, "w") as f:
        json.dump(jobs, f, indent=4)

def load():
    with open(JOBS_PATH, "r") as f:
        jobs = json.load(f)
    return jobs