-- Reference schema for DjangoFinSim Section 7.
--
-- Django migrations are the source of truth; this file is provided so you can
-- inspect or bootstrap the two tables manually. Table names match Django's
-- default "<app>_<model>" naming.
--
-- For a fresh PostgreSQL database, Django's migrations are still recommended:
--   python manage.py migrate

CREATE TABLE IF NOT EXISTS stocks_ticker (
    id          BIGSERIAL PRIMARY KEY,
    symbol      VARCHAR(12) NOT NULL UNIQUE,
    name        VARCHAR(120) NOT NULL,
    hq_name     VARCHAR(160) NOT NULL DEFAULT '',
    hq_address  VARCHAR(255) NOT NULL DEFAULT '',
    latitude    NUMERIC(9, 6) NULL,
    longitude   NUMERIC(9, 6) NULL,
    created_at  TIMESTAMPTZ NOT NULL,
    updated_at  TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS stocks_pricesnapshot (
    id           BIGSERIAL PRIMARY KEY,
    ticker_id    BIGINT NOT NULL REFERENCES stocks_ticker (id) ON DELETE CASCADE,
    price        NUMERIC(12, 2) NOT NULL,
    observed_at  TIMESTAMPTZ NOT NULL,
    source       VARCHAR(32) NOT NULL DEFAULT 'demo',
    CONSTRAINT uniq_ticker_observed_source UNIQUE (ticker_id, observed_at, source)
);

CREATE INDEX IF NOT EXISTS stocks_pricesnapshot_ticker_observed_idx
    ON stocks_pricesnapshot (ticker_id, observed_at DESC);
