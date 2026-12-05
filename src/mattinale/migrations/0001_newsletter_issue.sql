CREATE TABLE newsletter_issue (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    received_at timestamptz NOT NULL DEFAULT now(),
    sender text NOT NULL,
    subject text NOT NULL,
    web_url text,
    raw_s3_key text NOT NULL UNIQUE,
    body_text text NOT NULL,
    summary jsonb,
    status text NOT NULL CHECK (status IN ('summarized', 'unknown_sender', 'failed')),
    digest_sent_at timestamptz,
    search tsvector GENERATED ALWAYS AS (
        to_tsvector('simple', subject || ' ' || body_text)
        || coalesce(jsonb_to_tsvector('simple', summary, '["string"]'), ''::tsvector)
    ) STORED
);

CREATE INDEX newsletter_issue_search_idx ON newsletter_issue USING gin (search);
