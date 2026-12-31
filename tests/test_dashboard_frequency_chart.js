const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const test = require("node:test");
const vm = require("node:vm");

class Element {
  constructor(tag = "div") {
    this.tag = tag;
    this.attributes = {};
    this.children = [];
    this.style = {};
    this.classList = {add() {}};
    this.textContent = "";
    this._innerHTML = "";
  }

  setAttribute(name, value) { this.attributes[name] = String(value); }
  appendChild(child) { this.children.push(child); return child; }
  set innerHTML(value) { this._innerHTML = value; this.children = []; }
  get innerHTML() { return this._innerHTML; }
}

function harness() {
  const elements = new Map();
  const document = {
    documentElement: {},
    addEventListener() {},
    createElementNS(_namespace, tag) { return new Element(tag); },
    getElementById(id) {
      if (!elements.has(id)) elements.set(id, new Element());
      return elements.get(id);
    },
  };
  const window = {};
  const sourcePath = path.join(__dirname, "..", "optimizer", "dashboard", "dashboard.js");
  const source = fs.readFileSync(sourcePath, "utf8");
  const marker = "  window.renderOptimizationDashboard = renderDashboard;";
  assert.ok(source.includes(marker));
  const instrumented = source.replace(
    marker,
    "  window.__chartTest = { bandReadings, renderOverviewStrip, renderCurveComparison, normalizeDashboardState, getCurveFrequencyDomain, getBandWorstMetric, getSimulationProgress, renderSimulationProgress, buildBestSoFarSeries, objectiveSummary, trend(state, raw) {showEvaluations = raw; renderChart(state);} };\n" + marker,
  );
  vm.runInNewContext(instrumented, { document, window, console });
  return {
    chart: window.__chartTest,
    element: (id) => document.getElementById(id),
    svg: (id) => document.getElementById(id).children[0],
  };
}

function withRole(svg, role) {
  return svg.children.filter((child) => child.attributes["data-role"] === role);
}

function render(env, input) {
  env.chart.renderCurveComparison(env.chart.normalizeDashboardState(input));
}

test("S11 probe keeps different grids separate and reports the tightest limit, including endpoints", () => {
  const env = harness();
  const state = env.chart.normalizeDashboardState({
    target: {freq_band: [59, 61], s11_threshold: -10, s11_profile: {
      edge_points: [{freq: 59, threshold: -14}, {freq: 59, threshold: -15}],
    }},
    s11Curves: {
      best: [{freq: 61, s11: -10}, {freq: 59, s11: -14}, {freq: 60, s11: -20}, {freq: 58, s11: -2}],
      last: [{freq: 59.5, s11: -18}, {freq: 60, s11: -5}, {freq: 61, s11: "N/A"}],
    },
  });
  const {total, passed, limiting, samples} = env.chart.bandReadings(state);
  assert.equal(total, 3);
  assert.equal(passed, 2);
  assert.equal(limiting.freq, 59);
  assert.equal(limiting.margin, -1);
  assert.equal(samples[0].threshold, null);
  assert.equal(samples[2].best, null);
  assert.equal(samples[3].last, -5);
  assert.equal(samples[4].last, null);
});

test("budget exhaustion, design outcome and S11 are independent and costs include verification", () => {
  const env = harness();
  const state = env.chart.normalizeDashboardState({
    task_type: "opt", status: {label: "Stopped"}, termination_label: "达到搜索求解上限",
    target: {freq_band: [60, 60], s11_threshold: -10},
    runtime: {processed_simulations: 8, total_solve_attempts: 9, export_verification_solve_attempts: 1},
    selection: {params: {x: 1}, target_met: false, export_verified: true},
    s11Curves: {best: [{freq: 60, s11: -14.25}]},
  });
  env.chart.renderOverviewStrip(state, env.chart.bandReadings(state));
  const html = env.element("overview-strip").innerHTML;
  for (const label of ["未达标", "达到搜索求解上限", "已独立复验", "1 / 1", "+4.25 dB", "9 次", "搜索 8 · 导出复验 1"]) {
    assert.ok(html.includes(label), label);
  }
});

test("missing counts, thresholds or band samples never imply a pass or zero solves", () => {
  const env = harness();
  const state = env.chart.normalizeDashboardState({
    status: {label:"Failed", detail:"<invalid>"},
    runtime: {total_solve_attempts: false, cache_reused: -1},
    target: {freq_band: [59, 61], s11_threshold: -10},
    s11Curves: {best: [{freq: 58.99, s11: -22}]},
  });
  const readings = env.chart.bandReadings(state);
  assert.equal(readings.limiting, null);
  assert.equal(state.runtime.cache_reused, null);
  env.chart.renderOverviewStrip(state, readings);
  assert.match(env.element("overview-strip").innerHTML, /暂无判定/);
  assert.doesNotMatch(env.element("overview-strip").innerHTML, /已达标|0 次|余量|<invalid>/);
});

test("paired curves share a vertical scale and use the available viewport width", () => {
  const env = harness();
  for (const id of ["s11-best-chart","s11-last-chart"]) {
    env.element(id).clientWidth = 275;
    env.element(id).clientHeight = 224;
  }
  render(env, {s11Curves:{
    best:[{freq: 59, s11: -10}, {freq: 61, s11:-50}],
    last:[{freq: 59, s11: -10}, {freq: 61, s11:-4}],
  }});
  const charts = ["s11-best-chart", "s11-last-chart"].map((id) => env.svg(id));
  const first = (svg) => svg.children.find((node) => node.tag === "circle");
  assert.equal(first(charts[0]).attributes.cy, first(charts[1]).attributes.cy);
  assert.equal(charts[0].attributes.viewBox, "0 0 275 224");
});

test("even the first compact layout keeps valid SVG geometry", () => {
  const env = harness();
  env.element("s11-best-chart").clientWidth = 62;
  env.element("s11-best-chart").clientHeight = 48;
  render(env, { target:{freq_band:[59,61], s11_threshold:-10},
    s11Curves:{best:[{freq:55,s11:-3},{freq:65,s11:-7}]} });
  const box = withRole(env.svg("s11-best-chart"), "target-band")[0];
  assert.ok(Number(box.attributes.width) > 0 && Number(box.attributes.height) > 0);
});

test("exact edge limits use nominal frequencies while preserving the original grid", () => {
  const {normalizeDashboardState, bandReadings} = harness().chart;
  const freq = 61e9 * 1e-9;
  const state = normalizeDashboardState({
    target:{freq_band:[59,61], s11_threshold:-10,
      s11_profile:{freq_tolerance:0, edge_points:[{freq:61,threshold:-15}]}},
    s11Curves:{best:[{freq,s11:-14}]},
  });
  const result = bandReadings(state);
  assert.equal(result.limiting.margin, -1);
  assert.equal(result.passed, 0);
  assert.equal(result.samples[0].freq, freq);
});

test("NSGA-II keeps representative objectives and violations separate from the latest proposal", () => {
  const {objectiveSummary} = harness().chart;
  const current = {objectives:[-8,-9], constraint_violation:4};
  const selection = {objectives:[-12,-13], constraint_violation:0, export_verified:true};
  const stopped = {status:{label:"Stopped"}, current};
  const final = objectiveSummary({...stopped,selection});
  assert.equal(final.label, "最终复验");
  assert.deepEqual(final.values, [-12,-13]);
  assert.equal(final.violation, 0);
  for (const state of [stopped, {...stopped,selection:{objectives:[-12,-13]}}, {current,selection}]) {
    assert.equal(objectiveSummary(state).label, "最近一次评价");
    assert.equal(objectiveSummary(state).violation, 4);
    assert.deepEqual(objectiveSummary(state).values, [-8,-9]);
  }
});

test("actual scores and the cumulative minimum can be distinguished without changing history", () => {
  const env = harness();
  const history = [{sim_id:3,fitness:525.97}, {sim_id:1,fitness:2}, {sim_id:2,fitness:-3},
    {sim_id:4,fitness:null}];
  const before = JSON.stringify(history);
  const state = env.chart.normalizeDashboardState({task_type:"opt",fitnessHistory:history});
  const series = env.chart.buildBestSoFarSeries(history);
  assert.deepEqual(Array.from(series, x => x.bestFitness), [2,-3,-3]);
  env.chart.trend(state, true);
  const scores = withRole(env.svg("fitness-chart"), "evaluation");
  assert.equal(scores.length, 3);
  assert.match(scores[2].children[0].textContent, /525\.97.*-3/);
  assert.equal(env.element("trend-actual").attributes["aria-pressed"], "true");
  env.chart.trend(state, false);
  assert.equal(withRole(env.svg("fitness-chart"), "evaluation").length, 0);
  assert.equal(JSON.stringify(history), before);
  env.chart.trend({...state, task_type:"val"}, true);
  assert.ok(env.element("trend-actual").hidden);
});

test("wide S-parameter curves use all data and highlight only the target band", () => {
  const env = harness();
  render(env, {
    target: { freq_band: [27.5, 28.35], s11_threshold: -10, s12_threshold: -20 },
    s11Curves: {
      best: [{ freq: 26, s11: -4 }, { freq: 29, s11: -14 }, { freq: 32, s11: -5 }],
      last: [{ freq: 26, s11: -5 }, { freq: 32, s11: -6 }],
    },
    s12Curves: {
      best: [{ freq: 26, s12: -35 }, { freq: 29, s12: -15 }, { freq: 32, s12: -10 }],
    },
  });

  for (const id of ["s11-best-chart", "s11-last-chart", "s12-best-chart"]) {
    const svg = env.svg(id);
    assert.deepEqual(withRole(svg, "frequency-tick").map((el) => el.textContent), ["26", "29", "32"]);
    const shade = withRole(svg, "target-band");
    assert.equal(shade.length, 1);
    assert.ok(Math.abs(Number(shade[0].attributes.x) - 176.5) < 1e-9);
    assert.ok(Math.abs(Number(shade[0].attributes.width) - (0.85 / 6 * 482)) < 1e-9);
    assert.equal(withRole(svg, "threshold").length, 1);
  }
  assert.equal(env.element("s12-best-summary").textContent, "min -35 dB @ 26 GHz");
  const s12Circles = env.svg("s12-best-chart").children.filter((child) => child.tag === "circle");
  assert.equal(Number(s12Circles[0].attributes.cx), 56);
});

test("narrow fractional frequencies retain distinct precise ticks", () => {
  const env = harness();
  render(env, {
    target: { freq_band: [27.5, 28.35], s11_threshold: -10 },
    s11Curves: { last: [{ freq: 27.5, s11: -8 }, { freq: 28.35, s11: -12 }] },
  });
  const svg = env.svg("s11-last-chart");
  assert.deepEqual(withRole(svg, "frequency-tick").map((el) => el.textContent), ["27.5", "27.925", "28.35"]);
});

test("all available curves share their combined frequency range", () => {
  const env = harness();
  render(env, {
    target: { freq_band: [27, 28] },
    s11Curves: { best: [{ freq: 26, s11: -9 }, { freq: 29, s11: -12 }] },
    s21Curves: { last: [{ freq: 25, s21: -31 }, { freq: 32, s21: -12 }] },
  });
  for (const id of ["s11-best-chart", "s12-last-chart"]) {
    assert.deepEqual(withRole(env.svg(id), "frequency-tick").map((el) => el.textContent), ["25", "28.5", "32"]);
  }
  assert.equal(env.element("s12-last-summary").textContent, "min -31 dB @ 25 GHz");
});

test("one frequency is centered on a nonzero range and no target adds no shade", () => {
  const env = harness();
  const domain = env.chart.getCurveFrequencyDomain([{ best: [{ freq: 28 }], last: [] }]);
  assert.ok(domain.xMin < 28 && domain.xMax > 28);
  render(env, {
    target: { s11_threshold: -10 },
    s11Curves: { best: [{ freq: 28, s11: -12 }] },
  });
  const svg = env.svg("s11-best-chart");
  assert.equal(withRole(svg, "target-band").length, 0);
  assert.equal(withRole(svg, "threshold").length, 1);
  const circle = svg.children.find((child) => child.tag === "circle");
  assert.ok(Math.abs(Number(circle.attributes.cx) - 297) < 1e-6);
});

test("an out-of-range target does not draw or scale by its threshold", () => {
  const env = harness();
  render(env, {
    target: { freq_band: [35, 36], s11_threshold: -30 },
    s11Curves: { best: [{ freq: 26, s11: -4 }, { freq: 32, s11: -5 }] },
  });
  const svg = env.svg("s11-best-chart");
  assert.equal(withRole(svg, "target-band").length, 0);
  assert.equal(withRole(svg, "threshold").length, 0);
  assert.ok(svg.children.filter((el) => el.tag === "text").every((el) => el.textContent !== "-30"));
});

test("band limits allow numeric roundoff but exclude actual out-of-band samples", () => {
  const { getBandWorstMetric } = harness().chart;
  const points = [
    { freq: 59 - 1e-8, s11: 0 }, { freq: 59 - 1e-14, s11: -5 },
    { freq: 60, s11: -14 }, { freq: 61e9 * 1e-9, s11: -3 }, { freq: 61 + 1e-8, s11: -1 },
  ];
  assert.equal(getBandWorstMetric(points, [59, 61]).value, "-3 dB");
  assert.equal(getBandWorstMetric(points, [59, 60]).value, "-5 dB");
  assert.equal(getBandWorstMetric(points, [62, 63]).value, "N/A");
});

test("processed, successful and failed cases have different meanings", () => {
  const { getSimulationProgress, renderSimulationProgress } = harness().chart;
  const view = (runtime) => renderSimulationProgress(getSimulationProgress({ runtime }));
  const mixed = view({ processed_simulations: 3, completed_simulations: 2, failed_simulations: 1, max_simulations: 3 });
  assert.match(mixed.meta, /已处理 3 · 有效 2 · 失败 1/);
  assert.match(mixed.valueHtml, /100%/);
  assert.doesNotMatch(view({ completed_simulations: 3 }).meta, /已完成|有效/);
});

test("legacy optimization summaries distinguish minimum and most recent fitness", () => {
  const { normalizeDashboardState } = harness().chart;
  const source = { metrics: { fitness: { value: 525.97, unit: "cost" } },
    fitnessHistory: [{ sim_id: 1, fitness: 47 }, { sim_id: 2, fitness: -3 }, { sim_id: 3, fitness: 525.97 }] };
  const state = normalizeDashboardState(source);
  assert.equal(state.metrics.best_fitness.value, -3);
  assert.equal(state.metrics.current_fitness.value, 525.97);
  assert.equal(source.metrics.best_fitness, undefined);
  assert.equal(normalizeDashboardState({ metrics: source.metrics }).metrics.best_fitness.value, null);
  const explicit = normalizeDashboardState({
    metrics: { best_fitness: { value: 0 }, current_fitness: { value: 1 } },
  });
  assert.equal(explicit.metrics.best_fitness.value, 0);
  assert.equal(explicit.metrics.current_fitness.value, 1);
});
