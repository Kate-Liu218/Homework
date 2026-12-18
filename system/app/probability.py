"""Validate prediction fields before rendering an alert or its time axis."""

from math import isfinite
from numbers import Real

import altair as alt


def _number(value):
    return isinstance(value, Real) and not isinstance(value, bool) and isfinite(value)


def validate_result(result):
    """Respect the predictor's decision; never infer a timestamp from the peak."""
    if not isinstance(result, dict) or not {"times", "probs", "is_fall", "fall_time"} <= result.keys():
        raise ValueError("缺少预测字段。")
    times, probs = result["times"], result["probs"]
    if not isinstance(times, list) or not isinstance(probs, list) or len(times) != len(probs):
        raise ValueError("窗口时刻与概率数量不一致。")
    if not times:
        raise ValueError("没有可用的预测窗口。")
    if (not all(_number(t) and t >= 0 for t in times)
            or any(b <= a for a, b in zip(times, times[1:]))):
        raise ValueError("窗口时刻必须非负且严格递增。")
    if not all(_number(p) and 0 <= p <= 1 for p in probs):
        raise ValueError("跌倒概率必须在 0 到 1 之间。")
    decision, first = result["is_fall"], result["fall_time"]
    if not isinstance(decision, bool):
        raise ValueError("缺少有效的跌倒判定。")
    if decision and (not _number(first) or first < 0):
        raise ValueError("缺少有效的首次跌倒时刻。")
    if not decision and first is not None:
        raise ValueError("未跌倒结果不应包含首次跌倒时刻。")


def probability_chart(result, threshold):
    """Plot actual window times. The threshold is a guide, not a second classifier."""
    times, probs = result["times"], result["probs"]
    first = result["fall_time"]
    rows = [{"time": t, "prob": p} for t, p in zip(times, probs)]
    start = min(times[0], first) if first is not None else times[0]
    end = max(times[-1], first) if first is not None else times[-1]
    if start == end:
        start, end = max(0, start - 0.5), end + 0.5

    x = alt.X("time:Q", scale=alt.Scale(domain=[start, end], nice=False),
              axis=alt.Axis(title=None, tickCount=5, labelExpr="datum.label + 's'",
                            grid=False, labelOverlap=True))
    # Reserve a narrow band above 100% for the time label, outside the data.
    y = alt.Y("prob:Q", scale=alt.Scale(domain=[0, 1.20 if first is not None else 1], nice=False),
              axis=alt.Axis(title=None, format=".0%", values=[0, .25, .50, .75, 1],
                            gridColor="#e5ebf4", gridDash=[3, 3]))
    base = alt.Chart(alt.Data(values=rows)).encode(x=x, y=y)
    blue, red = "#2865eb", "#d73542"
    fill = alt.Gradient(gradient="linear", x1=0, x2=0, y1=0, y2=1,
                        stops=[alt.GradientStop(offset=0, color="#c4daff"),
                               alt.GradientStop(offset=1, color="#f7faff")])
    guide = alt.Chart(alt.Data(values=[{"prob": threshold}])).mark_rule(
        strokeDash=[5, 4], color=red, strokeWidth=1.4).encode(y=y)
    layers = [base.mark_area(color=fill, opacity=.8), guide,
              base.mark_line(color=blue, strokeWidth=2.5)]
    if first is not None:
        marker = alt.Chart(alt.Data(values=[{"time": first}])).encode(x=x)
        layers.append(marker.mark_rule(color=red, strokeDash=[3, 3], strokeWidth=1.4)
                      .encode(y=alt.YDatum(1), y2=alt.Y2Datum(0)))
        fraction = (first - start) / (end - start)
        align = "left" if fraction < .25 else "right" if fraction > .75 else "center"
        layers.append(marker.mark_text(
            text=f"首次 {first:.2f}s", color=red, fontSize=12, fontWeight="bold", align=align,
        ).encode(y=alt.value(8)))
    hover = alt.selection_point(fields=["time"], nearest=True, on="pointerover",
                                clear="pointerout", empty=False)
    dots = base.mark_circle(stroke="white", strokeWidth=1.4, opacity=1).encode(
        color=alt.condition(alt.datum.time == first, alt.value(red), alt.value(blue))
        if first is not None else alt.value(blue),
        size=alt.condition(hover, alt.value(125), alt.value(47 if len(rows) <= 40 else 10)),
        tooltip=[alt.Tooltip("time:Q", title="时间（秒）", format=".2f"),
                 alt.Tooltip("prob:Q", title="跌倒概率", format=".1%")],
    ).add_params(hover)
    return (alt.layer(*layers, dots).properties(height=174)
            .configure_view(stroke=None)
            .configure_axis(domain=False, ticks=False, labelPadding=7, labelFontSize=11,
                            labelColor="#62738e"))
