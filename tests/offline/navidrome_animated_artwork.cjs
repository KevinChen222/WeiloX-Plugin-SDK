"use strict";

const assert = require("node:assert/strict");
const crypto = require("node:crypto");
const Module = require("node:module");
const path = require("node:path");

// Lightweight Node.js shim for QuickJS built-in `crypto-js` used by Navidrome auth.js.
function makeCryptoJsShim() {
  const wrapHex = (hex) => ({
    toString() {
      return hex;
    }
  });
  return {
    enc: { Hex: "hex" },
    lib: {
      WordArray: {
        random(bytes) {
          return wrapHex(crypto.randomBytes(bytes).toString("hex"));
        }
      }
    },
    MD5(input) {
      return wrapHex(crypto.createHash("md5").update(String(input), "utf8").digest("hex"));
    },
    SHA256(input) {
      return wrapHex(crypto.createHash("sha256").update(String(input), "utf8").digest("hex"));
    }
  };
}

const origLoad = Module._load;
Module._load = function (request, parent, isMain) {
  if (request === "crypto-js") {
    return makeCryptoJsShim();
  }
  return origLoad.apply(this, arguments);
};

const navidromeDir = path.resolve(__dirname, "../../examples/upstream/navidrome");
const plugin = require(path.join(navidromeDir, "src/index.js"));
const mappers = require(path.join(navidromeDir, "src/mappers.js"));
const animatedArtwork = require(path.join(navidromeDir, "src/animatedArtwork.js"));
const capabilities = require(path.join(navidromeDir, "src/capabilities.js"));

function createMockStorage() {
  const data = Object.create(null);
  return {
    _raw: data,
    get(key) {
      if (!Object.prototype.hasOwnProperty.call(data, key)) return undefined;
      return JSON.parse(JSON.stringify(data[key]));
    },
    set(key, val) {
      data[key] = JSON.parse(JSON.stringify(val));
    },
    remove(key) {
      delete data[key];
    }
  };
}

function makeResponse({ status = 200, statusText = "OK", url = "", headers = {}, body = "" }) {
  const lowerHeaders = Object.create(null);
  for (const [k, v] of Object.entries(headers)) {
    lowerHeaders[k.toLowerCase()] = String(v);
  }
  return {
    status,
    statusText,
    url,
    headers: {
      get(name) {
        const key = String(name || "").toLowerCase();
        return Object.prototype.hasOwnProperty.call(lowerHeaders, key) ? lowerHeaders[key] : null;
      }
    },
    async text() {
      return typeof body === "string" ? body : JSON.stringify(body);
    }
  };
}

function setupEnv({ variables = {}, endpoints = null, fetchImpl = null, serverType = null } = {}) {
  animatedArtwork.clearMemoryCache();
  const storage = createMockStorage();
  const currentVars = Object.assign(
    {
      endpoints: JSON.stringify([
        { id: "primary", url: "https://nv.example.com", allowInsecureHttp: false, isActive: true }
      ]),
      authMode: "api_key",
      apiKey: "test-api-key"
    },
    variables
  );

  global.env = {
    storage,
    endpoints: endpoints || [
      { id: "primary", url: "https://nv.example.com", allowInsecureHttp: false, isActive: true }
    ],
    getUserVariables() {
      return Object.assign({}, currentVars);
    },
    t(key, fallback) {
      return fallback || key;
    },
    reportEndpointOutcome() {}
  };

  if (serverType) {
    capabilities.saveCapabilities(
      Object.assign(capabilities.createDefaultCapabilities(), {
        serverType,
        probedAtMs: Date.now()
      })
    );
  }

  const calls = [];
  global.fetch = async (url, opts) => {
    calls.push({ url, opts: opts || {} });
    if (typeof fetchImpl === "function") {
      return fetchImpl(url, opts || {}, calls.length);
    }
    throw new Error("Unexpected fetch call: " + url);
  };

  return { storage, currentVars, calls };
}

async function runTests() {
  // 1. Explicit fields priority + mapAlbum passthrough
  {
    const { calls } = setupEnv({
      variables: { animatedArtworkPath: "/api/animated?id={albumId}" }
    });
    const mapped = mappers.mapAlbum({
      id: "al-explicit-1",
      name: "Lover",
      artist: "Taylor Swift",
      year: 2019,
      coverArt: "al-explicit-1",
      tallVideoUrl: "https://cdn.example.com/lover-tall.m3u8",
      animatedCoverUrl: "https://cdn.example.com/lover-square.mp4",
      previewFrameUrl: "https://cdn.example.com/lover-poster.jpg",
      videoCoverUrl: "javascript:alert(1)"
    });
    assert.equal(mapped.tallVideoUrl, "https://cdn.example.com/lover-tall.m3u8");
    assert.equal(mapped.animatedCoverUrl, "https://cdn.example.com/lover-square.mp4");
    assert.equal(mapped.previewFrameUrl, "https://cdn.example.com/lover-poster.jpg");
    assert.equal(mapped.videoCoverUrl, undefined, "Non-HTTP URL must be stripped by mapAlbum");

    const spec = await plugin.getAnimatedArtwork(mapped);
    assert.equal(calls.length, 0, "Explicit fields must require 0 network requests");
    assert.deepEqual(spec, {
      tallVideoUrl: "https://cdn.example.com/lover-tall.m3u8",
      squareVideoUrl: "https://cdn.example.com/lover-square.mp4",
      previewFrameUrl: "https://cdn.example.com/lover-poster.jpg",
      mimeType: "application/x-mpegURL",
      cacheControl: "allow",
      sourceKind: "native_server"
    });
  }

  // 2. Same-origin JSON metadata template + default query builder + cross-origin rejection
  {
    const { calls, storage } = setupEnv({
      variables: {
        animatedArtworkMode: "custom_endpoint",
        animatedArtworkPath: "/api/animated?id={albumId}&album={album}&artist={artist}&year={year}",
        animatedArtworkToken: "proxy-secret-token"
      },
      endpoints: [
        { id: "primary", url: "https://nv.example.com/music", allowInsecureHttp: false, isActive: true }
      ],
      fetchImpl: async (url, opts) => {
        assert.equal(opts.method, "GET");
        assert.equal(opts.timeout, 4000);
        assert.equal(opts.headers.Authorization, "Bearer proxy-secret-token");
        return makeResponse({
          status: 200,
          url,
          headers: { "Content-Type": "application/json; charset=utf-8" },
          body: {
            code: 0,
            data: {
              tallVideoUrl: "https://mvod.example.net/tall.m3u8",
              squareVideoUrl: "https://mvod.example.net/square.m3u8",
              previewFrameUrl: "https://mvod.example.net/poster.jpg",
              aspectRatio: 0.75
            }
          }
        });
      }
    });

    const album = {
      id: "al-1989",
      title: "1989 (Taylor's Version)",
      artist: "Taylor Swift",
      year: 2023,
      coverArtId: "cov-1989"
    };
    const spec = await plugin.getAnimatedArtwork(album);
    assert.equal(calls.length, 1);
    assert.equal(
      calls[0].url,
      "https://nv.example.com/music/api/animated?id=al-1989&album=1989%20(Taylor's%20Version)&artist=Taylor%20Swift&year=2023"
    );
    assert.equal(spec.tallVideoUrl, "https://mvod.example.net/tall.m3u8");
    assert.equal(spec.squareVideoUrl, "https://mvod.example.net/square.m3u8");
    assert.equal(spec.previewFrameUrl, "https://mvod.example.net/poster.jpg");
    assert.equal(spec.aspectRatio, 0.75);
    assert.equal(spec.mimeType, "application/x-mpegURL");
    assert.equal(spec.sourceKind, "plugin_external");
    assert.equal(spec.headers, undefined, "Proxy token must NOT leak to external video CDN headers");
    assert.equal(
      JSON.stringify(storage._raw).includes("proxy-secret-token"),
      false,
      "Token plaintext must never be persisted to env.storage"
    );

    // Base path without placeholders appends host-compatible query params.
    const autoUrl = animatedArtwork.buildCustomArtworkUrl(
      "/api/animated-artwork",
      { normalizedUrl: "https://nv.example.com", allowInsecureHttp: false },
      album
    );
    assert.equal(
      autoUrl,
      "https://nv.example.com/api/animated-artwork?album=1989%20(Taylor's%20Version)&artist=Taylor%20Swift&year=2023&id=al-1989"
    );

    // Scheme B rejects unauthorized external host URLs before issuing any request.
    const rejectedUrl = animatedArtwork.buildCustomArtworkUrl(
      "https://third-party.evil.test/api?id={albumId}",
      { normalizedUrl: "https://nv.example.com", allowInsecureHttp: false },
      album
    );
    assert.equal(rejectedUrl, null, "External host outside configured endpoints must be rejected");
  }

  // 3. Direct video URL template (HEAD, 405->GET Range fallback, Bearer header, SPA HTML rejection)
  {
    const { calls, storage } = setupEnv({
      variables: {
        animatedArtworkMode: "custom_endpoint",
        animatedArtworkPath: "/animated/{albumId}.mp4",
        animatedArtworkToken: "direct-tok-123"
      },
      fetchImpl: async (url, opts) => {
        if (url.includes("al-head-ok")) {
          assert.equal(opts.method, "HEAD");
          assert.equal(opts.headers.Authorization, "Bearer direct-tok-123");
          return makeResponse({
            status: 200,
            url,
            headers: { "Content-Type": "video/mp4" }
          });
        }
        if (url.includes("al-405")) {
          if (opts.method === "HEAD") {
            return makeResponse({ status: 405, url });
          }
          assert.equal(opts.method, "GET");
          assert.equal(opts.headers.Range, "bytes=0-0");
          return makeResponse({
            status: 206,
            url,
            headers: { "Content-Type": "video/mp4" }
          });
        }
        if (url.includes("al-html-spa")) {
          return makeResponse({
            status: 200,
            url,
            headers: { "Content-Type": "text/html; charset=utf-8" }
          });
        }
        return makeResponse({ status: 404, url });
      }
    });

    const spec = await plugin.getAnimatedArtwork({ id: "al-head-ok", title: "Direct MP4" });
    assert.equal(calls.length, 1);
    assert.deepEqual(spec, {
      squareVideoUrl: "https://nv.example.com/animated/al-head-ok.mp4",
      mimeType: "video/mp4",
      cacheControl: "allow",
      sourceKind: "plugin_external",
      headers: { Authorization: "Bearer direct-tok-123" }
    });
    assert.equal(
      JSON.stringify(storage._raw).includes("direct-tok-123"),
      false,
      "Bearer token must not be written in plaintext to env.storage"
    );

    const spec405 = await plugin.getAnimatedArtwork({ id: "al-405", title: "Range Fallback" });
    assert.equal(spec405.squareVideoUrl, "https://nv.example.com/animated/al-405.mp4");
    assert.equal(spec405.headers.Authorization, "Bearer direct-tok-123");

    const specHtml = await plugin.getAnimatedArtwork({ id: "al-html-spa", title: "SPA Catchall" });
    assert.equal(specHtml, null, "HTML 200 catch-all must be rejected");
  }

  // 4. Cache hit (RAM + env.storage hydration) + config change invalidation + route switch isolation
  {
    let fetchCount = 0;
    const { currentVars } = setupEnv({
      variables: {
        animatedArtworkMode: "custom_endpoint",
        animatedArtworkPath: "/animated/{albumId}.mp4",
        animatedArtworkToken: "tok-v1"
      },
      fetchImpl: async (url) => {
        fetchCount++;
        return makeResponse({
          status: 200,
          url,
          headers: { "Content-Type": "video/mp4" }
        });
      }
    });

    const album = { id: "al-cache-1", title: "Cached Album" };
    const first = await plugin.getAnimatedArtwork(album);
    assert.equal(fetchCount, 1);
    assert.equal(first.headers.Authorization, "Bearer tok-v1");

    // Second query hits RAM cache -> 0 new network calls.
    const second = await plugin.getAnimatedArtwork(album);
    assert.equal(fetchCount, 1);
    assert.deepEqual(second, first);

    // Clearing RAM cache still hits env.storage -> 0 new network calls + Bearer re-attached.
    animatedArtwork.clearMemoryCache();
    const fromStorage = await plugin.getAnimatedArtwork(album);
    assert.equal(fetchCount, 1);
    assert.equal(fromStorage.squareVideoUrl, "https://nv.example.com/animated/al-cache-1.mp4");
    assert.equal(fromStorage.headers.Authorization, "Bearer tok-v1");

    // Changing animatedArtworkPath invalidates cache immediately.
    currentVars.animatedArtworkPath = "/v2/animated/{albumId}.mp4";
    const afterPathChange = await plugin.getAnimatedArtwork(album);
    assert.equal(fetchCount, 2);
    assert.equal(afterPathChange.squareVideoUrl, "https://nv.example.com/v2/animated/al-cache-1.mp4");

    // Switching active endpoint isolates cache immediately.
    global.env.endpoints = [
      { id: "lan", url: "https://lan.example.com", allowInsecureHttp: false, isActive: true },
      { id: "primary", url: "https://nv.example.com", allowInsecureHttp: false, isActive: false }
    ];
    const afterEndpointSwitch = await plugin.getAnimatedArtwork(album);
    assert.equal(fetchCount, 3);
    assert.equal(afterEndpointSwitch.squareVideoUrl, "https://lan.example.com/v2/animated/al-cache-1.mp4");
  }

  // 5. Graceful degradation: 404 writes negative cache; 502 / timeout does NOT write negative cache
  {
    let mode = "404";
    const { calls } = setupEnv({
      variables: {
        animatedArtworkMode: "custom_endpoint",
        animatedArtworkPath: "/api/animated?id={albumId}"
      },
      fetchImpl: async (url) => {
        if (mode === "404") return makeResponse({ status: 404, url });
        if (mode === "502") return makeResponse({ status: 502, url });
        if (mode === "timeout") {
          const err = new Error("Request timed out");
          err.code = "TIMEOUT";
          throw err;
        }
        return makeResponse({
          status: 200,
          url,
          headers: { "Content-Type": "application/json" },
          body: { squareVideoUrl: "https://cdn.example.com/recovered.mp4" }
        });
      }
    });

    // 404 -> negative cached
    assert.equal(await plugin.getAnimatedArtwork({ id: "al-404" }), null);
    assert.equal(calls.length, 1);
    assert.equal(await plugin.getAnimatedArtwork({ id: "al-404" }), null);
    assert.equal(calls.length, 1, "404 result must hit 15-min negative cache");

    // 502 -> NOT negative cached
    mode = "502";
    assert.equal(await plugin.getAnimatedArtwork({ id: "al-transient" }), null);
    assert.equal(calls.length, 2);

    // Timeout -> NOT negative cached
    mode = "timeout";
    assert.equal(await plugin.getAnimatedArtwork({ id: "al-transient" }), null);
    assert.equal(calls.length, 3);

    // Upstream recovers -> immediately succeeds on next call
    mode = "ok";
    const recovered = await plugin.getAnimatedArtwork({ id: "al-transient" });
    assert.equal(calls.length, 4);
    assert.equal(recovered.squareVideoUrl, "https://cdn.example.com/recovered.mp4");
  }

  // 6. Mode switching: off (0 network), custom_endpoint (skip sidecar), auto (sidecar + Navidrome skip)
  {
    // 6a. off mode: 0 network requests, even with explicit fields or path set
    const offEnv = setupEnv({
      variables: {
        animatedArtworkMode: "off",
        animatedArtworkPath: "/api/animated?id={albumId}"
      }
    });
    const offRes = await plugin.getAnimatedArtwork({
      id: "al-off",
      animatedCoverUrl: "https://cdn.example.com/ignored.mp4"
    });
    assert.equal(offRes, null);
    assert.equal(offEnv.calls.length, 0);

    // 6b. auto mode on stock Navidrome without custom path: skips redundant getMusicDirectory probe
    const nvEnv = setupEnv({
      variables: { animatedArtworkMode: "auto", animatedArtworkPath: "" },
      serverType: "navidrome"
    });
    assert.equal(await plugin.getAnimatedArtwork({ id: "al-nv-static" }), null);
    assert.equal(nvEnv.calls.length, 0, "Stock Navidrome must skip redundant getMusicDirectory probe");

    // 6c. auto mode on generic OpenSubsonic server: falls back to getMusicDirectory sidecar
    const subsonicEnv = setupEnv({
      variables: { animatedArtworkMode: "auto", animatedArtworkPath: "" },
      serverType: "gonic",
      fetchImpl: async (url) => {
        assert.ok(url.includes("/rest/getMusicDirectory"), "Expected getMusicDirectory fallback");
        return makeResponse({
          status: 200,
          url,
          headers: { "Content-Type": "application/json" },
          body: {
            "subsonic-response": {
              status: "ok",
              version: "1.16.1",
              directory: {
                id: "al-sidecar",
                child: [
                  { id: "tr-1", title: "01.flac", path: "Artist/Album/01.flac" },
                  { id: "vid-1", title: "cover.mov", path: "Artist/Album/cover.mov" }
                ]
              }
            }
          }
        });
      }
    });
    const sidecarSpec = await plugin.getAnimatedArtwork({ id: "al-sidecar", title: "Sidecar Album" });
    assert.equal(subsonicEnv.calls.length, 1);
    assert.ok(sidecarSpec.squareVideoUrl.includes("/rest/download?"));
    assert.ok(sidecarSpec.squareVideoUrl.includes("id=vid-1"));
    assert.equal(sidecarSpec.mimeType, "video/quicktime");
    assert.equal(sidecarSpec.sourceKind, "native_server");
  }

  console.log("navidrome animatedArtwork: all 6 test suites passed");
}

runTests().catch((err) => {
  console.error(err);
  process.exit(1);
});
