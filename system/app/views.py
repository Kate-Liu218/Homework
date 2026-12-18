"""Small, non-interactive presentation elements for the Streamlit page."""

from base64 import b64encode

import streamlit as st


ICONS = {
    "video": '<rect x="2" y="5" width="14" height="14" rx="3"/><path d="m16 10 6-3v10l-6-3"/>',
    "pulse": '<path d="M2 12h5l3-9 4 18 3-9h5"/>',
    "logo": '<path d="M8 3H4v4m12-4h4v4M4 17v4h4m12-4v4h-4M7 10l5 2 5-2m-8 7 3-5 3 5"/><circle cx="12" cy="7.5" r="1.5" fill="currentColor"/>',
}


def svg_image(svg, alt=""):
    # Streamlit sanitizes inline SVG. Embed our drawings as static images.
    svg = svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
    encoded = b64encode(svg.encode()).decode("ascii")
    return f'<img src="data:image/svg+xml;base64,{encoded}" alt="{alt}">'


def icon(name):
    color = "white" if name == "logo" else "#2964ed"
    return svg_image(f'<svg width="23" height="23" viewBox="0 0 24 24" fill="none" '
                     f'color="{color}" stroke="{color}" stroke-width="1.9" stroke-linecap="round" '
                     f'stroke-linejoin="round">{ICONS[name]}</svg>')


def topbar():
    with st.container(key="top", horizontal=True, vertical_alignment="center"):
        with st.container():
            st.html(f'<div class="brand"><i>{icon("logo")}</i>PoseGuard'
                    '<span>跌倒检测系统</span><small>模拟模式</small></div>')
        with st.popover("使用说明", icon=":material/help_outline:"):
            st.markdown("""**如何使用**

1. 选择 MP4、AVI 文件，或载入自制步行示例。
2. 播放预览，确认画面完整。部分视频会转为静音 WebM。
3. 打开「骨架叠加」对照原画，点击「下载骨架视频」保存静音 WebM。示例使用动画坐标，上传视频使用本机 MediaPipe，缺失帧保留原画。
4. 点击「运行模拟预测」查看固定的模拟结果。
5. 点击「更换视频」清除当前结果并重新上传。

模拟接口对所有输入返回同一组数据，不能用于实际判断跌倒。""")


def heading(kind, title, status):
    badge = f'<span>{status}</span>' if status else ""
    st.html(f'<div class="heading">{icon(kind)}<b>{title}</b>{badge}</div>')


def result_view(result, ready):
    if result is None:
        label = "视频已就绪" if ready else "等待上传视频"
        help_text = "点击下方按钮查看模拟结果" if ready else "上传后可运行模拟预测"
        monitor = svg_image("""
          <svg viewBox="0 0 160 110" width="146" fill="none" aria-hidden="true">
            <circle cx="80" cy="55" r="53" fill="#f3f7ff"/>
            <circle cx="80" cy="55" r="41" stroke="#d6e4ff" stroke-dasharray="3 4"/>
            <rect x="30" y="22" width="100" height="68" rx="12" fill="#e2ebff"/>
            <rect x="30" y="18" width="100" height="68" rx="12" fill="white" stroke="#b1caff" stroke-width="2"/>
            <path d="M47 67h66M47 39h66M47 53h66" stroke="#e6eeff"/>
            <path d="M17 56h43l8-12 11 24 9-33 10 21h45" stroke="#6898fa" stroke-width="3" stroke-linejoin="round"/>
            <circle cx="17" cy="56" r="3" fill="#6898fa"/><circle cx="143" cy="56" r="3" fill="#6898fa"/>
          </svg>""")
        st.html(f'<div class="waiting">{monitor}<b>{label}</b><span>{help_text}</span></div>')
        return

    times, probs = result["times"], result["probs"]
    event = "检测到跌倒" if result["is_fall"] else "未检测到跌倒"
    when = "—" if result["fall_time"] is None else f'{result["fall_time"]:.2f} 秒'
    points = " ".join(f"{300*(t-times[0])/(times[-1]-times[0]):.2f},{77-72*p:.2f}"
                      for t, p in zip(times, probs))
    graph = svg_image(f"""
      <svg viewBox="0 0 300 80" preserveAspectRatio="none" width="100%" height="88" role="img" aria-label="模拟概率随时间变化">
        <defs><linearGradient id="area" x1="0" y1="0" x2="0" y2="1">
          <stop stop-color="#4984ff" stop-opacity=".27"/><stop offset="1" stop-color="#4984ff" stop-opacity=".02"/>
        </linearGradient></defs>
        <path d="M0 5H300 M0 41H300 M0 77H300" stroke="#e6edfa" stroke-dasharray="4 3"/>
        <polygon points="0,77 {points} 300,77" fill="url(#area)"/>
        <polyline points="{points}" fill="none" stroke="#326dff" stroke-width="2.5" stroke-linejoin="round"/>
      </svg>""", "模拟概率随时间变化")
    st.html(f"""
    <div class="summary">
      <div class="verdict"><span>模拟判定</span><strong>{event}</strong></div>
      <div class="numbers">
        <div>首次跌倒时刻<b>{when}</b></div><div>峰值概率<b>{max(probs):.0%}</b></div>
      </div>
      <div class="chart">模拟跌倒概率<span>{len(times)} 个时间窗口</span></div>
      {graph}
      <div class="ticks">{times[0]:.2f} 秒<span>{times[-1]:.2f} 秒</span></div>
    </div>""")
