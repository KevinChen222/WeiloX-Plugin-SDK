"use strict";

// One local fixture playlist. Persist only IDs found in the supplied catalog.
module.exports = function playlistHooks(storage, catalog) {
  const key = "demo.queue.v1";
  const sheet = { id: "practice", title: "Practice" };
  const byId = new Map(catalog.map(track => [track.id, track]));

  function read() {
    return (storage.get(key) || []).filter(id => byId.has(id));
  }

  function change(target, tracks, add) {
    if (target.id !== sheet.id || tracks.some(t => !byId.has(t.id))) {
      return { ok: false, message: "Unknown playlist or track" };
    }
    const ids = new Set(read());
    for (const track of tracks) {
      if (add) ids.add(track.id);
      else ids.delete(track.id);
    }
    storage.set(key, Array.from(ids));
    return { ok: true };
  }

  return {
    getUserPlaylists(page = 1) {
      return { isEnd: true, created: page === 1 ? [{ ...sheet, songCount: read().length }] : [] };
    },
    getMusicSheetInfo(item, page = 1) {
      const ids = item.id === sheet.id && page === 1 ? read() : [];
      return { isEnd: true, musicList: ids.map(id => byId.get(id)) };
    },
    addSongsToPlaylist: (target, tracks) => change(target, tracks, true),
    removeSongsFromPlaylist: (target, tracks) => change(target, tracks, false)
  };
};
