"use strict";

// Simulate account responses without accepting credentials.
function state() {
  return env.getUserVariables().demoState || "guest";
}

function getAuthStatus() {
  if (state() === "active" || state() === "limited") {
    return { loggedIn: true, account: { id: "fixture", nickname: "Pulse" } };
  }
  return { loggedIn: false, message: "Select active in Fixture session" };
}

function songs() {
  if (!getAuthStatus().loggedIn) {
    const code = state() === "expired" ? "AUTH_EXPIRED" : "AUTH_REQUIRED";
    throw Object.assign(new Error("Select active in Fixture session"), { code });
  }
  if (state() === "limited") {
    throw Object.assign(new Error("Demo cooldown"), {
      code: "RATE_LIMITED", httpStatus: 429, retryAfterMs: 30000
    });
  }
  const key = "fixture.songs.v1";
  const cached = env.storage.get(key);
  if (cached && Date.now() < cached.until) return cached.rows;
  const rows = [1, 2, 3].map(i => ({ id: "p" + i, title: "Pulse " + i, artist: "Pulse Studio" }));
  env.storage.set(key, { until: Date.now() + 60000, rows });
  return rows;
}

function paginate(rows, page) {
  const start = 2 * (page - 1);
  return { data: rows.slice(start, start + 2), isEnd: start + 2 >= rows.length };
}

function sections() {
  const reverse = env.getUserVariables().reverse === "true";
  const shelves = [
    { id: "all_signals", title: reverse ? "Catalogue" : "All signals" },
    { id: "first_signal", title: "First" }
  ];
  return (reverse ? shelves.reverse() : shelves).map(s => ({
    ...s, itemType: "song", requiresAuth: true
  }));
}

function items(id) {
  if (id === "all_signals") return songs();
  if (id === "first_signal") return songs().slice(0, 1);
  return [];
}

module.exports = {
  getAuthStatus,
  search(query, page = 1, type = "music") {
    const matches = songs().filter(s => type === "music" && s.title.toLowerCase().includes(query.toLowerCase()));
    return paginate(matches, page);
  },
  getLibrarySections: sections,
  getLibrarySectionItems(id, page = 1) {
    return paginate(items(id), page);
  },
  getHomeSections() {
    if (!getAuthStatus().loggedIn) return [];
    return sections().map(({ id, title, itemType }) => ({ id, title, itemType, items: items(id) }));
  }
};
