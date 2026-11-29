import { Component, onMounted, onWillDestroy, useEffect, useRef, useState } from "@odoo/owl";
import { loadBundle } from "@web/core/assets";
import { cookie } from "@web/core/browser/cookie";
import { hexToRGBA } from "@web/core/colors/colors";
import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";

const isDark = cookie.get("color_scheme") === "dark";
const tickColor = isDark ? "#D2D6E0" : "#546070";
const gridColor = isDark ? "rgba(255, 255, 255, 0.12)" : "rgba(37, 47, 63, 0.09)";

function chartPalette(accent, lightStroke = accent, darkStroke = accent) {
    return { accent, stroke: isDark ? darkStroke : lightStroke };
}

class ProgressChart extends Component {
    static template = "fitjourney_statistics.ProgressChart";
    static props = {
        title: String,
        unit: String,
        points: Array,
        palette: Object,
    };

    setup() {
        const canvas = useRef("canvas");
        useEffect(
            (element, points, unit, { accent, stroke }) => {
                if (!element) {
                    return;
                }
                // Each point uses a Unix timestamp in milliseconds and a numeric value.
                const chart = new globalThis.Chart(element, {
                    type: "line",
                    data: {
                        datasets: [{
                            data: points.map(({ timestamp, value }) => ({
                                x: timestamp,
                                y: value,
                            })),
                            borderColor: stroke,
                            borderWidth: 2.5,
                            cubicInterpolationMode: "monotone",
                            fill: "start",
                            backgroundColor: ({ chart: { ctx, chartArea } }) => {
                                if (!chartArea) {
                                    return hexToRGBA(accent, 0.14);
                                }
                                const gradient = ctx.createLinearGradient(
                                    0, chartArea.top, 0, chartArea.bottom
                                );
                                gradient.addColorStop(0, hexToRGBA(accent, 0.26));
                                gradient.addColorStop(1, hexToRGBA(accent, 0.02));
                                return gradient;
                            },
                            pointBackgroundColor: stroke,
                            pointBorderColor: stroke,
                            pointRadius: points.length > 50 ? 1.5 : 3,
                            pointHoverRadius: 5,
                        }],
                    },
                    options: {
                        parsing: false,
                        responsive: true,
                        maintainAspectRatio: false,
                        interaction: { mode: "nearest", axis: "x", intersect: false },
                        scales: {
                            x: {
                                type: "time",
                                time: { tooltipFormat: "DD t" },
                                grid: { display: false },
                                border: { display: false },
                                ticks: { color: tickColor, maxRotation: 0, maxTicksLimit: 5 },
                            },
                            y: {
                                title: { display: true, text: unit, color: tickColor },
                                ticks: { color: tickColor, maxTicksLimit: 5 },
                                grid: { color: gridColor, drawTicks: false },
                                border: { display: false },
                            },
                        },
                        plugins: {
                            legend: { display: false },
                            tooltip: {
                                callbacks: {
                                    label: ({ formattedValue }) => `${formattedValue} ${unit}`,
                                },
                            },
                        },
                    },
                });
                return () => chart.destroy();
            },
            () => [canvas.el, this.props.points, this.props.unit, this.props.palette]
        );
    }
}

class ProgressDashboard extends Component {
    static template = "fitjourney_statistics.ProgressDashboard";
    static components = { ProgressChart };
    static props = ["*"];

    setup() {
        this.orm = useService("orm");
        this.state = useState({
            period: "30_days",
            exerciseId: "",
            series: {},
            exercises: [],
            loading: true,
            loadFailed: false,
        });
        this.requestId = 0;
        onMounted(() => {
            this.loadProgress();
        });
        onWillDestroy(() => {
            this.requestId++;
        });
    }

    async loadProgress() {
        const requestId = ++this.requestId;
        this.state.loading = true;
        this.state.loadFailed = false;
        try {
            const result = await this.orm.silent.call(
                "fitjourney.profile",
                "get_progress_data",
                [],
                {
                    period: this.state.period,
                    exercise_id: Number(this.state.exerciseId) || null,
                }
            );
            if (requestId !== this.requestId) {
                return;
            }
            if (this.charts.some(({ key }) => result.series[key]?.length)) {
                await loadBundle("web.chartjs_lib");
            }
            if (requestId === this.requestId) {
                this.state.series = result.series;
                this.state.exercises = result.exercises;
                this.state.exerciseId = result.selected_exercise_id?.toString() ?? "";
            }
        } catch {
            if (requestId === this.requestId) {
                this.state.loadFailed = true;
            }
        } finally {
            if (requestId === this.requestId) {
                this.state.loading = false;
            }
        }
    }

    changePeriod(event) {
        this.state.period = event.currentTarget.value;
        return this.loadProgress();
    }

    changeExercise(event) {
        this.state.exerciseId = event.currentTarget.value;
        return this.loadProgress();
    }

    charts = [
        {
            key: "exercise_weight",
            title: _t("Carga por ejercicio"),
            unit: "kg",
            palette: chartPalette("#FCBB00", "#956500"),
        },
        {
            key: "body_weight",
            title: _t("Peso corporal"),
            unit: "kg",
            palette: chartPalette("#13D2C3", "#00897D"),
        },
        {
            key: "body_fat",
            title: _t("Grasa corporal"),
            unit: "%",
            palette: chartPalette("#028182", "#028182", "#54ACB1"),
        },
        {
            key: "resting_heart_rate",
            title: _t("Frecuencia cardiaca en reposo"),
            unit: _t("ppm"),
            palette: chartPalette("#A74A8E", "#A74A8E", "#D98BC6"),
        },
    ];
}

registry.category("actions").add(
    "fitjourney_statistics.progress_dashboard",
    ProgressDashboard
);
