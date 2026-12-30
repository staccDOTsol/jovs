import journal from "../../journal.config.json" with { type: "json" };

const DEFAULT_UPSTREAM = "https://staccdotsol.github.io/jovs";
const archive = journal.indexing.zenodo;
const FEED_PATHS = new Set([
  "/api/v1/feed.json",
  "/api/v1/articles.json",
  "/api/v1/stats.json",
]);

function corsHeaders(extra = {}) {
  return {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "GET, HEAD, OPTIONS",
    "Access-Control-Allow-Headers": "Accept, Content-Type",
    ...extra,
  };
}

function jsonResponse(data, status = 200, headers = {}) {
  return new Response(JSON.stringify(data, null, 2) + "\n", {
    status,
    headers: corsHeaders({
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "public, max-age=30, s-maxage=60, stale-while-revalidate=120",
      ...headers,
    }),
  });
}

async function cachedJsonProxy(request, ctx, upstreamUrl, cacheSeconds) {
  const cache = caches.default;
  const cacheKey = new Request(upstreamUrl.toString(), { method: "GET" });
  const cached = await cache.match(cacheKey);
  if (cached) {
    const response = new Response(cached.body, cached);
    response.headers.set("X-JOVS-Cache", "HIT");
    response.headers.set("Access-Control-Allow-Origin", "*");
    return response;
  }

  let upstream;
  try {
    upstream = await fetch(upstreamUrl.toString(), {
      method: request.method === "HEAD" ? "HEAD" : "GET",
      headers: {
        Accept: "application/json",
        "User-Agent": "jovs-portal-worker/1.0",
      },
      cf: { cacheTtl: cacheSeconds, cacheEverything: true },
    });
  } catch (error) {
    return jsonResponse(
      {
        error: "UPSTREAM_FETCH_FAILED",
        upstream: upstreamUrl.toString(),
        detail: String(error && error.message ? error.message : error),
      },
      502,
    );
  }

  if (!upstream.ok) {
    return jsonResponse(
      {
        error: "UPSTREAM_HTTP_ERROR",
        upstream: upstreamUrl.toString(),
        status: upstream.status,
      },
      502,
    );
  }

  const headers = new Headers(upstream.headers);
  headers.set("Access-Control-Allow-Origin", "*");
  headers.set("Cache-Control", `public, max-age=30, s-maxage=${cacheSeconds}, stale-while-revalidate=120`);
  headers.set("X-JOVS-Cache", "MISS");
  headers.set("X-Content-Type-Options", "nosniff");

  const response = new Response(upstream.body, { status: 200, headers });
  const cacheable = response.clone();
  if (ctx && typeof ctx.waitUntil === "function") {
    ctx.waitUntil(cache.put(cacheKey, cacheable));
  }
  return response;
}

async function upstreamReleases(env) {
  const headers = {
    Accept: "application/vnd.github+json",
    "User-Agent": "jovs-portal-worker/1.0",
    "X-GitHub-Api-Version": "2022-11-28",
  };
  if (env && env.GITHUB_TOKEN) {
    headers.Authorization = `Bearer ${env.GITHUB_TOKEN}`;
  }
  const upstream = await fetch("https://api.github.com/repos/staccDOTsol/jovs/releases?per_page=10", {
    headers,
    cf: { cacheTtl: 300, cacheEverything: true },
  });
  if (!upstream.ok) {
    return jsonResponse(
      {
        error: "GITHUB_RELEASES_ERROR",
        status: upstream.status,
        note: "The GitHub release feed is unavailable.",
      },
      502,
    );
  }
  const releases = await upstream.json();
  const compact = Array.isArray(releases)
    ? releases.map((release) => ({
        tag_name: release.tag_name,
        name: release.name,
        draft: release.draft,
        prerelease: release.prerelease,
        published_at: release.published_at,
        html_url: release.html_url,
        zenodo_doi: release.tag_name === archive.release ? archive.doi : null,
      }))
    : [];
  return jsonResponse(
    {
      repository: "staccDOTsol/jovs",
      releases: compact,
      zenodo_status: archive.status,
    },
    200,
    { "Cache-Control": "public, max-age=60, s-maxage=300, stale-while-revalidate=600" },
  );
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders() });
    }

    if (request.method !== "GET" && request.method !== "HEAD") {
      return jsonResponse({ error: "METHOD_NOT_ALLOWED" }, 405);
    }

    if (url.pathname === "/") {
      return Response.redirect((env && env.UPSTREAM_BASE) || DEFAULT_UPSTREAM, 302);
    }

    if (url.pathname === "/api/v1/health") {
      return jsonResponse({
        service: "jovs-portal",
        status: "ok",
        edge: "cloudflare-worker",
        upstream: (env && env.UPSTREAM_BASE) || DEFAULT_UPSTREAM,
        feed_paths: Array.from(FEED_PATHS),
        doi_status: archive.status,
        zenodo_doi: archive.doi,
        zenodo_release: archive.release,
        crossref_status: journal.indexing.crossref.status,
        note: "Optional edge proxy. Site remains fully static on GitHub Pages.",
      });
    }

    if (FEED_PATHS.has(url.pathname)) {
      const base = ((env && env.UPSTREAM_BASE) || DEFAULT_UPSTREAM).replace(/\/$/, "");
      return cachedJsonProxy(request, ctx, new URL(base + url.pathname), 60);
    }

    if (url.pathname === "/api/v1/upstream/releases") {
      return upstreamReleases(env);
    }

    return jsonResponse({ error: "NOT_FOUND", path: url.pathname }, 404);
  },
};
