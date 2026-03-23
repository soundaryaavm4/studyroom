import contextlib
import socket
import threading

import streamlit as st
from werkzeug.serving import make_server

from app import app as flask_app  # noqa: E402


def _pick_free_port() -> int:
    with contextlib.closing(socket.socket(socket.AF_INET, socket.SOCK_STREAM)) as sock:
        sock.bind(("127.0.0.1", 0))
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        return int(sock.getsockname()[1])


@st.cache_resource
def _start_flask_server():
    port = _pick_free_port()
    server = make_server("127.0.0.1", port, flask_app)
    thread = threading.Thread(target=server.serve_forever, name="flask-server", daemon=True)
    thread.start()
    return server, thread, f"http://127.0.0.1:{port}"


st.set_page_config(page_title="CourseFlow", layout="wide", initial_sidebar_state="collapsed")

# Keep Streamlit chrome out of the way so the embedded UI looks the same.
st.markdown(
    """
    <style>
      #MainMenu { visibility: hidden; }
      header { visibility: hidden; }
      footer { visibility: hidden; }
      .block-container { padding-top: 0.5rem; padding-bottom: 0.5rem; }
      div[data-testid="stToolbar"] { visibility: hidden; height: 0px; position: fixed; }
    </style>
    """,
    unsafe_allow_html=True,
)

server, _thread, base_url = _start_flask_server()

st.components.v1.iframe(base_url + "/", height=900, scrolling=True)

