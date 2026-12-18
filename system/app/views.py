"""Small, non-interactive presentation elements for the Streamlit page."""

from base64 import b64encode

import streamlit as st

from system.app.probability import probability_chart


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
                    '<span>跌倒检测系统</span><small>本地模型</small></div>')
        with st.popover("使用说明", icon=":material/help_outline:"):
            st.markdown("""**如何使用**

1. 选择 MP4、AVI 文件，或载入自制步行示例。
2. 播放预览，确认画面完整。部分视频会转为静音 WebM。
3. 点击「开始检测」。模型分析原始视频，每 30 帧为一个窗口，每次前进 5 帧。请至少上传 30 帧。
4. 检测完成后可切换骨架或下载静音骨架视频。缺失姿态的帧保留原画。
5. 红色横虚线表示模型阈值，竖线标出首次报警窗口的中心时刻。悬停查看各窗口概率。部分窗口无法评分时接口用 0 占位。
6. 点击「更换视频」清除结果并重新上传。

自制动画仅用于演示操作。远景、遮挡和多人入镜都可能导致误判。""")


def heading(kind, title, status):
    badge = f'<span>{status}</span>' if status else ""
    st.html(f'<div class="heading">{icon(kind)}<b>{title}</b>{badge}</div>')


def result_view(result, ready, threshold):
    if result is None:
        label = "视频已就绪" if ready else "等待上传视频"
        help_text = "点击下方按钮分析视频并生成骨架" if ready else "上传后可开始检测"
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

    first = result["fall_time"]
    probs = result["probs"]
    alarm = result["is_fall"]
    when = f"{first:.2f} 秒" if alarm else "—"
    title = "跌倒报警" if alarm else "未检测到跌倒"
    style = "alarm" if alarm else "normal"
    role = "alert" if alarm else "status"
    glyph = ('<path d="M10.3 4a2 2 0 0 1 3.4 0l8 14a2 2 0 0 1-1.7 3H4a2 2 0 0 1-1.7-3Z"/>'
             '<path d="M12 9v4m0 4h.01"/>' if alarm else
             '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>')
    symbol = svg_image(f'<svg width="23" height="23" viewBox="0 0 24 24" fill="none" '
                       f'stroke="white" stroke-linecap="round" stroke-width="2">{glyph}</svg>')
    st.html(f"""
    <div class="summary {style}">
      <div class="verdict" role="{role}">{symbol}<strong>{title}</strong><span>随机森林</span></div>
      <div class="numbers">
        <div>首次跌倒时刻<b>{when}</b></div><div>峰值概率<b>{max(probs):.0%}</b></div>
      </div>
      <div class="chart">跌倒概率随时间变化<span>阈值 {threshold:.0%}</span></div>
    </div>""")
    st.altair_chart(probability_chart(result, threshold), theme=None, width="stretch",
                    alt=f"跌倒概率，共 {len(probs)} 个窗口，首次跌倒时刻 {when}")
