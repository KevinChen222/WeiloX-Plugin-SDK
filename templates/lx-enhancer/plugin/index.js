"use strict";

const { EVENT_NAMES, on, send } = globalThis.lx;
const qualitys = ["128k"];
on(EVENT_NAMES.request, ({ source, action, info }) => {
  if (source !== "pulse" || action !== "musicUrl" || !info || !info.musicInfo) return null;
  if (info.musicInfo.id !== "tone" || !qualitys.includes(info.type)) return null;
  return {
    url: "https://raw.githubusercontent.com/KevinChen222/WeiloX-Plugin-SDK/main/examples/recipes/tone.wav",
    type: "128k", mimeType: "audio/wav", preferChunkedRange: false
  };
});
send(EVENT_NAMES.inited, {
  sources: { pulse: { name: "Pulse Lab", type: "music", actions: ["musicUrl"], qualitys } }
});
