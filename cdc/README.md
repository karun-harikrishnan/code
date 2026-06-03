# CDC setup for PostgreSQL -> Databricks

This folder contains a local CDC pipeline blueprint using Debezium and Kafka.

## 1. Enable logical replication in PostgreSQL

Edit `postgresql.conf` and set:

```sql
wal_level = logical
max_replication_slots = 4
max_wal_senders = 4
```

Then reload:

```sql
SELECT pg_reload_conf();
```

Create the publication in `sample_db`:

```sql
CREATE PUBLICATION sample_pub FOR TABLE departments, employees;
```

## 2. Start Debezium + Kafka

From `/Users/karun/Documents/code/cdc`:

```bash
docker compose up -d
```

Register the connector:

```bash
curl -X POST http://localhost:8083/connectors \
  -H "Content-Type: application/json" \
  -d @postgres-connector.json
```

This will create Kafka topics like:
- `dbserver1.public.departments`
- `dbserver1.public.employees`

## 3. Consume CDC in Databricks

If your Databricks cluster can reach the Kafka bootstrap server, use a notebook like this:

```python
kafka_bootstrap_servers = "<kafka-host>:9092"
topics = "dbserver1.public.departments,dbserver1.public.employees"

raw = (
    spark.readStream
        .format("kafka")
        .option("kafka.bootstrap.servers", kafka_bootstrap_servers)
        .option("subscribe", topics)
        .option("startingOffsets", "earliest")
        .load()
)

from pyspark.sql.functions import col, from_json
from pyspark.sql.types import StructType, StructField, IntegerType, StringType, DecimalType, DateType

payload_schema = StructType([
    StructField("before", StringType()),
    StructField("after", StringType()),
    StructField("op", StringType()),
    StructField("source", StructType([StructField("table", StringType())])),
    StructField("ts_ms", StringType())
])

parsed = raw.select(from_json(col("value").cast("string"), payload_schema).alias("data"))

# Example write stream to Delta
(parsed
 .writeStream
 .format("delta")
 .option("checkpointLocation", "/tmp/checkpoints/postgres_cdc")
 .foreachBatch(lambda df, epoch: df.write.mode("append").saveAsTable("sample_cdc"))
 .start())
```

## 4. Notes for Databricks

- If your Databricks account cannot access a local Kafka endpoint, use a managed Kafka service or stage events in cloud storage.
- Another option is to use a Kafka Connect S3 sink or Azure Blob sink, then ingest the files via Databricks Auto Loader.

## 5. Useful local commands

List connector status:

```bash
curl http://localhost:8083/connectors/postgres-connector/status
```

Stop the pipeline:

```bash
docker compose down
```
