"use strict";

(function () {
  const PALETTE = [
    "#0d6efd", "#6610f2", "#198754", "#ffc107", "#dc3545",
    "#0dcaf0", "#fd7e14", "#20c997", "#d63384", "#6c757d",
    "#a78bfa", "#22d3ee", "#f472b6", "#34d399", "#facc15",
  ];

  Chart.defaults.color = "#cbd5e1";
  Chart.defaults.borderColor = "rgba(255,255,255,0.08)";
  Chart.defaults.font.family =
    '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif';

  function makeChart(canvasId, config) {
    const el = document.getElementById(canvasId);
    if (!el) return;
    new Chart(el.getContext("2d"), config);
  }

  async function init() {
    const res = await fetch("/api/v1/stats");
    if (!res.ok) {
      document.getElementById("charts-error").classList.remove("d-none");
      return;
    }
    const data = await res.json();

    document.getElementById("kpi-total").textContent = data.total_threats;
    document.getElementById("kpi-measures").textContent = data.total_measures;
    document.getElementById("kpi-tactics").textContent = data.total_tactics;
    document.getElementById("kpi-cia").textContent =
      data.cia.confidentiality + data.cia.integrity + data.cia.availability;

    makeChart("chartCIA", {
      type: "doughnut",
      data: {
        labels: ["Конфиденциальность", "Целостность", "Доступность"],
        datasets: [
          {
            data: [
              data.cia.confidentiality,
              data.cia.integrity,
              data.cia.availability,
            ],
            backgroundColor: ["#0d6efd", "#198754", "#ffc107"],
            borderColor: "rgba(0,0,0,0)",
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { position: "bottom" } },
      },
    });

    makeChart("chartAttackers", {
      type: "bar",
      data: {
        labels: data.top_attackers.map((x) => truncate(x.name, 40)),
        datasets: [
          {
            label: "Угроз",
            data: data.top_attackers.map((x) => x.count),
            backgroundColor: PALETTE[3],
            borderRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        indexAxis: "y",
        plugins: { legend: { display: false } },
        scales: { x: { beginAtZero: true } },
      },
    });

    makeChart("chartObjects", {
      type: "bar",
      data: {
        labels: data.top_objects.map((x) => truncate(x.name, 35)),
        datasets: [
          {
            label: "Угроз",
            data: data.top_objects.map((x) => x.count),
            backgroundColor: PALETTE[0],
            borderRadius: 6,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        indexAxis: "y",
        plugins: { legend: { display: false } },
        scales: { x: { beginAtZero: true } },
      },
    });

    makeChart("chartTactics", {
      type: "polarArea",
      data: {
        labels: data.by_tactic.map((x) => truncate(x.name, 25)),
        datasets: [
          {
            data: data.by_tactic.map((x) => x.count),
            backgroundColor: data.by_tactic.map(
              (_, i) => PALETTE[i % PALETTE.length] + "cc"
            ),
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: { legend: { position: "right" } },
      },
    });
  }

  function truncate(s, n) {
    return (s || "").length > n ? s.slice(0, n - 1) + "…" : s || "";
  }

  if (document.readyState !== "loading") init();
  else document.addEventListener("DOMContentLoaded", init);
})();
