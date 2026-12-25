# Observe systems under strict security or regulation

Use this for healthcare, finance, government, or any system where telemetry may contain protected data.

## The tension

Security isolates. Compliance asks for evidence. Observability connects things. Careless correlation can break the isolation, so design for all three.

- Ordinary good practice becomes mandatory here, and you must *prove* it: encryption, data handling, and approved cryptography such as FIPS 140-3 in the collector (140-2 validations are now historical).
- Bring in security and compliance people early. If teams aren't allowed to instrument, nothing else matters.
- You can't force people to care about observability. Offer it as the way to collect compliance evidence, and give credit to those who help.
- Security work is often better funded, so it can be a good way in.

## Controls

| Area | Practice |
|---|---|
| In transit | Mutual TLS between all components, even inside a trusted network. Prefer local sockets within a host |
| At rest | Encrypt. Some rules want more than encrypted disks |
| Identity | Short-lived credentials, attested identities, narrow permissions on telemetry paths |
| Minimisation | Be able to show that every byte sent is allowed. Send only what is needed, only to approved places |
| Egress | Send through proxies you control. Scan, apply policy, and keep evidence of what reaches third parties |
| Tokens | Keep sensitive or long content, such as chat logs and query text, out of telemetry. Store a token and look it up through a separate, controlled path. Use consistent one-way hashes |
| Schema | Tag fields by confidentiality and check automatically |

- **Combinations identify people.** Two fields that are harmless alone, or in one region, can identify someone once joined. Schema rules and tokenising stop such joins across the company.
- Run schema checks in CI to produce evidence that telemetry carries no forbidden data.
- Scan code and validate schemas in development, CI, deployment, and production.

## Don't apply production rules everywhere

Define tiers, and let a service move up through them. A developer should see local data within minutes, with synthetic content. If the only option is a production-grade framework, people wait months for their first trace. The point is to bring the *benefit* early, not only the tools.

## What else is expected

- Regulators look at your vendors too, and at the contracts. If you ask vendors for extra work, pay for it.
- Provide long-term support plans, a migration model, and documentation.
- Charging teams for usage can show value, fund staff, and put cost into business terms. Where trust is low it can also cause resentment, so introduce it with care.
- Most of this work is invisible to users, so do it quickly and cheaply.
