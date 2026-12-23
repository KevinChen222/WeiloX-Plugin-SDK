import type { WeiloXPlugin, MusicItem } from "weilox-plugin";

const plugin: WeiloXPlugin = {
  supportedSearchType: ["music"],
  search(query, page, type) {
    const qs = require("querystring");
    const song: MusicItem = { id: "ts", title: "Pulse TS", artist: "Pulse Studio" };
    const match = song.title.toLowerCase().includes(query.toLowerCase());
    const data = type === "music" && page === 1 && match
      ? [{ ...song, lookup: qs.stringify({ id: song.id }) }] : [];
    return { data, isEnd: true };
  }
};
export = plugin;
