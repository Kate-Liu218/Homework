"""PoseGuard — run with streamlit run system/app/app.py from the repo root."""

from html import escape
import logging
from pathlib import Path
import sys

import cv2
import streamlit as st

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from system.app.detection import detect, is_urfd
from system.app.skeleton import render_overlay
from system.app.video_io import prepare_preview, video_path
from system.app.views import heading, result_view, topbar


def clear_preview():
    for key in ("preview", "result", "threshold", "problem", "overlay", "prediction_error", "run_prediction"):
        st.session_state.pop(key, None)


def reset(demo=False):
    clear_preview()
    st.session_state.demo = demo
    st.session_state.serial += 1


def request_prediction():
    st.session_state.run_prediction = True


def run_detection(name, data):
    state = st.session_state
    for key in ("result", "threshold", "prediction_error", "overlay"):
        state.pop(key, None)
    try:
        with st.spinner("正在提取人体姿态并分析跌倒概率…"):
            with video_path(name, data) as path:
                result, threshold = detect(path, state.preview, name)
        state.result = result
        state.threshold = threshold
    except ValueError as exc:
        state.prediction_error = f"无法完成检测。{exc}"
    except FileNotFoundError:
        state.prediction_error = "缺少模型文件，请检查随机森林和 MediaPipe 姿态模型。"
    except ImportError:
        state.prediction_error = "无法导入推理模块，请按 requirements.txt 安装项目依赖。"
    except Exception:
        logging.exception("Video prediction failed")
        state.prediction_error = "模型推理失败，请检查运行日志、模型文件及依赖版本。"


def show_prediction():
    state = st.session_state
    ready = "preview" in state
    result = state.get("result")
    status = f'{len(result["times"])} 个窗口' if result else ("待检测" if ready else "等待视频")
    heading("pulse", "检测结果", status)
    if "prediction_error" in state:
        st.error(state.prediction_error)
    else:
        result_view(result, ready, state.get("threshold"))
    if result and 0.0 in result["probs"]:
        st.caption("姿态不足的窗口以 0 占位，不参与报警。")
    st.button("重新检测" if result else "开始检测", type="primary",
              icon=":material/play_arrow:", disabled=not ready, width="stretch",
              on_click=request_prediction)
    st.html('<div class="notice">检测结果仅供课程演示，请结合原视频核对。</div>')


def show_video(name, data, controls):
    state = st.session_state
    info = state.preview
    with controls:
        enabled = "result" in state and st.toggle(
            "骨架叠加", value=True, key=f"pose{state.serial}"
        )
    if enabled and "overlay" not in state:
        bar = st.progress(0.0, text="正在逐帧绘制骨架…")
        try:
            with video_path(name, data) as path:
                points = state.result["keypoints"]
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
    if is_urfd(name, info):
        st.caption("URFD 双画面 · 仅分析右侧彩色视频，时间轴与原片一致。")
    if overlay and overlay.mismatch:
        st.warning("关键点和视频帧数不同，按帧序号匹配，缺失帧保留原画面。")
    if overlay and overlay.drawn:
        st.html(f'<div class="pose-key"><span>左侧</span><span>右侧</span>'
                f'<small>模型骨架 · 已绘制 {overlay.drawn}/{overlay.frames} 帧</small></div>')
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
            st.html('<h1>视频分析</h1><div class="sub">上传单人视频，检测跌倒并查看骨架和概率曲线。</div>')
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
                if state.pop("run_prediction", False):
                    run_detection(name, data)
                show_video(name, data, controls)
        else:
            st.html('<div class="upload-hint">建议使用固定机位拍摄，保持单人全身入镜。</div>')

    with right, st.container(key="prediction", border=True):
        show_prediction()

    st.html('<div class="foot">视频由本地服务处理，临时文件用后删除。<span>课程演示 · 仅供学习</span></div>')


if __name__ == "__main__":
    main()
