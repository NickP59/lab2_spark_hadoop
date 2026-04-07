.PHONY: clean start_1dn start_3dn upload run_base run_opt plot all down

clean:
	powershell -Command "Remove-Item -Recurse -Force spark/results/* -ErrorAction SilentlyContinue"
	powershell -Command "New-Item -ItemType Directory -Force -Path spark/results/logs"
	@echo Clean done


start_1dn:
	docker-compose down -v
	docker-compose up -d namenode datanode1 spark
	powershell -Command "Start-Sleep -Seconds 10"
	@echo 1DN cluster started


start_3dn:
	docker-compose down -v
	docker-compose --profile scale up -d
	powershell -Command "Start-Sleep -Seconds 10"
	@echo 3DN cluster started


upload:
	docker cp dataset/spotify.csv namenode:/tmp/spotify.csv
	docker exec namenode hdfs dfs -rm -r -f /data
	docker exec namenode hdfs dfs -mkdir -p /data
	docker exec namenode hdfs dfs -put -f /tmp/spotify.csv /data/
	docker exec namenode hdfs dfs -ls /data
	@echo Upload done


run_base:
	docker exec -e EXPERIMENT=$(EXP) spark python /opt/spark-apps/baseline.py

run_opt:
	docker exec -e EXPERIMENT=$(EXP) spark python /opt/spark-apps/optimized.py

upload_big:
	docker cp dataset/spotify_big.csv namenode:/tmp/spotify_big.csv
	docker exec namenode hdfs dfs -rm -r -f /data_big
	docker exec namenode hdfs dfs -mkdir -p /data_big
	docker exec namenode hdfs dfs -put -f /tmp/spotify_big.csv /data_big/
	docker exec namenode hdfs dfs -ls /data_big

run_big:
	docker exec -e EXPERIMENT=BIG_BASE -e DATA_PATH=/data_big/spotify_big.csv spark python /opt/spark-apps/baseline.py
	docker exec -e EXPERIMENT=BIG_OPT -e DATA_PATH=/data_big/spotify_big.csv spark python /opt/spark-apps/optimized.py

all:
	make clean

	make start_1dn
	make upload
	make run_base EXP=1DN_BASE
	make run_opt EXP=1DN_OPT

	make start_3dn
	make upload
	make run_base EXP=3DN_BASE
	make run_opt EXP=3DN_OPT

	make upload_big
	make run_big

	make plot
	@echo ALL DONE


plot:
	python analysis/plot_results.py
	@echo Plots created


down:
	docker-compose down -v
	docker network prune -f 
	docker volume prune -f   