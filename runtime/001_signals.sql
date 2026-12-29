-- One dedicated database per brain. The deployment owns roles and grants.
CREATE TABLE IF NOT EXISTS public.brain_signals (
    unit text NOT NULL,
    source text NOT NULL,
    subject_ref text NOT NULL,
    kind text NOT NULL,
    observed_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (unit, source, subject_ref)
);
CREATE INDEX IF NOT EXISTS brain_signals_recent
    ON public.brain_signals (unit, source, observed_at DESC);
