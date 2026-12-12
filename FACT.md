# Fact check: legal-entity-identifiers

Claims: description, README lede and "What stands out", chart.

```sh
cat data/registrations-by-year.csv; head -8 data/leis-by-country.csv; grep CN, data/leis-by-country.csv; cat archive/build-summary.json
```

Cross-check against GLEIF: https://api.gleif.org/api/v1/lei-records/<LEI> for spot LEIs; https://www.gleif.org/en/lei-data/global-lei-index/lei-statistics for country totals (live, so a few days off).
