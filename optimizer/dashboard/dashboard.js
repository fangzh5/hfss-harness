(function () {
  const sampleState = {
    title: "case3_mvp Optimization Dashboard",
    meta: {
      source_name: "dipole-patch",
      task_name: "case3_mvp",
    },
    subtitle: "仅供预览，无实际求解任务",
    mode: "示例数据",
    task_type: "opt",
    algorithm: { method: "de", strategy: "jade", display_name: "DE · JADE", seed: 2026, max_simulations: 30 },
    runtime: {
      processed_simulations: 18, completed_simulations: 18, failed_simulations: 0, max_simulations: 30,
      export_verification_solve_attempts: 0, total_solve_attempts: 18, progress_percent: 60,
      total_runtime_display: "01:24:16", last_sim_runtime_display: "00:04:08",
    },
    optimization_mode: "single_objective",
    status: {
      label: "Running",
      tone: "running",
      detail: "示例任务，已评价 18 个设计",
    },
    current: {
      sim_id: 18,
      iter_id: 6,
      stage: "stage_1",
      checkpoint: false,
      elapsed: "01:24:16",
    },
    metrics: {
      best_s11: { value: -8.8, unit: "dB", note: "最优设计的带内最差值" },
      last_s11: { value: -7.1, unit: "dB", note: "上一次仿真" },
      best_s12: { value: -11.5, unit: "dB", note: "最优设计的带内最差值" },
      last_s12: { value: -10.8, unit: "dB", note: "上一次仿真" },
      fitness: { value: -15.62, unit: "cost", note: "最近一次有效评价" },
    },
    s11Curves: {
      threshold: -12,
      best: [
        { freq: 50, s11: -8.8 },
        { freq: 52, s11: -11.2 },
        { freq: 54, s11: -14.4 },
        { freq: 56, s11: -16.1 },
        { freq: 58, s11: -18.3 },
        { freq: 60, s11: -20.1 },
        { freq: 62, s11: -18.8 },
        { freq: 64, s11: -16.0 },
        { freq: 67, s11: -13.5 },
      ],
      last: [
        { freq: 50, s11: -7.1 },
        { freq: 52, s11: -9.4 },
        { freq: 54, s11: -11.1 },
        { freq: 56, s11: -12.8 },
        { freq: 58, s11: -14.2 },
        { freq: 60, s11: -15.4 },
        { freq: 62, s11: -14.6 },
        { freq: 64, s11: -13.3 },
        { freq: 67, s11: -11.7 },
      ],
    },
    s12Curves: {
      threshold: -20,
      best: [
        { freq: 50, s12: -11.5 },
        { freq: 52, s12: -13.0 },
        { freq: 54, s12: -14.8 },
        { freq: 56, s12: -16.4 },
        { freq: 58, s12: -17.5 },
        { freq: 60, s12: -18.3 },
        { freq: 62, s12: -19.1 },
        { freq: 64, s12: -20.2 },
        { freq: 67, s12: -21.0 },
      ],
      last: [
        { freq: 50, s12: -10.8 },
        { freq: 52, s12: -12.1 },
        { freq: 54, s12: -13.7 },
        { freq: 56, s12: -15.0 },
        { freq: 58, s12: -16.2 },
        { freq: 60, s12: -17.0 },
        { freq: 62, s12: -17.6 },
        { freq: 64, s12: -18.0 },
        { freq: 67, s12: -18.5 },
      ],
    },
    target: {
      freq_band: [50, 67],
      s11_threshold: -12,
      s12_threshold: -20,
      bandwidth_target: 17.0,
      gain_min: null,
      stages: [
        {
          name: "stage_1",
          freq_band: [50, 67],
          s11_threshold: -12,
          s12_threshold: -20,
          bandwidth_target: 17.0,
          gain_min: null,
        },
      ],
    },
    parameters: [
      {
        name: "dipole_w",
        value: 0.18,
        min: 0.14,
        max: 0.2,
        unit: "mm",
        mode: "count",
        count: 7,
        resolution: 0.01,
        state: "active",
      },
      {
        name: "dipole_g",
        value: 0.41,
        min: 0.3,
        max: 0.55,
        unit: "mm",
        mode: "count",
        count: 7,
        resolution: 0.01,
        state: "active",
      },
      {
        name: "dipole_l",
        value: 1.04,
        min: 0.95,
        max: 1.1,
        unit: "mm",
        mode: "count",
        count: 7,
        resolution: 0.01,
        state: "active",
      },
      {
        name: "dipole_s",
        value: 0.08,
        min: 0.05,
        max: 0.1,
        unit: "mm",
        mode: "count",
        count: 7,
        resolution: 0.01,
        state: "active",
      },
      {
        name: "patch_x",
        value: 0.92,
        min: 0.8,
        max: 0.98,
        unit: "mm",
        mode: "count",
        count: 7,
        resolution: 0.01,
        state: "active",
      },
      {
        name: "patch_y",
        value: 0.95,
        min: 0.88,
        max: 1.02,
        unit: "mm",
        mode: "count",
        count: 7,
        resolution: 0.01,
        state: "active",
      },
      {
        name: "patch_g",
        value: 0.12,
        min: 0.08,
        max: 0.14,
        unit: "mm",
        mode: "count",
        count: 7,
        resolution: 0.01,
        state: "active",
      },
    ],
    fitnessHistory: [
      { sim_id: 1, iter_id: 1, fitness: -10.8 },
      { sim_id: 2, iter_id: 1, fitness: -11.4 },
      { sim_id: 3, iter_id: 2, fitness: -12.2 },
      { sim_id: 4, iter_id: 2, fitness: -13.1 },
      { sim_id: 5, iter_id: 2, fitness: -13.8 },
      { sim_id: 6, iter_id: 3, fitness: -14.7 },
      { sim_id: 7, iter_id: 3, fitness: -15.2 },
      { sim_id: 8, iter_id: 4, fitness: -12.6 },
      { sim_id: 9, iter_id: 4, fitness: -16.1 },
      { sim_id: 10, iter_id: 4, fitness: -16.4 },
      { sim_id: 11, iter_id: 5, fitness: -16.9 },
      { sim_id: 12, iter_id: 5, fitness: -17.2 },
      { sim_id: 13, iter_id: 5, fitness: -14.6 },
      { sim_id: 14, iter_id: 6, fitness: -17.8 },
      { sim_id: 15, iter_id: 6, fitness: -18.0 },
      { sim_id: 16, iter_id: 6, fitness: -18.12 },
      { sim_id: 17, iter_id: 6, fitness: -18.25 },
      { sim_id: 18, iter_id: 6, fitness: -15.62 },
    ],
    events: [
      { time: "12:06:41", message: "第 18 次求解完成，最低评分保持不变", severity: "success" },
      { time: "12:05:18", message: "iter_id 6 进入后半段评估", severity: "info" },
      { time: "12:02:33", message: "参数边界自动适配完成", severity: "info" },
      { time: "12:01:09", message: "checkpoint 写入成功", severity: "success" },
    ],
  };

  function clamp(value, min, max) {
    return Math.min(Math.max(value, min), max);
  }

  function getNiceTickStep(range, desiredTicks = 6) {
    if (!Number.isFinite(range) || range <= 0) {
      return 1;
    }

    const safeDesiredTicks = Math.max(1, desiredTicks);
    const rawStep = range / safeDesiredTicks;
    if (rawStep <= 1) {
      return 1;
    }

    const exponent = Math.floor(Math.log10(rawStep));
    const base = 10 ** exponent;
    const candidates = [1, 2, 5, 10].map((factor) => factor * base);

    return candidates.reduce((best, candidate) => {
      const bestDelta = Math.abs(best - rawStep);
      const candidateDelta = Math.abs(candidate - rawStep);
      if (candidateDelta < bestDelta) {
        return candidate;
      }
      if (candidateDelta === bestDelta && candidate < best) {
        return candidate;
      }
      return best;
    }, candidates[0]);
  }

  function formatAxisTick(value) {
    const rounded = Math.round(value);
    if (Math.abs(value - rounded) < 1e-6) {
      return String(rounded);
    }
    return formatNumber(value, 0);
  }

  function buildAdaptiveXAxisTicks(min, max, plotWidth) {
    if (!Number.isFinite(min) || !Number.isFinite(max)) {
      return [];
    }
    if (max <= min) {
      return [min];
    }

    const desiredTicks = clamp(Math.round(plotWidth / 170), 4, 8);
    const step = getNiceTickStep(max - min, desiredTicks);
    const epsilon = step * 1e-6;
    const ticks = [];
    const pushTick = (value) => {
      const normalized = Number(value.toFixed(10));
      if (!ticks.some((tick) => Math.abs(tick - normalized) < epsilon)) {
        ticks.push(normalized);
      }
    };

    pushTick(min);

    const firstAligned = Math.ceil(min / step) * step;
    for (let value = firstAligned; value <= max + epsilon; value += step) {
      pushTick(value);
    }

    pushTick(max);
    return ticks.sort((a, b) => a - b);
  }

  function formatNumber(value, digits = 2) {
    if (value === null || value === undefined || value === "") {
      return "N/A";
    }
    const numeric = Number(value);
    if (Number.isNaN(numeric)) {
      return String(value);
    }
    return Number.isInteger(numeric) ? String(numeric) : numeric.toFixed(digits);
  }

  function formatBand(value) {
    if (!Array.isArray(value) || value.length < 2) {
      return "N/A";
    }
    return `${formatNumber(value[0])} - ${formatNumber(value[1])} GHz`;
  }

  function formatValue(value, key) {
    if (value === null || value === undefined || value === "") {
      return "N/A";
    }
    if (Array.isArray(value)) {
      return value.join(" - ");
    }
    if (typeof value === "boolean") {
      return value ? "True" : "False";
    }
    if (typeof value === "number") {
      if (key === "freq_band") {
        return formatNumber(value);
      }
      return formatNumber(value, 3);
    }
    return String(value);
  }

  function formatMetric(metric) {
    if (!metric) {
      return { value: "N/A", note: "" };
    }
    const value = metric.unit && metric.unit !== "cost"
      ? `${formatNumber(metric.value, 2)} ${metric.unit}`
      : formatNumber(metric.value, 2);
    return { value, note: metric.note || "" };
  }

  function themeColor(name, fallback) {
    if (typeof window === "undefined" || typeof getComputedStyle !== "function" || !document?.documentElement) {
      return fallback;
    }
    const value = getComputedStyle(document.documentElement).getPropertyValue(name);
    return value ? value.trim() || fallback : fallback;
  }

  const THEME_PREFERENCE_STORAGE_KEY = "optimizer-dashboard-theme-preference";

  function getSystemThemePreference() {
    if (typeof window === "undefined" || typeof window.matchMedia !== "function") {
      return "light";
    }
    return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  }

  function getThemePreferenceFromLocation() {
    try {
      const params = new URLSearchParams(window.location.search);
      const theme = params.get("theme");
      return normalizeThemePreference(theme);
    } catch (error) {
      return "auto";
    }
  }

  function normalizeThemePreference(preference) {
    if (preference === "light" || preference === "dark" || preference === "auto") {
      return preference;
    }
    return "auto";
  }

  function readThemePreference() {
    const locationPreference = getThemePreferenceFromLocation();
    if (locationPreference === "light" || locationPreference === "dark") {
      return locationPreference;
    }

    const datasetPreference = document?.documentElement?.dataset?.themePreference;
    const normalizedDatasetPreference = normalizeThemePreference(datasetPreference);
    if (normalizedDatasetPreference !== "auto" || datasetPreference === "auto") {
      return normalizedDatasetPreference;
    }

    try {
      const storedPreference = window.localStorage.getItem(THEME_PREFERENCE_STORAGE_KEY);
      const normalizedStoredPreference = normalizeThemePreference(storedPreference);
      if (normalizedStoredPreference !== "auto" || storedPreference === "auto") {
        return normalizedStoredPreference;
      }
    } catch (error) {
      return normalizedDatasetPreference;
    }

    return normalizedDatasetPreference;
  }

  function resolveThemePreference(preference) {
    const normalizedPreference = normalizeThemePreference(preference);
    if (normalizedPreference === "light" || normalizedPreference === "dark") {
      return normalizedPreference;
    }
    return getSystemThemePreference();
  }

  function nextThemePreference(preference) {
    const normalizedPreference = normalizeThemePreference(preference);
    const resolvedTheme = resolveThemePreference(normalizedPreference);
    if (normalizedPreference === "auto") {
      return resolvedTheme === "dark" ? "light" : "dark";
    }
    if (normalizedPreference === "dark") {
      return "light";
    }
    return "auto";
  }

  function writeThemePreference(preference) {
    try {
      window.localStorage.setItem(THEME_PREFERENCE_STORAGE_KEY, preference);
    } catch (error) {
      return;
    }
  }

  function applyThemePreference(preference, { persist = false } = {}) {
    const normalizedPreference = normalizeThemePreference(preference);
    const resolvedTheme = resolveThemePreference(normalizedPreference);
    if (persist) {
      writeThemePreference(normalizedPreference);
    }
    if (document?.documentElement) {
      document.documentElement.dataset.themePreference = normalizedPreference;
      document.documentElement.dataset.theme = resolvedTheme;
    }
    const button = document.getElementById("theme-toggle");
    const state = document.getElementById("theme-toggle-state");
    if (button) {
      button.setAttribute("aria-pressed", resolvedTheme === "dark" ? "true" : "false");
      button.setAttribute("aria-label", normalizedPreference === "auto"
        ? `切换主题，当前跟随系统(${resolvedTheme === "dark" ? "夜间" : "日间"})`
        : `切换主题，当前${resolvedTheme === "dark" ? "夜间" : "日间"}`);
    }
    if (state) {
      state.textContent = normalizedPreference === "auto"
        ? "自动"
        : (resolvedTheme === "dark" ? "夜间" : "日间");
    }
    // The SVG fills are resolved when drawn. A static task will not poll again.
    if (trendState) redrawCharts();
    return { preference: normalizedPreference, theme: resolvedTheme };
  }

  function setupThemeToggle() {
    const button = document.getElementById("theme-toggle");
    if (!button) {
      return;
    }

    applyThemePreference(readThemePreference(), { persist: false });

    button.addEventListener("click", () => {
      const currentPreference = readThemePreference();
      const nextPreference = nextThemePreference(currentPreference);
      applyThemePreference(nextPreference, { persist: true });
    });

    const mediaQuery = window.matchMedia("(prefers-color-scheme: dark)");
    const handleSystemThemeChange = () => {
      if (readThemePreference() === "auto") {
        applyThemePreference("auto", { persist: false });
      }
    };

    if (typeof mediaQuery.addEventListener === "function") {
      mediaQuery.addEventListener("change", handleSystemThemeChange);
    } else if (typeof mediaQuery.addListener === "function") {
      mediaQuery.addListener(handleSystemThemeChange);
    }
  }

  function isPlainObject(value) {
    return value !== null && typeof value === "object" && !Array.isArray(value);
  }

  function toFiniteNumber(value) {
    if (value === null || value === undefined || value === "") {
      return null;
    }
    const numeric = Number(value);
    return Number.isFinite(numeric) ? numeric : null;
  }

  function toTimestamp(value) {
    if (value === null || value === undefined || value === "") {
      return null;
    }
    if (typeof value === "number") {
      return Number.isFinite(value) ? value : null;
    }
    const parsed = Date.parse(value);
    return Number.isFinite(parsed) ? parsed : null;
  }

  function toBoolean(value) {
    if (typeof value === "boolean") {
      return value;
    }
    if (typeof value === "string") {
      const normalized = value.trim().toLowerCase();
      if (normalized === "true") {
        return true;
      }
      if (normalized === "false") {
        return false;
      }
    }
    return Boolean(value);
  }

  function normalizeObjectiveList(items) {
    if (!Array.isArray(items)) {
      return [];
    }
    return items
      .map((item) => toFiniteNumber(item))
      .filter((item) => item !== null);
  }

  function normalizeControl(control) {
    if (!isPlainObject(control)) {
      return {
        stop_requested: false,
        reason: "",
        requested_at: null,
        requested_at_iso: null,
      };
    }
    return {
      stop_requested: toBoolean(control.stop_requested),
      reason: control.reason || "",
      requested_at: control.requested_at ?? null,
      requested_at_iso: control.requested_at_iso ?? null,
    };
  }

  function normalizeCurvePoints(points, fallbackKey) {
    if (!Array.isArray(points)) {
      return [];
    }

    return points
      .map((point) => {
        if (!isPlainObject(point)) {
          return null;
        }
        const freq = toFiniteNumber(point.freq);
        if (freq === null) {
          return null;
        }

        const normalized = { ...point, freq };
        ["s11", "s12", "s21", "value"].forEach((key) => {
          if (point[key] === undefined) {
            return;
          }
          const numeric = toFiniteNumber(point[key]);
          normalized[key] = numeric;
        });

        const candidateKeys = [fallbackKey, "s11", "s12", "s21", "value"];
        const hasValue = candidateKeys.some((key) => normalized[key] !== undefined && normalized[key] !== null);
        if (!hasValue) {
          return null;
        }
        if (normalized[fallbackKey] === undefined && normalized.value !== undefined) {
          normalized[fallbackKey] = normalized.value;
        }
        return normalized;
      })
      .filter(Boolean);
  }

  function normalizeCurveCollection(curves, fallbackKey) {
    if (!isPlainObject(curves)) {
      return { threshold: null, best: [], last: [] };
    }
    return {
      threshold: curves.threshold ?? null,
      best: normalizeCurvePoints(curves.best, fallbackKey),
      last: normalizeCurvePoints(curves.last, fallbackKey),
    };
  }

  function normalizeStage(stage) {
    if (!isPlainObject(stage)) {
      return {};
    }
    return {
      ...stage,
      s12_threshold: stage.s12_threshold ?? stage.s21_threshold ?? null,
      s21_threshold: stage.s21_threshold ?? stage.s12_threshold ?? null,
    };
  }

  function normalizeS11Profile(profile) {
    if (!isPlainObject(profile)) {
      return null;
    }

    const edgePoints = Array.isArray(profile.edge_points)
      ? profile.edge_points
        .map((item) => {
          if (!isPlainObject(item)) {
            return null;
          }
          const freq = toFiniteNumber(item.freq);
          const threshold = toFiniteNumber(item.threshold);
          if (freq === null || threshold === null) {
            return null;
          }
          return { freq, threshold };
        })
        .filter(Boolean)
      : [];

    return {
      interior_threshold: toFiniteNumber(profile.interior_threshold ?? profile.default_threshold),
      freq_tolerance: toFiniteNumber(profile.freq_tolerance) ?? 1e-6,
      edge_points: edgePoints,
    };
  }

  function getS11ThresholdAtFreq(freq, profile, fallbackThreshold) {
    const normalized = normalizeS11Profile(profile);
    const fallback = toFiniteNumber(fallbackThreshold);
    if (!normalized) {
      return fallback;
    }

    const numericFreq = toFiniteNumber(freq);
    if (numericFreq === null) {
      return fallback;
    }

    for (const item of [...normalized.edge_points].reverse()) {
      if (Math.abs(numericFreq - item.freq) <= normalized.freq_tolerance) {
        return item.threshold;
      }
    }

    return normalized.interior_threshold ?? fallback;
  }

  // Use the same edge tolerance as optimizer.results, without changing the trace.
  function thresholdFrequency(freq, low, high) {
    for (const edge of [low, high]) {
      if (Number.isFinite(edge) && Math.abs(freq - edge) <= 8 * Number.EPSILON * Math.abs(edge)) return edge;
    }
    return freq;
  }

  function inFrequencyBand(freq, low, high) {
    return Number.isFinite(freq) && freq >= low - 8 * Number.EPSILON * Math.abs(low)
      && freq <= high + 8 * Number.EPSILON * Math.abs(high);
  }

  function buildS11ThresholdSeries(points, profile, fallbackThreshold, band = null) {
    const source = Array.isArray(points) ? points : [];
    if (!source.length) {
      return [];
    }

    const bandMin = Array.isArray(band) && band.length >= 1 ? toFiniteNumber(band[0]) : null;
    const bandMax = Array.isArray(band) && band.length >= 2 ? toFiniteNumber(band[1]) : null;

    return source
      .map((point) => ({
        freq: point.freq,
        threshold: getS11ThresholdAtFreq(thresholdFrequency(point.freq, bandMin, bandMax), profile, fallbackThreshold),
      }))
      .filter((item) => Number.isFinite(item.threshold))
      .filter((item) => {
        if (bandMin === null || bandMax === null) {
          return true;
        }
        return inFrequencyBand(item.freq, bandMin, bandMax);
      });
  }

  function describeS11ThresholdProfile(profile, fallbackThreshold, band) {
    const normalized = normalizeS11Profile(profile);
    const fallback = toFiniteNumber(fallbackThreshold);
    if (!normalized) {
      return fallback !== null ? `${formatNumber(fallback)} dB` : "N/A";
    }

    if (!normalized.edge_points.length) {
      if (normalized.interior_threshold !== null && normalized.interior_threshold !== undefined) {
        return `${formatNumber(normalized.interior_threshold)} dB`;
      }
      return fallback !== null ? `${formatNumber(fallback)} dB` : "N/A";
    }

    const edgeFreqs = normalized.edge_points.map((item) => item.freq);
    const edgeThreshold = normalized.edge_points[0].threshold;
    const interiorThreshold = normalized.interior_threshold ?? fallback;

    if (edgeFreqs.length >= 2 && interiorThreshold !== null && interiorThreshold !== undefined) {
      const edgeMin = Math.min(...edgeFreqs);
      const edgeMax = Math.max(...edgeFreqs);
      const bandStart = Array.isArray(band) && band.length >= 1 ? Number(band[0]) : edgeMin;
      const bandEnd = Array.isArray(band) && band.length >= 2 ? Number(band[1]) : edgeMax;
      const innerStart = Math.min(Math.max(edgeMin + 1, bandStart), bandEnd);
      const innerEnd = Math.max(Math.min(edgeMax - 1, bandEnd), bandStart);
      return `${formatNumber(edgeMin, 0)}/${formatNumber(edgeMax, 0)} GHz ${formatNumber(edgeThreshold)} dB, ${formatNumber(innerStart, 0)}-${formatNumber(innerEnd, 0)} GHz ${formatNumber(interiorThreshold)} dB`;
    }

    if (interiorThreshold !== null && interiorThreshold !== undefined) {
      return `${normalized.edge_points.length} edge points @ ${formatNumber(edgeThreshold)} dB, interior ${formatNumber(interiorThreshold)} dB`;
    }

    return `${normalized.edge_points.length} edge points @ ${formatNumber(edgeThreshold)} dB`;
  }

  function normalizeHistory(history, optimizationMode) {
    if (!Array.isArray(history)) {
      return [];
    }

    return history
      .map((item, index) => {
        if (!isPlainObject(item)) {
          return null;
        }
        const simId = toFiniteNumber(item.sim_id ?? index + 1);
        const iterId = toFiniteNumber(item.iter_id ?? item.iter);
        const fitness = toFiniteNumber(item.fitness);
        if (simId === null || fitness === null) {
          return null;
        }

        return {
          ...item,
          sim_id: simId,
          iter_id: iterId,
          fitness,
          objectives: optimizationMode === "multi_objective" ? normalizeObjectiveList(item.objectives) : [],
          constraint_violation: optimizationMode === "multi_objective" ? toFiniteNumber(item.constraint_violation) : null,
        };
      })
      .filter(Boolean);
  }

  function normalizeParetoFront(points) {
    if (!Array.isArray(points)) {
      return [];
    }

    return points
      .map((point) => {
        if (!isPlainObject(point)) {
          return null;
        }
        const objectives = normalizeObjectiveList(point.objectives);
        if (objectives.length < 1) {
          return null;
        }
        return {
          ...point,
          objectives,
          constraint_violation: toFiniteNumber(point.constraint_violation),
        };
      })
      .filter(Boolean);
  }

  function inferOptimizationMode(explicitMode, target, paretoFront, objectives) {
    if (explicitMode === "multi_objective" || explicitMode === "single_objective") {
      return explicitMode;
    }
    if (target?.multi_objective?.enabled === true) {
      return "multi_objective";
    }
    if (Array.isArray(paretoFront) && paretoFront.length > 0) {
      return "multi_objective";
    }
    if (Array.isArray(objectives) && objectives.length >= 2) {
      return "multi_objective";
    }
    return "single_objective";
  }

  function normalizeDashboardState(state) {
    const source = isPlainObject(state) ? state : {};
    const currentRaw = isPlainObject(source.current) ? source.current : {};
    const targetRaw = isPlainObject(source.target) ? source.target : {};
    const statusRaw = isPlainObject(source.status) ? source.status : {};
    const controlRaw = isPlainObject(source.control) ? source.control : {};
    const metricsRaw = isPlainObject(source.metrics) ? source.metrics : {};
    const metaRaw = isPlainObject(source.meta) ? source.meta : {};
    const runtimeRaw = isPlainObject(source.runtime) ? source.runtime : {};
    const algorithmRaw = isPlainObject(source.algorithm) ? source.algorithm : {};
    const s11Curves = normalizeCurveCollection(source.s11Curves, "s11");
    const normalizedS12Curves = normalizeCurveCollection(source.s12Curves, "s12");
    const normalizedS21Curves = normalizeCurveCollection(source.s21Curves, "s21");
    const pointingErrorCurves = normalizeCurveCollection(source.pointingErrorCurves, "value");
    const mergedS12Curves = (normalizedS12Curves.best.length || normalizedS12Curves.last.length)
      ? {
        ...normalizedS12Curves,
        threshold: normalizedS12Curves.threshold ?? targetRaw.s12_threshold ?? targetRaw.s21_threshold ?? null,
      }
      : {
        threshold: normalizedS21Curves.threshold ?? targetRaw.s12_threshold ?? targetRaw.s21_threshold ?? null,
        best: normalizedS21Curves.best,
        last: normalizedS21Curves.last,
      };
    const objectives = normalizeObjectiveList(currentRaw.objectives);
    const paretoFront = normalizeParetoFront(source.paretoFront);
    const target = {
      ...targetRaw,
      multi_objective: isPlainObject(targetRaw.multi_objective) ? targetRaw.multi_objective : {},
      s11_profile: normalizeS11Profile(targetRaw.s11_profile),
      s12_threshold: targetRaw.s12_threshold ?? targetRaw.s21_threshold ?? null,
      s21_threshold: targetRaw.s21_threshold ?? targetRaw.s12_threshold ?? null,
      stages: Array.isArray(targetRaw.stages) ? targetRaw.stages.map(normalizeStage) : [],
    };
    const optimizationMode = inferOptimizationMode(source.optimization_mode, target, paretoFront, objectives);
    const fitnessHistory = normalizeHistory(source.fitnessHistory, optimizationMode);
    const metrics = { ...metricsRaw };
    if ((source.task_type || "opt") === "opt" && optimizationMode === "single_objective") {
      // A legacy snapshot has only 'fitness' (the latest score). Never label it
      // the historical minimum unless there is evidence in the history.
      const minimum = fitnessHistory.reduce((best, item) => Math.min(best, item.fitness), Infinity);
      metrics.best_fitness ??= {
        value: Number.isFinite(minimum) ? minimum : null, unit: "cost", note: "历史最低分",
      };
      metrics.current_fitness ??= {
        value: toFiniteNumber(currentRaw.fitness ?? metricsRaw.fitness?.value),
        unit: "cost", note: "最近一次有效评价",
      };
    }

    return {
      ...source,
      title: source.title || "Optimization Dashboard",
      subtitle: source.subtitle || "",
      mode: source.mode || "Static preview",
      meta: {
        source_name: metaRaw.source_name || source.source_name || "N/A",
        task_name: metaRaw.task_name || source.task_name || "N/A",
      },
      optimization_mode: optimizationMode,
      status: {
        label: statusRaw.label || "N/A",
        tone: statusRaw.tone || "running",
        detail: statusRaw.detail || "",
      },
      control: normalizeControl(controlRaw),
      runtime: {
        run_started_at: runtimeRaw.run_started_at || null,
        finished_at: runtimeRaw.finished_at || null,
        active_sim_started_at: runtimeRaw.active_sim_started_at || null,
        active_sim_id: toFiniteNumber(runtimeRaw.active_sim_id ?? currentRaw.active_sim_id),
        active_iter_id: toFiniteNumber(runtimeRaw.active_iter_id ?? currentRaw.active_iter_id),
        completed_simulations: toFiniteNumber(runtimeRaw.completed_simulations ?? currentRaw.sim_id),
        processed_simulations: toFiniteNumber(runtimeRaw.processed_simulations),
        ...Object.fromEntries(["total_solve_attempts", "export_verification_solve_attempts", "cache_reused", "cache_rejected"]
          .map((key) => [key, Number.isSafeInteger(runtimeRaw[key]) && runtimeRaw[key] >= 0 ? runtimeRaw[key] : null])),
        failed_simulations: toFiniteNumber(runtimeRaw.failed_simulations),
        max_simulations: toFiniteNumber(runtimeRaw.max_simulations ?? algorithmRaw.max_simulations),
        progress_fraction: toFiniteNumber(runtimeRaw.progress_fraction),
        progress_percent: toFiniteNumber(runtimeRaw.progress_percent),
        total_runtime_seconds: toFiniteNumber(runtimeRaw.total_runtime_seconds),
        total_runtime_display: runtimeRaw.total_runtime_display || currentRaw.elapsed || "N/A",
        current_sim_runtime_seconds: toFiniteNumber(runtimeRaw.current_sim_runtime_seconds),
        current_sim_runtime_display: runtimeRaw.current_sim_runtime_display || "N/A",
        last_sim_runtime_seconds: toFiniteNumber(runtimeRaw.last_sim_runtime_seconds),
        last_sim_runtime_display: runtimeRaw.last_sim_runtime_display || "N/A",
      },
      algorithm: {
        method: algorithmRaw.method || source.method || null,
        display_name: typeof algorithmRaw.display_name === "string" ? algorithmRaw.display_name : null,
        seed: Number.isInteger(algorithmRaw.seed) ? algorithmRaw.seed : null,
        population_size: toFiniteNumber(algorithmRaw.population_size),
        max_iterations: toFiniteNumber(algorithmRaw.max_iterations),
        max_simulations: toFiniteNumber(algorithmRaw.max_simulations ?? runtimeRaw.max_simulations),
        history_loaded: toFiniteNumber(algorithmRaw.history_loaded),
      },
      current: {
        ...currentRaw,
        sim_id: toFiniteNumber(currentRaw.sim_id),
        iter_id: toFiniteNumber(currentRaw.iter_id ?? currentRaw.iter),
        checkpoint: toBoolean(currentRaw.checkpoint),
        elapsed: currentRaw.elapsed || "N/A",
        component_costs: isPlainObject(currentRaw.component_costs) ? currentRaw.component_costs : {},
        raw_metrics: isPlainObject(currentRaw.raw_metrics) ? currentRaw.raw_metrics : {},
        adaptive_scales: isPlainObject(currentRaw.adaptive_scales) ? currentRaw.adaptive_scales : {},
        extra_metrics: isPlainObject(currentRaw.extra_metrics) ? currentRaw.extra_metrics : {},
        objectives: optimizationMode === "multi_objective" ? objectives : [],
        constraint_violation: optimizationMode === "multi_objective" ? toFiniteNumber(currentRaw.constraint_violation) : null,
      },
      metrics,
      s11Curves,
      s12Curves: mergedS12Curves,
      s21Curves: normalizedS21Curves,
      pointingErrorCurves,
      target,
      parameters: Array.isArray(source.parameters) ? source.parameters : [],
      fitnessHistory,
      paretoFront: optimizationMode === "multi_objective" ? paretoFront : [],
      events: Array.isArray(source.events) ? source.events : [],
    };
  }

  function hasCurveContent(dataset) {
    return Boolean((dataset?.best || []).length || (dataset?.last || []).length);
  }

  function signalLabel(valueKey) {
    switch (valueKey) {
      case "s21":
        return "S21";
      case "s12":
        return "S12";
      default:
        return "S11";
    }
  }

  function formatDurationClock(totalSeconds) {
    if (totalSeconds === null || totalSeconds === undefined || Number.isNaN(Number(totalSeconds))) {
      return "N/A";
    }
    const whole = Math.max(Math.floor(Number(totalSeconds)), 0);
    const hours = Math.floor(whole / 3600);
    const minutes = Math.floor((whole % 3600) / 60);
    const seconds = whole % 60;
    return `${String(hours).padStart(2, "0")}:${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;
  }

  function statusToneClass(tone) {
    switch (tone) {
      case "success":
        return "pill-success";
      case "paused":
        return "pill-paused";
      case "failed":
        return "pill-failed";
      default:
        return "pill-running";
    }
  }

  function escapeHtml(value) {
    return String(value)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }

  function getCurveDataset(state, candidates, defaultValueKey = "s11") {
    const curveKeys = Array.isArray(candidates) ? candidates : [candidates];
    for (const key of curveKeys) {
      const curves = state?.[key];
      const best = Array.isArray(curves?.best) ? curves.best : [];
      const last = Array.isArray(curves?.last) ? curves.last : [];
      if (!best.length && !last.length) {
        continue;
      }

      const samplePoint = best[0] || last[0] || {};
      const valueKey = [defaultValueKey, "s21", "s12", "s11"].find((candidate) => samplePoint[candidate] !== undefined) || defaultValueKey;
      return {
        threshold: curves?.threshold ?? null,
        best,
        last,
        valueKey,
      };
    }

    return {
      threshold: null,
      best: [],
      last: [],
      valueKey: defaultValueKey,
    };
  }

  function renderSummaryMetric(metric, label, valueClass = "") {
    return `
      <div class="summary-stat">
        <div class="summary-stat-label">${escapeHtml(label)}</div>
        <div class="summary-stat-value ${valueClass}">${escapeHtml(metric?.value ?? "N/A")}</div>
        <div class="summary-stat-meta">${escapeHtml(metric?.note ?? "")}</div>
      </div>
    `;
  }

  function renderSummaryRow({ label, value = "N/A", meta = "", valueClass = "", valueHtml = "" }) {
    const renderedValue = valueHtml || escapeHtml(value ?? "N/A");
    return `
      <div class="summary-row">
        <div class="summary-row-copy">
          <div class="summary-row-label">${escapeHtml(label)}</div>
          <div class="summary-row-meta">${escapeHtml(meta)}</div>
        </div>
        <div class="summary-row-value ${valueClass}">${renderedValue}</div>
      </div>
    `;
  }

  function renderSummaryRuntimeRow({
    label,
    role,
    value = "N/A",
    meta = "",
    valueClass = "",
    startedAt = null,
    finishedAt = null,
    fallbackSeconds = null,
  }) {
    const startedAtAttr = startedAt ? ` data-started-at="${escapeHtml(String(startedAt))}"` : "";
    const finishedAtAttr = finishedAt ? ` data-finished-at="${escapeHtml(String(finishedAt))}"` : "";
    const fallbackSecondsAttr = fallbackSeconds !== null && fallbackSeconds !== undefined
      ? ` data-fallback-seconds="${escapeHtml(String(fallbackSeconds))}"`
      : "";
    return renderSummaryRow({
      label,
      meta,
      valueClass,
      valueHtml: `<span data-runtime-role="${escapeHtml(role)}"${startedAtAttr}${finishedAtAttr}${fallbackSecondsAttr}>${escapeHtml(value)}</span>`,
    });
  }

  function isMultiObjective(state) {
    return state?.optimization_mode === "multi_objective";
  }

  function getObjectiveDefinitions(state) {
    const definitions = state?.target?.multi_objective?.objectives;
    return Array.isArray(definitions) ? definitions.filter((item) => isPlainObject(item)) : [];
  }

  function getObjectiveLabel(state, index) {
    const definition = getObjectiveDefinitions(state)[index];
    return definition?.name || definition?.type || `objective_${index + 1}`;
  }

  function getObjectiveCount(state) {
    const definitionCount = getObjectiveDefinitions(state).length;
    const currentCount = Array.isArray(state?.current?.objectives) ? state.current.objectives.length : 0;
    const historyCount = Array.isArray(state?.fitnessHistory)
      ? state.fitnessHistory.reduce(
          (count, item) => Math.max(count, Array.isArray(item?.objectives) ? item.objectives.length : 0),
          0,
        )
      : 0;
    const selectedCount = Array.isArray(state?.selection?.objectives) ? state.selection.objectives.length : 0;
    return Math.max(definitionCount, currentCount, historyCount, selectedCount);
  }

  function objectiveSummary(state) {
    const selected = state.selection;
    const final = isTerminal(state) && Array.isArray(selected?.objectives) && selected.objectives.length > 0
      && selected.objectives.every(Number.isFinite) && Number.isFinite(selected.constraint_violation);
    const record = final ? selected : state.current;
    return {
      label: final ? (selected.export_verified ? "最终复验" : "最终选点") : "最近一次评价",
      values: Array.isArray(record?.objectives) ? record.objectives : [],
      violation: toFiniteNumber(record?.constraint_violation),
    };
  }

  function getCurrentPeakLossMetric(state) {
    const worst = state?.current?.extra_metrics?.far_field?.summary?.worst_peak_loss_db;
    const freq = state?.current?.extra_metrics?.far_field?.summary?.worst_peak_loss_frequency;
    if (worst === null || worst === undefined || Number.isNaN(Number(worst))) {
      return { value: "N/A", note: "当前 peak_loss 最差点" };
    }
    return {
      value: `${formatNumber(worst, 3)} dB`,
      note: freq ? `worst @ ${freq}` : "当前 peak_loss 最差点",
    };
  }

  function getCurrentPointingErrorMetric(state) {
    const worst = state?.current?.extra_metrics?.far_field?.summary?.worst_pointing_error_deg;
    const freq = state?.current?.extra_metrics?.far_field?.summary?.worst_pointing_error_frequency;
    if (worst === null || worst === undefined || Number.isNaN(Number(worst))) {
      return { value: "N/A", note: "当前 pointing error 最差点" };
    }
    return {
      value: `${formatNumber(worst, 3)} deg`,
      note: freq ? `worst @ ${freq}` : "当前 pointing error 最差点",
    };
  }

  function getParetoFrontSize(state) {
    return Array.isArray(state?.paretoFront) ? state.paretoFront.length : 0;
  }

  function getSimulationProgress(state) {
    const successful = toFiniteNumber(state?.runtime?.completed_simulations);
    const failed = toFiniteNumber(state?.runtime?.failed_simulations);
    const completed = toFiniteNumber(state?.runtime?.processed_simulations) ?? successful ?? state?.current?.sim_id ?? 0;
    const activeSimId = toFiniteNumber(state?.runtime?.active_sim_id);
    const maxSimulations = toFiniteNumber(state?.runtime?.max_simulations ?? state?.algorithm?.max_simulations);
    const inFlight = Boolean(state?.runtime?.active_sim_started_at) && !state?.runtime?.finished_at && activeSimId !== null;
    let fraction = toFiniteNumber(state?.runtime?.progress_fraction);
    if (fraction === null && maxSimulations && maxSimulations > 0) {
      fraction = clamp(completed / maxSimulations, 0, 1);
    }
    return {
      completed,
      successful,
      failed,
      maxSimulations,
      activeSimId,
      inFlight,
      fraction,
      percent: fraction === null ? null : fraction * 100,
    };
  }

  function renderSimulationProgress(progress) {
    const maxLabel = progress.maxSimulations !== null ? String(progress.maxSimulations) : "N/A";
    const completedLabel = String(progress.completed ?? 0);
    const percentLabel = progress.percent !== null ? `${formatNumber(progress.percent, 1)}%` : "N/A";
    const width = progress.fraction !== null ? `${Math.max(progress.fraction * 100, 2)}%` : "8%";
    const trackClass = progress.fraction !== null ? "" : " progress-track--indeterminate";
    // Older snapshots recorded the last sim_id, not the number of valid results.
    const counts = progress.failed === null || progress.successful === null
      ? `已处理 ${completedLabel} 次`
      : `已处理 ${completedLabel} · 有效 ${progress.successful} · 失败 ${progress.failed}`;
    const meta = progress.inFlight ? `${counts} · 正在运行 #${progress.activeSimId}` : counts;
    return {
      meta,
      valueHtml: `
        <div class="progress-stack">
          <div class="progress-head">
            <span class="progress-count mono">${escapeHtml(completedLabel)} / ${escapeHtml(maxLabel)}</span>
            <span class="progress-percent mono">${escapeHtml(percentLabel)}</span>
          </div>
          <div class="progress-track${trackClass}">
            <div class="progress-fill" style="width: ${escapeHtml(width)}"></div>
          </div>
        </div>
      `,
    };
  }

  function renderOverviewItem(label, value, meta = "", valueClass = "") {
    return `
      <article class="overview-item">
        <div class="overview-label">${escapeHtml(label)}</div>
        <div class="overview-value ${valueClass}">${escapeHtml(value ?? "N/A")}</div>
        <div class="overview-meta">${escapeHtml(meta)}</div>
      </article>
    `;
  }

  let runtimeTickerId = null;

  function stopRuntimeTicker() {
    if (runtimeTickerId !== null) {
      window.clearInterval(runtimeTickerId);
      runtimeTickerId = null;
    }
  }

  function refreshRuntimeLabels() {
    const labels = document.querySelectorAll("[data-runtime-role]");
    labels.forEach((node) => {
      const role = node.getAttribute("data-runtime-role");
      const startedAt = toTimestamp(node.getAttribute("data-started-at"));
      const finishedAt = toTimestamp(node.getAttribute("data-finished-at"));
      const fallbackSeconds = toFiniteNumber(node.getAttribute("data-fallback-seconds"));
      if (startedAt !== null) {
        const end = finishedAt !== null ? finishedAt : Date.now();
        const elapsedSeconds = Math.max((end - startedAt) / 1000, 0);
        node.textContent = formatDurationClock(elapsedSeconds);
        return;
      }
      if ((role === "current-sim" || role === "total-runtime") && fallbackSeconds !== null) {
        node.textContent = formatDurationClock(fallbackSeconds);
      }
    });
  }

  function startRuntimeTicker() {
    stopRuntimeTicker();
    refreshRuntimeLabels();
    const hasRunningTimer = document.querySelector('[data-runtime-role][data-started-at]:not([data-finished-at])');
    if (!hasRunningTimer) {
      return;
    }
    runtimeTickerId = window.setInterval(refreshRuntimeLabels, 1000);
  }

  function bandReadings(state) {
    const { target, s11Curves } = state;
    const band = getFrequencyBand(target.freq_band);
    const rows = new Map();
    for (const key of ["best", "last"]) {
      for (const { freq, s11 } of s11Curves[key]) {
        if (!Number.isFinite(s11)) continue;
        if (!rows.has(freq)) {
          const threshold = band && inFrequencyBand(freq, ...band)
            ? getS11ThresholdAtFreq(thresholdFrequency(freq, ...band), target.s11_profile ?? target.multi_objective?.s11_profile,
                target.s11_threshold ?? s11Curves.threshold) : null;
          rows.set(freq, { freq, threshold, best: null, last: null });
        }
        rows.get(freq)[key] = s11;
      }
    }
    // Exact matches only. Never interpolate a measurement across independent grids.
    const samples = Array.from(rows.values()).sort((a, b) => a.freq - b.freq);
    let limiting = null, passed = 0, total = 0;
    for (const point of samples) {
      if (point.best === null || point.threshold === null) continue;
      total += 1;
      const margin = point.threshold - point.best;
      if (margin >= 0) passed += 1;
      if (!limiting || margin < limiting.margin) limiting = { freq: point.freq, margin };
    }
    return { samples, limiting, passed, total };
  }

  function readableFrequency(freq) {
    return Number(freq.toPrecision(12)) + " GHz";
  }

  function renderOverviewStrip(state, readings) {
    const strip = document.getElementById("overview-strip");
    const { runtime, selection } = state;
    const { limiting, passed, total } = readings;
    const terminal = isTerminal(state);
    const selected = terminal && isPlainObject(selection?.params);
    const known = selected && typeof selection.target_met === "boolean";
    const search = runtime.processed_simulations;
    const exports = runtime.export_verification_solve_attempts;
    const combined = runtime.total_solve_attempts;
    const items = [];
    if ((state.task_type || "opt") === "opt") {
      const verified = selection?.export_verified === true;
      const outcome = known ? (selection.target_met ? "已达标" : "未达标") : (terminal ? "暂无判定" : "等待判定");
      const detail = !selected ? (state.termination_label || state.status.detail || "等待评价")
        : [state.termination_label, verified ? "已独立复验" : "无最终复验记录"].filter(Boolean).join(" · ");
      items.push(renderOverviewItem("设计目标", outcome, detail,
        known ? (selection.target_met ? "metric-pass" : "metric-miss") : ""));
      const source = selection?.trace_source === "export_verification" ? "复验曲线"
        : (selected ? "选点曲线" : "当前最优曲线");
      if (limiting) {
        items.push(renderOverviewItem("S11 达标采样点", passed + " / " + total,
          source + " · " + formatBand(state.target.freq_band), "mono"));
        const margin = limiting.margin;
        items.push(renderOverviewItem("S11 最小余量",
          (margin > 0 ? "+" : "") + formatNumber(margin, 2) + " dB",
          readableFrequency(limiting.freq) + (margin < 0 ? " · 超过上限" : " · 满足上限"),
          margin < 0 ? "mono metric-miss" : "mono metric-pass"));
      }
      if (combined !== null && search !== null && exports !== null && combined === search + exports) {
        items.push(renderOverviewItem("求解合计", combined + " 次",
          "搜索 " + search + " · 导出复验 " + exports, "mono"));
      } else if (search !== null) {
        items.push(renderOverviewItem("搜索求解", search + " 次", "不含导出复验", "mono"));
      }
    }
    strip.hidden = !items.length;
    strip.innerHTML = items.join("");
  }

  function renderSummary(state) {
    const summaryGrid = document.getElementById("summary-grid");
    if (!summaryGrid) {
      return;
    }

    const multiObjective = isMultiObjective(state);
    const current = state.current || {};
    const runtime = state.runtime || {};
    const targetBand = state.target?.freq_band || null;
    const s11Curves = getCurveDataset(state, ["s11Curves"], "s11");
    const s12Curves = getCurveDataset(state, ["s12Curves", "s21Curves"], "s12");
    const bestWorstS11 = getBandWorstMetric(s11Curves.best || [], targetBand, "s11");
    const lastWorstS11 = getBandWorstMetric(s11Curves.last || [], targetBand, "s11");
    const bestWorstS21 = getBandWorstMetric(s12Curves.best || [], targetBand, s12Curves.valueKey);
    const lastWorstS21 = getBandWorstMetric(s12Curves.last || [], targetBand, s12Curves.valueKey);
    const s11Threshold = state.target?.s11_threshold;
    const s11Profile = state.target?.s11_profile;
    const s11ThresholdDisplay = describeS11ThresholdProfile(s11Profile, s11Threshold, state.target?.freq_band);
    const s12Threshold = state.target?.s12_threshold ?? state.target?.s21_threshold;
    const hasSecondarySignal = hasCurveContent(s12Curves) || (s12Threshold !== undefined && s12Threshold !== null);
    const secondarySignalLabel = signalLabel(s12Curves.valueKey);
    const peakLossThreshold = state.target?.multi_objective?.peak_loss_threshold;
    const objectives = objectiveSummary(state);
    const objectiveSummaryRows = Array.from({ length: getObjectiveCount(state) }, (_, index) => renderSummaryRow({
      label: getObjectiveLabel(state, index),
      meta: objectives.label + " · 目标 " + (index + 1),
      value: formatNumber(objectives.values[index], 3),
      valueClass: "mono",
    })).join("");
    const currentPeakLoss = getCurrentPeakLossMetric(state);
    const currentPointingError = getCurrentPointingErrorMetric(state);
    const frontSize = getParetoFrontSize(state);
    const simProgress = getSimulationProgress(state);
    const simProgressRow = renderSimulationProgress(simProgress);
    const algorithmMethod = String(state.algorithm?.method || "N/A");
    const isBoMethod = algorithmMethod.toLowerCase() === "bo";
    const algorithmLabel = state.algorithm.display_name || algorithmMethod.toUpperCase();
    const algorithmNote = state.algorithm.seed === null ? "搜索方法" : "随机种子 " + state.algorithm.seed;
    const reuse = isBoMethod ? runtime.cache_rejected : runtime.cache_reused;
    const cacheRow = reuse === null ? "" : renderSummaryRow({
      label: isBoMethod ? "重复候选" : "缓存复用",
      meta: isBoMethod ? "命中缓存后重新选点" : "以当前目标重新评分",
      value: reuse + " 次", valueClass: "mono",
    });
    const boDiagnostics = isPlainObject(current.extra_metrics?.bo_diagnostics) ? current.extra_metrics.bo_diagnostics : {};
    const boSummary = isPlainObject(boDiagnostics.summary) ? boDiagnostics.summary : {};
    const boHistoryLoaded = toFiniteNumber(state.algorithm?.history_loaded ?? boSummary.history_loaded) ?? 0;
    const boPhaseMap = {
      seed: "SEED",
      initial: "INITIAL",
      bo: "BO",
      fallback: "FALLBACK",
    };
    const boPhase = boDiagnostics.phase ? (boPhaseMap[String(boDiagnostics.phase).toLowerCase()] || String(boDiagnostics.phase).toUpperCase()) : "N/A";
    const boSource = {
      seed: "指定初始点", initial: "Sobol 初始采样", bo: "采集函数优化",
      bo_sobol: "重复候选后按采集值补点", fallback_random: "随机补点，无模型预测",
    }[boDiagnostics.candidate_source] || "当前搜索阶段";
    const boObservations = toFiniteNumber(boSummary.observations);
    const boMaeValue = toFiniteNumber(boSummary.mae);
    const bestFitnessValue = toFiniteNumber(state.metrics?.best_fitness?.value);
    const boMaePercentValue = boMaeValue !== null && bestFitnessValue !== null && Math.abs(bestFitnessValue) > 1e-12
      ? (boMaeValue / Math.abs(bestFitnessValue)) * 100.0
      : null;
    const boMaeDisplay = boMaePercentValue !== null ? `${formatNumber(boMaePercentValue, 1)}%` : "N/A";
    const boMaeMeta = boObservations !== null && boObservations > 0
      ? `相对最低分绝对值，共 ${boObservations} 次预测`
      : "等待可核对的预测";
    const stages = Array.isArray(state.target?.stages) ? state.target.stages : [];
    const bandLabel = formatBand(state.target?.freq_band);
    const bandwidthTarget = state.target?.bandwidth_target !== null && state.target?.bandwidth_target !== undefined
      ? `${formatNumber(state.target.bandwidth_target)} GHz`
      : "N/A";
    const stageCount = stages.length || 1;
    const stopRequested = Boolean(state.control?.stop_requested);
    const stopRequestedAt = state.control?.requested_at_iso || state.control?.requested_at || null;
    const stopButtonLabel = isTerminal(state) ? "已结束" : (stopRequested ? "已请求终止" : "请求终止");
    const stopButtonDisabled = stopRequested || isTerminal(state);
    const stopButtonMeta = isTerminal(state) ? "任务已结束，无需停止"
      : (stopRequestedAt ? `已请求 · ${stopRequestedAt}` : "当前仿真完成后安全停止");
    const stopButtonHtml = `
      <button type="button" class="action-button ${stopRequested ? "action-button--armed" : ""}" ${stopButtonDisabled ? "disabled" : ""} data-stop-run-button="1">
        ${escapeHtml(stopButtonLabel)}
      </button>
    `;
    const activeSimId = runtime.active_sim_id ?? current.sim_id;
    const activeIterId = runtime.active_iter_id ?? current.iter_id;
    const isActiveSimulation = Boolean(runtime.active_sim_started_at) && !runtime.finished_at;
    const currentSimLabel = isActiveSimulation ? "本次仿真" : "最近一次仿真";
    const currentSimMeta = isActiveSimulation
      ? `sim_id ${activeSimId ?? "N/A"} / iter ${activeIterId ?? "N/A"}`
      : `sim_id ${current.sim_id ?? "N/A"} / iter ${current.iter_id ?? "N/A"}`;
    const currentSimValue = isActiveSimulation
      ? (runtime.current_sim_runtime_display || "00:00:00")
      : (runtime.last_sim_runtime_display || "N/A");
    const runStatusHtml = `<span class="pill ${statusToneClass(state.status?.tone || "running")}">${escapeHtml(state.status?.label ?? "N/A")}</span>`;
    const taskType = state.task_type || "opt";
    const bestFitnessMetric = formatMetric(state.metrics?.best_fitness);
    const currentFitnessMetric = formatMetric(state.metrics?.current_fitness);

    if (taskType === "sweep") {
      const sweepValue = current.value !== null && current.value !== undefined ? formatNumber(current.value, 4) : "N/A";
      const sweepPointLabel = current.sweep_variable ? `${current.sweep_variable} = ${sweepValue}` : sweepValue;
      summaryGrid.innerHTML = `
        <article class="card summary-card">
          <div class="summary-label">运行概览</div>
          <div class="summary-rows">
            ${renderSummaryRow({ label: "运行状态", meta: state.termination_label || state.status?.detail || "当前任务状态", valueHtml: runStatusHtml })}
            ${renderSummaryRow({ label: "当前扫描点", meta: "variable = value", value: sweepPointLabel, valueClass: "mono" })}
            ${renderSummaryRow({ label: "仿真进度", meta: simProgressRow.meta, valueHtml: simProgressRow.valueHtml })}
            ${renderSummaryRuntimeRow({ label: currentSimLabel, role: "current-sim", value: currentSimValue, meta: currentSimMeta, valueClass: "mono", startedAt: isActiveSimulation ? runtime.active_sim_started_at : null, finishedAt: runtime.finished_at, fallbackSeconds: isActiveSimulation ? runtime.current_sim_runtime_seconds : runtime.last_sim_runtime_seconds })}
            ${renderSummaryRuntimeRow({ label: "总运行时间", role: "total-runtime", value: runtime.total_runtime_display || current.elapsed || "N/A", meta: runtime.finished_at ? "从启动到结束" : "从启动到当前", valueClass: "mono", startedAt: runtime.run_started_at, finishedAt: runtime.finished_at, fallbackSeconds: runtime.total_runtime_seconds })}
            ${renderSummaryRow({ label: "任务终止", meta: stopButtonMeta, valueHtml: stopButtonHtml })}
          </div>
        </article>
        <article class="card summary-card">
          <div class="summary-label">扫描设置</div>
          <div class="summary-rows">
            ${renderSummaryRow({ label: "扫描变量", meta: "configured variables", value: (state.parameters || []).map((item) => item.name).filter(Boolean).join(", ") || "N/A" })}
            ${renderSummaryRow({ label: "分析频段", meta: `${(state.parameters || []).length || 0} variables`, value: bandLabel })}
            ${renderSummaryRow({ label: "S11 阈值", meta: "band max gate", value: s11ThresholdDisplay })}
            ${hasSecondarySignal ? renderSummaryRow({ label: `${secondarySignalLabel} 阈值`, meta: "传输系数上限", value: s12Threshold !== undefined && s12Threshold !== null ? `${formatNumber(s12Threshold)} dB` : "N/A" }) : ""}
          </div>
        </article>
        <article class="card summary-card">
          <div class="summary-label">扫描结果</div>
          <div class="summary-rows">
            ${renderSummaryRow({ label: "历史最佳 S11", meta: bestWorstS11.note, value: bestWorstS11.value, valueClass: "summary-accent" })}
            ${renderSummaryRow({ label: "最近一次 S11", meta: lastWorstS11.note, value: lastWorstS11.value, valueClass: "summary-accent" })}
            ${hasSecondarySignal ? renderSummaryRow({ label: `历史最佳 ${secondarySignalLabel}`, meta: bestWorstS21.note, value: bestWorstS21.value }) : renderSummaryRow({ label: "最佳扫描指标", meta: bestFitnessMetric.note || "best task metric", value: bestFitnessMetric.value, valueClass: "mono" })}
            ${hasSecondarySignal ? renderSummaryRow({ label: `最近一次 ${secondarySignalLabel}`, meta: lastWorstS21.note, value: lastWorstS21.value }) : renderSummaryRow({ label: "最近扫描指标", meta: currentFitnessMetric.note || "latest task metric", value: currentFitnessMetric.value, valueClass: "mono" })}
          </div>
        </article>
      `;
      startRuntimeTicker();
      return;
    }

    if (taskType === "val") {
      summaryGrid.innerHTML = `
        <article class="card summary-card">
          <div class="summary-label">运行概览</div>
          <div class="summary-rows">
            ${renderSummaryRow({ label: "运行状态", meta: state.termination_label || state.status?.detail || "当前任务状态", valueHtml: runStatusHtml })}
            ${renderSummaryRow({ label: "当前案例", meta: "case name", value: current.case_name || "N/A", valueClass: "mono" })}
            ${renderSummaryRow({ label: "仿真进度", meta: simProgressRow.meta, valueHtml: simProgressRow.valueHtml })}
            ${renderSummaryRuntimeRow({ label: currentSimLabel, role: "current-sim", value: currentSimValue, meta: currentSimMeta, valueClass: "mono", startedAt: isActiveSimulation ? runtime.active_sim_started_at : null, finishedAt: runtime.finished_at, fallbackSeconds: isActiveSimulation ? runtime.current_sim_runtime_seconds : runtime.last_sim_runtime_seconds })}
            ${renderSummaryRuntimeRow({ label: "总运行时间", role: "total-runtime", value: runtime.total_runtime_display || current.elapsed || "N/A", meta: runtime.finished_at ? "从启动到结束" : "从启动到当前", valueClass: "mono", startedAt: runtime.run_started_at, finishedAt: runtime.finished_at, fallbackSeconds: runtime.total_runtime_seconds })}
            ${renderSummaryRow({ label: "任务终止", meta: stopButtonMeta, valueHtml: stopButtonHtml })}
          </div>
        </article>
        <article class="card summary-card">
          <div class="summary-label">验证目标</div>
          <div class="summary-rows">
            ${renderSummaryRow({ label: "案例总数", meta: "configured validation cases", value: simProgress.maxSimulations !== null ? String(simProgress.maxSimulations) : "N/A", valueClass: "mono" })}
            ${renderSummaryRow({ label: "分析频段", meta: "target band", value: bandLabel })}
            ${renderSummaryRow({ label: "S11 阈值", meta: "band max gate", value: s11ThresholdDisplay })}
            ${hasSecondarySignal ? renderSummaryRow({ label: `${secondarySignalLabel} 阈值`, meta: "传输系数上限", value: s12Threshold !== undefined && s12Threshold !== null ? `${formatNumber(s12Threshold)} dB` : "N/A" }) : ""}
          </div>
        </article>
        <article class="card summary-card">
          <div class="summary-label">验证结果</div>
          <div class="summary-rows">
            ${renderSummaryRow({ label: "当前 cost", meta: currentFitnessMetric.note || "latest task metric", value: currentFitnessMetric.value, valueClass: "mono" })}
            ${renderSummaryRow({ label: "最佳 cost", meta: bestFitnessMetric.note || "best task metric", value: bestFitnessMetric.value, valueClass: "mono" })}
            ${renderSummaryRow({ label: "历史最佳 S11", meta: bestWorstS11.note, value: bestWorstS11.value, valueClass: "summary-accent" })}
            ${renderSummaryRow({ label: "最近一次 S11", meta: lastWorstS11.note, value: lastWorstS11.value, valueClass: "summary-accent" })}
          </div>
        </article>
      `;
      startRuntimeTicker();
      return;
    }

    if (multiObjective) {
      summaryGrid.innerHTML = `
        <article class="card summary-card">
          <div class="summary-label">运行概览</div>
          <div class="summary-rows">
            ${renderSummaryRow({
              label: "运行状态",
              meta: state.termination_label || state.status?.detail || "当前任务状态",
              valueHtml: runStatusHtml,
            })}
            ${renderSummaryRow({
              label: "当前迭代",
              meta: "仿真编号 / 迭代轮次",
              value: `${current.sim_id ?? "N/A"} / ${current.iter_id ?? "N/A"}`,
              valueClass: "mono",
            })}
            ${renderSummaryRow({
              label: "仿真进度",
              meta: simProgressRow.meta,
              valueHtml: simProgressRow.valueHtml,
            })}
            ${renderSummaryRuntimeRow({
              label: currentSimLabel,
              role: "current-sim",
              value: currentSimValue,
              meta: currentSimMeta,
              valueClass: "mono",
              startedAt: isActiveSimulation ? runtime.active_sim_started_at : null,
              finishedAt: runtime.finished_at,
              fallbackSeconds: isActiveSimulation ? runtime.current_sim_runtime_seconds : runtime.last_sim_runtime_seconds,
            })}
            ${renderSummaryRuntimeRow({
              label: "总运行时间",
              role: "total-runtime",
              value: runtime.total_runtime_display || current.elapsed || "N/A",
              meta: runtime.finished_at ? "从启动到结束" : "从启动到当前",
              valueClass: "mono",
              startedAt: runtime.run_started_at,
              finishedAt: runtime.finished_at,
              fallbackSeconds: runtime.total_runtime_seconds,
            })}
            ${renderSummaryRow({
              label: "任务终止",
              meta: stopButtonMeta,
              valueHtml: stopButtonHtml,
            })}
          </div>
        </article>

        <article class="card summary-card">
          <div class="summary-label">目标信息</div>
          <div class="summary-rows">
            ${renderSummaryRow({
              label: "Algorithm",
              meta: algorithmNote,
              value: algorithmLabel,
              valueClass: "mono",
            })}
            ${cacheRow}
            ${renderSummaryRow({
              label: "优化模式",
              meta: "按非支配关系选择",
              value: "多目标 / Pareto",
            })}
            ${renderSummaryRow({
              label: "优化频段",
              meta: `共 ${stageCount} 个阶段`,
              value: bandLabel,
            })}
            ${renderSummaryRow({
              label: "S11 阈值",
              meta: "目标频段内的上限",
              value: s11ThresholdDisplay,
            })}
            ${state.target?.multi_objective?.pointing_error_threshold != null ? renderSummaryRow({
              label: "指向误差上限", meta: "多目标约束",
              value: formatNumber(state.target.multi_objective.pointing_error_threshold, 3) + "°",
            }) : ""}
            ${peakLossThreshold != null ? renderSummaryRow({
              label: "峰值损失上限", meta: "多目标约束", value: formatNumber(peakLossThreshold, 3) + " dB",
            }) : ""}
          </div>
        </article>

        <article class="card summary-card">
          <div class="summary-label">结果摘要</div>
          <div class="summary-rows">
            ${renderSummaryRow({
              label: "Pareto front",
              meta: "当前非支配解数量",
              value: String(frontSize),
              valueClass: "mono",
            })}
            ${renderSummaryRow({
              label: "约束违反量",
              meta: objectives.label,
              value: objectives.violation === null ? "N/A" : formatNumber(objectives.violation, 4),
              valueClass: "mono",
            })}
            ${objectiveSummaryRows}
            ${renderSummaryRow({
              label: state.selection?.trace_source === "export_verification" ? "最终复验 S11" : "最优设计 S11",
              meta: bestWorstS11.note,
              value: bestWorstS11.value,
              valueClass: "summary-accent",
            })}
            ${currentPointingError.value !== "N/A" ? renderSummaryRow({
              label: "最近一次最大指向误差",
              meta: currentPointingError.note,
              value: currentPointingError.value,
              valueClass: "summary-accent",
            }) : ""}
            ${currentPeakLoss.value !== "N/A" ? renderSummaryRow({
              label: "最近一次最大峰值损失",
              meta: currentPeakLoss.note,
              value: currentPeakLoss.value,
              valueClass: "summary-muted",
            }) : ""}
          </div>
        </article>
      `;
      startRuntimeTicker();
      return;
    }

    summaryGrid.innerHTML = `
      <article class="card summary-card">
        <div class="summary-label">运行概览</div>
        <div class="summary-rows">
          ${renderSummaryRow({
            label: "运行状态",
            meta: state.termination_label || state.status?.detail || "当前任务状态",
            valueHtml: runStatusHtml,
          })}
          ${renderSummaryRow({
            label: "当前迭代",
            meta: "仿真编号 / 迭代轮次",
            value: `${current.sim_id ?? "N/A"} / ${current.iter_id ?? "N/A"}`,
            valueClass: "mono",
          })}
          ${renderSummaryRow({
            label: "仿真进度",
            meta: simProgressRow.meta,
            valueHtml: simProgressRow.valueHtml,
          })}
          ${renderSummaryRuntimeRow({
            label: currentSimLabel,
            role: "current-sim",
            value: currentSimValue,
            meta: currentSimMeta,
            valueClass: "mono",
            startedAt: isActiveSimulation ? runtime.active_sim_started_at : null,
            finishedAt: runtime.finished_at,
            fallbackSeconds: isActiveSimulation ? runtime.current_sim_runtime_seconds : runtime.last_sim_runtime_seconds,
          })}
          ${renderSummaryRuntimeRow({
            label: "总运行时间",
            role: "total-runtime",
            value: runtime.total_runtime_display || current.elapsed || "N/A",
            meta: runtime.finished_at ? "从启动到结束" : "从启动到当前",
            valueClass: "mono",
            startedAt: runtime.run_started_at,
            finishedAt: runtime.finished_at,
            fallbackSeconds: runtime.total_runtime_seconds,
          })}
          ${renderSummaryRow({
            label: "任务终止",
            meta: stopButtonMeta,
            valueHtml: stopButtonHtml,
          })}
        </div>
      </article>

      <article class="card summary-card">
        <div class="summary-label">目标信息</div>
        <div class="summary-rows">
          ${renderSummaryRow({
            label: "Algorithm",
            meta: algorithmNote,
            value: algorithmLabel,
            valueClass: "mono",
          })}
          ${cacheRow}
          ${renderSummaryRow({
            label: "优化模式",
            meta: "按综合评分选择",
            value: "单目标 / Fitness",
          })}
          ${renderSummaryRow({
            label: "优化频段",
            meta: `共 ${stageCount} 个阶段`,
            value: bandLabel,
          })}
          ${renderSummaryRow({
            label: "带宽目标",
            meta: "要求的连续带宽",
            value: bandwidthTarget,
          })}
          ${renderSummaryRow({
            label: "S11 阈值",
            meta: "目标频段内的上限",
            value: s11ThresholdDisplay,
          })}
          ${hasSecondarySignal
            ? renderSummaryRow({
              label: `${secondarySignalLabel} 阈值`,
              meta: "传输系数上限",
              value: s12Threshold !== undefined && s12Threshold !== null ? `${formatNumber(s12Threshold)} dB` : "N/A",
            })
            : ""}
        </div>
      </article>

      <article class="card summary-card">
        <div class="summary-label">结果摘要</div>
        <div class="summary-rows">
          ${renderSummaryRow({
            label: state.selection?.trace_source === "export_verification" ? "最终复验 S11" : "历史最佳 S11",
            meta: bestWorstS11.note,
            value: bestWorstS11.value,
            valueClass: "summary-accent",
          })}
          ${renderSummaryRow({
            label: "最近一次 S11",
            meta: lastWorstS11.note,
            value: lastWorstS11.value,
            valueClass: "summary-accent",
          })}
          ${hasSecondarySignal
            ? renderSummaryRow({
              label: `历史最佳 ${secondarySignalLabel}`,
              meta: bestWorstS21.note,
              value: bestWorstS21.value,
            })
            : renderSummaryRow({
              label: "历史最佳 fitness",
              meta: bestFitnessMetric.note || "历史最低分",
              value: bestFitnessMetric.value,
              valueClass: "mono",
            })}
          ${hasSecondarySignal
            ? renderSummaryRow({
              label: `最近一次 ${secondarySignalLabel}`,
              meta: lastWorstS21.note,
              value: lastWorstS21.value,
            })
            : renderSummaryRow({
              label: "当前 fitness",
              meta: currentFitnessMetric.note || "最近一次有效评价",
              value: currentFitnessMetric.value,
              valueClass: "mono",
            })}
          ${isBoMethod
            ? renderSummaryRow({
              label: "BO Phase",
              meta: boSource,
              value: boPhase,
              valueClass: "mono",
            })
            : ""}
          ${isBoMethod
            ? renderSummaryRow({
              label: "History Loaded",
              meta: "通过来源校验的历史点",
              value: formatNumber(boHistoryLoaded, 0),
              valueClass: "mono",
            })
            : ""}
          ${isBoMethod
            ? renderSummaryRow({
              label: "BO MAE %",
              meta: boMaeMeta,
              value: boMaeDisplay,
              valueClass: "mono",
            })
            : ""}
        </div>
      </article>
    `;
    startRuntimeTicker();
  }

  function collectParamColumns(parameters) {
    const priority = [
      "name",
      "value",
      "unit",
      "min",
      "max",
      "resolution",
      "mode",
      "step",
      "count",
      "constraint",
      "state",
    ];
    const keys = new Set();
    parameters.forEach((item) => {
      Object.keys(item || {}).forEach((key) => keys.add(key));
    });

    const extras = [...keys].filter((key) => !priority.includes(key)).sort();
    return [...priority.filter((key) => keys.has(key)), ...extras];
  }

  function formatParamHeader(key) {
    const labels = {
      name: "名称",
      value: "当前值",
      min: "最小值",
      max: "最大值",
      unit: "单位",
      mode: "模式",
      step: "步进",
      count: "数量",
      resolution: "精度",
      constraint: "约束",
      state: "状态",
    };
    return labels[key] || key.toUpperCase();
  }

  function renderSelection(state) {
    const panel = document.getElementById("selection-summary");
    const selected = state.selection;
    const params = selected?.params;
    panel.hidden = true;
    if (!isTerminal(state) || !isPlainObject(params) || !Array.isArray(state.parameters)) return;
    const entries = state.parameters.map(({ name, unit }) => {
      const value = toFiniteNumber(params[name]);
      return value === null ? null : [name, value, unit || ""];
    });
    if (!entries.length || entries.some((entry) => entry === null)) return;
    const status = [];
    if (Number.isInteger(selected.sim_id) && selected.sim_id > 0) status.push("来源 #" + selected.sim_id);
    if (typeof selected.target_met === "boolean") status.push(selected.target_met ? "已达标" : "未达标");
    if (selected.export_verified === true) status.push("已独立复验");
    document.getElementById("selection-verdict").textContent = status.join(" · ");
    const values = document.getElementById("selection-values");
    values.replaceChildren(...entries.map(([name, value, unit]) => {
      const span = document.createElement("span");
      span.textContent = name + " = " + value + (unit ? " " + unit : "");
      return span;
    }));
    panel.hidden = false;
  }

  function renderParameterTable(parameters) {
    const table = document.getElementById("param-table");
    const detail = document.getElementById("parameter-detail");
    detail.hidden = true;
    if (!parameters || parameters.length === 0) {
      table.innerHTML = '<tr><td class="chart-empty">暂无参数数据</td></tr>';
      return;
    }

    const columns = collectParamColumns(parameters);
    detail.hidden = columns.length <= 3;
    const headers = columns.map((key) => `<th>${escapeHtml(formatParamHeader(key))}</th>`).join("");
    const rows = parameters
      .map((param) => {
        const cells = columns
          .map((key) => {
            const raw = param[key];
            if (key === "name") {
              return `<td><span class="param-name">${escapeHtml(raw)}</span></td>`;
            }
            if (key === "constraint") {
              return `<td>${raw ? `<span class="pill pill-paused mono">${escapeHtml(raw)}</span>` : "N/A"}</td>`;
            }
            if (key === "state") {
              const normalized = raw ? String(raw).toUpperCase() : "N/A";
              const tone = String(raw).toLowerCase() === "active" ? "pill-running" : "pill-paused";
              return `<td><span class="pill ${tone}">${escapeHtml(normalized)}</span></td>`;
            }
            if (key === "value" || key === "min" || key === "max" || key === "step" || key === "resolution") {
              return `<td class="mono">${escapeHtml(formatValue(raw, key))}</td>`;
            }
            if (key === "count") {
              return `<td class="mono">${raw ?? "N/A"}</td>`;
            }
            return `<td>${escapeHtml(formatValue(raw, key))}</td>`;
          })
          .join("");
        return `<tr>${cells}</tr>`;
      })
      .join("");

    table.innerHTML = `<thead><tr>${headers}</tr></thead><tbody>${rows}</tbody>`;
  }

  function formatCurveSummary(points, valueKey = "s11", options = {}) {
    if (!Array.isArray(points) || points.length === 0) {
      return "N/A";
    }
    const highlightMode = options.highlightMode === "max" ? "max" : "min";
    const unit = options.unit || "dB";
    const focus = points.reduce(
      (currentBest, point) => {
        if (highlightMode === "max") {
          return Number(point[valueKey]) > Number(currentBest[valueKey]) ? point : currentBest;
        }
        return Number(point[valueKey]) < Number(currentBest[valueKey]) ? point : currentBest;
      },
      points[0],
    );
    return `${highlightMode} ${formatNumber(focus[valueKey], 2)} ${unit} @ ${formatNumber(focus.freq, 2)} GHz`;
  }

  function getFrequencyBand(band) {
    if (!Array.isArray(band) || band.length < 2) {
      return null;
    }
    const start = toFiniteNumber(band[0]);
    const end = toFiniteNumber(band[1]);
    if (start === null || end === null || end < start) {
      return null;
    }
    return [start, end];
  }

  function getCurveFrequencyDomain(datasets, fallbackBand = null) {
    const frequencies = (datasets || []).flatMap((dataset) => [
      ...(dataset?.best || []),
      ...(dataset?.last || []),
    ]).map((point) => toFiniteNumber(point.freq)).filter((freq) => freq !== null);
    let xMin;
    let xMax;
    if (frequencies.length) {
      xMin = frequencies.reduce((lowest, freq) => Math.min(lowest, freq), frequencies[0]);
      xMax = frequencies.reduce((highest, freq) => Math.max(highest, freq), frequencies[0]);
    } else {
      [xMin, xMax] = getFrequencyBand(fallbackBand) || [0, 1];
    }
    if (xMin === xMax) {
      const pad = Math.max(Math.abs(xMin) * 0.01, 0.01);
      xMin -= pad;
      xMax += pad;
    }
    return { xMin, xMax };
  }

  function formatFrequencyTick(value, interval) {
    const numeric = Number(value);
    if (!Number.isFinite(numeric)) {
      return "N/A";
    }
    const tolerance = Math.max(Math.abs(Number(interval) || 0) * 1e-6, 1e-12);
    let digits = 0;
    while (digits < 10 && Math.abs(numeric - Number(numeric.toFixed(digits))) > tolerance) {
      digits += 1;
    }
    return String(Number(numeric.toFixed(digits)));
  }

  function getBandWorstMetric(points, band, valueKey = "s11") {
    const source = Array.isArray(points) ? points : [];
    if (!source.length) {
      return { value: "N/A", note: `目标频段内最大 ${String(valueKey).toUpperCase()}` };
    }

    const inBand = Array.isArray(band) && band.length >= 2
      ? source.filter((point) => inFrequencyBand(Number(point.freq), band[0], band[1]))
      : source;
    if (!inBand.length) {
      return { value: "N/A", note: "目标频段内无采样点" };
    }
    const candidates = inBand;
    const worst = candidates.reduce(
      (currentWorst, point) => (Number(point[valueKey]) > Number(currentWorst[valueKey]) ? point : currentWorst),
      candidates[0],
    );

    return {
      value: `${formatNumber(worst[valueKey], 2)} dB`,
      note: "带内最差值 · " + readableFrequency(Number(worst.freq)),
    };
  }

  function renderCurveChart(container, points, options = {}) {
    if (!container) {
      return;
    }

    const sortedPoints = [...(points || [])].sort((a, b) => a.freq - b.freq);
    if (!sortedPoints.length) {
      container.innerHTML = '<div class="chart-empty">暂无曲线数据</div>';
      return;
    }

    const valueKey = options.valueKey || "s11";
    const unitLabel = options.unitLabel || "dB";
    const highlightMode = options.highlightMode === "max" ? "max" : "min";
    const startColor = options.startColor || themeColor("--chart-best-start", "#ff5f92");
    const endColor = options.endColor || themeColor("--chart-best-end", "#ff9b69");
    const gridStrong = themeColor("--chart-grid-strong", "rgba(255, 194, 148, 0.18)");
    const gridSoft = themeColor("--chart-grid-soft", "rgba(255, 194, 148, 0.08)");
    const thresholdColor = themeColor("--chart-threshold", "rgba(255, 191, 134, 0.92)");
    const thresholdLabelColor = themeColor("--chart-threshold-label", "#ffc48f");
    const axisLabelColor = themeColor("--chart-axis-text", "#a9949b");
    const dotFill = themeColor("--chart-dot-fill", "#140d13");
    const dotStroke = themeColor("--chart-dot-stroke", "#ff7a95");
    const highlightFill = themeColor("--chart-highlight-fill", "#ffbf86");
    const bestLabelColor = themeColor("--chart-best-label", "#ffd8ba");
    // A grid can still be narrower than its axis padding on the first layout.
    const width = Math.max(200, container.clientWidth || 560);
    const height = Math.max(140, container.clientHeight || 248);
    const compact = width < 460;
    const padding = { left: 56, right: 22, top: 22, bottom: 42 };
    const plotWidth = width - padding.left - padding.right;
    const plotHeight = height - padding.top - padding.bottom;
    const xMin = options.xMin ?? sortedPoints[0].freq;
    const xMax = options.xMax ?? sortedPoints[sortedPoints.length - 1].freq;
    const yValues = sortedPoints.map((point) => Number(point[valueKey]));
    const targetBand = getFrequencyBand(options.targetBand);
    const thresholdWindow = targetBand
      ? [Math.max(xMin, targetBand[0]), Math.min(xMax, targetBand[1])]
      : [xMin, xMax];
    const hasThresholdWindow = thresholdWindow[0] <= thresholdWindow[1];
    const thresholdPoints = hasThresholdWindow
      ? [
        ...sortedPoints.filter((point) => inFrequencyBand(point.freq, ...thresholdWindow)),
        { freq: thresholdWindow[0] },
        { freq: thresholdWindow[1] },
        ...(normalizeS11Profile(options.thresholdProfile)?.edge_points || []),
      ].sort((a, b) => a.freq - b.freq)
      : [];
    const thresholdSeries = buildS11ThresholdSeries(
      thresholdPoints,
      options.thresholdProfile,
      options.threshold,
      thresholdWindow,
    );
    const thresholdValues = thresholdSeries.map((item) => Number(item.threshold)).filter((item) => Number.isFinite(item));
    const yMinRaw = thresholdValues.reduce((min, x) => Math.min(min, x),
      options.dataMin ?? yValues.reduce((a, b) => Math.min(a, b)));
    const yMaxRaw = thresholdValues.reduce((max, x) => Math.max(max, x),
      options.dataMax ?? yValues.reduce((a, b) => Math.max(a, b)));
    const yPad = Math.max((yMaxRaw - yMinRaw) * 0.18, 0.8);
    const yMin = yMinRaw - yPad;
    const yMax = yMaxRaw + yPad;
    const xRange = xMax - xMin || 1;
    const yRange = yMax - yMin || 1;

    const xFor = (value) => padding.left + ((value - xMin) / xRange) * plotWidth;
    const yFor = (value) => padding.top + ((yMax - value) / yRange) * plotHeight;

    const pointsWithCoords = sortedPoints.map((point) => ({
      ...point,
      x: xFor(point.freq),
      y: yFor(point[valueKey]),
    }));

    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", options.ariaLabel || "S11 frequency chart");
    svg.style.width = "100%";
    svg.style.height = "100%";
    svg.style.display = "block";

    const defs = createSvgNode("defs");
    const gradientId = options.gradientId || "s11-gradient";
    const gradient = createSvgNode("linearGradient", { id: gradientId, x1: "0", x2: "1", y1: "0", y2: "1" });
    gradient.appendChild(createSvgNode("stop", { offset: "0%", "stop-color": startColor }));
    gradient.appendChild(createSvgNode("stop", { offset: "100%", "stop-color": endColor }));
    defs.appendChild(gradient);
    svg.appendChild(defs);

    if (targetBand && thresholdWindow[1] > thresholdWindow[0]) {
      svg.appendChild(createSvgNode("rect", {
        "data-role": "target-band",
        x: xFor(thresholdWindow[0]),
        y: padding.top,
        width: xFor(thresholdWindow[1]) - xFor(thresholdWindow[0]),
        height: plotHeight,
        fill: themeColor("--chart-target-band", "rgba(142, 166, 216, 0.12)"),
      }));
    }

    for (let i = 0; i <= 4; i += 1) {
      const y = padding.top + (plotHeight / 4) * i;
      svg.appendChild(createSvgNode("line", {
        x1: padding.left,
        x2: width - padding.right,
        y1: y,
        y2: y,
        stroke: i === 4 ? gridStrong : gridSoft,
        "stroke-dasharray": i === 4 ? "0" : "5 8",
      }));
    }

    if (thresholdSeries.length) {
      const thresholdPath = thresholdSeries
        .map((point, index) => `${index === 0 ? "M" : "L"} ${xFor(point.freq)} ${yFor(point.threshold)}`)
        .join(" ");
      svg.appendChild(createSvgNode("path", {
        d: thresholdPath,
        "data-role": "threshold",
        fill: "none",
        stroke: thresholdColor,
        "stroke-width": "1.6",
        "stroke-dasharray": "6 6",
      }));

      const labelText = options.thresholdLabel
        || (options.threshold !== undefined && options.threshold !== null
          ? `threshold ${formatNumber(options.threshold, 2)} ${unitLabel}`
          : `threshold profile ${unitLabel}`);
      const lastThreshold = thresholdSeries[thresholdSeries.length - 1];
      const tag = createSvgNode("text", {
        x: clamp(xFor(lastThreshold.freq) - 4, padding.left + 65, width - padding.right - 4),
        y: Math.max(yFor(lastThreshold.threshold) - 6, 18),
        fill: thresholdLabelColor,
        "font-size": "13",
        "text-anchor": "end",
        "font-family": "Cascadia Mono, Consolas, monospace",
      });
      tag.textContent = compact && labelText.length > 12 ? "分段上限" : labelText;
      svg.appendChild(tag);
    }

    const pathData = pointsWithCoords
      .map((point, index) => `${index === 0 ? "M" : "L"} ${point.x} ${point.y}`)
      .join(" ");
    const fillPath =
      `${pathData} L ${pointsWithCoords[pointsWithCoords.length - 1].x} ${height - padding.bottom} ` +
      `L ${pointsWithCoords[0].x} ${height - padding.bottom} Z`;

    svg.appendChild(createSvgNode("path", {
      d: fillPath,
      fill: `url(#${gradientId})`,
      opacity: "0.11",
    }));

    svg.appendChild(createSvgNode("path", {
      d: pathData,
      fill: "none",
      stroke: `url(#${gradientId})`,
      "stroke-width": compact ? "2.4" : "3",
      "stroke-linecap": "round",
      "stroke-linejoin": "round",
    }));

    const highlightValue = yValues.reduce((a, b) => highlightMode === "max" ? Math.max(a, b) : Math.min(a, b));
    pointsWithCoords.forEach((point) => {
      const isBest = point[valueKey] === highlightValue;
      svg.appendChild(createSvgNode("circle", {
        cx: point.x,
        cy: point.y,
        r: isBest ? "4.5" : (compact ? "2.1" : "3.2"),
        fill: isBest ? highlightFill : dotFill,
        stroke: isBest ? highlightFill : dotStroke,
        "stroke-width": compact ? "1.35" : "1.8",
      }));
    });

    const xTicks = [xMin, (xMin + xMax) / 2, xMax];
    xTicks.forEach((value) => {
      const x = xFor(value);
      const label = createSvgNode("text", {
        "data-role": "frequency-tick",
        x,
        y: height - 16,
        fill: axisLabelColor,
        "font-size": "13",
        "text-anchor": value === xMax ? "end" : "middle",
        "font-family": "Cascadia Mono, Consolas, monospace",
      });
      label.textContent = formatFrequencyTick(value, xRange / 2);
      svg.appendChild(label);
    });

    const yTicks = 4;
    for (let i = 0; i <= yTicks; i += 1) {
      const value = yMin + ((yMax - yMin) / yTicks) * i;
      const label = createSvgNode("text", {
        x: 3,
        y: yFor(value) + 4,
        fill: axisLabelColor,
        "font-size": "13",
        "font-family": "Cascadia Mono, Consolas, monospace",
      });
      const formatted = formatNumber(value, 2);
      label.textContent = formatted.length > 8 ? value.toExponential(1) : formatted;
      svg.appendChild(label);
    }

    const bestPoint = pointsWithCoords.reduce((best, current) => {
      if (highlightMode === "max") {
        return Number(current[valueKey]) > Number(best[valueKey]) ? current : best;
      }
      return Number(current[valueKey]) < Number(best[valueKey]) ? current : best;
    }, pointsWithCoords[0]);
    const bestTag = createSvgNode("text", {
      x: clamp(bestPoint.x + 10, padding.left + 10, width - 140),
      y: clamp(bestPoint.y - 12, 20, height - 18),
      fill: bestLabelColor,
      "font-size": "13",
      "font-family": "Cascadia Mono, Consolas, monospace",
    });
    bestTag.textContent = `${highlightMode} ${formatNumber(bestPoint[valueKey], 2)} ${unitLabel}`;
    if (!compact) svg.appendChild(bestTag);
    if (valueKey === "s11") {
      svg.positionForFrequency = xFor;
      svg.appendChild(createSvgNode("line", {
        "data-role": "probe", x1: -1, x2: -1, y1: padding.top, y2: padding.top + plotHeight,
        stroke: "currentColor", "stroke-width": 1.8, "stroke-dasharray": "4 4", opacity: 0.7,
      }));
    }

    container.innerHTML = "";
    container.appendChild(svg);
  }

  let probeRun = null;
  let probeFreq = null;

  function renderFrequencyProbe(state, { samples, limiting }) {
    const panel = document.getElementById("frequency-probe");
    panel.hidden = samples.length === 0;
    if (panel.hidden) return;
    const run = JSON.stringify([state.meta.source_name, state.meta.task_name, state.runtime.run_started_at]);
    if (run !== probeRun) probeFreq = null;
    probeRun = run;
    const input = document.getElementById("probe-slider");
    const limit = document.getElementById("probe-limit");
    input.max = String(samples.length - 1);
    input.disabled = samples.length < 2;
    limit.hidden = !limiting;
    const graphs = [...document.querySelectorAll("#s11-best-chart svg, #s11-last-chart svg")];
    const db = (v) => Number.isFinite(v) ? formatNumber(v, 2) + " dB" : "无采样";
    const display = (index) => {
      const row = samples[index];
      input.value = String(index);
      const label = readableFrequency(row.freq);
      const best = (state.selection?.trace_source === "export_verification" ? "复验 " : "最优 ") + db(row.best);
      const last = "最近 " + db(row.last);
      const gate = row.threshold === null ? "" : "上限 " + db(row.threshold);
      document.getElementById("probe-frequency").textContent = label;
      document.getElementById("probe-best").textContent = best;
      document.getElementById("probe-last").textContent = last;
      document.getElementById("probe-threshold").textContent = gate;
      input.setAttribute("aria-valuetext", [label, best, last, gate].filter(Boolean).join("，"));
      graphs.forEach((svg) => {
        const mark = svg.querySelector('[data-role="probe"]');
        const x = svg.positionForFrequency(row.freq);
        mark.setAttribute("x1", x);
        mark.setAttribute("x2", x);
      });
    };
    const select = (index) => {
      probeFreq = samples[index].freq;
      display(index);
    };
    input.oninput = () => select(Number(input.value));
    limit.onclick = () => {
      probeFreq = null;
      display(samples.findIndex((point) => point.freq === limiting.freq));
    };
    for (const svg of graphs) {
      svg.onclick = (event) => {
        const matrix = svg.getScreenCTM();
        if (!matrix) return;
        const { x } = new DOMPoint(event.clientX, event.clientY).matrixTransform(matrix.inverse());
        let nearest = 0;
        for (let i = 1; i < samples.length; i++) {
          if (Math.abs(svg.positionForFrequency(samples[i].freq) - x) <
              Math.abs(svg.positionForFrequency(samples[nearest].freq) - x)) nearest = i;
        }
        select(nearest);
      };
    }
    const preferred = probeFreq ?? limiting?.freq;
    const index = samples.findIndex((point) => point.freq === preferred);
    display(index < 0 ? Math.floor(samples.length / 2) : index);
  }

  function renderCurveComparison(state) {
    const target = state.target || {};
    const container = document.getElementById("curve-grid");
    const panelTitle = document.getElementById("curve-panel-title");
    const panelNote = document.getElementById("curve-panel-note");
    const s11Curves = getCurveDataset(state, ["s11Curves"], "s11");
    const s12Curves = getCurveDataset(state, ["s12Curves", "s21Curves"], "s12");
    const pointingCurves = getCurveDataset(state, ["pointingErrorCurves"], "value");
    const xBand = getFrequencyBand(target.freq_band);
    const frequencyDomain = getCurveFrequencyDomain([s11Curves, s12Curves, pointingCurves], xBand);
    const curveFamilies = [
      {
        family: "s11",
        label: signalLabel(s11Curves.valueKey),
        dataset: s11Curves,
        range: {
          ...frequencyDomain,
          targetBand: xBand,
          threshold: target.s11_threshold ?? s11Curves.threshold ?? null,
          thresholdProfile: target.s11_profile ?? target.multi_objective?.s11_profile ?? null,
          thresholdLabel: describeS11ThresholdProfile(target.s11_profile, target.s11_threshold, target.freq_band),
          valueKey: s11Curves.valueKey,
          unitLabel: "dB",
          highlightMode: "min",
        },
        colors: {
          best: [themeColor("--chart-best-start", "#ff5f92"), themeColor("--chart-best-end", "#ff9b69")],
          last: [themeColor("--chart-last-start", "#ffb168"), themeColor("--chart-last-end", "#ff7a95")],
        },
        summary: {
          unit: "dB",
          highlightMode: "min",
        },
      },
      {
        family: "s12",
        label: signalLabel(s12Curves.valueKey),
        dataset: s12Curves,
        range: {
          ...frequencyDomain,
          targetBand: xBand,
          threshold: s12Curves.threshold ?? target.s12_threshold ?? target.s21_threshold ?? null,
          valueKey: s12Curves.valueKey,
          unitLabel: "dB",
          highlightMode: "min",
        },
        colors: {
          best: [themeColor("--chart-secondary-best-start", "#ff7b9d"), themeColor("--chart-secondary-best-end", "#ffc47f")],
          last: [themeColor("--chart-secondary-last-start", "#ff8f72"), themeColor("--chart-secondary-last-end", "#ffd6a9")],
        },
        summary: {
          unit: "dB",
          highlightMode: "min",
        },
      },
    ];
    if (pointingCurves.best.length || pointingCurves.last.length) {
      curveFamilies.push({
        family: "pointing",
        label: "pointing_error",
        dataset: pointingCurves,
        range: {
          ...frequencyDomain,
          targetBand: xBand,
          threshold: pointingCurves.threshold ?? target.multi_objective?.pointing_error_threshold ?? null,
          valueKey: pointingCurves.valueKey,
          unitLabel: "deg",
          highlightMode: "max",
        },
        colors: {
          best: [themeColor("--chart-tertiary-best-start", "#6d86c9"), themeColor("--chart-tertiary-best-end", "#60c1b6")],
          last: [themeColor("--chart-tertiary-last-start", "#94a7d8"), themeColor("--chart-tertiary-last-end", "#8fd4cb")],
        },
        summary: {
          unit: "deg",
          highlightMode: "max",
        },
      });
    }

    const panels = [];
    curveFamilies.forEach((familyConfig) => {
      const { family, label, dataset, range, colors, summary } = familyConfig;
      // Use one vertical scale per signal so a change in depth is visible.
      const values = [...dataset.best, ...dataset.last].map((point) => point[dataset.valueKey]).filter(Number.isFinite);
      if (values.length) {
        range.dataMin = values.reduce((a, b) => Math.min(a, b));
        range.dataMax = values.reduce((a, b) => Math.max(a, b));
      }
      if (dataset.best.length) {
        panels.push({
          id: `${family}-best`,
          title: (state.selection?.trace_source === "export_verification" ? "最终复验 " : "最优 ") + label,
          points: dataset.best,
          valueKey: dataset.valueKey,
          summary,
          options: {
            ...range,
            gradientId: `${family}-best-gradient`,
            startColor: colors.best[0],
            endColor: colors.best[1],
            ariaLabel: `best ${label} frequency chart`,
          },
        });
      }
      if (dataset.last.length) {
        panels.push({
          id: `${family}-last`,
          title: `最近一次 ${label}`,
          points: dataset.last,
          valueKey: dataset.valueKey,
          summary,
          options: {
            ...range,
            gradientId: `${family}-last-gradient`,
            startColor: colors.last[0],
            endColor: colors.last[1],
            ariaLabel: `last ${label} frequency chart`,
          },
        });
      }
    });

    if (panelTitle) {
      panelTitle.textContent = panels.length ? "关键频率曲线对比" : "频率曲线";
    }
    if (panelNote) {
      const hasPointing = panels.some((panel) => panel.title.includes("pointing_error"));
      panelNote.textContent = panels.length
        ? `${hasPointing ? "显示完整的 S 参数与 pointing error 曲线。" : "显示完整 S 参数曲线。"}横轴单位 GHz。${xBand ? "阴影表示目标频段。" : ""}`
        : "当前快照未提供可绘制的频率曲线。";
    }

    if (!panels.length) {
      container.innerHTML = '<div class="chart-empty curve-empty">暂无频率曲线数据</div>';
      return;
    }

    const wideClass = panels.length === 1 ? " curve-card--wide" : "";
    container.innerHTML = panels
      .map(
        (panel) => `
          <section class="curve-card${wideClass}">
            <div class="curve-head">
              <div>
                <div class="curve-title">${escapeHtml(panel.title)}</div>
                <div class="curve-subtitle" id="${panel.id}-summary"></div>
              </div>
            </div>
            <div class="curve-chart" id="${panel.id}-chart"></div>
          </section>
        `,
      )
      .join("");

    panels.forEach((panel) => {
      const summaryEl = document.getElementById(`${panel.id}-summary`);
      if (summaryEl) {
        summaryEl.textContent = formatCurveSummary(panel.points, panel.valueKey, panel.summary || {});
      }
      renderCurveChart(document.getElementById(`${panel.id}-chart`), panel.points, panel.options);
    });
  }

  function createSvgNode(tag, attrs = {}) {
    const el = document.createElementNS("http://www.w3.org/2000/svg", tag);
    Object.entries(attrs).forEach(([key, value]) => el.setAttribute(key, value));
    return el;
  }

  function buildBestSoFarSeries(history) {
    const items = Array.isArray(history) ? history : [];
    const normalized = items
      .map((point, index) => {
        const simId = Number(point?.sim_id ?? index + 1);
        const fitness = toFiniteNumber(point?.fitness);
        return {
          ...point,
          sim_id: Number.isFinite(simId) ? simId : index + 1,
          fitness: Number.isFinite(fitness) ? fitness : null,
          _order: index,
        };
      })
      .filter((point) => Number.isFinite(point.sim_id) && Number.isFinite(point.fitness))
      .sort((a, b) => a.sim_id - b.sim_id || a._order - b._order);

    let runningBest = Infinity;
    return normalized.map((point) => {
      runningBest = Math.min(runningBest, point.fitness);
      return {
        ...point,
        bestFitness: runningBest,
      };
    });
  }

  let trendState = null;
  let trendWidth = 0;
  let curveWidth = 0;
  let showEvaluations = false;

  function redrawCharts() {
    renderCurveComparison(trendState);
    renderFrequencyProbe(trendState, bandReadings(trendState));
    renderChart(trendState);
  }

  function trendDimensions(container) {
    const width = clamp(container.clientWidth || 760, 280, 1100);
    return { width, height: clamp(Math.round(width * 0.38), 224, 420) };
  }

  function renderChart(state) {
    trendState = state;
    trendWidth = document.getElementById("fitness-chart").clientWidth;
    curveWidth = document.getElementById("curve-grid").clientWidth;
    const toggle = document.getElementById("trend-actual");
    const supportsActual = (state.task_type || "opt") === "opt" && !isMultiObjective(state);
    const showActual = supportsActual && showEvaluations;
    toggle.hidden = !supportsActual || !state.fitnessHistory?.length;
    toggle.setAttribute("aria-pressed", String(showActual));
    toggle.textContent = showActual ? "只看历史最低" : "叠加逐次评分";
    if (supportsActual) {
      document.getElementById("trend-panel-note").textContent = showActual
        ? "实线为历史最低分，菱形为各次评分。" : "每次求解后的历史最低分，越低越好。";
    }
    if (isMultiObjective(state)) {
      if (getObjectiveCount(state) <= 1) {
        renderSingleObjectiveParetoChart(state);
      } else {
        renderParetoChart(state);
      }
      return;
    }
    const container = document.getElementById("fitness-chart");
    const history = Array.isArray(state.fitnessHistory) ? state.fitnessHistory : [];
    if (history.length === 0) {
      container.innerHTML = '<div class="chart-empty">暂无 fitness 历史数据</div>';
      return;
    }

    const { width, height } = trendDimensions(container);
    const padding = { left: 80, right: 24, top: 26, bottom: 42 };
    const axisLabelColor = themeColor("--chart-axis-text", "#a9949b");
    const plotWidth = width - padding.left - padding.right;
    const plotHeight = height - padding.top - padding.bottom;
    const series = buildBestSoFarSeries(history);
    if (series.length === 0) {
      container.innerHTML = '<div class="chart-empty">暂无 fitness 历史数据</div>';
      return;
    }
    const minY = series[series.length - 1].bestFitness;
    const maxY = showActual ? series.reduce((top, p) => Math.max(top, p.fitness), minY) : series[0].bestFitness;
    const yPad = Math.max((maxY - minY) * 0.18, 0.3);
    const yMin = minY - yPad;
    const yMax = maxY + yPad;
    const yRange = yMax - yMin || 1;
    const xMin = series[0].sim_id;
    const xMax = series[series.length - 1].sim_id;
    const xRange = xMax - xMin || 1;

    const xFor = (simId) => padding.left + ((simId - xMin) / xRange) * plotWidth;
    const yFor = (value) => padding.top + ((yMax - value) / yRange) * plotHeight;

    const points = series.map((point) => ({
      ...point,
      x: xFor(point.sim_id),
      y: yFor(point.bestFitness),
    }));

    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", "fitness trend chart");
    svg.classList.add("fitness-svg");
    svg.style.width = "100%";
    svg.style.height = "auto";
    svg.style.display = "block";

    const defs = createSvgNode("defs");
    const gradient = createSvgNode("linearGradient", { id: "fitness-gradient", x1: "0", x2: "1", y1: "0", y2: "1" });
    gradient.appendChild(createSvgNode("stop", { offset: "0%", "stop-color": themeColor("--chart-best-start", "#ff5f92") }));
    gradient.appendChild(createSvgNode("stop", { offset: "100%", "stop-color": themeColor("--chart-best-end", "#ff9b69") }));
    defs.appendChild(gradient);

    const glow = createSvgNode("filter", { id: "fitness-glow", x: "-40%", y: "-40%", width: "180%", height: "180%" });
    glow.appendChild(createSvgNode("feGaussianBlur", { stdDeviation: "4", result: "blur" }));
    const merge = createSvgNode("feMerge");
    merge.appendChild(createSvgNode("feMergeNode", { in: "blur" }));
    merge.appendChild(createSvgNode("feMergeNode", { in: "SourceGraphic" }));
    glow.appendChild(merge);
    defs.appendChild(glow);

    svg.appendChild(defs);

    for (let i = 0; i <= 4; i += 1) {
      const y = padding.top + (plotHeight / 4) * i;
      const grid = createSvgNode("line", {
        x1: padding.left,
        x2: width - padding.right,
        y1: y,
        y2: y,
        stroke: i === 4 ? themeColor("--chart-grid-strong", "rgba(255, 194, 148, 0.18)") : themeColor("--chart-grid-soft", "rgba(255, 194, 148, 0.08)"),
        "stroke-dasharray": i === 4 ? "0" : "6 8",
      });
      svg.appendChild(grid);
    }

    const areaPath = points
      .map((point, index) => `${index === 0 ? "M" : "L"} ${point.x} ${point.y}`)
      .join(" ");
    const closedAreaPath =
      `${areaPath} L ${points[points.length - 1].x} ${height - padding.bottom} ` +
      `L ${points[0].x} ${height - padding.bottom} Z`;

    const area = createSvgNode("path", {
      d: closedAreaPath,
      fill: "url(#fitness-gradient)",
      opacity: "0.14",
    });
    svg.appendChild(area);

    const line = createSvgNode("path", {
      d: areaPath,
      fill: "none",
      stroke: "url(#fitness-gradient)",
      "stroke-width": "5",
      "stroke-linecap": "round",
      "stroke-linejoin": "round",
      filter: "url(#fitness-glow)",
    });
    svg.appendChild(line);

    points.forEach((point) => {
      const title = createSvgNode("title");
      title.textContent = `#${point.sim_id} · 本次 ${formatNumber(point.fitness, 4)} · 历史最低 ${formatNumber(point.bestFitness, 4)}`;
      const dot = createSvgNode("circle", {
        cx: point.x,
        cy: point.y,
        r: point.sim_id === state.current?.sim_id ? "7" : "5",
        fill: point.sim_id === state.current?.sim_id ? themeColor("--chart-highlight-fill", "#ffbf86") : themeColor("--chart-dot-fill", "#140d13"),
        stroke: point.sim_id === state.current?.sim_id ? themeColor("--chart-highlight-stroke", "#ffbf86") : themeColor("--chart-dot-stroke", "#ff7a95"),
        "stroke-width": "3",
      });
      dot.appendChild(title);
      svg.appendChild(dot);
      if (showActual) {
        const x = point.x, y = yFor(point.fitness);
        const actual = createSvgNode("path", {
          "data-role": "evaluation", d: `M ${x} ${y - 5} l 5 5 -5 5 -5 -5 Z`,
          fill: themeColor("--accent-3", "#509bad"), stroke: themeColor("--chart-dot-fill", "#140d13"),
          "stroke-width": "1.2",
        });
        const detail = createSvgNode("title");
        detail.textContent = title.textContent;
        actual.appendChild(detail);
        svg.appendChild(actual);
      }
    });

    const xTicks = buildAdaptiveXAxisTicks(xMin, xMax, plotWidth);
    xTicks.forEach((value) => {
      const x = xFor(value);
      svg.appendChild(createSvgNode("line", {
        x1: x,
        x2: x,
        y1: padding.top,
        y2: height - padding.bottom,
        stroke: themeColor("--chart-grid-vertical", "rgba(255, 153, 133, 0.06)"),
        "stroke-dasharray": "4 8",
      }));
      const label = createSvgNode("text", {
        x,
        y: height - 18,
        fill: axisLabelColor,
        "font-size": "14",
        "text-anchor": "middle",
        "font-family": "Cascadia Mono, Consolas, monospace",
      });
      label.textContent = formatAxisTick(value);
      svg.appendChild(label);
    });

    const yTicks = 4;
    for (let i = 0; i <= yTicks; i += 1) {
      const value = yMin + ((yMax - yMin) / yTicks) * i;
      const y = yFor(value);
      const label = createSvgNode("text", {
        x: padding.left - 10,
        y: y + 4,
        fill: axisLabelColor,
        "text-anchor": "end",
        "font-size": "14",
        "font-family": "Cascadia Mono, Consolas, monospace",
      });
      const formatted = formatNumber(value, 2);
      label.textContent = formatted.length > 8 ? value.toExponential(1) : formatted;
      svg.appendChild(label);
    }

    const bestPoint = points.reduce((best, current) => (current.bestFitness < best.bestFitness ? current : best), points[0]);
    const bestLabel = createSvgNode("text", {
      x: clamp(bestPoint.x + 10, padding.left + 10, width - 160),
      y: clamp(bestPoint.y - 14, 24, height - 24),
      fill: themeColor("--chart-best-label", "#ffd8ba"),
      "font-size": "14",
      "font-family": "Cascadia Mono, Consolas, monospace",
    });
    const bestText = formatNumber(bestPoint.bestFitness, 2);
    bestLabel.textContent = "最低 " + (bestText.length > 10 ? bestPoint.bestFitness.toExponential(2) : bestText);
    svg.appendChild(bestLabel);

    container.innerHTML = "";
    container.appendChild(svg);
  }

  function buildSingleObjectiveParetoSeries(history) {
    const items = Array.isArray(history) ? history : [];
    const normalized = items
      .map((point, index) => {
        const simId = toFiniteNumber(point?.sim_id ?? index + 1);
        const objective = toFiniteNumber(point?.objectives?.[0]);
        const violation = toFiniteNumber(point?.constraint_violation);
        if (simId === null || objective === null) {
          return null;
        }
        return {
          ...point,
          sim_id: simId,
          objective,
          constraint_violation: violation,
          feasible: violation !== null && violation <= 1e-12,
          _order: index,
        };
      })
      .filter(Boolean)
      .sort((a, b) => a.sim_id - b.sim_id || a._order - b._order);

    let bestFeasible = null;
    return normalized.map((point) => {
      if (point.feasible) {
        bestFeasible = bestFeasible === null ? point.objective : Math.min(bestFeasible, point.objective);
      }
      return { ...point, bestFeasible };
    });
  }

  function renderSingleObjectiveParetoChart(state) {
    const container = document.getElementById("fitness-chart");
    const series = buildSingleObjectiveParetoSeries(state.fitnessHistory);
    if (!series.length) {
      container.innerHTML = '<div class="chart-empty">暂无 objective 历史数据</div>';
      return;
    }

    const { width, height } = trendDimensions(container);
    const padding = { left: 78, right: 30, top: 28, bottom: 58 };
    const plotWidth = width - padding.left - padding.right;
    const plotHeight = height - padding.top - padding.bottom;
    const axisLabelColor = themeColor("--chart-axis-text", "#a9949b");
    const objectiveValues = series.map((point) => point.objective);
    const bestValues = series.map((point) => point.bestFeasible).filter((value) => value !== null);
    const values = objectiveValues.concat(bestValues);
    const minY = Math.min(...values);
    const maxY = Math.max(...values);
    const yPad = Math.max((maxY - minY) * 0.18, 0.05);
    const yMin = minY - yPad;
    const yMax = maxY + yPad;
    const yRange = yMax - yMin || 1;
    const xMin = series[0].sim_id;
    const xMax = series[series.length - 1].sim_id;
    const xRange = xMax - xMin || 1;
    const xFor = (simId) => padding.left + ((simId - xMin) / xRange) * plotWidth;
    const yFor = (value) => padding.top + ((yMax - value) / yRange) * plotHeight;

    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", `${getObjectiveLabel(state, 0)} Pareto evolution chart`);
    svg.classList.add("fitness-svg");
    svg.style.width = "100%";
    svg.style.height = "auto";
    svg.style.display = "block";

    for (let i = 0; i <= 4; i += 1) {
      const y = padding.top + (plotHeight / 4) * i;
      svg.appendChild(createSvgNode("line", {
        x1: padding.left,
        x2: width - padding.right,
        y1: y,
        y2: y,
        stroke: i === 4 ? themeColor("--chart-grid-strong", "rgba(255, 194, 148, 0.18)") : themeColor("--chart-grid-soft", "rgba(255, 194, 148, 0.08)"),
        "stroke-dasharray": i === 4 ? "0" : "6 8",
      }));
    }

    const frontPoints = series.filter((point) => point.bestFeasible !== null);
    if (frontPoints.length) {
      const frontPath = frontPoints
        .map((point, index) => `${index === 0 ? "M" : "L"} ${xFor(point.sim_id)} ${yFor(point.bestFeasible)}`)
        .join(" ");
      svg.appendChild(createSvgNode("path", {
        d: frontPath,
        fill: "none",
        stroke: themeColor("--chart-best-end", "#ff9b69"),
        "stroke-width": "4",
        "stroke-linecap": "round",
        "stroke-linejoin": "round",
      }));
    }

    series.forEach((point) => {
      const current = point.sim_id === state.current?.sim_id;
      svg.appendChild(createSvgNode("circle", {
        cx: xFor(point.sim_id),
        cy: yFor(point.objective),
        r: current ? "6.5" : "4.5",
        fill: point.feasible ? themeColor("--chart-highlight-fill", "#ffbf86") : "none",
        stroke: point.feasible ? themeColor("--chart-highlight-stroke", "#ffbf86") : axisLabelColor,
        "stroke-width": current ? "3" : "2",
        opacity: point.feasible ? "1" : "0.58",
      }));
    });

    buildAdaptiveXAxisTicks(xMin, xMax, plotWidth).forEach((value) => {
      const x = xFor(value);
      svg.appendChild(createSvgNode("line", {
        x1: x,
        x2: x,
        y1: padding.top,
        y2: height - padding.bottom,
        stroke: themeColor("--chart-grid-vertical", "rgba(255, 153, 133, 0.06)"),
        "stroke-dasharray": "4 8",
      }));
      const label = createSvgNode("text", {
        x,
        y: height - 18,
        fill: axisLabelColor,
        "font-size": "14",
        "text-anchor": "middle",
        "font-family": "Cascadia Mono, Consolas, monospace",
      });
      label.textContent = formatAxisTick(value);
      svg.appendChild(label);
    });

    for (let i = 0; i <= 4; i += 1) {
      const value = yMin + ((yMax - yMin) / 4) * i;
      const label = createSvgNode("text", {
        x: padding.left - 12,
        y: yFor(value) + 4,
        fill: axisLabelColor,
        "font-size": "14",
        "text-anchor": "end",
        "font-family": "Cascadia Mono, Consolas, monospace",
      });
      label.textContent = formatNumber(value, 3);
      svg.appendChild(label);
    }

    const xLabel = createSvgNode("text", {
      x: width / 2,
      y: height - 4,
      fill: axisLabelColor,
      "font-size": "14",
      "text-anchor": "middle",
      "font-family": "Cascadia Mono, Consolas, monospace",
    });
    xLabel.textContent = "Simulation";
    svg.appendChild(xLabel);

    const yLabel = createSvgNode("text", {
      x: 22,
      y: height / 2,
      fill: axisLabelColor,
      "font-size": "14",
      "text-anchor": "middle",
      "font-family": "Cascadia Mono, Consolas, monospace",
      transform: `rotate(-90 22 ${height / 2})`,
    });
    yLabel.textContent = getObjectiveLabel(state, 0);
    svg.appendChild(yLabel);

    container.innerHTML = "";
    container.appendChild(svg);
  }

  function renderParetoChart(state) {
    const container = document.getElementById("fitness-chart");
    const points = Array.isArray(state.paretoFront) ? state.paretoFront : [];
    if (!points.length) {
      container.innerHTML = '<div class="chart-empty">暂无 Pareto front 数据</div>';
      return;
    }

    const { width, height } = trendDimensions(container);
    const padding = { left: 96, right: 34, top: 28, bottom: 58 };
    const axisLabelColor = themeColor("--chart-axis-text", "#a9949b");
    const plotWidth = width - padding.left - padding.right;
    const plotHeight = height - padding.top - padding.bottom;
    const xs = points.map((point) => Number(point.objectives?.[0]));
    const ys = points.map((point) => Number(point.objectives?.[1] ?? 0));
    const xMin = Math.min(...xs);
    const xMax = Math.max(...xs);
    const yMin = Math.min(...ys);
    const yMax = Math.max(...ys);
    const xPad = Math.max((xMax - xMin) * 0.18, 0.05);
    const yPad = Math.max((yMax - yMin) * 0.18, 0.05);
    const sxMin = xMin - xPad;
    const sxMax = xMax + xPad;
    const syMin = yMin - yPad;
    const syMax = yMax + yPad;
    const xRange = sxMax - sxMin || 1;
    const yRange = syMax - syMin || 1;

    const xFor = (value) => padding.left + ((value - sxMin) / xRange) * plotWidth;
    const yFor = (value) => padding.top + ((syMax - value) / yRange) * plotHeight;

    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
    svg.setAttribute("role", "img");
    svg.setAttribute("aria-label", "Pareto front chart");
    svg.classList.add("fitness-svg");
    svg.style.width = "100%";
    svg.style.height = "auto";
    svg.style.display = "block";

    for (let i = 0; i <= 4; i += 1) {
      const y = padding.top + (plotHeight / 4) * i;
      svg.appendChild(createSvgNode("line", {
        x1: padding.left,
        x2: width - padding.right,
        y1: y,
        y2: y,
        stroke: i === 4 ? themeColor("--chart-grid-strong", "rgba(255, 194, 148, 0.18)") : themeColor("--chart-grid-soft", "rgba(255, 194, 148, 0.08)"),
        "stroke-dasharray": i === 4 ? "0" : "6 8",
      }));
    }

    for (let i = 0; i <= 4; i += 1) {
      const x = padding.left + (plotWidth / 4) * i;
      svg.appendChild(createSvgNode("line", {
        x1: x,
        x2: x,
        y1: padding.top,
        y2: height - padding.bottom,
        stroke: themeColor("--chart-grid-vertical", "rgba(255, 153, 133, 0.06)"),
        "stroke-dasharray": "4 8",
      }));
    }

    points.forEach((point, index) => {
      const x = xFor(Number(point.objectives?.[0]));
      const y = yFor(Number(point.objectives?.[1] ?? 0));
      svg.appendChild(createSvgNode("circle", {
        cx: x,
        cy: y,
        r: index === 0 ? "7" : "5.5",
        fill: index === 0 ? themeColor("--chart-highlight-fill", "#ffbf86") : themeColor("--chart-dot-fill", "#140d13"),
        stroke: index === 0 ? themeColor("--chart-highlight-stroke", "#ffbf86") : themeColor("--chart-dot-stroke", "#ff7a95"),
        "stroke-width": "3",
      }));
    });

    const xTicks = [sxMin, (sxMin + sxMax) / 2, sxMax];
    xTicks.forEach((value) => {
      const x = xFor(value);
      const label = createSvgNode("text", {
        x,
        y: height - 18,
        fill: axisLabelColor,
        "font-size": "14",
        "text-anchor": "middle",
        "font-family": "Cascadia Mono, Consolas, monospace",
      });
      label.textContent = formatNumber(value, 3);
      svg.appendChild(label);
    });

    const yTicks = 4;
    for (let i = 0; i <= yTicks; i += 1) {
      const value = syMin + ((syMax - syMin) / yTicks) * i;
      const y = yFor(value);
      const label = createSvgNode("text", {
        x: padding.left - 12,
        y: y + 4,
        fill: axisLabelColor,
        "font-size": "14",
        "text-anchor": "end",
        "font-family": "Cascadia Mono, Consolas, monospace",
      });
      label.textContent = formatNumber(value, 3);
      svg.appendChild(label);
    }

    const xLabel = createSvgNode("text", {
      x: width / 2,
      y: height - 4,
      fill: axisLabelColor,
      "font-size": "14",
      "text-anchor": "middle",
      "font-family": "Cascadia Mono, Consolas, monospace",
    });
    xLabel.textContent = getObjectiveLabel(state, 0);
    svg.appendChild(xLabel);

    const yLabel = createSvgNode("text", {
      x: 28,
      y: height / 2,
      fill: axisLabelColor,
      "font-size": "14",
      "text-anchor": "middle",
      "font-family": "Cascadia Mono, Consolas, monospace",
      transform: `rotate(-90 28 ${height / 2})`,
    });
    yLabel.textContent = getObjectiveLabel(state, 1);
    svg.appendChild(yLabel);

    container.innerHTML = "";
    container.appendChild(svg);
  }

  function renderEvents(state) {
    const list = document.getElementById("event-list");
    const events = Array.isArray(state.events) ? state.events : [];
    if (!events.length) {
      list.innerHTML = '<div class="chart-empty">暂无事件</div>';
      return;
    }

    list.innerHTML = events
      .map(
        (event) => `
          <div class="event-row">
            <div>
              <div class="event-time">${escapeHtml(event.time || "N/A")}</div>
              <div class="event-message">${escapeHtml(event.message || "N/A")}</div>
            </div>
            <div class="pill ${event.severity === "success" ? "pill-success" : "pill-running"}">
              ${escapeHtml(event.severity || "info")}
            </div>
          </div>
        `,
      )
      .join("");
  }

  function renderDashboard(state) {
    const normalized = normalizeDashboardState(state);
    document.title = normalized.title || "Optimization Dashboard";
    const heroMeta = document.getElementById("dashboard-meta");
    const modePill = document.getElementById("run-mode-pill");
    const runSubtitle = document.getElementById("run-subtitle");
    const taskType = normalized.task_type || "opt";
    const sourceName = normalized.meta?.source_name || normalized.source_name || "N/A";
    const taskName = normalized.meta?.task_name || normalized.task_name || "N/A";
    document.getElementById("dashboard-title").textContent =
      { sweep: "参数扫描看板", val: "验证看板", opt: "仿真优化看板" }[taskType] || "仿真看板";
    document.getElementById("parameter-note").textContent =
      taskType === "opt" ? (isTerminal(normalized) ? "最近一次与搜索范围" : "当前值与搜索范围") : "当前值与参数范围";
    document.querySelector(".param-legend").hidden = taskType !== "opt";
    document.querySelector(".main-grid").hidden = false;
    if (heroMeta) {
      heroMeta.textContent = sourceName === "N/A" ? `任务 · ${taskName}` : `${sourceName} · ${taskName}`;
    }
    if (modePill) {
      modePill.textContent = isTerminal(normalized) && normalized.mode === "实时监控"
        ? "任务已结束" : (normalized.mode || "Static preview");
    }
    if (runSubtitle) {
      runSubtitle.textContent = normalized.subtitle || "";
      runSubtitle.title = normalized.subtitle || "";
    }
    const trendTitle = document.getElementById("trend-panel-title");
    const trendNote = document.getElementById("trend-panel-note");
    const curvePanelTitle = document.getElementById("curve-panel-title");
    const curvePanelNote = document.getElementById("curve-panel-note");
    if (trendTitle) {
      const objectiveCount = getObjectiveCount(normalized);
      trendTitle.textContent = isMultiObjective(normalized)
        ? (objectiveCount <= 1 ? `${getObjectiveLabel(normalized, 0)} Front Evolution` : "Pareto Front")
        : (taskType === "sweep" ? "Sweep 指标趋势" : (taskType === "val" ? "Validation 指标趋势" : "Fitness 随仿真次数变化"));
    }
    if (trendNote) {
      const objectiveCount = getObjectiveCount(normalized);
      trendNote.textContent = isMultiObjective(normalized)
        ? (objectiveCount <= 1
          ? "实心点满足硬约束，空心点违反约束；曲线为 best feasible so far。"
          : "非支配解散点图。X/Y 轴对应当前配置的前两个 objective。")
        : (taskType === "sweep" ? "按仿真顺序显示带内最差 S11 的历史最优值。" : (taskType === "val" ? "按案例顺序显示 cost 的 best-so-far 曲线。" : "累计 best-so-far 曲线。"));
    }
    if (curvePanelTitle) {
      curvePanelTitle.textContent = taskType === "val" ? "案例 S 参数对比" : "关键 S 参数对比";
    }
    if (curvePanelNote) {
      curvePanelNote.textContent = taskType === "sweep"
        ? "展示当前最佳点与最近一次扫描点的 S 参数曲线。"
        : (taskType === "val" ? "展示当前最佳案例与最近一次案例的 S 参数曲线。" : "根据快照中可用的曲线自动收缩布局。");
    }

    const readings = bandReadings(normalized);
    renderOverviewStrip(normalized, readings);
    renderSummary(normalized);
    renderSelection(normalized);
    renderParameterTable(normalized.parameters || []);
    renderCurveComparison(normalized);
    renderFrequencyProbe(normalized, readings);
    renderChart(normalized);
    renderEvents(normalized);
    bindStopRequestButton(normalized);
  }

  function getTaskDirFromLocation() {
    try {
      const params = new URLSearchParams(window.location.search);
      return params.get("task_dir") || "";
    } catch (error) {
      return "";
    }
  }

  function getStateFileFromLocation() {
    try {
      const params = new URLSearchParams(window.location.search);
      return params.get("state_file") || "";
    } catch (error) {
      return "";
    }
  }

  async function fetchDashboardState({ taskDir = "", stateFile = "" } = {}) {
    const search = new URLSearchParams();
    if (stateFile) {
      search.set("state_file", stateFile);
    } else if (taskDir) {
      search.set("task_dir", taskDir);
    }
    const response = await fetch(`/api/state?${search.toString()}`, {
      cache: "no-store",
      signal: AbortSignal.timeout(15000),
    });
    if (!response.ok) {
      throw new Error(`state request failed: ${response.status}`);
    }
    const state = await response.json();
    if (!isPlainObject(state) || !(state.status || state.runtime || state.s11Curves || state.metrics)) {
      throw new Error("无法识别看板数据");
    }
    return state;
  }

  async function requestOptimizationStop(taskDir) {
    const search = new URLSearchParams();
    if (taskDir) {
      search.set("task_dir", taskDir);
    }
    const response = await fetch(`/api/control/stop?${search.toString()}`, {
      method: "POST",
      cache: "no-store",
      signal: AbortSignal.timeout(15000),
    });
    if (!response.ok) {
      throw new Error(`stop request failed: ${response.status}`);
    }
    return response.json();
  }

  function isTerminal(state) {
    return Boolean(state?.runtime?.finished_at)
      || ["Completed", "Failed", "Stopped"].includes(state?.status?.label);
  }

  let refreshLive = null;
  let submittingStop = false;

  function showMessage(id, message) {
    const node = document.getElementById(id);
    node.textContent = message;
    node.hidden = !message;
  }

  function bindStopRequestButton(state) {
    const button = document.querySelector("[data-stop-run-button='1']");
    if (!button) return;
    const taskDir = window.dashboardTaskDir;
    const canStop = taskDir && !isTerminal(state) && !state.control?.stop_requested
      && state.status?.label === "Running";
    button.disabled = !canStop || submittingStop;
    if (isTerminal(state)) showMessage("stop-message", "");

    button.addEventListener("click", async () => {
      if (!canStop || submittingStop) return;
      submittingStop = true;
      showMessage("stop-message", "");
      button.disabled = true;
      const previousLabel = button.textContent;
      button.textContent = "请求中…";
      try {
        const result = await requestOptimizationStop(taskDir);
        if (!result.ok && !result.finished) throw new Error("未收到确认");
        await refreshLive();
      } catch (error) {
        if (!isTerminal(window.dashboardSampleState)) {
          showMessage("stop-message", `终止请求失败，请检查服务后重试（${error.message}）`);
        }
      } finally {
        submittingStop = false;
        // A poll may have replaced the button while this request was in flight.
        const current = document.querySelector("[data-stop-run-button='1']");
        if (current === button) button.textContent = previousLabel;
        const latest = window.dashboardSampleState;
        if (current && !isTerminal(latest) && latest?.status?.label === "Running"
            && !latest.control?.stop_requested) current.disabled = false;
      }
    });
  }

  function startLivePolling(taskDir) {
    window.dashboardTaskDir = taskDir;
    showMessage("run-mode-pill", "实时监控");
    showMessage("run-subtitle", taskDir);
    let requested = 0;
    let displayed = 0;
    let closed = false;
    let pollTimer;
    let lastSuccess;
    refreshLive = async () => {
      if (closed) return;
      const requestId = ++requested;
      try {
        const state = await fetchDashboardState({ taskDir });
        // A delayed response cannot replace a newer snapshot or reopen a finished run.
        if (closed || requestId <= displayed) return;
        displayed = requestId;
        window.dashboardSampleState = state;
        renderDashboard({ ...state, mode: "实时监控", subtitle: taskDir });
        lastSuccess = new Date().toLocaleTimeString();
        showMessage("load-message", "");
        if (isTerminal(state)) {
          closed = true;
          window.clearInterval(pollTimer);
        }
      } catch (error) {
        if (closed || requestId <= displayed) return;
        const notice = lastSuccess ? `上次更新 ${lastSuccess}` : "等待运行数据";
        showMessage("load-message", `${notice}，读取失败，正在重试（${error.message}）`);
      }
    };
    pollTimer = window.setInterval(refreshLive, 2000);
    refreshLive();
  }

  async function startStaticStateLoad(stateFile) {
    window.dashboardTaskDir = "";
    showMessage("run-mode-pill", "静态快照");
    try {
      const state = await fetchDashboardState({ stateFile });
      window.dashboardSampleState = state;
      renderDashboard({ ...state, mode: "静态快照", subtitle: stateFile });
    } catch (error) {
      showMessage("run-subtitle", `快照读取失败 · ${stateFile}（${error.message}）`);
      document.getElementById("retry-load").hidden = false;
    }
  }

  window.renderOptimizationDashboard = renderDashboard;
  window.dashboardSampleState = null;

  document.addEventListener("DOMContentLoaded", () => {
    const externalState = window.__OPTIMIZER_DASHBOARD_STATE__ || window.dashboardState;
    const stateFile = getStateFileFromLocation();
    const taskDir = getTaskDirFromLocation();
    setupThemeToggle();
    document.getElementById("trend-actual").addEventListener("click", () => {
      showEvaluations = !showEvaluations;
      if (trendState) renderChart(trendState);
    });
    if (typeof ResizeObserver !== "undefined") {
      const chart = document.getElementById("fitness-chart");
      const grid = document.getElementById("curve-grid");
      const observer = new ResizeObserver(() => {
        if (trendState && chart.clientWidth && (chart.clientWidth !== trendWidth || grid.clientWidth !== curveWidth)) {
          redrawCharts();
        }
      });
      observer.observe(chart);
      observer.observe(grid);
    }
    document.getElementById("retry-load").addEventListener("click", () => window.location.reload());
    const detail = document.getElementById("parameter-detail");
    detail.addEventListener("click", () => {
      const expanded = detail.getAttribute("aria-expanded") !== "true";
      detail.setAttribute("aria-expanded", String(expanded));
      detail.textContent = expanded ? "精简列" : "显示全部列";
      document.getElementById("param-table").classList.toggle("all-columns", expanded);
    });
    const offline = document.getElementById("dashboard-offline");
    if (offline) {
      const state = JSON.parse(offline.textContent);
      window.dashboardTaskDir = "";
      window.dashboardSampleState = state;
      renderDashboard(state);
      return;
    }
    if (stateFile) return startStaticStateLoad(stateFile);
    if (taskDir) return startLivePolling(taskDir);
    if (externalState || new URLSearchParams(window.location.search).get("preview") === "1") {
      const state = externalState || { ...sampleState, mode: "示例数据", subtitle: "仅供预览，无实际求解任务" };
      window.dashboardSampleState = state;
      renderDashboard(state);
    }
  });
})();
