import Plotly from "plotly.js-dist-min";
import createPlotlyComponent from "react-plotly.js/factory";
import type { PlotlyFigure } from "../api/types";

const Plot = createPlotlyComponent(Plotly);

export function PlotlyChart({ figure }: { figure: PlotlyFigure }) {
  return (
    <Plot
      data={figure.data as never}
      layout={{
        ...figure.layout,
        autosize: true,
        margin: { t: 40, r: 20, b: 40, l: 50 },
      }}
      useResizeHandler
      style={{ width: "100%", height: "360px" }}
      config={{ responsive: true, displaylogo: false }}
    />
  );
}
