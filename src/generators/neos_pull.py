import logging
import re
import sys
from datetime import datetime

from src.generators.common import get_neos_client, load, save
from src.generators.graph_algo import m

TASK_TIMEOUT_MINUTES = 20

logging.basicConfig(level="INFO", datefmt="%Y-%m-%d %H:%M:%S", format="%(asctime)s [%(levelname)s] %(message)s", stream=sys.stdout)
neos = get_neos_client("https://neos-server.org:3333")
jobs = load()
times = 50

optimal_solution_pattern = r"Optimal Solution:\s*([\d.]+)"

for i in range(1, times+1):
    for n in [100, 200, 500, 600, 1000]:
        job_key = f"{n}_{i}"
        job = jobs[job_key]

        if job["status"] != "Submitted":
            continue

        job_number = job.get("id")
        job_password = job.get("password")
        uptime = datetime.fromisoformat(job["uptime"])
        duration_minutes = (datetime.now() - uptime).total_seconds() / 60

        try:
            status = neos.getJobStatus(job_number, job_password)
            logging.info(f"Задача {job_key} (ID: {job_number}) статус выполнения: {status}")

            if status == "Done":
                result_bytes = neos.getFinalResults(job_number, job_password)
                result = result_bytes.data.decode("utf-8")

                match_obj = re.search(optimal_solution_pattern, result)
                if match_obj:
                    optimal = float(match_obj.group(1))
                    optimal = -optimal + m * n

                    logging.info(f"Для задачи {job_key} успешно распакован оптимум.")
                    job["status"] = "Optimal Found"
                    job["optimal"] = optimal
                    job["uptime"] = datetime.now().isoformat()
                    save(jobs)

                else:
                    logging.error(f"Не удалось распарсить 'Optimal Solution' в ответе для {job_key}")
                    job["status"] = "Created"
                    job["uptime"] = datetime.now().isoformat()
                    save(jobs)

            elif status in ("Running", "Waiting"):
                if duration_minutes > TASK_TIMEOUT_MINUTES:
                    logging.warning(f"Задача {job_key} (ID: {job_number}) зависла ({round(duration_minutes, 1)} мин). Перезапускаем.")
                    neos.killJob(job_number, job_password)
                    job["status"] = "Created"
                    job["id"] = None
                    job["password"] = None
                    job["uptime"] = datetime.now().isoformat()
                    save(jobs)

            else:
                logging.warning(f"Неожиданный статус сервера для {job_key}: {status}")

        except IOError:
            logging.warning(f"Не удалось достучаться до задачи {job_key}")