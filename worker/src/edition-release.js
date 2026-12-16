export function matchesDailyOutput(job, edition) {
  if (edition?.id !== job.id || String(edition.seed) !== job.seed || !edition.assets ||
      !Array.isArray(edition.tracks) || !edition.tracks.length) return false;
  if (job.config.engine_sha256 && edition.engine_hash !== job.config.engine_sha256) return false;
  const [min, max] = job.config.generation?.tracks || [];
  if (min === undefined || min !== max) return true;
  return edition.tracks.length === min && edition.tracks.every((track, index) => track?.n === index + 1);
}
