"use strict";

const { artist, album, music, pageOf } = require("./catalog");
const url = "https://raw.githubusercontent.com/KevinChen222/WeiloX-Plugin-SDK/main/examples/recipes/tone.wav";

module.exports = {
  getHomeSections() {
    return { replaceDefault: true, heroItems: [{ ...album, itemType: "album" }], sections: [] };
  },
  search(query, page = 1, type = "music") {
    return pageOf({ music, album, artist }[type], page, query);
  },
  getAlbumInfo(item, page = 1) {
    if (item.id !== album.id) return { isEnd: true, musicList: [] };
    return { isEnd: true, albumItem: album, musicList: pageOf(music, page).data };
  },
  getArtistWorks(item, page = 1, type = "music") {
    if (item.id !== artist.id) return { isEnd: true, data: [] };
    return { artistItem: artist, ...pageOf(type === "album" ? album : music, page) };
  },
  getArtistInfo(item) {
    return item.id === artist.id ? { artistItem: artist, biography: "Three synthetic notes" } : null;
  },
  getAvailableQualities(item) {
    return item.id === music.id ? ["standard"] : [];
  },
  getMediaSource(item) {
    if (item.id !== music.id) return null;
    return { url, mimeType: "audio/wav", sampleRateHz: 8000, bitDepth: 16, preferChunkedRange: false };
  },
  getLyric(item) {
    if (item.id !== music.id) return null;
    return {
      lines: [
        { startMs: 0, endMs: 4000, text: "First note" },
        { startMs: 4000, endMs: 8000, text: "Higher" },
        { startMs: 8000, endMs: 12000, text: "Highest" }
      ]
    };
  }
};
