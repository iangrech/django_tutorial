-- PostgreSQL schema for the stock tracker (Section 5).
-- Django migrations are the source of truth; this file documents the data
-- model and can bootstrap the two application tables manually if desired.

CREATE TABLE stocks_ticker (
    id          BIGSERIAL PRIMARY KEY,
    symbol      VARCHAR(16) NOT NULL UNIQUE,
    name        VARCHAR(255) NOT NULL
);

CREATE TABLE stocks_pricesnapshot (
    id           BIGSERIAL PRIMARY KEY,
    ticker_id    BIGINT NOT NULL REFERENCES stocks_ticker (id) ON DELETE CASCADE,
    price        NUMERIC(12, 4) NOT NULL,
    observed_at  TIMESTAMPTZ NOT NULL,
    source       VARCHAR(32) NOT NULL DEFAULT 'demo',
    CONSTRAINT unique_ticker_observed_at UNIQUE (ticker_id, observed_at)
);

CREATE INDEX stocks_pricesnapshot_ticker_observed_idx
    ON stocks_pricesnapshot (ticker_id, observed_at DESC);
