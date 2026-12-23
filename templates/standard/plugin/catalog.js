"use strict";

const artist = { id: "studio", name: "Pulse Studio" };
const album = {
  id: "lab", title: "Pulse Lab", artist: artist.name, artistId: artist.id, songCount: 1
};
const music = {
  id: "tone", title: "Pulse One", duration: 12,
  artist: artist.name, artistId: artist.id, artists: [artist],
  album: album.title, albumId: album.id, lxSource: "pulse"
};

function pageOf(item, page, query = "") {
  const text = item && (item.title || item.name);
  const match = text && text.toLowerCase().includes(query.trim().toLowerCase());
  return { isEnd: true, data: page === 1 && match ? [item] : [] };
}

module.exports = { artist, album, music, pageOf };
