# Historical acquisition protocol

Start with permitted public CSV/JSON facts and official exchange archives. No grey-market fields may be requested or retained. Record source URL, retrieval time, source publication time, raw category, exchange, listing date and final issue price. Verify opening price against exchange listing-day records. Do not use a closing return as the opening return.

Before enabling a source, document its exact endpoint, terms, schema, recorded fixture and successful connectivity test. Do not bypass access controls.

The seed CSV is empty by design. Imported rows remain unverified until provenance is checked. Research reports must exclude mock and unverified records. Feature-level availability must be verified independently before training; a row-level timestamp alone is insufficient.

Descriptive correlations are not coefficients or evidence of causal effects. Use only training-period data for feature selection; reserve chronological holdout data for evaluation.
