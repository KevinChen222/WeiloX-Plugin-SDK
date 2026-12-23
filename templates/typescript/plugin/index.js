"use strict";
const plugin = {
    supportedSearchType: ["music"],
    search(query, page, type) {
        const qs = require("querystring");
        const song = { id: "ts", title: "Pulse TS", artist: "Pulse Studio" };
        const match = song.title.toLowerCase().includes(query.toLowerCase());
        const data = type === "music" && page === 1 && match
            ? [{ ...song, lookup: qs.stringify({ id: song.id }) }] : [];
        return { data, isEnd: true };
    }
};
module.exports = plugin;
