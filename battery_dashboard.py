import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import random
import time
from datetime import datetime, timedelta
import json

# Page configuration
st.set_page_config(
    page_title="Battery Cell Simulation Dashboard",
    page_icon="🔋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for futuristic styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        color: white;
        text-align: center;
    }
    .cell-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1rem;
        border-radius: 15px;
        margin: 0.5rem;
        color: white;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
        backdrop-filter: blur(4px);
        border: 1px solid rgba(255, 255, 255, 0.18);
    }
    .metric-card {
        background: rgba(255, 255, 255, 0.1);
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2);
    }
    .task-card {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a24 100%);
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        color: white;
    }
    .stSelectbox > div > div > div {
        background-color: rgba(255, 255, 255, 0.1);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'cells_data' not in st.session_state:
    st.session_state.cells_data = {}
if 'tasks_data' not in st.session_state:
    st.session_state.tasks_data = {}
if 'simulation_running' not in st.session_state:
    st.session_state.simulation_running = False
if 'historical_data' not in st.session_state:
    st.session_state.historical_data = []

def create_cell_data(cell_type, idx):
    """Create cell data based on type"""
    voltage = 3.2 if cell_type.lower() == "lfp" else 3.6
    min_voltage = 2.8 if cell_type.lower() == "lfp" else 3.2
    max_voltage = 3.6 if cell_type.lower() == "lfp" else 4.0
    current = round(random.uniform(-5, 5), 2)
    temp = round(random.uniform(25, 40), 1)
    capacity = round(abs(voltage * current), 2)
    
    return {
        "id": f"cell_{idx}_{cell_type}",
        "type": cell_type,
        "voltage": voltage,
        "current": current,
        "temp": temp,
        "capacity": capacity,
        "min_voltage": min_voltage,
        "max_voltage": max_voltage,
        "status": "Normal",
        "last_update": datetime.now()
    }

def update_cell_simulation():
    """Simulate real-time cell parameter updates"""
    for cell_id, cell_data in st.session_state.cells_data.items():
        # Add some random variation to simulate real behavior
        cell_data["voltage"] += random.uniform(-0.05, 0.05)
        cell_data["current"] += random.uniform(-0.2, 0.2)
        cell_data["temp"] += random.uniform(-0.5, 0.5)
        
        # Keep values within realistic bounds
        cell_data["voltage"] = max(cell_data["min_voltage"], 
                                 min(cell_data["max_voltage"], cell_data["voltage"]))
        cell_data["temp"] = max(20, min(60, cell_data["temp"]))
        cell_data["capacity"] = round(abs(cell_data["voltage"] * cell_data["current"]), 2)
        
        # Update status based on conditions
        if (cell_data["voltage"] < cell_data["min_voltage"] * 1.1 or 
            cell_data["voltage"] > cell_data["max_voltage"] * 0.9):
            cell_data["status"] = "Warning"
        elif cell_data["temp"] > 45:
            cell_data["status"] = "Hot"
        else:
            cell_data["status"] = "Normal"
        
        cell_data["last_update"] = datetime.now()

def create_gauge_chart(value, min_val, max_val, title, unit):
    """Create a gauge chart for cell parameters"""
    fig = go.Figure(go.Indicator(
        mode = "gauge+number+delta",
        value = value,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': f"{title} ({unit})"},
        delta = {'reference': (min_val + max_val) / 2},
        gauge = {
            'axis': {'range': [min_val, max_val]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [min_val, min_val + (max_val - min_val) * 0.3], 'color': "lightgray"},
                {'range': [min_val + (max_val - min_val) * 0.3, min_val + (max_val - min_val) * 0.7], 'color': "gray"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': max_val * 0.9
            }
        }
    ))
    fig.update_layout(height=200, margin=dict(l=20, r=20, t=40, b=20))
    return fig

def create_3d_heatmap():
    """Create 3D visualization of cell performance"""
    if not st.session_state.cells_data:
        return go.Figure()
    
    cells = list(st.session_state.cells_data.values())
    x_pos = [i % 4 for i in range(len(cells))]
    y_pos = [i // 4 for i in range(len(cells))]
    z_pos = [0] * len(cells)
    
    voltages = [cell["voltage"] for cell in cells]
    temps = [cell["temp"] for cell in cells]
    cell_ids = [cell["id"] for cell in cells]
    
    fig = go.Figure(data=go.Scatter3d(
        x=x_pos,
        y=y_pos,
        z=z_pos,
        mode='markers+text',
        marker=dict(
            size=20,
            color=voltages,
            colorscale='Viridis',
            colorbar=dict(title="Voltage (V)"),
            line=dict(width=2, color='white')
        ),
        text=cell_ids,
        textposition="middle center",
        hovertemplate='<b>%{text}</b><br>' +
                     'Voltage: %{marker.color:.2f}V<br>' +
                     'Position: (%{x}, %{y})<br>' +
                     '<extra></extra>'
    ))
    
    fig.update_layout(
        title="3D Battery Pack Visualization",
        scene=dict(
            xaxis_title="X Position",
            yaxis_title="Y Position",
            zaxis_title="Z Position",
            bgcolor="black"
        ),
        height=500,
        margin=dict(l=0, r=0, t=30, b=0)
    )
    return fig

# Main Dashboard Header
st.markdown('<div class="main-header"><h1>🔋 Futuristic Battery Cell Simulation Dashboard</h1></div>', 
           unsafe_allow_html=True)

# Sidebar - Cell Configuration
with st.sidebar:
    st.header("🔧 Cell Configuration")
    
    # Cell Setup
    num_cells = st.number_input("Number of Cells", min_value=1, max_value=20, value=4)
    
    cell_types = []
    for i in range(num_cells):
        cell_type = st.selectbox(f"Cell {i+1} Type", ["LFP", "NMC"], key=f"cell_type_{i}")
        cell_types.append(cell_type)
    
    if st.button("Initialize Cells", type="primary"):
        st.session_state.cells_data = {}
        for i, cell_type in enumerate(cell_types):
            cell_data = create_cell_data(cell_type, i+1)
            st.session_state.cells_data[cell_data["id"]] = cell_data
        st.success(f"Initialized {num_cells} cells!")
    
    st.divider()
    
    # Simulation Controls
    st.header("⚡ Simulation Controls")
    
    if st.button("▶️ Start Simulation"):
        st.session_state.simulation_running = True
    
    if st.button("⏸️ Stop Simulation"):
        st.session_state.simulation_running = False
    
    if st.button("🔄 Update Data"):
        if st.session_state.cells_data:
            update_cell_simulation()
            st.success("Data updated!")
    
    # Theme Selection
    st.divider()
    st.header("🎨 Theme")
    theme = st.selectbox("Select Theme", ["Dark", "Light", "OLED"])

# Main Dashboard Layout
if st.session_state.cells_data:
    # Auto-update if simulation is running
    if st.session_state.simulation_running:
        update_cell_simulation()
        time.sleep(0.1)
        st.rerun()
    
    # Create main dashboard tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Live Monitoring", "📋 Task Automation", "📈 Analytics", "🔧 Debug Tools"])
    
    with tab1:
        # Live Cell Monitoring
        st.subheader("🔋 Live Cell Status")
        
        # Cell overview metrics
        col1, col2, col3, col4 = st.columns(4)
        
        total_cells = len(st.session_state.cells_data)
        avg_voltage = np.mean([cell["voltage"] for cell in st.session_state.cells_data.values()])
        avg_temp = np.mean([cell["temp"] for cell in st.session_state.cells_data.values()])
        total_capacity = sum([cell["capacity"] for cell in st.session_state.cells_data.values()])
        
        col1.metric("Total Cells", total_cells)
        col2.metric("Avg Voltage", f"{avg_voltage:.2f}V")
        col3.metric("Avg Temperature", f"{avg_temp:.1f}°C")
        col4.metric("Total Capacity", f"{total_capacity:.2f}Wh")
        
        # Individual cell cards
        st.subheader("Individual Cell Status")
        
        cols = st.columns(min(3, len(st.session_state.cells_data)))
        
        for idx, (cell_id, cell_data) in enumerate(st.session_state.cells_data.items()):
            with cols[idx % 3]:
                with st.container():
                    st.markdown(f"### {cell_id}")
                    st.markdown(f"**Type:** {cell_data['type']}")
                    st.markdown(f"**Status:** {cell_data['status']}")
                    
                    # Create gauge charts
                    gauge_fig = create_gauge_chart(
                        cell_data["voltage"], 
                        cell_data["min_voltage"], 
                        cell_data["max_voltage"],
                        "Voltage", "V"
                    )
                    st.plotly_chart(gauge_fig, use_container_width=True)
                    
                    # Temperature and current
                    col_a, col_b = st.columns(2)
                    col_a.metric("Temperature", f"{cell_data['temp']:.1f}°C")
                    col_b.metric("Current", f"{cell_data['current']:.2f}A")
        
        # 3D Visualization
        st.subheader("🌐 3D Battery Pack Visualization")
        heatmap_fig = create_3d_heatmap()
        st.plotly_chart(heatmap_fig, use_container_width=True)
    
    with tab2:
        # Task Automation Panel
        st.subheader("⚙️ Task Automation")
        
        # Task Creation
        with st.expander("➕ Create New Task", expanded=True):
            task_type = st.selectbox("Task Type", ["CC_CV", "IDLE", "CC_CD"])
            
            if task_type == "CC_CV":
                col1, col2 = st.columns(2)
                with col1:
                    cc_input = st.text_input("CC Value (e.g., '5A' or '10W')", value="5A")
                    cv_voltage = st.number_input("CV Voltage (V)", value=3.6)
                    current = st.number_input("Current (A)", value=2.0)
                with col2:
                    capacity = st.number_input("Capacity", value=100.0)
                    time_seconds = st.number_input("Time (seconds)", value=3600)
                
                if st.button("Add CC_CV Task"):
                    task_data = {
                        "task_type": "CC_CV",
                        "cc_cp": cc_input,
                        "cv_voltage": cv_voltage,
                        "current": current,
                        "capacity": capacity,
                        "time_seconds": time_seconds,
                        "created_at": datetime.now()
                    }
                    task_key = f"task_{len(st.session_state.tasks_data) + 1}"
                    st.session_state.tasks_data[task_key] = task_data
                    st.success("Task added successfully!")
            
            elif task_type == "IDLE":
                time_seconds = st.number_input("Time (seconds)", value=1800)
                
                if st.button("Add IDLE Task"):
                    task_data = {
                        "task_type": "IDLE",
                        "time_seconds": time_seconds,
                        "created_at": datetime.now()
                    }
                    task_key = f"task_{len(st.session_state.tasks_data) + 1}"
                    st.session_state.tasks_data[task_key] = task_data
                    st.success("Task added successfully!")
            
            elif task_type == "CC_CD":
                col1, col2 = st.columns(2)
                with col1:
                    cc_input = st.text_input("CC Value (e.g., '5A' or '10W')", value="3A")
                    voltage = st.number_input("Voltage (V)", value=2.8)
                with col2:
                    capacity = st.number_input("Capacity", value=50.0)
                    time_seconds = st.number_input("Time (seconds)", value=2400)
                
                if st.button("Add CC_CD Task"):
                    task_data = {
                        "task_type": "CC_CD",
                        "cc_cp": cc_input,
                        "voltage": voltage,
                        "capacity": capacity,
                        "time_seconds": time_seconds,
                        "created_at": datetime.now()
                    }
                    task_key = f"task_{len(st.session_state.tasks_data) + 1}"
                    st.session_state.tasks_data[task_key] = task_data
                    st.success("Task added successfully!")
        
        # Task Queue Display
        if st.session_state.tasks_data:
            st.subheader("📋 Task Queue")
            
            for task_key, task_data in st.session_state.tasks_data.items():
                with st.container():
                    col1, col2, col3 = st.columns([3, 1, 1])
                    
                    with col1:
                        st.markdown(f"**{task_key}** - {task_data['task_type']}")
                        st.write(f"Duration: {task_data['time_seconds']}s")
                    
                    with col2:
                        if st.button("▶️", key=f"run_{task_key}"):
                            st.info(f"Running {task_key}...")
                    
                    with col3:
                        if st.button("❌", key=f"del_{task_key}"):
                            del st.session_state.tasks_data[task_key]
                            st.rerun()
    
    with tab3:
        # Analytics and Historical Data
        st.subheader("📈 Performance Analytics")
        
        if st.session_state.cells_data:
            # Create historical trend charts
            df_cells = pd.DataFrame(st.session_state.cells_data).T
            
            # Voltage trends
            fig_voltage = px.bar(
                df_cells, 
                x=df_cells.index, 
                y='voltage',
                color='type',
                title="Cell Voltage Comparison",
                color_discrete_sequence=['#FF6B6B', '#4ECDC4']
            )
            st.plotly_chart(fig_voltage, use_container_width=True)
            
            # Temperature vs Voltage scatter
            fig_scatter = px.scatter(
                df_cells,
                x='voltage',
                y='temp',
                color='type',
                size='capacity',
                hover_data=['current'],
                title="Temperature vs Voltage Analysis"
            )
            st.plotly_chart(fig_scatter, use_container_width=True)
    
    with tab4:
        # Debug Tools
        st.subheader("🔧 Debug & Diagnostics")
        
        # System Status
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Active Cells", len(st.session_state.cells_data))
            st.metric("Active Tasks", len(st.session_state.tasks_data))
            st.metric("Simulation Status", "Running" if st.session_state.simulation_running else "Stopped")
        
        with col2:
            st.write("**Session State:**")
            st.json({
                "cells_initialized": len(st.session_state.cells_data) > 0,
                "tasks_created": len(st.session_state.tasks_data),
                "simulation_active": st.session_state.simulation_running
            })
        
        # Raw Data Export
        if st.button("📥 Export Cell Data"):
            if st.session_state.cells_data:
                df_export = pd.DataFrame(st.session_state.cells_data).T
                csv = df_export.to_csv(index=False)
                st.download_button(
                    label="Download CSV",
                    data=csv,
                    file_name=f"battery_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )

else:
    st.info("👈 Please configure and initialize cells in the sidebar to begin monitoring.")
    
    # Welcome message with instructions
    st.markdown("""
    ## Welcome to the Battery Cell Simulation Dashboard!
    
    This dashboard provides:
    - **Real-time monitoring** of LFP and NMC battery cells
    - **Task automation** for CC_CV, IDLE, and CC_CD operations  
    - **3D visualization** of battery pack performance
    - **Advanced analytics** and debugging tools
    
    To get started:
    1. Set the number of cells in the sidebar
    2. Choose cell types (LFP or NMC)
    3. Click "Initialize Cells"
    4. Start the simulation to see real-time updates
    """)

# Auto-refresh indicator
if st.session_state.simulation_running:
    st.sidebar.success("🟢 Simulation Running - Auto-refreshing...")
else:
    st.sidebar.info("🔴 Simulation Stopped")