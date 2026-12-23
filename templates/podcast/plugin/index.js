"use strict";

const show = { id: "pod_pulse", title: "Pulse Radio", host: "Pulse Studio", episodeCount: 3 };
const episodes = [1, 2, 3].map(i => ({
  id: "ep_signal_" + i, episodeId: "signal_" + i,
  title: "Pulse " + i, host: show.host, duration: 12,
  mediaType: "podcast_episode", podcastId: show.id, podcastTitle: show.title,
  publishedAtEpochMs: Date.UTC(2025, 0, i),
  episodeDescription: i === 1 ? "" : "Listen for three rising notes."
}));

function paginate(rows, page) {
  const start = (page - 1) * 2;
  return { data: rows.slice(start, start + 2), isEnd: start + 2 >= rows.length };
}

function getPodcastEpisodes(item, page = 1, options = {}) {
  if (item.id !== show.id) return { data: [], isEnd: true };
  const oldest = options && options.sortOrder === "oldest";
  return paginate(oldest ? episodes : episodes.slice().reverse(), page);
}

module.exports = {
  search(query, page = 1, type = "podcast") {
    const rows = type === "podcast" ? [show] : type === "podcast_episode" ? episodes.slice().reverse() : [];
    return paginate(rows.filter(row => row.title.toLowerCase().includes(query.toLowerCase())), page);
  },
  getPodcastInfo(item, page, options) {
    if (item.id !== show.id) return { data: [], isEnd: true };
    return { podcastItem: show, totalCount: episodes.length, ...getPodcastEpisodes(item, page, options) };
  },
  getPodcastEpisodes,
  getRecommendPodcasts(page = 1) {
    return paginate([show], page);
  },
  getMediaSource(item) {
    if (!episodes.some(ep => ep.id === item.id || ep.episodeId === item.id)) return null;
    return {
      url: "https://raw.githubusercontent.com/KevinChen222/WeiloX-Plugin-SDK/main/examples/recipes/tone.wav",
      mimeType: "audio/wav", preferChunkedRange: false
    };
  }
};
