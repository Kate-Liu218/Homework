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

from system.app.mock_predict import MOCK_THRESHOLD, normal_demo, predict_video
from system.app.probability import validate_result
from system.app.skeleton import render_overlay
from system.app.video_io import prepare_preview, video_path
from system.app.views import heading, result_view, topbar


def clear_preview():
    for key in ("preview", "result", "problem", "overlay", "prediction_error", "run_prediction"):
        st.session_state.pop(key, None)


def reset(demo=False):
    clear_preview()
    st.session_state.demo = demo
    st.session_state.serial += 1


def request_prediction():
    st.session_state.run_prediction = True


def show_prediction(name, data):
    state = st.session_state
    ready = "preview" in state
    with st.container(horizontal=True, vertical_alignment="center"):
        with st.container():
            heading("pulse", "预测结果", "" if ready else "等待视频")
        if ready:
            scenario = st.segmented_control(
                "模拟场景", ["跌倒模拟", "正常模拟"], default="跌倒模拟",
                required=True, key=f"scenario{state.serial}", label_visibility="collapsed",
                on_change=request_prediction,
            )
    if ready and state.pop("run_prediction", False):
        state.pop("result", None)
        state.pop("prediction_error", None)
        predictor = normal_demo if scenario == "正常模拟" else predict_video
        try:
            with video_path(name, data) as path:
                result = predictor(str(path))
            validate_result(result)
            state.result = result
        except ValueError as exc:
            state.prediction_error = f"无法显示预测结果。{exc}"
        except (OSError, RuntimeError, cv2.error):
            state.prediction_error = "模拟预测未完成，请重试或更换视频。"

    if "prediction_error" in state:
        st.error(state.prediction_error)
    else:
        result_view(state.get("result"), ready, MOCK_THRESHOLD)
    st.button("重新模拟预测" if "result" in state else "运行模拟预测", type="primary",
              icon=":material/play_arrow:", disabled=not ready, width="stretch",
              on_click=request_prediction)
    st.html('<div class="notice">模拟结果仅用于演示，与视频中的实际动作无关。</div>')


def show_video(name, data, controls):
    state = st.session_state
    info = state.preview
    with controls:
        enabled = st.toggle("骨架叠加", value=state.demo, key=f"pose{state.serial}")
    if enabled and "overlay" not in state:
        bar = st.progress(0.0, text="正在逐帧绘制骨架…")
        try:
            with video_path(name, data) as path:
                # Fixed mock coordinates only match walk.mp4, never arbitrary uploads.
                points = predict_video(str(path))["keypoints"] if state.demo else None
                state.overlay = render_overlay(path, info, points, bar.progress)
        except ValueError as exc:
            st.warning(str(exc))
        except (OSError, RuntimeError, ImportError, cv2.error):
            st.warning("骨架生成失败，已保留原视频预览。请检查模型及视频编码。")
        finally:
            bar.empty()

    overlay = state.get("overlay") if enabled else None
    if overlay and overlay.drawn:
        st.video(overlay.webm, format="video/webm")
    else:
        if overlay:
            st.info("没有可绘制的关节连线，正在显示原视频。")
        if info.webm is None:
            st.video(data)
        else:
            st.video(info.webm, format="video/webm")
    label = "步行示例.mp4" if state.demo else escape(name)
    note = " · 静音预览" if info.webm or (overlay and overlay.drawn) else ""
    st.html(f'<div class="file"><strong>{label}</strong><span>'
            f'{info.width} × {info.height} · {info.frames/info.fps:.1f} 秒 · '
            f'{info.fps:.1f} fps{note}</span></div>')
    if overlay and overlay.mismatch:
        st.warning("关键点和视频帧数不同，按帧序号匹配，缺失帧保留原画面。")
    if overlay and overlay.drawn:
        source = "示例坐标" if state.demo else "本机姿态估计"
        st.html(f'<div class="pose-key"><span>左侧</span><span>右侧</span>'
                f'<small>{source} · 已绘制 {overlay.drawn}/{overlay.frames} 帧</small></div>')
        with st.container(horizontal=True):
            st.button("更换视频", icon=":material/swap_horiz:", on_click=reset, width="stretch")
            st.download_button("下载骨架视频", overlay.webm, file_name="pose.webm",
                               mime="video/webm", icon=":material/download:", width="stretch",
                               on_click="ignore")
    else:
        st.button("更换视频", icon=":material/swap_horiz:", on_click=reset, width="stretch")


def main():
    st.set_page_config(page_title="PoseGuard · 跌倒检测系统", page_icon=":material/monitor_heart:", layout="wide")
    st.html(HERE / "style.css")
    state = st.session_state
    state.setdefault("serial", 0)
    state.setdefault("demo", False)
    topbar()
    with st.container(key="intro", horizontal=True, vertical_alignment="center"):
        with st.container(gap=None):
            st.html('<h1>视频分析</h1><div class="sub">上传单人视频，查看人体骨架并体验模拟跌倒预测。</div>')
        if not state.demo:
            st.button("载入示例视频", icon=":material/movie:", on_click=reset, args=(True,))

    left, right = st.columns([1.52, 1], gap="medium")
    with left, st.container(key="media", border=True):
        with st.container(horizontal=True, vertical_alignment="center"):
            with st.container():
                heading("video", "视频预览", "")
            controls = st.container(width="content")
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
                st.button("更换视频", icon=":material/swap_horiz:", on_click=reset, width="stretch")
            else:
                show_video(name, data, controls)
        else:
            st.html('<div class="upload-hint">建议使用固定机位拍摄，保持单人全身入镜。</div>')

    with right, st.container(key="prediction", border=True):
        show_prediction(name, data)

    st.html('<div class="foot">视频由本地服务处理，临时文件用后删除。<span>课程演示 · 仅供学习</span></div>')


if __name__ == "__main__":
    main()
