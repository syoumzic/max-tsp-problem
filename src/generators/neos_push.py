import logging
import ssl
import sys
import time
from datetime import datetime

from src.generators import graph_algo
from src.generators.common import get_neos_client, load, save
from src.settings import ROOT_DIR, EMAIL, NEOS_USERNAME, NEOS_PASSWORD

DATASET_DIR = ROOT_DIR / "datasets"


def to_xml(tsp_data: str) -> str:
    return (
        f"<document>\n"
        f"<category>co</category>\n"
        f"<solver>concorde</solver>\n"
        f"<inputMethod>TSP</inputMethod>\n"
        f"<email> insert valid email address </email>\n"
        f"<client><![CDATA[Mozilla/5.0 (X11; Linux x86_64; rv:150.0) Gecko/20100101 Firefox/150.0@188.68.94.242]]></client>\n"
        f"<priority><![CDATA[long]]></priority>\n"
        f"<email>{EMAIL}</email>\n"
        f"<inputType><![CDATA[tsplib]]></inputType>\n"
        f"<tsp><![CDATA[{tsp_data}]]></tsp>\n"
        f"<algorithm><![CDATA[cplex]]></algorithm>\n"
        f"</document>"
    )

logging.basicConfig(level="INFO", datefmt="%Y-%m-%d %H:%M:%S", format="%(asctime)s [%(levelname)s] %(message)s", stream=sys.stdout)
neos = get_neos_client("https://neos-server.org:3333")
jobs = load()
times = 50

for i in range(1, times+1):
    for n in [100, 200, 500, 600, 1000]:
        job_key = f"{n}_{i}"
        job = jobs[job_key]

        if job["status"] != "Created":
            continue

        logging.info(f"Генерация графа для {job_key}")
        problem, reverse_problem = graph_algo.random_graphs(n, i)
        xml_data = to_xml(reverse_problem.render())

        job_number = 0
        while job_number == 0:
            try:
                job_number, job_password = neos.authenticatedSubmitJob(xml_data, NEOS_USERNAME, NEOS_PASSWORD)
            except ssl.SSLEOFError:
                logging.info(f"Сервер разорвал соединение, не удалось запушить задачу {job_key}")
                time.sleep(5 * 60)
                continue

            if job_number == 0:
                logging.info(f"Не удалось выгрузить задачу {job_key}")
                time.sleep(5 * 60)
                continue

            with open(DATASET_DIR / problem.name, "w") as f_out:
                problem.write(f_out)

            with open(DATASET_DIR / reverse_problem.name, "w") as f_out:
                reverse_problem.write(f_out)

            logging.info(f"Задача {job_key} успешно отправлена. ID: {job_number}")
            job["id"] = job_number
            job["password"] = job_password
            job["status"] = "Submitted"
            job["uptime"] = datetime.now().isoformat()
            save(jobs)