# Run a telemetry pipeline

Use this when several services send telemetry, when you need central redaction or cost control, or when you want to change tools.

## Why have one

If each application chooses its own destinations, every change of tool touches every application. Treat the flow of telemetry as a system in its own right.

- Add or change a destination by configuration. That also strengthens your hand with vendors.
- Enforce privacy, retention, and residency in one place.
- Use one clean stream for observability, security, compliance, and analytics. Don't collect it four times.
- Avoid agents tied to one vendor's destination, because their data can't be reused.

## Stages

| Stage | What to do |
|---|---|
| Collect | Accept every relevant signal in standard formats |
| Normalise and secure | Parse text into fields, fix timestamps, apply the schema, convert to OTLP. Redact personal data, and apply access and residency rules (GDPR, HIPAA, FedRAMP) before anything leaves |
| Enrich | Add region, zone, environment, customer, and tier, and look up external facts |
| Reduce | Filter, remove duplicates, aggregate, sample. Change it live when needed |
| Route | Send to several tools and to a full-detail archive |

Do the second stage early. It saves rework and lowers risk in everything after it. Early enrichment also speeds detection.

## Shape

The OTel Collector is built from receivers, processors, and exporters, with connectors that join one pipeline to another. Extensions add services such as health checks. The same program can play two roles:

- **Agent**, close to the source. Keep it light: little processing, firm CPU and memory limits, small buffers.
- **Gateway**, a shared group of collectors. It does the heavy work. Scale it out, balance the load, buffer, and watch queue depth, latency, and errors.

Start with agent plus gateway. Agents alone tie sources to destinations. Add regional tiers when size demands it.

- Build your own collector with only the parts you need (OTel Collector Builder). It uses fewer resources and has less to attack. A small extension can be easier to maintain than a huge configuration file.
- Keep configuration in one place, so it is easy to see why something was dropped.
- Give developers a default local pipeline, so they can see what they emit.
- Drop high-cardinality fields from metrics here, before they multiply.
- Use the collector and schema checks to control volume and quality after the code has done its part.

## Make it dependable

- Buffer at each stage, on disk where loss matters. Retry with exponential backoff, and apply backpressure. Run spare gateways with failover.
- Monitor the pipeline itself: throughput, errors, delay, and drops.
- Use a control plane for central policy, live configuration, and incident actions, such as replaying from archive, rerouting, or isolating a source.
- Manage many collectors with OpAMP: versioned rollouts, health, and remote upgrades.

## Control cost

- Look for data nobody reads. In security tools, 20% to 40% of what is ingested may never be queried.
- Drop fields that change constantly and help no one, collapse duplicates, sample noisy sources, and archive the rest cheaply.
- Show in real time what flows where and what it costs.
- A rough model from the field: cut ingest cost by half or more, spend about a tenth of the original on the pipeline, and keep about 40%.

## Introduce it in phases

1. Take one new application through end to end, on OTel standards.
2. Redirect existing agents to your gateway.
3. Replace those agents. Fragile old systems can stay at step 2 for good.

- Begin with the streams that matter most. Be open about what gets worse as well as better. Keep the old route running in parallel until people trust the new one, and train them.
- During a migration or a change in sampling, send a second copy to cheap object storage, so you can compare and recover.
- Build it, buy it, or combine open standards with a commercial control plane. The mix is increasingly common. See [build-or-buy.md](build-or-buy.md).
