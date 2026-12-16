"""PoseGuard — run with streamlit run system/app/app.py from the repo root."""

from html import escape
from pathlib import Path
import sys

import cv2
import streamlit as st

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from system.app.mock_predict import predict_video
from system.app.video_io import prepare_preview, video_path
from system.app.views import heading, result_view, topbar


def clear_preview():
    for key in ("preview", "result", "problem"):
        st.session_state.pop(key, None)


def reset(demo=False):
    clear_preview()
    st.session_state.demo = demo
    st.session_state.serial += 1


def main():
    st.set_page_config(page_title="PoseGuard · 跌倒检测系统", page_icon=":material/monitor_heart:", layout="wide")
    st.html(HERE / "style.css")
    state = st.session_state
    state.setdefault("serial", 0)
    state.setdefault("demo", False)
    topbar()
    with st.container(key="intro", horizontal=True, vertical_alignment="center"):
        with st.container(gap=None):
            st.html('<h1>视频分析</h1><div class="sub">上传单人视频，预览画面并查看模拟预测结果。</div>')
        if not state.demo:
            st.button("载入示例视频", icon=":material/movie:", on_click=reset, args=(True,))

    left, right = st.columns([1.52, 1], gap="medium")
    with left, st.container(key="media", border=True):
        heading("video", "视频预览", "示例视频" if state.demo else "")
        if state.demo:
            name = "walk.mp4"
            data = (HERE.parent / "demo" / name).read_bytes()
        else:
            widget = f"clip{state.serial}"
            occupied = state.get(widget) is not None
            with st.container(key="occupied" if occupied else "drop"):
                upload = st.file_uploader("选择视频文件", type=["mp4", "avi"],
                                          key=widget, on_change=clear_preview,
                                          label_visibility="collapsed")
            name, data = (upload.name, upload.getvalue()) if upload else ("", None)

        if data is not None:
            if "preview" not in state and "problem" not in state:
                try:
                    with st.spinner("正在准备视频预览…"):
                        state.preview = prepare_preview(name, data)
                except ValueError as exc:
                    state.problem = str(exc)
                except (OSError, cv2.error):
                    state.problem = "视频解码失败，请尝试其他文件。"
            if "problem" in state:
                st.error(state.problem)
            else:
                info = state.preview
                if info.webm is None:
                    st.video(data)
                else:
                    st.video(info.webm, format="video/webm")
                label = "步行示例.mp4" if state.demo else escape(name)
                note = " · 静音转码预览" if info.webm else ""
                st.html(f'<div class="file"><strong>{label}</strong><span>'
                        f'{info.width} × {info.height} · {info.frames/info.fps:.1f} 秒 · '
                        f'{info.fps:.1f} fps{note}</span></div>')
            st.button("更换视频", icon=":material/swap_horiz:", on_click=reset, width="stretch")
        else:
            st.html('<div class="upload-hint">建议使用固定机位拍摄，保持单人全身入镜。</div>')

    with right, st.container(key="prediction", border=True):
        ready = "preview" in state
        done = "result" in state
        heading("pulse", "预测结果", "已完成" if done else "待预测" if ready else "等待视频")
        result_view(state.get("result"), ready)
        if st.button("重新模拟预测" if done else "运行模拟预测", type="primary",
                     icon=":material/play_arrow:", disabled=not ready, width="stretch"):
            try:
                with video_path(name, data) as path:
                    state.result = predict_video(str(path))
            except (OSError, ValueError, RuntimeError, cv2.error):
                state.pop("result", None)
                st.error("模拟预测未完成，请重新选择视频后再试。")
            else:
                st.rerun()
        st.html('<div class="notice">模拟接口返回固定数据，结果与视频内容无关。</div>')

    st.html('<div class="foot">视频由本地服务处理，临时文件用后删除。<span>课程演示 · 仅供学习</span></div>')


if __name__ == "__main__":
    main()
