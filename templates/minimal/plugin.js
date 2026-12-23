"use strict";

module.exports = {
  platform: "wx_sdk_minimal",
  version: "1.0.0",
  minHostVersion: "2.0.69",
  networkPolicy: { allowedHosts: ["example.invalid"], allowPrivateNetwork: false },
  supportedSearchType: ["music"],
  search(query, page = 1, type = "music") {
    if (typeof query !== "string" || !Number.isInteger(page) || page < 1) {
      throw Object.assign(new Error("Expected text and page >= 1"), { code: "INVALID_RESPONSE" });
    }
    const song = { id: "signal", title: "Pulse Signal", artist: "Pulse Studio" };
    const match = type === "music" && song.title.toLowerCase().includes(query.trim().toLowerCase());
    return { isEnd: true, data: page === 1 && match ? [song] : [] };
  }
};
