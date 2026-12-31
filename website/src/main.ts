import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

interface Run {
  team: string;
  name: string;
  file: string;
  role: "primary" | "alternate";
  share: number;
  judged_16_25: number;
  judged_26_50: number;
}

interface PoolData extends StudyData {
  n_cohort: number;
  teams: string[];
  runs: Run[];
  primary: { D: number; ci95: [number, number]; per_team: Record<string, number>; call: string };
  with_xyphoc: { D: number; ci95: [number, number] };
}

interface Prefs {
  team: string;
  compare: Record<string, string>;
}

const PREFS_KEY = "arqmath3-pool-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const fmt = (x: number): string => x.toFixed(4);

function el<K extends keyof HTMLElementTagNameMap>(tag: K, attrs: Record<string, string> = {}, text?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  return node;
}

function shownValue(data: PoolData, claimId: string, value: string): string {
  const claim = data.claims.find((c) => c.id === claimId);
  if (!claim || !claim.display_values.includes(value)) throw new Error(`${value} is not a display value of ${claimId}`);
  return value;
}

function isPoolData(data: StudyData): data is PoolData {
  const d = data as Partial<PoolData>;
  return Array.isArray(d.runs) && Array.isArray(d.teams) && typeof d.primary === "object" && typeof d.with_xyphoc === "object";
}

// One run's judged fractions: ranks 16 to 25 as 10 cells, the pool line, ranks 26 to 50 as 25 cells.
function strip(run: Run): HTMLElement {
  const wrap = el("div", { class: "strip-block" });
  const head = el("p", { class: "strip-head" });
  head.append(el("span", { class: "run-name" }, run.name), el("span", { class: "role" }, run.role === "primary" ? "primary" : "alternate"));
  const fig = el("div", {
    class: "strip",
    role: "img",
    "aria-label": `${run.name}, ${run.role} run: judged fraction ${fmt(run.judged_16_25)} at ranks 16 to 25 and ${fmt(run.judged_26_50)} at ranks 26 to 50`,
  });
  const group = (cls: string, fraction: number, from: string, to: string): HTMLElement => {
    const g = el("div", { class: `win-group ${cls}` });
    const win = el("div", { class: "win" });
    const fill = el("div", { class: "fill" });
    fill.style.width = `${fraction * 100}%`;
    win.append(fill);
    const ranks = el("div", { class: "ranks", "aria-hidden": "true" });
    ranks.append(el("span", {}, from), el("span", {}, to));
    g.append(win, ranks);
    return g;
  };
  fig.append(group("a", run.judged_16_25, "16", "25"), el("div", { class: "pool-line" }), group("b", run.judged_26_50, "26", "50"));
  const facts = el("dl", { class: "pair-list facts" });
  for (const [label, value] of [["Share", run.share], ["Judged, ranks 16 to 25", run.judged_16_25], ["Judged, ranks 26 to 50", run.judged_26_50]] as const) {
    facts.append(el("dt", {}, label), el("dd", { class: "num" }, fmt(value)));
  }
  wrap.append(head, fig, facts);
  return wrap;
}

function chartRow(label: string, lo: number | null, hi: number | null, ticks: { at: number; text: string; lead?: boolean }[], scale: (x: number) => number): HTMLElement {
  const row = el("div", { class: "chart-row" });
  row.append(el("p", { class: "chart-label" }, label));
  const track = el("div", { class: "track", "aria-hidden": "true" });
  const zero = el("div", { class: "rule zero" });
  zero.style.left = `${scale(0)}%`;
  const limit = el("div", { class: "rule limit" });
  limit.style.left = `${scale(0.05)}%`;
  track.append(zero, limit);
  if (lo !== null && hi !== null) {
    const bar = el("div", { class: ticks.some((t) => t.lead) ? "interval lead" : "interval" });
    bar.style.left = `${scale(lo)}%`;
    bar.style.width = `${scale(hi) - scale(lo)}%`;
    track.append(bar);
  }
  for (const t of ticks) {
    const tick = el("div", { class: t.lead ? "tick lead" : "tick" });
    tick.style.left = `${scale(t.at)}%`;
    track.append(tick);
  }
  row.append(track);
  return row;
}

function renderChart(data: PoolData): void {
  const rows = document.querySelector<HTMLElement>("#chart-rows")!;
  rows.replaceChildren();
  const min = -0.02;
  const max = 0.06;
  const scale = (x: number): number => ((x - min) / (max - min)) * 100;
  const v = (id: string, s: string): string => shownValue(data, id, s);
  const [lo, hi] = data.primary.ci95;
  const [xlo, xhi] = data.with_xyphoc.ci95;
  rows.append(
    chartRow(`D, 3 teams: ${v("C1", fmt(data.primary.D))}, interval ${v("C1", fmt(lo))} to ${v("C1", fmt(hi))}`, lo, hi, [{ at: data.primary.D, text: "D", lead: true }], scale),
    chartRow(`D with XYPhoc as a fourth team: about ${v("C3", "0")}, interval ${v("C3", fmt(xlo))} to ${v("C3", fmt(xhi))}`, xlo, xhi, [{ at: data.with_xyphoc.D, text: "D" }], scale),
    chartRow(
      `Team contrasts: ${data.teams.map((t) => `${t} ${v("C4", fmt(data.primary.per_team[t]))}`).join(", ")}`,
      null,
      null,
      data.teams.map((t) => ({ at: data.primary.per_team[t], text: t })),
      scale,
    ),
  );
  const axis = el("div", { class: "axis" });
  const a0 = el("span", { class: "axis-zero" }, v("C3", "0"));
  a0.style.left = `${scale(0)}%`;
  const a5 = el("span", { class: "axis-limit" }, v("C2", "0.05"));
  a5.style.left = `${scale(0.05)}%`;
  axis.append(a0, a5);
  rows.append(axis);
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  if (!retrying) errorBox.hidden = true;
  app.hidden = true;
  try {
    const data = await loadData();
    if (!isPoolData(data)) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = document.querySelector<HTMLElement>("#title")!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

let playback: Playback | undefined;

function render(data: PoolData): void {
  for (const slot of document.querySelectorAll<HTMLElement>("[data-claim]")) {
    const claim = data.claims.find((c) => c.id === slot.dataset.claim);
    if (!claim) throw new Error(`missing claim ${slot.dataset.claim}`);
    slot.textContent = claim.text;
  }
  for (const r of data.runs) for (const value of [r.share, r.judged_16_25, r.judged_26_50]) shownValue(data, "C18", fmt(value));

  const byName = (name: string): Run => data.runs.find((r) => r.name === name)!;
  document.querySelector("#lead-strips")!.replaceChildren(strip(byName("TangentCFT2ED")), strip(byName("MathAMR")));

  const saved = readPrefs<Prefs>(PREFS_KEY, { team: "DPRL", compare: {} });
  const state: Prefs = {
    team: typeof saved.team === "string" && data.teams.includes(saved.team) ? saved.team : "DPRL",
    compare: typeof saved.compare === "object" && saved.compare !== null ? { ...saved.compare } : {},
  };

  const teamsBox = document.querySelector<HTMLFieldSetElement>("#teams")!;
  teamsBox.querySelectorAll("label").forEach((n) => n.remove());
  for (const team of data.teams) {
    const label = el("label", { class: "team" });
    const input = el("input", { type: "radio", name: "team", value: team, "data-team": team });
    input.checked = team === state.team;
    input.addEventListener("change", () => { if (input.checked) selectTeam(team); });
    label.append(input, el("span", {}, team));
    teamsBox.append(label);
  }

  const ledger = document.querySelector<HTMLElement>("#ledger")!;
  const ledgerTitle = document.querySelector<HTMLElement>("#ledger-title")!;
  const select = document.querySelector<HTMLSelectElement>("#compare")!;
  const result = document.querySelector<HTMLElement>("#compare-result")!;
  const exportStatus = document.querySelector<HTMLElement>("#export-status")!;

  function alternatesOf(team: string): Run[] {
    return data.runs.filter((r) => r.team === team && r.role === "alternate");
  }
  function primaryOf(team: string): Run {
    return data.runs.find((r) => r.team === team && r.role === "primary")!;
  }
  function compared(): Run {
    const alts = alternatesOf(state.team);
    return alts.find((r) => r.name === state.compare[state.team]) ?? alts[0];
  }
  function save(): void {
    writePrefs(PREFS_KEY, state);
  }

  function showCompare(): void {
    const prim = primaryOf(state.team);
    const alt = compared();
    const title = el("p", { class: "cmp-caption" }, `${state.team} on the 25 topics: ${prim.name} against ${alt.name}`);
    const grid = el("div", { class: "stack-grid cmp-grid" });
    for (const r of [prim, alt]) {
      const card = el("div", { class: r.role === "primary" ? "cmp-card primary" : "cmp-card" });
      const head = el("p", { class: "strip-head" });
      head.append(el("span", { class: "run-name" }, r.name), el("span", { class: "role" }, r.role));
      const list = el("dl", { class: "pair-list facts" });
      for (const [label, key] of [["Share", "share"], ["Judged, ranks 16 to 25", "judged_16_25"], ["Judged, ranks 26 to 50", "judged_26_50"]] as const) {
        list.append(el("dt", {}, label), el("dd", { class: "num" }, fmt(r[key])));
      }
      card.append(head, list);
      grid.append(card);
    }
    const note = el("p", { class: "muted" }, `Team contrast for ${state.team}, over all its alternates: ${shownValue(data, "C4", fmt(data.primary.per_team[state.team]))}`);
    result.replaceChildren(title, grid, note);
  }

  function selectTeam(team: string): void {
    state.team = team;
    teamsBox.querySelectorAll<HTMLInputElement>("input[name=team]").forEach((i) => { i.checked = i.value === team; });
    const runs = data.runs.filter((r) => r.team === team);
    ledgerTitle.textContent = `${team}: the primary run, then its alternates`;
    ledger.replaceChildren(...runs.map((r) => {
      const li = el("li", { class: r.role === "primary" ? "primary" : "" });
      li.append(strip(r));
      return li;
    }));
    select.replaceChildren(...alternatesOf(team).map((r) => el("option", { value: r.name }, r.name)));
    select.value = compared().name;
    showCompare();
    exportStatus.textContent = "";
    save();
  }

  select.onchange = () => {
    state.compare[state.team] = select.value;
    showCompare();
    exportStatus.textContent = "";
    save();
  };

  document.querySelector<HTMLButtonElement>("#export")!.onclick = () => {
    const prim = primaryOf(state.team);
    const alt = compared();
    const card = (r: Run) => ({ name: r.name, file: r.file, role: r.role, share: r.share, judged_16_25: r.judged_16_25, judged_26_50: r.judged_26_50 });
    const filename = `arqmath3-run-card-${state.team}-${alt.name}`.replace(/[^A-Za-z0-9_-]+/g, "-") + ".json";
    downloadJson(filename, {
      kind: "arqmath3 run comparison card",
      team: state.team,
      cohort_topics: data.n_cohort,
      team_contrast: data.primary.per_team[state.team],
      primary: card(prim),
      compared: card(alt),
    }, data, ["C4", "C18"]);
    exportStatus.textContent = `Saved ${filename}`;
  };

  renderChart(data);

  const playButton = document.querySelector<HTMLButtonElement>("#play")!;
  const pauseButton = document.querySelector<HTMLButtonElement>("#pause")!;
  const resetButton = document.querySelector<HTMLButtonElement>("#reset")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const controls = document.querySelector<HTMLElement>("#play-controls")!;
  const syncMotion = (): void => {
    controls.hidden = reducedMotion.matches;
    if (reducedMotion.matches) playback?.pause();
  };
  if (!playback) {
    playback = new Playback(data.teams.length, 2400, (i) => selectTeam(data.teams[i]), (s) => { playState.textContent = s; });
    reducedMotion.addEventListener("change", syncMotion);
  }
  playButton.onclick = () => playback!.play();
  pauseButton.onclick = () => playback!.pause();
  resetButton.onclick = () => playback!.reset();
  syncMotion();

  selectTeam(state.team);
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
