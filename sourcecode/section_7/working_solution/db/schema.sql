-- PostgreSQL schema for the stock tracker (Section 7).
-- Django migrations are the source of truth; this file documents the data
-- model and can bootstrap the application tables manually if desired.
-- Django's auth_user table is created by Django migrations.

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

CREATE TABLE stocks_pricealert (
    id                 BIGSERIAL PRIMARY KEY,
    user_id            INTEGER NOT NULL REFERENCES auth_user (id) ON DELETE CASCADE,
    ticker_id          BIGINT NOT NULL REFERENCES stocks_ticker (id) ON DELETE CASCADE,
    threshold          NUMERIC(12, 4) NOT NULL,
    direction          VARCHAR(5) NOT NULL DEFAULT 'above'
                       CHECK (direction IN ('above', 'below')),
    active             BOOLEAN NOT NULL DEFAULT TRUE,
    last_triggered_at  TIMESTAMPTZ,
    created_at         TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX stocks_pricealert_user_active_idx
    ON stocks_pricealert (user_id, active);
