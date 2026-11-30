import {
  ResponsiveContainer,
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
} from "recharts";

const PHASE_META = {
  on: {
    label: "On window",
    color: "#c98b4a",
  },
  post: {
    label: "Post-window",
    color: "#4f8f9d",
  },
  baseline: {
    label: "Baseline",
    color: "#7d8580",
  },
};

function formatDate(value) {
  if (!value) return "";

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return String(value).slice(5, 10);
  }

  return date.toLocaleDateString("en-IN", {
    day: "2-digit",
    month: "short",
  });
}

function getPhaseMeta(phase) {
  return PHASE_META[phase] || PHASE_META.baseline;
}

/* -------------------------------------------------------
   CUSTOM TOOLTIP
------------------------------------------------------- */

function ChartTooltip({ active, payload, label, metric }) {
  if (!active || !payload?.length) return null;

  const item = payload[0]?.payload;
  const phase = getPhaseMeta(item?.phase);

  return (
    <div className="chart-tooltip">
      <div className="chart-tooltip-date">{label}</div>

      <div className="chart-tooltip-value">
        <strong>{payload[0].value}</strong>
        <span>/10</span>
      </div>

      <div className="chart-tooltip-phase">
        <span
          className="chart-tooltip-dot"
          style={{ backgroundColor: phase.color }}
        />
        {phase.label}
      </div>
    </div>
  );
}

/* -------------------------------------------------------
   PHASE LEGEND
------------------------------------------------------- */

export function PhaseLegend() {
  return (
    <div className="phase-legend">
      {Object.entries(PHASE_META).map(([key, phase]) => (
        <div className="phase-legend-item" key={key}>
          <span
            className="phase-legend-dot"
            style={{ backgroundColor: phase.color }}
          />
          <span>{phase.label}</span>
        </div>
      ))}
    </div>
  );
}

/* -------------------------------------------------------
   CHECK-IN CHART
------------------------------------------------------- */

export function CheckInChart({ data = [], metric = "energy" }) {
  if (!data.length) {
    return (
      <div className="chart-empty">
        No check-in data available.
      </div>
    );
  }

  const chartData = data.map((item) => ({
    ...item,
    displayDate: formatDate(item.day),
    metricValue:
      item[metric] !== undefined && item[metric] !== null
        ? Number(item[metric])
        : null,
  }));

  return (
    <div className="chart-wrapper">
      <ResponsiveContainer width="100%" height={290}>
        <LineChart
          data={chartData}
          margin={{
            top: 18,
            right: 12,
            left: 4,
            bottom: 4,
          }}
        >
          <CartesianGrid
            stroke="#e9e4db"
            strokeDasharray="2 4"
            vertical={false}
          />

          <XAxis
            dataKey="displayDate"
            tick={{
              fontSize: 10,
              fill: "#89918c",
            }}
            tickLine={false}
            axisLine={false}
            minTickGap={28}
          />

          <YAxis
            domain={[0, 10]}
            ticks={[0, 2, 4, 6, 8, 10]}
            tick={{
              fontSize: 10,
              fill: "#89918c",
            }}
            tickLine={false}
            axisLine={false}
            width={28}
          />

          <Tooltip
            cursor={{
              stroke: "#ded8ce",
              strokeWidth: 1,
              strokeDasharray: "3 3",
            }}
            content={
              <ChartTooltip
                metric={metric}
              />
            }
          />

          <Line
            type="monotone"
            dataKey="metricValue"
            name={metric}
            stroke="#26332f"
            strokeWidth={2}
            dot={(props) => {
              const { cx, cy, payload } = props;
              const phase = getPhaseMeta(payload.phase);

              return (
                <circle
                  cx={cx}
                  cy={cy}
                  r={4.5}
                  fill={phase.color}
                  stroke="#fffdf9"
                  strokeWidth={2}
                />
              );
            }}
            activeDot={{
              r: 7,
              stroke: "#fffdf9",
              strokeWidth: 2,
            }}
            connectNulls
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

/* -------------------------------------------------------
   BIOMARKER CHART
------------------------------------------------------- */

export function BiomarkerChart({ rows = [] }) {
  if (!rows.length) {
    return (
      <div className="chart-empty">
        No biomarker data available.
      </div>
    );
  }

  const chartData = rows.map((item) => ({
    ...item,
    displayDate: formatDate(item.measured_on),
    numericValue: Number(item.value),
  }));

  return (
    <div className="chart-wrapper">
      <ResponsiveContainer width="100%" height={290}>
        <LineChart
          data={chartData}
          margin={{
            top: 18,
            right: 12,
            left: 4,
            bottom: 4,
          }}
        >
          <CartesianGrid
            stroke="#e9e4db"
            strokeDasharray="2 4"
            vertical={false}
          />

          <XAxis
            dataKey="displayDate"
            tick={{
              fontSize: 10,
              fill: "#89918c",
            }}
            tickLine={false}
            axisLine={false}
            minTickGap={28}
          />

          <YAxis
            tick={{
              fontSize: 10,
              fill: "#89918c",
            }}
            tickLine={false}
            axisLine={false}
            width={35}
          />

          <Tooltip
            cursor={{
              stroke: "#ded8ce",
              strokeWidth: 1,
              strokeDasharray: "3 3",
            }}
            contentStyle={{
              borderRadius: "10px",
              border: "1px solid #ded8ce",
              boxShadow: "0 12px 30px rgba(38, 51, 47, 0.08)",
              background: "#fffdf9",
              padding: "10px 12px",
            }}
            formatter={(value) => [
              value,
              rows[0]?.unit || "Value",
            ]}
            labelFormatter={(label) => label}
          />

          <Line
            type="linear"
            dataKey="numericValue"
            name={rows[0]?.name || "Biomarker"}
            stroke="#26332f"
            strokeWidth={2}
            dot={(props) => {
              const { cx, cy, payload } = props;
              const phase = getPhaseMeta(payload.phase);

              return (
                <circle
                  cx={cx}
                  cy={cy}
                  r={5}
                  fill={phase.color}
                  stroke="#fffdf9"
                  strokeWidth={2}
                />
              );
            }}
            activeDot={{
              r: 7,
              stroke: "#fffdf9",
              strokeWidth: 2,
            }}
            connectNulls
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}