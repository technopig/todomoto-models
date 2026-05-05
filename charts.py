import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from models import PayResult


def bar_all_models(
    results: list[PayResult], distributable: float, total_revenue: float
) -> go.Figure:
    """Grouped bar chart comparing all models for the current scenario."""
    # Collect data
    mechanic_names = list(results[0].pays.keys())
    models = [r.model_name for r in results]

    fig = go.Figure()

    # One trace per model
    for model_idx, result in enumerate(results):
        values = [result.pays[name] for name in mechanic_names]
        fig.add_trace(
            go.Bar(
                name=result.model_name,
                x=mechanic_names,
                y=values,
                text=[f"${v:.0f}" for v in values],
                textposition="auto",
            )
        )

    # Add a reference line for equal split
    equal_split = distributable / 3
    fig.add_hline(
        y=equal_split,
        line_dash="dash",
        line_color="gray",
        annotation_text="Equal Split",
        annotation_position="right",
    )

    fig.update_layout(
        barmode="group",
        template="plotly_white",
        title="Pay Comparison Across All Models",
        xaxis_title="Mechanic",
        yaxis_title="Weekly Pay ($)",
        height=500,
        hovermode="x unified",
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.2, xanchor="center", x=0.5),
    )

    fig.update_yaxes(zeroline=True, zerolinewidth=1, zerolinecolor="lightgray")

    return fig


def line_junior_risk(
    data: list[dict], min_acceptable_pay: float
) -> go.Figure:
    """Line chart showing junior pay as job complexity varies."""
    # data is a list of dicts: {"complexity_pct": X, "Model A": Y, "Model B": Y, ...}

    complexity_values = [d["complexity_pct"] for d in data]
    fig = go.Figure()

    model_names = [k for k in data[0].keys() if k != "complexity_pct"]

    for model_name in sorted(model_names):
        values = [d[model_name] for d in data]
        fig.add_trace(
            go.Scatter(
                x=complexity_values,
                y=values,
                mode="lines+markers",
                name=model_name,
                hovertemplate="%{x:.0f}% complex → $%{y:.0f}<extra></extra>",
            )
        )

    # Add safety floor band
    fig.add_hline(
        y=min_acceptable_pay,
        line_dash="dash",
        line_color="red",
        annotation_text=f"Safety Floor: ${min_acceptable_pay:.0f}",
        annotation_position="right",
    )

    fig.update_layout(
        template="plotly_white",
        title="Junior Mechanic Pay vs. Job Complexity",
        xaxis_title="% Complex Jobs (0 = all easy, 100 = all complex)",
        yaxis_title="Junior's Weekly Pay ($)",
        height=450,
        hovermode="x unified",
        xaxis=dict(range=[0, 100]),
    )

    return fig


def heatmap_scenario_grid(results_df: pd.DataFrame) -> go.Figure:
    """Heatmap of pay across scenarios and models."""
    fig = go.Figure(
        data=go.Heatmap(
            z=results_df.values,
            x=results_df.columns,
            y=results_df.index,
            colorscale="Viridis",
            text=results_df.values.astype(int),
            texttemplate="$%{text}",
            textfont={"size": 10},
            hovertemplate="%{y} — %{x}: $%{z:.0f}<extra></extra>",
        )
    )

    fig.update_layout(
        template="plotly_white",
        title="Pay Comparison: All Scenarios × All Models",
        xaxis_title="Mechanic & Model",
        yaxis_title="Scenario",
        height=600,
        xaxis=dict(tickangle=-45),
    )

    return fig


def bar_scenario_grid(
    all_results: dict[str, list[PayResult]], mechanic_names: list[str]
) -> go.Figure:
    """Grouped bar chart with subplots, one per mechanic."""
    scenarios = list(all_results.keys())
    models = [r.model_name for r in all_results[scenarios[0]]]

    fig = make_subplots(
        rows=len(mechanic_names),
        cols=1,
        subplot_titles=mechanic_names,
        shared_xaxes=True,
        vertical_spacing=0.08,
    )

    for row, mechanic in enumerate(mechanic_names, 1):
        for model_idx, model_name in enumerate(models):
            scenario_pays = []
            for scenario in scenarios:
                result = next(
                    r for r in all_results[scenario] if r.model_name == model_name
                )
                scenario_pays.append(result.pays[mechanic])

            fig.add_trace(
                go.Bar(
                    x=scenarios,
                    y=scenario_pays,
                    name=model_name,
                    showlegend=(row == 1),
                    text=[f"${v:.0f}" for v in scenario_pays],
                    textposition="auto",
                ),
                row=row,
                col=1,
            )

    fig.update_yaxes(title_text="Pay ($)", row=len(mechanic_names), col=1)
    fig.update_xaxes(title_text="Scenario", row=len(mechanic_names), col=1)

    fig.update_layout(
        template="plotly_white",
        title="Pay by Scenario and Model (Grouped View)",
        height=600,
        barmode="group",
        hovermode="x unified",
    )

    return fig
