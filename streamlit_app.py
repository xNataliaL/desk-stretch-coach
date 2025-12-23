import time
import pathlib
import streamlit as st

st.set_page_config(page_title="Desk Stretch Coach", page_icon="🧘", layout="centered")
st.title("🧘 Desk Stretch Coach")
st.caption("Gentle, office-friendly routines. Not medical advice. Stop if symptoms worsen or radiate.")

# ---- Where images live ----
IMG_DIR = pathlib.Path("images")  # put your pictures in ./images

# name -> (how-to, seconds, positions, image filename)
DISC_FRIENDLY = {
    "Diaphragmatic Breathing (seated)": (
        "Sit tall, one hand on belly. Slow nose inhale, relaxed exhale.",
        40, "Seated", "breathing.png"
    ),
    "Scapular Retractions": (
        "Shoulder blades back/down; 2s hold, release.",
        45, "Seated", "scap_retract.png"
    ),
    "Hip Flexor Mini-Lunge": (
        "Short split-stance; pelvis neutral; light stretch front of hip.",
        60, "Standing", "hip_flexor_lunge.png"
    ),
    "Glute Sets": (
        "Stand or sit; squeeze glutes 3s, release.",
        45, "Seated/Standing", "glute_sets.png"
    ),
    "Standing Back Extensions": (
        "Hands on hips, gentle extension. Stop if symptoms worsen.",
        40, "Standing", "back_extension.png"
    ),
    "Calf Pumps / Ankle Circles": (
        "Light ankle mobility to promote circulation.",
        40, "Seated", "ankle_circles.png"
    ),
}

GENERAL_DESK = {
    "Upper-Trap Stretch": (
        "Ear away from shoulder; gentle, no yank.",
        40, "Seated/Standing", "upper_trap.png"
    ),
    "Doorway Pec Stretch": (
        "Forearm on frame; step through gently.",
        40, "Standing", "pec_doorway.png"
    ),
    "Wrist Extensor Stretch": (
        "Elbow straight; flex wrist with other hand.",
        35, "Seated", "wrist_extensor.png"
    ),
    "Thoracic Open-Book": (
        "Rotate upper back with knees together.",
        45, "Seated", "open_book.png"
    ),
    "Cat-Camel (gentle)": (
        "Small ranges; move with breath.",
        45, "Standing/Seated edge", "cat_camel.png"
    ),
    "Hip Flexor Stretch": (
        "Short lunge; upright torso.",
        45, "Standing", "hip_flexor_lunge.png"
    ),
    "Ankle Mobility": (
        "Heel raises or ankle circles.",
        35, "Seated/Standing", "ankle_circles.png"
    ),
}

def filter_by_position(moves: dict, pos_choice: str) -> dict:
    if pos_choice == "Seated only":
        return {k:v for k,v in moves.items() if "Seated" in v[2]}
    return moves

def routine_from(moves: dict, total_minutes: int) -> list[tuple[str, tuple]]:
    # Average ~40s per move
    avg = 40
    target = max(4, min(len(moves), (total_minutes*60)//avg))
    names = list(moves.keys())[:target]
    return [(n, moves[n]) for n in names]

def show_image_or_label(filename: str, label: str):
    path = IMG_DIR / filename
    if path.exists():
        # Works on older Streamlit versions too
        st.image(str(path))  # (you can add: , width=600 if you want it smaller)
    else:
        st.markdown(f"🖼️ *Add `{filename}` to `/images` for an illustration of {label}.*")


def run_timer(seconds: int):
    pb = st.progress(0)                 # progress bar
    big = st.empty()                    # big countdown number
    start = time.time()
    end = start + seconds
    while True:
        remaining = int(end - time.time())
        if remaining < 0:
            remaining = 0
        elapsed = seconds - remaining
        pct = 0 if seconds == 0 else int((elapsed/seconds)*100)
        pb.progress(min(pct, 100))
        big.markdown(
            f"<div style='text-align:center;font-size:48px;font-weight:700'>{remaining}s</div>",
            unsafe_allow_html=True
        )
        if remaining <= 0:
            break
        time.sleep(1)


with st.sidebar:
    mode = st.radio("Mode", ["Herniated disc–friendly", "General desk"], index=0)
    duration = st.select_slider("Total time", options=[5,10,15], value=10)
    position = st.radio("Positions", ["Seated only", "Seated + Standing"], index=1)
    st.markdown("---")
    st.caption("Disc-friendly mode avoids lumbar **flexion** and **twisting**; favor neutral spine and gentle activation.")

moves_lib = DISC_FRIENDLY if mode == "Herniated disc–friendly" else GENERAL_DESK
moves_lib = filter_by_position(moves_lib, position)
routine = routine_from(moves_lib, duration)

st.subheader("Your routine")
total_time = sum(v[1] for _, v in routine)
st.write(f"~{total_time//60} min {total_time%60:02d}s · {len(routine)} steps")

for name, (how, secs, pos, img) in routine:
    with st.expander(f"{name} — {secs}s · {pos}"):
        show_image_or_label(img, name)
        st.write(how)
        start = st.button(f"Start {name}", key=f"start_{name}")
        if start:
            run_timer(secs)
            st.success("Done ✅")

st.markdown("---")
st.caption("Stop any move that increases pain or causes radiating symptoms down the leg. When in doubt, skip and talk to a clinician/physio.")
