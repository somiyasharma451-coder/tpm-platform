CREATE SCHEMA IF NOT EXISTS `tpm_platform`;

CREATE TABLE IF NOT EXISTS `tpm_platform.events` (
  source STRING NOT NULL,
  entity_type STRING NOT NULL,
  entity_id STRING NOT NULL,
  event_type STRING NOT NULL,
  event_ts TIMESTAMP NOT NULL,
  program_id STRING,
  team_id STRING,
  payload JSON,
  ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP()
)
PARTITION BY DATE(event_ts);

CREATE TABLE IF NOT EXISTS `tpm_platform.daily_briefings` (
  briefing_date DATE NOT NULL,
  generated_at TIMESTAMP NOT NULL,
  audience STRING NOT NULL,
  content STRING NOT NULL,
  model_provider STRING NOT NULL,
  metadata JSON
)
PARTITION BY briefing_date;
