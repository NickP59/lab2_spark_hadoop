import time
import logging
import os
import psutil
import csv
import datetime

from pyspark.sql import SparkSession
from pyspark.sql.functions import col, avg, count

EXPERIMENT = os.getenv("EXPERIMENT", "1DN_OPT")
DATA_PATH = os.getenv("DATA_PATH", "/data/spotify.csv")
RESULTS_DIR = "/opt/spark-apps/results"
LOG_DIR = f"{RESULTS_DIR}/logs"
METRICS_FILE = f"{RESULTS_DIR}/metrics.csv"

os.makedirs(LOG_DIR, exist_ok=True)

log_file = f"{LOG_DIR}/{EXPERIMENT}.log"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(log_file),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def get_memory_usage():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / (1024 * 1024)


def save_metrics(data):
    file_exists = os.path.isfile(METRICS_FILE)

    with open(METRICS_FILE, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=data.keys())

        if not file_exists:
            writer.writeheader()

        writer.writerow(data)


def main():
    logger.info(f"=== {EXPERIMENT} ===")

    spark = SparkSession.builder \
        .appName(EXPERIMENT) \
        .config("spark.driver.memory", "1g") \
        .config("spark.executor.memory", "1g") \
        .config("spark.sql.shuffle.partitions", "8") \
        .config("spark.hadoop.fs.defaultFS", "hdfs://namenode:9000") \
        .getOrCreate()

    spark.sparkContext.setLogLevel("ERROR")

    total_start = time.time()
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    start_mem = get_memory_usage()

    # READ
    t0 = time.time()

    df = spark.read.csv(
        f"hdfs://namenode:9000{DATA_PATH}",
        header=True,
        inferSchema=True
    )

    df = df.withColumn("popularity", col("popularity").cast("int")) \
        .withColumn("energy", col("energy").cast("double"))

    read_time = time.time() - t0
    logger.info(f"Read time: {read_time:.2f} sec")


    # OPTIMIZATION
    df = df.repartition("track_genre").cache()
    df.count()
    logger.info("Caching completed")


    # TRANSFORM
    t1 = time.time()

    df = df.dropna()

    result = df.groupBy("track_genre", "explicit") \
        .agg(
            avg("popularity").alias("avg_popularity"),
            count("*").alias("track_count")
        ) \
        .orderBy("track_count", ascending=False)

    result.show(10, False)

    transform_time = time.time() - t1
    total_time = time.time() - total_start
    end_mem = get_memory_usage()

    logger.info(f"Transform time: {transform_time:.2f} sec")
    logger.info(f"Total time: {total_time:.2f} sec")
    logger.info(f"RAM: {end_mem:.2f} MB")

    save_metrics({
        "timestamp": timestamp,
        "experiment": EXPERIMENT,
        "total_time": total_time,
        "transform_time": transform_time,
        "read_time": read_time,
        "ram_start": start_mem,
        "ram_end": end_mem
    })

    df.unpersist()
    spark.stop()


if __name__ == "__main__":
    main()