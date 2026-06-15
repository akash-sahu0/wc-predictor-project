const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function apiFetch(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, options);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Unknown error" }));
    throw new Error(err.detail || `HTTP ${res.status}`);
  }
  return res.json();
}

export async function predictMatch(homeTeam, awayTeam, homeRank = 50, awayRank = 50) {
  return apiFetch("/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      home_team: homeTeam,
      away_team: awayTeam,
      home_rank: homeRank,
      away_rank: awayRank,
    }),
  });
}

export async function getFixtures() {
  return apiFetch("/fixtures");
}

export async function getTeams() {
  return apiFetch("/teams");
}

export async function healthCheck() {
  return apiFetch("/health");
}
