# SQL Templates

SQL templates are reviewed query patterns used by the metric platform.

Template variables use `${name}` syntax:

- `${biz_date}`: partition date or date expression.
- `${dimensions}`: selected group-by dimensions.
- `${filters}`: optional business filters.

The SQL generation service will render these templates after validating supported dimensions and filters.

