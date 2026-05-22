# SOP: Emission Factor Selection and Versioning

## Purpose

To ensure that every emission factor used in a Verdant Edge calculation is appropriate, current, documented, and reproducible. This SOP applies to all carbon accounting work products.

## Authoritative sources

The default hierarchy of sources, in order of preference:

1. **Country- and grid-specific** - national inventory factors (EPA eGRID, DEFRA, ADEME, IEA national factors).
2. **Supplier-specific** - primary data from a supplier, verified or under verification.
3. **Process LCA databases** - ecoinvent (current version), GaBi, Exiobase for spend-based fallbacks.
4. **Industry averages** - sector-specific studies from peer-reviewed or governmental sources.

Off-list sources require Methodology Council approval before use.

## Selection rules

- Match the geography of the activity (consumption location for electricity, production location for goods).
- Match the reporting year. If a current-year factor is unavailable, use the most recent prior-year factor and document the lag in the methodology memo.
- Prefer Well-to-Wheel over Tank-to-Wheel for fuels unless the framework requires otherwise.
- Always record the global warming potential (GWP) set used. We default to IPCC AR6 100-year unless the framework specifies AR5.

## Versioning

Each project workbook contains an Emission Factors sheet with columns for: factor value, unit, source, source version, source URL or DOI, GWP set, date retrieved, and retriever initials. No factor may be hard-coded into a formula.

## Annual refresh

The Methodology Council reviews the firm-wide default factor library every January and June. Updates are released as a versioned factor pack. Active projects continue to use the factor pack version locked at their baseline year.

## Disputes and changes

Any mid-project factor change requires a change control entry citing the source, rationale, and quantitative impact on results.
