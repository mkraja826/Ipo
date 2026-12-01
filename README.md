# Indian IPO Screener

Mainboard and SME analytics. Estimated Listing Gain (model) and IPO Health Score. No grey-market data ingestion or display.

Development status: architecture approved; implementation in progress. No validated predictions yet.

Stack: Python 3.11, FastAPI, SQLAlchemy/SQLite, APScheduler, scikit-learn/LightGBM; Next.js App Router, Tailwind, Recharts.

See config/model_policy.yaml for approved scoring policy. Numerical coefficients and additional thresholds require explicit approval before activation. Mock mode must require no credentials.

Model estimates, not investment advice. Listing gains are volatile and not guaranteed.
