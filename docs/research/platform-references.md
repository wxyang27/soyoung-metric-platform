# Metric Platform References

## Alibaba DataWorks / OneData

Key ideas:

- Use atomic metrics, derived metrics, and composite metrics to govern business definitions.
- Bind metrics to business domains, statistics periods, modifiers, and source tables.
- Make metric definitions reusable across data products.

Application to this project:

- The current Soyoung metric dictionary already follows a similar pattern: atomic metrics, derived metrics, dimensions, source tables, and dashboard mapping.

## Airbnb Minerva

Key ideas:

- Define metrics once and reuse them across analysis, dashboards, and experimentation.
- Reduce metric inconsistency caused by different teams writing their own SQL.

Application to this project:

- Management-center metrics such as verify income, new customer income, product category income, and pay GMV should have one canonical definition.

## Looker Semantic Model

Key ideas:

- Wrap tables, fields, dimensions, and measures into a business-friendly semantic layer.
- Give business users a consistent interface over warehouse tables.

Application to this project:

- The metric platform should expose business concepts like customer type, channel, product category, store, and time instead of raw table fields only.

## dbt Semantic Layer

Key ideas:

- Define entities, dimensions, and measures as reusable semantic assets.
- Serve metrics to BI, notebooks, APIs, and AI assistants.

Application to this project:

- The platform can start from JSON metadata and later evolve into an API-based semantic layer for BI and `soyoung_data_assistant`.

