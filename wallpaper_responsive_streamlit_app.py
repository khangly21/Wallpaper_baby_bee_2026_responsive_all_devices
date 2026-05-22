from __future__ import annotations

import io
import zipfile
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import streamlit as st
from PIL import Image, ImageDraw, ImageFilter, ImageOps


# =========================================================
# CONFIG
# =========================================================
APP_TITLE = "Wallpaper Download Center"
APP_SUBTITLE = "Choose your device size and download a ready-to-use wallpaper."

# Put your original image here.
# Example:
# project/
#   app.py
#   assets/
#     bee_garden.jpg
SOURCE_IMAGE_PATH = Path("assets/bee_garden.jpg")

OUTPUT_FORMAT = "JPEG"  # JPEG is best for wallpaper photos. Use PNG for transparent/graphic art.
JPEG_QUALITY = 95


DeviceCategory = Literal[
    "Smartphone",
    "Desktop / Laptop",
    "Tablet",
    "Smart TV",
    "Car Screen",
    "Music Player",
    "Game Device",
    "Social / Cover",
]


@dataclass(frozen=True)
class WallpaperPreset:
    category: DeviceCategory
    name: str
    width: int
    height: int
    note: str

    @property
    def label(self) -> str:
        return f"{self.name} — {self.width}×{self.height}"

    @property
    def filename(self) -> str:
        safe = (
            self.label.lower()
            .replace(" ", "_")
            .replace("/", "-")
            .replace("—", "-")
            .replace("×", "x")
            .replace("__", "_")
        )
        return f"wallpaper_{safe}.jpg"


PRESETS: list[WallpaperPreset] = [
    # Smartphone portrait
    WallpaperPreset("Smartphone", "iPhone / Android portrait FHD+", 1080, 2400, "Common tall phone wallpaper."),
    WallpaperPreset("Smartphone", "iPhone portrait 19.5:9", 1290, 2796, "Modern large iPhone style."),
    WallpaperPreset("Smartphone", "Android QHD portrait", 1440, 3200, "High-quality Android wallpaper."),
    WallpaperPreset("Smartphone", "Phone landscape", 2400, 1080, "For horizontal phone display."),

    # Desktop / laptop
    WallpaperPreset("Desktop / Laptop", "Laptop Full HD", 1920, 1080, "Most common laptop / monitor wallpaper."),
    WallpaperPreset("Desktop / Laptop", "Laptop 16:10", 1920, 1200, "Common productivity laptop ratio."),
    WallpaperPreset("Desktop / Laptop", "QHD Monitor", 2560, 1440, "Sharp desktop display."),
    WallpaperPreset("Desktop / Laptop", "4K Desktop", 3840, 2160, "High-quality 4K monitor wallpaper."),
    WallpaperPreset("Desktop / Laptop", "Ultrawide", 3440, 1440, "Ultrawide monitor wallpaper."),

    # Tablet
    WallpaperPreset("Tablet", "Tablet portrait", 1668, 2388, "Common tablet portrait wallpaper."),
    WallpaperPreset("Tablet", "Tablet landscape", 2388, 1668, "Common tablet landscape wallpaper."),
    WallpaperPreset("Tablet", "iPad Pro style", 2048, 2732, "Large tablet portrait."),

    # Smart TV
    WallpaperPreset("Smart TV", "Smart TV Full HD", 1920, 1080, "Full HD TV wallpaper."),
    WallpaperPreset("Smart TV", "Smart TV 4K", 3840, 2160, "4K TV wallpaper."),
    WallpaperPreset("Smart TV", "Smart TV 8K", 7680, 4320, "Very large display; may take longer."),

    # Car screens
    WallpaperPreset("Car Screen", "Car screen wide", 1920, 720, "Very wide dashboard-style screen."),
    WallpaperPreset("Car Screen", "Car screen 16:9", 1280, 720, "Common car screen wallpaper."),
    WallpaperPreset("Car Screen", "Car portrait console", 1200, 1920, "Vertical car console display."),

    # Music player devices
    WallpaperPreset("Music Player", "Square album-style", 1400, 1400, "Square display or album-style background."),
    WallpaperPreset("Music Player", "Small player portrait", 720, 1280, "Small music player screen."),
    WallpaperPreset("Music Player", "Small player landscape", 1280, 720, "Landscape media player."),

    # Game devices
    WallpaperPreset("Game Device", "Handheld console", 1280, 720, "Nintendo Switch / handheld style."),
    WallpaperPreset("Game Device", "Steam Deck / handheld", 1280, 800, "16:10 handheld display."),
    WallpaperPreset("Game Device", "Console TV 4K", 3840, 2160, "Game console on 4K TV."),

    # Social / cover extras
    WallpaperPreset("Social / Cover", "YouTube thumbnail / cover", 1280, 720, "Useful for preview banners."),
    WallpaperPreset("Social / Cover", "Facebook cover style", 1640, 624, "Wide social cover."),
    WallpaperPreset("Social / Cover", "Story / Reel vertical", 1080, 1920, "Vertical story format."),
]


# =========================================================
# PAGE SETUP
# =========================================================
st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🖼️",
    layout="wide",
)

st.markdown(
    """
    <style>
        .block-container {
            max-width: 1250px;
            padding-top: 1.2rem;
            padding-bottom: 2rem;
        }
        .hero {
            padding: 1.2rem 1.4rem;
            border-radius: 1.4rem;
            background: linear-gradient(135deg, #0f172a, #1d4ed8 55%, #f59e0b);
            color: white;
            margin-bottom: 1.2rem;
        }
        .hero h1 {
            margin: 0;
            font-size: clamp(2rem, 5vw, 4.5rem);
            line-height: 1.05;
        }
        .hero p {
            margin: .5rem 0 0;
            font-size: clamp(1rem, 2vw, 1.35rem);
            opacity: .95;
        }
        .info-card {
            padding: 1rem;
            border-radius: 1rem;
            border: 1px solid #dbeafe;
            background: #f8fafc;
        }
        .small-note {
            color: #475569;
            font-size: .95rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# IMAGE PROCESSING
# =========================================================
@st.cache_data(show_spinner=False)
def load_source_image(path_str: str) -> Image.Image:
    path = Path(path_str)
    if not path.exists():
        raise FileNotFoundError(
            f"Source image not found: {path}. Create an assets folder and put your image there."
        )
    img = Image.open(path).convert("RGB")
    img = ImageOps.exif_transpose(img)
    return img


def image_to_bytes(img: Image.Image, fmt: str = OUTPUT_FORMAT) -> bytes:
    buffer = io.BytesIO()
    if fmt.upper() == "JPEG":
        img.convert("RGB").save(buffer, format="JPEG", quality=JPEG_QUALITY, optimize=True)
    else:
        img.save(buffer, format=fmt)
    return buffer.getvalue()


@st.cache_data(show_spinner=False)
def create_wallpaper_bytes(
    source_bytes: bytes,
    target_width: int,
    target_height: int,
    mode: str,
    focal_x: float,
    focal_y: float,
    blur_strength: int,
    add_overlay: bool,
    title_text: str,
) -> bytes:
    source = Image.open(io.BytesIO(source_bytes)).convert("RGB")
    wallpaper = create_wallpaper(
        source=source,
        target_width=target_width,
        target_height=target_height,
        mode=mode,
        focal_x=focal_x,
        focal_y=focal_y,
        blur_strength=blur_strength,
        add_overlay=add_overlay,
        title_text=title_text,
    )
    return image_to_bytes(wallpaper)


def crop_cover_with_focal_point(
    img: Image.Image,
    target_width: int,
    target_height: int,
    focal_x: float,
    focal_y: float,
) -> Image.Image:
    """
    Resize image to cover target size, then crop around a focal point.
    focal_x and focal_y are 0.0 to 1.0.
    """
    src_w, src_h = img.size
    target_ratio = target_width / target_height
    src_ratio = src_w / src_h

    if src_ratio > target_ratio:
        new_h = target_height
        new_w = round(new_h * src_ratio)
    else:
        new_w = target_width
        new_h = round(new_w / src_ratio)

    resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

    max_left = max(0, new_w - target_width)
    max_top = max(0, new_h - target_height)

    left = round(max_left * focal_x)
    top = round(max_top * focal_y)

    return resized.crop((left, top, left + target_width, top + target_height))


def fit_contain_with_blur_background(
    img: Image.Image,
    target_width: int,
    target_height: int,
    focal_x: float,
    focal_y: float,
    blur_strength: int,
) -> Image.Image:
    """
    Put the full image inside target size without cropping.
    Empty space is filled with a blurred cover background.
    """
    background = crop_cover_with_focal_point(
        img,
        target_width,
        target_height,
        focal_x,
        focal_y,
    ).filter(ImageFilter.GaussianBlur(radius=blur_strength))

    src_w, src_h = img.size
    scale = min(target_width / src_w, target_height / src_h)
    new_w = round(src_w * scale)
    new_h = round(src_h * scale)

    foreground = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    x = (target_width - new_w) // 2
    y = (target_height - new_h) // 2

    background.paste(foreground, (x, y))
    return background


def add_readability_overlay(img: Image.Image) -> Image.Image:
    """
    Add a subtle dark gradient at top/bottom so icons and text on devices remain visible.
    """
    w, h = img.size
    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    top_h = max(80, h // 5)
    bottom_h = max(100, h // 4)

    for y in range(top_h):
        alpha = int(75 * (1 - y / top_h))
        draw.line((0, y, w, y), fill=(0, 0, 0, alpha))

    for y in range(h - bottom_h, h):
        alpha = int(90 * ((y - (h - bottom_h)) / bottom_h))
        draw.line((0, y, w, y), fill=(0, 0, 0, alpha))

    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def add_title_text(img: Image.Image, text: str) -> Image.Image:
    if not text.strip():
        return img

    result = img.convert("RGBA")
    draw = ImageDraw.Draw(result)
    w, h = result.size

    # Use default PIL font for simplicity and Streamlit Cloud compatibility.
    # For production branding, replace with a local .ttf font.
    text = text.strip()
    margin = max(24, w // 30)
    box_h = max(70, h // 12)

    draw.rounded_rectangle(
        (margin, h - margin - box_h, w - margin, h - margin),
        radius=max(16, box_h // 4),
        fill=(15, 23, 42, 150),
    )

    draw.text(
        (margin + 24, h - margin - box_h + box_h // 3),
        text,
        fill=(255, 255, 255, 255),
    )
    return result.convert("RGB")


def create_wallpaper(
    source: Image.Image,
    target_width: int,
    target_height: int,
    mode: str,
    focal_x: float,
    focal_y: float,
    blur_strength: int,
    add_overlay: bool,
    title_text: str,
) -> Image.Image:
    if mode == "Cover crop":
        output = crop_cover_with_focal_point(
            source,
            target_width,
            target_height,
            focal_x,
            focal_y,
        )
    elif mode == "Contain + blurred background":
        output = fit_contain_with_blur_background(
            source,
            target_width,
            target_height,
            focal_x,
            focal_y,
            blur_strength,
        )
    else:
        raise ValueError(f"Unknown mode: {mode}")

    if add_overlay:
        output = add_readability_overlay(output)

    output = add_title_text(output, title_text)
    return output


def make_zip(files: list[tuple[str, bytes]]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for filename, data in files:
            zf.writestr(filename, data)
    return buffer.getvalue()


# =========================================================
# UI
# =========================================================
st.markdown(
    f"""
    <div class="hero">
        <h1>{APP_TITLE}</h1>
        <p>{APP_SUBTITLE}</p>
    </div>
    """,
    unsafe_allow_html=True,
)

try:
    source_img = load_source_image(str(SOURCE_IMAGE_PATH))
except FileNotFoundError as exc:
    st.error(str(exc))
    st.code(
        """
project/
  app.py
  assets/
    bee_garden.jpg
        """.strip(),
        language="text",
    )
    st.stop()

source_bytes = image_to_bytes(source_img)

with st.sidebar:
    st.header("Wallpaper controls")

    categories = sorted(set(p.category for p in PRESETS))
    selected_category = st.selectbox("Device category", categories, index=categories.index("Smartphone"))

    filtered_presets = [p for p in PRESETS if p.category == selected_category]
    selected_label = st.selectbox("Device size", [p.label for p in filtered_presets])
    selected_preset = next(p for p in filtered_presets if p.label == selected_label)

    mode = st.radio(
        "Resize mode",
        ["Cover crop", "Contain + blurred background"],
        index=0,
        help="Cover crop fills the device perfectly. Contain keeps the full image and fills empty space with blur.",
    )

    st.subheader("Focal point")
    st.caption("Use this when the important subject, such as a bee, is not centered.")
    focal_x = st.slider("Horizontal focus", 0.0, 1.0, 0.5, 0.01)
    focal_y = st.slider("Vertical focus", 0.0, 1.0, 0.5, 0.01)

    blur_strength = st.slider("Blur background strength", 5, 60, 24, 1)
    add_overlay = st.checkbox("Add subtle icon readability overlay", value=True)
    title_text = st.text_input("Optional title text on wallpaper", value="")

    st.divider()
    st.caption("Admin image path")
    st.code(str(SOURCE_IMAGE_PATH), language="text")

wallpaper_bytes = create_wallpaper_bytes(
    source_bytes=source_bytes,
    target_width=selected_preset.width,
    target_height=selected_preset.height,
    mode=mode,
    focal_x=focal_x,
    focal_y=focal_y,
    blur_strength=blur_strength,
    add_overlay=add_overlay,
    title_text=title_text,
)

wallpaper_img = Image.open(io.BytesIO(wallpaper_bytes)).convert("RGB")

left, right = st.columns([1, 1.25], vertical_alignment="top")

with left:
    st.subheader("Original image")
    st.image(source_img, use_container_width=True)

    st.markdown(
        f"""
        <div class="info-card">
            <b>Current source:</b> {SOURCE_IMAGE_PATH.name}<br>
            <b>Original size:</b> {source_img.width}×{source_img.height}<br>
            <span class="small-note">No public upload button is used. Replace the file in <code>assets/</code> when you want a new wallpaper topic.</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

with right:
    st.subheader(f"Preview: {selected_preset.label}")
    st.caption(selected_preset.note)
    st.image(wallpaper_img, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.download_button(
            label="Download this wallpaper",
            data=wallpaper_bytes,
            file_name=selected_preset.filename,
            mime="image/jpeg",
            use_container_width=True,
        )

    with c2:
        st.metric("Output size", f"{selected_preset.width}×{selected_preset.height}")

st.divider()

st.subheader("Download bundles")
st.caption("Generate multiple wallpapers from the same source image.")

bundle_col1, bundle_col2 = st.columns(2)

with bundle_col1:
    if st.button("Create ZIP for current category", use_container_width=True):
        with st.spinner("Creating wallpapers for this category..."):
            files = []
            for preset in filtered_presets:
                data = create_wallpaper_bytes(
                    source_bytes=source_bytes,
                    target_width=preset.width,
                    target_height=preset.height,
                    mode=mode,
                    focal_x=focal_x,
                    focal_y=focal_y,
                    blur_strength=blur_strength,
                    add_overlay=add_overlay,
                    title_text=title_text,
                )
                files.append((preset.filename, data))
            zip_bytes = make_zip(files)

        st.download_button(
            "Download category ZIP",
            data=zip_bytes,
            file_name=f"wallpapers_{selected_category.lower().replace(' ', '_').replace('/', '-')}.zip",
            mime="application/zip",
            use_container_width=True,
        )

with bundle_col2:
    if st.button("Create ZIP for all devices", use_container_width=True):
        with st.spinner("Creating all wallpaper sizes..."):
            files = []
            for preset in PRESETS:
                data = create_wallpaper_bytes(
                    source_bytes=source_bytes,
                    target_width=preset.width,
                    target_height=preset.height,
                    mode=mode,
                    focal_x=focal_x,
                    focal_y=focal_y,
                    blur_strength=blur_strength,
                    add_overlay=add_overlay,
                    title_text=title_text,
                )
                files.append((f"{preset.category}/{preset.filename}", data))
            zip_bytes = make_zip(files)

        st.download_button(
            "Download all-device ZIP",
            data=zip_bytes,
            file_name="wallpapers_all_devices.zip",
            mime="application/zip",
            use_container_width=True,
        )

with st.expander("How to change the wallpaper topic image"):
    st.markdown(
        """
1. Create an `assets` folder beside `app.py`.
2. Put your image there, for example `bee_garden.jpg`.
3. Update `SOURCE_IMAGE_PATH` if your filename is different.
4. Restart Streamlit.

This app intentionally has **no public upload button**, so normal users only choose device sizes and download wallpapers.
        """
    )

with st.expander("Recommended project files"):
    st.code(
        """
project/
  app.py
  requirements.txt
  assets/
    bee_garden.jpg
        """.strip(),
        language="text",
    )
    st.code(
        """
streamlit>=1.36.0
pillow>=10.3.0
        """.strip(),
        language="text",
    )
