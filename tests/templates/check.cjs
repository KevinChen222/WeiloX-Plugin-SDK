// Fixture behavior tests only. QuickJS verification and phone playback are separate.
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const base = path.resolve(__dirname, "../../templates");
const variables = {};
global.env = { storage: new Map(), getUserVariables: () => variables };
let handler, init;
global.lx = {
  EVENT_NAMES: { request: "request", inited: "inited" },
  on(name, fn) { assert.equal(name, "request"); handler = fn; },
  send(name, payload) { assert.equal(name, "inited"); init = payload; }
};

function load(name) {
  const dir = path.join(base, name);
  const plan = require(path.join(dir, "plan.json"));
  const plugin = require(path.join(dir, name === "minimal" ? "plugin.js" : "plugin/index.js"));
  const id = name === "minimal" ? "mf_" + plugin.platform : require(path.join(dir, "plugin/plugin.json")).id;
  assert.equal(id, plan.pluginId);
  for (const step of plan.steps) {
    if (step.caseId.includes(".hook.")) assert.equal(typeof plugin[step.caseId.split(".").pop()], "function");
  }
  return plugin;
}

const minimal = load("minimal");
assert.equal(minimal.search("pulse").data[0].id, "signal");
assert.throws(() => minimal.search("pulse", 0), { code: "INVALID_RESPONSE" });
const typed = load("typescript");
assert.equal(typed.search("Pulse", 1, "music").data[0].lookup, "id=ts");
const music = load("standard");
const song = music.search("pulse").data[0];
const album = music.search("pulse", 1, "album").data[0];
const artist = music.search("pulse", 1, "artist").data[0];
assert.equal(song.albumId, album.id);
assert.deepEqual(music.getArtistWorks(artist, 1, "album").data, [album]);
assert.deepEqual(music.getAlbumInfo(album).musicList, [song]);
assert.deepEqual(music.getAlbumInfo(album, 2).musicList, []);
assert.equal(music.getLyric(song).lines[1].startMs, 4000);
assert.deepEqual(music.getAvailableQualities(song), ["standard"]);
const audio = music.getMediaSource(song);
assert.ok(audio.url.endsWith("/examples/recipes/tone.wav"));
const wav = fs.readFileSync(path.join(base, "../examples/recipes/tone.wav"));
assert.equal(wav.readUInt32LE(40) / wav.readUInt32LE(28), song.duration);
for (const locale of ["en", "zh-CN"]) {
  const dict = require(path.join(base, "standard/plugin/locales", locale + ".json"));
  assert.ok(dict["plugin.name"] && dict["plugin.description"]);
}
const advanced = load("advanced");
assert.equal(advanced.getAuthStatus().loggedIn, false);
assert.throws(() => advanced.search("pulse"), { code: "AUTH_REQUIRED" });
variables.demoState = "expired";
assert.throws(() => advanced.search("pulse"), { code: "AUTH_EXPIRED" });
variables.demoState = "limited";
assert.throws(() => advanced.search("pulse"), { code: "RATE_LIMITED", retryAfterMs: 30000 });
variables.demoState = "active";
assert.equal(advanced.search("pulse").isEnd, false);
assert.equal(advanced.search("pulse", 2).isEnd, true);
assert.equal(advanced.search("pulse", 3).data.length, 0);
const first = advanced.getLibrarySections()[0];
variables.reverse = "true";
assert.equal(advanced.getHomeSections()[1].id, first.id);
assert.notEqual(advanced.getLibrarySections()[1].title, first.title);
assert.equal(advanced.getLibrarySectionItems(first.id, 2).data[0].id, "p3");
const podcast = load("podcast");
const show = podcast.search("pulse").data[0];
const latest = podcast.getPodcastInfo(show).data[0];
assert.equal(latest.id, "ep_signal_3");
assert.equal(podcast.getPodcastEpisodes(show, 2).data[0].id, "ep_signal_1");
assert.equal(podcast.getPodcastEpisodes(show, 1, { sortOrder: "oldest" }).data[0].id, "ep_signal_1");
assert.equal(podcast.getMediaSource(latest).url, audio.url);
load("lx-enhancer");
assert.ok(init.sources[song.lxSource].actions.includes("musicUrl"));
const event = { action: "musicUrl", source: song.lxSource, info: { type: "128k", musicInfo: song } };
assert.equal(handler(event).url, audio.url);
assert.equal(handler({ ...event, source: "other" }), null);
assert.equal(handler({ ...event, info: { type: "flac", musicInfo: song } }), null);
const playlist = require("../../examples/recipes/playlist")(env.storage, [song]);
const list = playlist.getUserPlaylists().created[0];
assert.ok(playlist.addSongsToPlaylist(list, [song, song]).ok);
assert.deepEqual(playlist.getMusicSheetInfo(list).musicList, [song]);
assert.ok(playlist.removeSongsFromPlaylist(list, [song]).ok);
assert.deepEqual(playlist.getMusicSheetInfo(list).musicList, []);
console.log("6 templates and local playlist fixture passed");
