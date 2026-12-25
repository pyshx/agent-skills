# Store and query wide events

Use this when you choose, design, or tune the store behind your telemetry. Skip it if a vendor runs the store and queries are fast.

## What the store must do

- Answer in seconds. If people leave to make coffee while a query runs, they stop investigating.
- Query any field at full resolution, with no pre-aggregation.
- Favour no field except time, and perhaps the service. Don't depend on someone choosing indexes in advance.
- Make data queryable within seconds of arrival. Old data sends people the wrong way and hides whether a fix worked.
- Survive your own outages. Keep it out of production's failure domain.
- Be equally quick for 30 minutes and for a week, because you compare with history.

For exploration, a fast answer matters more than a perfectly complete one.

## Which kind of store

| Kind | Problem for wide events |
|---|---|
| Time-series database | Every new tag combination is a new series, and events collapse into numbers |
| Document or general NoSQL store | Slow for arbitrary queries. Indexing every field makes indexes larger than the data |
| All in memory | Fast, and far too expensive. The book puts RAM at about 100 times the price of SSD per terabyte |
| Row store with sorted keys | Fine for fetching one trace. Compaction is costly, and in Google's Dapper, the index was almost three quarters of the size of the trace data |
| Full-text or trace-only stores | Not built for one interactive query across everything. Avoid running Elasticsearch or Cassandra for this |
| Pure column store, sharded by hand | Managing date shards becomes unworkable |
| **Columnar store partitioned by time** | The good fit |

ClickHouse is the common open-source choice. BigQuery, Druid, and others work too. All are feasible, so choose by what you can operate.

For small volumes, a single binary is plenty. Don't copy a vendor's many services, but keep a path to grow.

If a storage problem seems impossibly hard, you may be using the wrong abstraction.

Expect open table formats on object storage ("lakehouse") to take more telemetry over time, since they remove many limits of closed engines.

Use an existing interface. HyperDX is one open-source example. Don't build your own.

## How a purpose-built engine works

This helps you reason about speed in any columnar system. It follows the design the book describes for Honeycomb's Retriever.

**Writing**

- Split data by time into append-only segments. Accept late arrivals, and correct the order when reading.
- Close a segment at the first of three limits: about 1 GB, 250,000 records, or an hour of age.
- Keep one file per field per segment. Encode with dictionaries, run lengths, deltas, integer IDs, and bitmaps, then compress with something fast like LZ4. Quick decompression matters more than the smallest size.
- New fields are cheap if they are reused. Field names that contain changing data are ruinous.
- Old timestamps in a backfill widen a segment's time range and slow queries. Load them separately, and label them.
- Data still being written must be queryable, by flushing on demand.

**Reading**

1. Pick segments that overlap the time range.
2. Read only the columns the query names.
3. Filter rows.
4. Aggregate within each segment.
5. Merge across segments.
6. Sort, and return the top groups only.

- P99 needs a mergeable sketch such as t-digest. Distinct counts need one such as HyperLogLog.
- Compute derived fields at read time instead of storing copies. An expression can bridge a rename.
- Regular expressions over old text logs work as a bridge, but structure at write time is better.
- Small per-segment text indexes support keyword search.
- A trace is only a query: roots have no parent, and the rest share a trace ID. Storing spans as separate rows also lets you compare one span with its kind in other traces.
- To filter by whole-trace properties, route spans by trace ID so that one partition sees the whole trace. Join there, within a moving time window.
- Grouping by a field with huge numbers of values needs parallel reducers, a cap, or an early stop. No chart can show 100,000 lines.

**Scaling**

- Keep recent data on fast disks and move older data to object storage. Most queries want recent data.
- Many small workers reading object storage at once can beat one machine with a local disk.
- Don't wait for stragglers. When 90% of sub-queries are done, send the slowest 10% again and take the first reply. It adds about 10% cost and cuts the tail.
- Put a durable log such as Kafka between stateless receivers, which validate, and stateful writers. Keep hours to days of it for recovery.
- Separate writing from querying, so a heavy query doesn't stop ingest, and a bad write path only delays data.

For scale: in late 2025 that system held about 1.5 PB, took in 3 to 5 million spans a second, and answered with a 50 ms median and a 5 s P99.

## Working with ClickHouse

### Tables

- Use the MergeTree family. Each insert makes a sorted part. Parts merge in the background, up to about 150 GB. The index points at blocks of about 8,192 rows.
- The primary key sets the sort order. The engine finds matching blocks first and reads other columns only for matching rows. Put your most frequent filter first: service then time if you usually look at one service, time then service if you search across them.
- Partition coarsely, by day or week. Parts never merge across partitions, so fine ones hurt.
- Use real types. Numbers scan, cache, and compare faster than strings.
- Use a few typed columns for common fields, and a Map or JSON column for the rest. One column per attribute doesn't scale.
- With the default Map storage, reading one key reads the whole Map (newer releases offer a bucketed format), and keys can't be part of the primary key. Move popular keys into materialised columns.
- The JSON type makes real columns for frequent fields by itself.
- Expect compression of 10 to 20 times or better. 20 TB of raw data a day becomes 1 to 2 TB.
- Treat events as write-once. Keep updates and deletes off the busy path.

### Inserts

- Use the OTel Collector's exporter. Batch at a gateway, because a few large inserts beat many small ones.
- Without a gateway, use asynchronous inserts. Recent releases turn on `async_insert` by default; set it to 1 on older ones. Add `wait_for_async_insert=1` for confirmed, durable writes. Use 0 only if loss is acceptable.
- Replicated MergeTree tables drop identical blocks by default, so clients can retry safely. Plain MergeTree tables don't unless you set `non_replicated_deduplication_window`.
- If the collector's disk isn't buffer enough, put Kafka or object storage in front.

### Faster queries

Profile first, form a hypothesis, then change the model or the query. Hardware comes last.

| Tool | Use | Caution |
|---|---|---|
| Skip index: Bloom filter | Finding one ID (2.5% false positives by default, configurable) | Skip indexes help only if matches sit in few blocks. Otherwise they add size and time |
| Text index (it replaces the older token filter) | Words in text | Same |
| Skip index: min-max | Rare extremes, such as very long durations | Same |
| Projection | A second sort order for the same table | More storage and slower writes |
| Materialised view | Sending errors or key events to their own table, with their own retention | One more thing to maintain |
| Merge table | One query over several schema versions | |
| Caches | Conditions, files, and pages | Turn on the *query* cache for a few heavy repeat queries, not globally, or it churns |

Your telemetry is ordinary data. Join it with orders, customers, or billing when you query.

### Retention

- Move old data to object storage by age or disk use, then delete it, for example at 90 and 365 days. Drop whole parts, and match the partition size to the rule.
- Use conditions to keep valuable rows, such as errors, for longer, and roll old rows up into summaries.

### Growing

- Make one machine bigger before you split data across several. High availability comes from replicas, not shards.
- Replication is coordinated by Keeper and is eventually consistent. Use `insert_quorum` for stronger guarantees.
- When you do shard, a distributed table routes queries by a shard key such as service or region.
- A solid single-region setup: two data nodes and three Keeper nodes, all on separate hosts. As a guide, 32 cores and 128 GB handle about 20 billion events a day and peaks of 300,000 to 500,000 a second. Two nodes with 7.5 TB of fast disk each hold about three days.
- Across regions, write locally, shard by region, and leave data where it originated.
- The vendor's cloud edition separates storage from compute (SharedMergeTree).
- Back up to object storage, and test a restore from nothing.
