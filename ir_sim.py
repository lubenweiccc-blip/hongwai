# -*- coding: utf-8 -*-
import streamlit as st
import numpy as np
import matplotlib.pyplot as plt
from io import BytesIO

# 设置页面配置
st.set_page_config(page_title="红外仿真与温度反演", layout="centered")
st.title("🌡️ 红外辐射仿真与温度反演")

# ---------- 1. 侧边栏参数（保持中文） ----------
st.sidebar.header("目标参数")
T_real = st.sidebar.slider("真实地表温度 (K)", 250, 350, 300)
epsilon = st.sidebar.slider("地表发射率", 0.8, 1.0, 0.95, 0.01)

st.sidebar.header("大气参数")
tau = st.sidebar.slider("大气垂直透过率 (τ)", 0.1, 1.0, 0.8, 0.01)

# ---------- 2. 物理常数与波长 ----------
h, c, k = 6.626e-34, 3.0e8, 1.38e-23
wl = np.linspace(8, 14, 1000)  # 大气窗口
wl_m = wl * 1e-6

# ---------- 3. 普朗克黑体辐射 ----------
B = (2 * h * c**2) / (wl_m**5 * (np.exp(h * c / (wl_m * k * T_real)) - 1))
L_surface = epsilon * B

# ---------- 4. 大气衰减 ----------
L_sensor = L_surface * tau

# ---------- 5. 温度反演（单通道简化法） ----------
idx_center = np.argmin(np.abs(wl - 11.0))
B_center = B[idx_center]
L_center = L_sensor[idx_center]

# 反推黑体辐射亮度
B_est = L_center / epsilon / tau

# 普朗克逆函数
if B_est > 0:
    T_retrieved = h * c / (wl_m[idx_center] * k * np.log((2 * h * c**2) / (wl_m[idx_center]**5 * B_est) + 1))
else:
    T_retrieved = 0

# ---------- 6. 计算总辐射强度 ----------
total_radiance = np.trapezoid(L_sensor, wl)

# ---------- 7. 可视化（✅ 只改这里为英文） ----------
fig, ax = plt.subplots(figsize=(10, 6))

# 虚线：地表出射辐射（英文标签）
ax.plot(wl, L_surface, '--', label="Surface Emitted Radiance", alpha=0.7)
# 实线：传感器接收辐射（英文标签）
ax.plot(wl, L_sensor, '-', label="Sensor Received Radiance", linewidth=2)
ax.fill_between(wl, L_sensor, alpha=0.3)

# 坐标轴标签（英文）
ax.set_xlabel("Wavelength (μm)")
ax.set_ylabel("Radiance (W·m⁻²·sr⁻¹·μm⁻¹)")
ax.grid(True, alpha=0.3)
ax.legend()  # 图例用英文

# 标题（英文）
ax.set_title("Effect of Atmospheric Attenuation on IR Signal")

st.pyplot(fig)

# ---------- 8. 结果展示（保持中文） ----------
st.subheader("温度反演结果")
col1, col2, col3 = st.columns(3)

col1.metric("真实温度", f"{T_real:.2f} K")
col2.metric("反演温度", f"{T_retrieved:.2f} K")
error = T_retrieved - T_real
col3.metric("反演误差", f"{error:.2f} K", 
            delta=f"{error:.2f}", 
            delta_color="inverse")

st.info(f"💡 总接收辐射强度: {total_radiance:.2e} W/m²")

# ---------- 9. 下载高清图（保持中文） ----------
buffer = BytesIO()
fig.savefig(buffer, format="png", dpi=300, bbox_inches='tight', facecolor='white')
buffer.seek(0)

st.download_button(
    label="📥 下载高清图 (PNG)",
    data=buffer,
    file_name=f"IR_Inversion_T{T_real}_tau{tau}.png",
    mime="image/png"
)

st.success("✅ 仿真完成")
st.caption("适用于论文插图 | 支持交互式演示")