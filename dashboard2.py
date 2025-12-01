# app.py
import streamlit as st
from datetime import datetime, time
from PIL import Image, ImageDraw
import matplotlib.pyplot as plt
import numpy as np
import base64
from io import BytesIO
import random

# Initialize session state variables
if 'selected_camera' not in st.session_state:
    st.session_state.selected_camera = 0
if 'playing' not in st.session_state:
    st.session_state.playing = False
if 'position' not in st.session_state:
    st.session_state.position = 0
if 'report_generated' not in st.session_state:
    st.session_state.report_generated = False

st.set_page_config(
    page_title="Factory Camera Dashboard",
    layout="wide",
    page_icon="📹"
)


# -------- Helper Functions --------
def image_to_base64(img):
    """Convert PIL Image to base64 string"""
    buffered = BytesIO()
    img.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode()


def create_factory_image(color_idx):
    """Create realistic factory-like images"""
    colors = [
        (60, 80, 120),  # Dark blue industrial
        (120, 90, 60),  # Brown machinery
        (80, 100, 80),  # Green factory floor
        (100, 100, 100),  # Gray equipment
        (60, 70, 90),  # Blue warehouse
        (90, 80, 70)  # Brown warehouse
    ]

    img = Image.new("RGB", (640, 360), colors[color_idx % len(colors)])
    draw = ImageDraw.Draw(img)

    # Add some industrial patterns
    for i in range(0, 640, 40):
        draw.line([(i, 0), (i, 360)],
                  fill=(colors[color_idx % len(colors)][0] + 20,
                        colors[color_idx % len(colors)][1] + 20,
                        colors[color_idx % len(colors)][2] + 20),
                  width=1)

    # Add equipment-like shapes
    for j in range(3):
        x = random.randint(50, 590)
        y = random.randint(50, 310)
        size = random.randint(30, 80)
        draw.rectangle([x, y, x + size, y + size // 2],
                       fill=(colors[color_idx % len(colors)][0] - 20,
                             colors[color_idx % len(colors)][1] - 20,
                             colors[color_idx % len(colors)][2] - 20))

    return img


# -------- Camera Data --------
CAMERA_LABELS = [
    "Camera 1 (Processing Area)",
    "Camera 2 (Packaging Line)",
    "Camera 3 (Storage Facility)",
    "Camera 4 (Loading Dock)",
    "Camera 5 (Assembly Line)",
    "Camera 6 (Quality Control)"
]

# Create factory thumbnails
CAMERA_THUMBS = []
for i in range(6):
    img = create_factory_image(i)
    CAMERA_THUMBS.append(img)

# -------- CSS for styling --------
st.markdown("""
    <style>
    /* Navigation Styles */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2px;
        background-color: #f8f9fa;
        padding: 8px;
        border-radius: 12px;
        margin-bottom: 20px;
        border: 2px solid #e0e0e0;
    }

    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: white;
        border-radius: 8px 8px 0px 0px;
        gap: 1px;
        padding-top: 10px;
        padding-bottom: 10px;
        font-weight: 500;
        color: #666;
        border: 2px solid #e0e0e0;
        border-bottom: none;
    }

    .stTabs [aria-selected="true"] {
        background-color: #2fd1d8;
        color: white !important;
        border-color: #2fd1d8 !important;
    }

    /* Card Styles */
    .card {
        border-radius: 14px;
        overflow: hidden;
        position: relative;
        box-shadow: 0 6px 18px rgba(0,0,0,0.08);
        height: 280px;
        margin-bottom: 20px;
        border: 2px solid #e0e0e0;
        background: white;
        transition: transform 0.3s, border-color 0.3s;
    }

    .card:hover {
        transform: translateY(-5px);
        border-color: #2fd1d8;
        box-shadow: 0 10px 25px rgba(47, 209, 216, 0.15);
    }

    .card.selected {
        border-color: #2fd1d8;
        border-width: 3px;
        background: linear-gradient(135deg, #f8fdff 0%, #e6f7f8 100%);
    }

    .thumb-label {
        position: absolute;
        left: 0;
        right: 0;
        bottom: 0;
        background: linear-gradient(transparent, rgba(0,0,0,0.8));
        color: white;
        padding: 15px;
        font-weight: 600;
        text-align: center;
        z-index: 10;
        font-size: 14px;
    }

    /* Bordered containers */
    .bordered-container {
        border: 2px solid #e0e0e0;
        border-radius: 12px;
        padding: 20px;
        margin-top: 20px;
        background: white;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
    }

    .view-recording-box {
        border: 2px solid #e0e0e0;
        border-radius: 12px;
        padding: 25px;
        margin-top: 20px;
        background: white;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
    }

    .metric-card {
        background: white;
        border-radius: 12px;
        padding: 20px;
        border: 2px solid #e0e0e0;
        box-shadow: 0 2px 8px rgba(0,0,0,0.06);
        height: 100%;
    }

    .header-row {
        display: flex;
        gap: 16px;
        align-items: center;
        padding: 20px;
        background: white;
        border-radius: 12px;
        margin-bottom: 20px;
        border: 2px solid #e0e0e0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
    }

    /* Custom button styles */
    .stButton > button {
        border-radius: 8px;
        border: 2px solid #2fd1d8;
        background-color: white;
        color: #2fd1d8;
        font-weight: 600;
        padding: 10px 20px;
        transition: all 0.3s ease;
    }

    .stButton > button:hover {
        background-color: #2fd1d8;
        color: white;
        border-color: #2fd1d8;
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(47, 209, 216, 0.3);
    }

    /* Report specific styles */
    .chart-container {
        background: white;
        border-radius: 12px;
        padding: 20px;
        border: 2px solid #e0e0e0;
        margin-bottom: 20px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
    }

    /* Section headers */
    .section-header {
        background: linear-gradient(90deg, #2fd1d8, #4ecdc4);
        color: white;
        padding: 12px 20px;
        border-radius: 8px;
        margin: 20px 0;
        font-weight: 600;
        border: 2px solid #e0e0e0;
    }

    .status-online {
        color: #28a745;
        font-weight: 600;
    }

    .status-warning {
        color: #ffc107;
        font-weight: 600;
    }

    .status-offline {
        color: #dc3545;
        font-weight: 600;
    }

    .camera-img {
        width: 100%;
        height: 200px;
        object-fit: cover;
        border-radius: 10px;
    }
    </style>
""", unsafe_allow_html=True)


# -------- Page Functions --------
def live_view_page():
    """Live View/Camera Selection Page"""
    st.markdown("<div class='section-header'>🏭 Plant & Camera Selection</div>", unsafe_allow_html=True)

    # Header / Filters
    st.markdown("<div class='header-row'>", unsafe_allow_html=True)
    col1, col2, col3, col4 = st.columns([3, 2, 2, 1], gap="large")

    with col1:
        st.markdown("**Plant Select**")
        plant = st.selectbox(
            "",
            ["Plant A", "Plant B", "Plant C", "Plant D"],
            index=0,
            key="plant",
            label_visibility="collapsed"
        )

    with col2:
        st.markdown("**Date**")
        selected_date = st.date_input(
            "",
            value=datetime(2023, 10, 26).date(),
            key="date",
            label_visibility="collapsed"
        )

    with col3:
        st.markdown("**Time**")
        default_time = time(10, 30)
        selected_time = st.time_input(
            "",
            value=default_time,
            key="time",
            label_visibility="collapsed"
        )

    with col4:
        st.write("")
        st.write("")
        st.markdown("<div style='text-align:center; font-size:24px;'>🏭</div>", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")

    # Camera Selection
    st.markdown("<div class='section-header'>📷 Camera Selection</div>", unsafe_allow_html=True)

    # Camera grid - 2 rows of 3 cameras
    for row in range(2):
        camera_cols = st.columns(3, gap="large")
        for col_idx, col in enumerate(camera_cols):
            camera_idx = row * 3 + col_idx
            if camera_idx < len(CAMERA_THUMBS):
                with col:
                    is_selected = (st.session_state.selected_camera == camera_idx)
                    card_class = "card selected" if is_selected else "card"

                    img_base64 = image_to_base64(CAMERA_THUMBS[camera_idx])

                    st.markdown(
                        f"""
                        <div class='{card_class}'>
                            <img src="data:image/png;base64,{img_base64}" class='camera-img' />
                            <div class='thumb-label'>{CAMERA_LABELS[camera_idx]}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                    if st.button(
                            f"Select Camera {camera_idx + 1}",
                            key=f"select_{camera_idx}",
                            use_container_width=True,
                            type="primary" if is_selected else "secondary"
                    ):
                        st.session_state.selected_camera = camera_idx
                        st.rerun()

    selected_camera = st.session_state.selected_camera
    st.markdown(f"""
        <div class='metric-card' style='background: linear-gradient(135deg, #e6f7f8 0%, #d4f0f2 100%);'>
            <h4>✅ Selected Camera</h4>
            <p style='font-size: 16px; font-weight: 600; color: #2c3e50;'>{CAMERA_LABELS[selected_camera]}</p>
            <p style='font-size: 14px; color: #7f8c8d;'>Camera ID: CAM-{selected_camera + 1:03d} | Status: <span class='status-online'>Online</span></p>
        </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Camera Feed & Controls
    st.markdown("<div class='section-header'>📹 Camera Feed & Controls</div>", unsafe_allow_html=True)

    left, right = st.columns([3, 1], gap="large")

    with left:
        st.markdown("<div class='view-recording-box'>", unsafe_allow_html=True)

        # Display selected camera feed
        st.image(
            CAMERA_THUMBS[selected_camera],
            caption=f"Live Feed: {CAMERA_LABELS[selected_camera]}",
            use_column_width=True
        )

        st.markdown("---")

        # Playback Controls
        st.markdown("**🎮 Playback Controls**")

        controls_col1, controls_col2, controls_col3, controls_col4 = st.columns([1, 6, 1, 1])

        with controls_col1:
            if st.button("⏮️", key="back_btn", use_container_width=True, help="Skip back 10 seconds"):
                st.session_state.position = max(0, st.session_state.position - 10)
                st.rerun()

        with controls_col2:
            pos = st.slider(
                "Position",
                min_value=0,
                max_value=300,
                value=st.session_state.position,
                key="pos_slider",
                label_visibility="collapsed"
            )
            st.session_state.position = pos

        with controls_col3:
            if st.session_state.playing:
                if st.button("⏸️", key="pause_btn", use_container_width=True, help="Pause playback"):
                    st.session_state.playing = False
                    st.rerun()
            else:
                if st.button("▶️", key="play_btn", use_container_width=True, help="Start playback"):
                    st.session_state.playing = True
                    st.rerun()

        with controls_col4:
            if st.button("⏭️", key="forward_btn", use_container_width=True, help="Skip forward 10 seconds"):
                st.session_state.position = min(300, st.session_state.position + 10)
                st.rerun()

        # Playback info
        minutes = st.session_state.position // 60
        seconds = st.session_state.position % 60
        play_state = "▶️ Playing" if st.session_state.playing else "⏸️ Paused"

        info_col1, info_col2, info_col3 = st.columns(3)
        with info_col1:
            st.markdown(f"**Status:** {play_state}")
        with info_col2:
            st.markdown(f"**Current:** `{minutes:02d}:{seconds:02d}`")
        with info_col3:
            st.markdown(f"**Duration:** `05:00`")

        st.markdown("</div>", unsafe_allow_html=True)

    with right:
        st.markdown("<div class='bordered-container'>", unsafe_allow_html=True)
        st.markdown("**⚡ Quick Actions**")
        st.write("")

        if st.button("📊 View Analytics", use_container_width=True, key="view_analytics"):
            st.toast("Navigating to Analytics page...", icon="📊")

        if st.button("📁 Save Snapshot", use_container_width=True, key="save_snapshot"):
            st.toast("📸 Snapshot saved to archive!", icon="✅")

        if st.button("🔔 Set Alert", use_container_width=True, key="set_alert"):
            st.toast("🔔 Alert configured for this camera!", icon="🔔")

        if st.button("📋 Generate Report", use_container_width=True, key="gen_report_live",
                     help="Generate detailed report for this camera"):
            st.session_state.report_generated = True
            st.toast("📄 Report generation started!", icon="📊")

        st.markdown("---")

        # Camera Info
        st.markdown("**ℹ️ Camera Info**")
        location = CAMERA_LABELS[selected_camera].split('(')[1].split(')')[0]
        st.markdown(f"""
        <div style='background: #f8f9fa; padding: 15px; border-radius: 8px; border: 1px solid #e0e0e0; margin: 10px 0;'>
        <p><strong>Location:</strong> {location}</p>
        <p><strong>Resolution:</strong> 1080p</p>
        <p><strong>Status:</strong> <span class='status-online'>Active</span></p>
        <p><strong>Uptime:</strong> 99.8%</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)


def analytics_page():
    """Analytics/Reports Page"""
    st.markdown("<div class='section-header'>📊 Camera Analytics Report</div>", unsafe_allow_html=True)

    selected_camera = st.session_state.selected_camera

    # Date range selector
    with st.container():
        st.markdown("<div class='bordered-container'>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns([1, 1, 2])
        with col1:
            start_date = st.date_input("Start Date", value=datetime(2023, 10, 20).date())
        with col2:
            end_date = st.date_input("End Date", value=datetime(2023, 10, 26).date())
        with col3:
            report_type = st.selectbox(
                "Report Type",
                ["Hourly Activity", "Daily Summary", "Event Analysis", "Performance Metrics", "Comprehensive Report"]
            )

        # Generate Report Button
        report_col1, report_col2 = st.columns([4, 1])
        with report_col2:
            if st.button("🚀 Generate Report", key="generate_report_analytics",
                         use_container_width=True, type="primary"):
                st.session_state.report_generated = True
                st.toast("✅ Report generation completed!", icon="📊")
                st.rerun()

        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("---")

    # Summary Metrics
    st.markdown("<div class='section-header'>📈 Key Metrics</div>", unsafe_allow_html=True)
    metrics_cols = st.columns(4)

    metrics_data = [
        {"title": "Total Detections", "value": "1,247", "delta": "+12%", "icon": "🔍"},
        {"title": "Avg. Response Time", "value": "3.2s", "delta": "-0.4s", "icon": "⚡"},
        {"title": "Alert Count", "value": "18", "delta": "-3", "icon": "🚨"},
        {"title": "Uptime", "value": "99.8%", "delta": "+0.1%", "icon": "📈"}
    ]

    for i, col in enumerate(metrics_cols):
        with col:
            metric = metrics_data[i]
            st.markdown(f"""
            <div class='metric-card'>
                <div style='display: flex; align-items: center; margin-bottom: 10px;'>
                    <span style='font-size: 24px; margin-right: 10px;'>{metric['icon']}</span>
                    <h4 style='margin: 0;'>{metric['title']}</h4>
                </div>
                <h2 style='margin: 10px 0; color: #2c3e50;'>{metric['value']}</h2>
                <p style='color: {'#28a745' if '+' in metric['delta'] else '#dc3545'}; font-weight: 600;'>
                    {metric['delta']} from last week
                </p>
            </div>
            """, unsafe_allow_html=True)

    # Report Status
    if st.session_state.report_generated:
        st.markdown("""
        <div class='metric-card' style='background: linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%); 
                 border-color: #28a745; margin: 20px 0;'>
            <div style='display: flex; align-items: center;'>
                <span style='font-size: 28px; margin-right: 15px;'>✅</span>
                <div>
                    <h4 style='margin: 0; color: #155724;'>Report Generated Successfully!</h4>
                    <p style='margin: 5px 0 0 0; color: #155724; opacity: 0.8;'>
                        Comprehensive report for {CAMERA_LABELS[selected_camera]} is ready.
                    </p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.write("")

    # Charts Section
    st.markdown("<div class='section-header'>📊 Detailed Analytics</div>", unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["📈 Activity Timeline", "📊 Hourly Distribution", "📉 Trend Analysis"])

    with tab1:
        st.markdown("<div class='chart-container'>", unsafe_allow_html=True)
        st.markdown("**Activity Timeline**")

        hours = np.arange(0, 24)
        events = np.random.poisson(lam=10 + 5 * np.sin(hours / 24 * 2 * np.pi), size=24)

        fig1, ax1 = plt.subplots(figsize=(10, 4))
        bars = ax1.bar(hours, events, color='#2fd1d8', alpha=0.7, edgecolor='white', linewidth=2)
        ax1.set_xlabel("Hour of Day", fontsize=11, fontweight='bold')
        ax1.set_ylabel("Detected Events", fontsize=11, fontweight='bold')
        ax1.set_title(f"Hourly Activity - {CAMERA_LABELS[selected_camera]}",
                      fontsize=13, fontweight='bold', pad=20)
        ax1.grid(alpha=0.3, linestyle='--')
        ax1.set_xticks(range(0, 24, 3))
        ax1.set_facecolor('#f8f9fa')

        for bar in bars:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2., height + 0.5,
                     f'{int(height)}', ha='center', va='bottom', fontsize=9, fontweight='bold')

        plt.tight_layout()
        st.pyplot(fig1)
        plt.close(fig1)

        st.markdown("</div>", unsafe_allow_html=True)

    with tab2:
        st.markdown("<div class='chart-container'>", unsafe_allow_html=True)
        st.markdown("**Detection Categories Distribution**")

        categories = ['Personnel', 'Vehicles', 'Equipment', 'Packages', 'Other Objects']
        values = np.random.randint(20, 100, len(categories))
        colors = ['#2fd1d8', '#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4']

        fig2, ax2 = plt.subplots(figsize=(10, 4))
        bars = ax2.barh(categories, values, color=colors, alpha=0.8, edgecolor='white', linewidth=2)
        ax2.set_xlabel("Detection Count", fontsize=11, fontweight='bold')
        ax2.set_title("Detection Categories Analysis", fontsize=13, fontweight='bold', pad=20)
        ax2.set_facecolor('#f8f9fa')

        for bar, value in zip(bars, values):
            ax2.text(bar.get_width() + 2, bar.get_y() + bar.get_height() / 2,
                     f'{value} ({value / sum(values) * 100:.1f}%)',
                     va='center', fontsize=10, fontweight='bold')

        plt.tight_layout()
        st.pyplot(fig2)
        plt.close(fig2)

        st.markdown("</div>", unsafe_allow_html=True)

    with tab3:
        st.markdown("<div class='chart-container'>", unsafe_allow_html=True)
        st.markdown("**Weekly Performance Trend**")

        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        trend_data = np.random.randint(800, 1200, len(days))

        fig3, ax3 = plt.subplots(figsize=(10, 4))
        ax3.plot(days, trend_data, marker='o', color='#ff6b6b', linewidth=2.5, markersize=8)
        ax3.fill_between(days, trend_data, alpha=0.2, color='#ff6b6b')
        ax3.set_xlabel("Day of Week", fontsize=11, fontweight='bold')
        ax3.set_ylabel("Total Detections", fontsize=11, fontweight='bold')
        ax3.set_title("Weekly Detection Trend", fontsize=13, fontweight='bold', pad=20)
        ax3.grid(alpha=0.3, linestyle='--')
        ax3.set_facecolor('#f8f9fa')

        plt.tight_layout()
        st.pyplot(fig3)
        plt.close(fig3)

        st.markdown("</div>", unsafe_allow_html=True)

    # Export Options
    st.markdown("<div class='section-header'>📤 Export Options</div>", unsafe_allow_html=True)

    export_cols = st.columns(5)
    with export_cols[0]:
        if st.button("📥 Download PDF", use_container_width=True, key="download_pdf"):
            st.toast("📄 PDF report generated!", icon="✅")
    with export_cols[1]:
        if st.button("📊 Export CSV", use_container_width=True, key="export_csv"):
            st.toast("📈 Data exported to CSV!", icon="✅")
    with export_cols[2]:
        if st.button("📧 Email Report", use_container_width=True, key="email_report"):
            st.toast("📧 Report queued for email!", icon="✅")
    with export_cols[3]:
        if st.button("🖨️ Print Report", use_container_width=True, key="print_report"):
            st.toast("🖨️ Opening print dialog...", icon="✅")
    with export_cols[4]:
        if st.button("🔄 Refresh Data", use_container_width=True, key="refresh_data"):
            st.rerun()


def camera_management_page():
    """Camera Management Page"""
    st.markdown("<div class='section-header'>⚙️ Camera Management</div>", unsafe_allow_html=True)

    with st.expander("📋 Camera Configuration", expanded=True):
        st.markdown("<div class='bordered-container'>", unsafe_allow_html=True)
        config_cols = st.columns(2)

        with config_cols[0]:
            st.markdown("**Basic Settings**")
            camera_name = st.text_input("Camera Name", value=CAMERA_LABELS[st.session_state.selected_camera])
            camera_ip = st.text_input("IP Address", value="192.168.1.100")
            camera_port = st.number_input("Port", min_value=1, max_value=65535, value=554)

        with config_cols[1]:
            st.markdown("**Video Settings**")
            resolution = st.selectbox("Resolution", ["4K", "1080p", "720p", "480p"], index=1)
            fps = st.slider("FPS", min_value=1, max_value=60, value=30)
            quality = st.slider("Quality", min_value=1, max_value=100, value=85)

        st.markdown("---")

        save_col1, save_col2 = st.columns([3, 1])
        with save_col2:
            if st.button("💾 Save Configuration", use_container_width=True, type="primary"):
                st.toast("✅ Camera configuration saved!", icon="💾")

        st.markdown("</div>", unsafe_allow_html=True)

    # Camera Status
    st.markdown("<div class='section-header'>📊 Camera Status</div>", unsafe_allow_html=True)
    status_cols = st.columns(4)

    status_data = [
        {"name": "Camera 1", "status": "🟢 Online", "uptime": "99.8%", "last_check": "2 min ago"},
        {"name": "Camera 2", "status": "🟢 Online", "uptime": "99.5%", "last_check": "5 min ago"},
        {"name": "Camera 3", "status": "🟡 Warning", "uptime": "95.2%", "last_check": "10 min ago"},
        {"name": "Camera 4", "status": "🔴 Offline", "uptime": "0%", "last_check": "1 hr ago"}
    ]

    for i, col in enumerate(status_cols):
        with col:
            st.markdown("<div class='metric-card'>", unsafe_allow_html=True)
            st.markdown(f"**{status_data[i]['name']}**")
            st.markdown(f"Status: {status_data[i]['status']}")
            st.markdown(f"Uptime: {status_data[i]['uptime']}")
            st.markdown(f"Last Check: {status_data[i]['last_check']}")
            st.markdown("</div>", unsafe_allow_html=True)

    # Quick Actions
    st.markdown("<div class='section-header'>⚡ Quick Actions</div>", unsafe_allow_html=True)
    action_cols = st.columns(4)

    with action_cols[0]:
        if st.button("🔄 Restart Camera", use_container_width=True):
            st.toast("Camera restart initiated!", icon="🔄")
    with action_cols[1]:
        if st.button("🔧 Maintenance", use_container_width=True):
            st.toast("Entered maintenance mode!", icon="🔧")
    with action_cols[2]:
        if st.button("📸 Snapshot", use_container_width=True):
            st.toast("Snapshot captured!", icon="📸")
    with action_cols[3]:
        if st.button("📹 Test Stream", use_container_width=True):
            st.toast("Stream test initiated!", icon="📹")


# -------- Main Navigation --------
st.title("🏭 Factory Camera Dashboard")

# Create tabs for navigation
tab1, tab2, tab3 = st.tabs(["📹 Live View", "📊 Analytics", "⚙️ Management"])

with tab1:
    live_view_page()

with tab2:
    analytics_page()

with tab3:
    camera_management_page()

# -------- Footer --------
st.markdown("---")
st.markdown(
    """
    <div style="text-align: center; opacity: 0.7; font-size: 12px; padding: 20px; border-top: 2px solid #e0e0e0;">
    <strong>Factory Camera Dashboard v2.0</strong> | 📧 support@factorycam.com | 📞 +1 (555) 123-4567<br>
    Last updated: October 26, 2023 | All camera feeds are monitored and recorded
    </div>
    """,
    unsafe_allow_html=True,
)