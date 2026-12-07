// Create the edition tag with the publishing identity before a runner spends time on audio.
import {GitHubBucket} from './storage.js';

export function matchesDailyOutput(job, edition) {
  if (edition?.id !== job.id || String(edition.seed) !== job.seed || !edition.assets ||
      !Array.isArray(edition.tracks) || !edition.tracks.length) return false;
  if (job.config.engine_sha256 && edition.engine_hash !== job.config.engine_sha256) return false;
  const [min, max] = job.config.generation?.tracks || [];
  if (min === undefined || min !== max) return true;
  return edition.tracks.length === min && edition.tracks.every((track, index) => track?.n === index + 1);
}

export async function prepareEdition(coordinator, job) {
  const api = new GitHubBucket(coordinator, 'permanent');
  const repo = '/repos/' + coordinator.env.GITHUB_REPOSITORY;
  const ref = job.config.engine_ref;
  if (!/^engine-v\d+$/.test(ref) || !/^album-\d{4}-\d{2}-\d{2}$/.test(job.id)) {
    throw new Error('Invalid edition reference');
  }
  const commit = await api.api(repo + '/commits/' + ref);
  const tagPath = repo + '/git/ref/tags/' + job.id;
  let tag = await api.api(tagPath, {missing: true});
  if (!tag) {
    try {
      tag = await api.api(repo + '/git/refs', {method: 'POST', body: {ref: 'refs/tags/' + job.id, sha: commit.sha}});
    } catch (error) {
      if (error.upstreamStatus !== 422) throw error;
      tag = await api.api(tagPath);
    }
  }
  if (tag.object.type !== 'commit' || tag.object.sha !== commit.sha) throw new Error('Edition tag points to another commit');
  const releases = repo + '/releases';
  let draft = await api.api(releases + '/tags/' + job.id, {missing: true});
  if (!draft) {
    // GitHub may omit drafts from its tag lookup. The authenticated list includes them.
    for (let page = 1; ; page++) {
      const batch = await api.api(releases + '?per_page=100&page=' + page);
      draft = batch.find(item => item.tag_name === job.id);
      if (draft || batch.length < 100) break;
    }
  }
  if (!draft) {
    draft = await api.api(releases, {method: 'POST', body: {
      tag_name: job.id, target_commitish: commit.sha, draft: true,
      name: job.config.series.catalog_prefix + String(job.number).padStart(3, '0')
    }});
  }
  if (!draft.draft || draft.tag_name !== job.id) throw new Error('Expected an unpublished edition');
  return draft.id;
}

export async function titleEdition(coordinator, draftId, jobId, album) {
  const api = new GitHubBucket(coordinator, 'permanent');
  const path = '/repos/' + coordinator.env.GITHUB_REPOSITORY + '/releases/' + draftId;
  const draft = await api.api(path);
  if (draft.tag_name !== jobId || !draft.draft) throw new Error('Expected the reserved edition draft');
  const name = album.catalog + ' ' + album.title;
  if (draft.name !== name) {
    const updated = await api.api(path, {method: 'PATCH', body: {name, tag_name: jobId, target_commitish: draft.target_commitish, draft: true}});
    if (updated.tag_name !== jobId || !updated.draft || updated.name !== name) throw new Error('Edition title update lost its tag');
  }
}
