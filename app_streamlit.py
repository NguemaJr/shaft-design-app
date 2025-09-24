import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

# --- Basic material database ---
materials = {
    "AISI_1045": {"E": 210e9, "Sy": 530e6, "Sut": 620e6, "Se_rot": 275e6},
    "Al_7075": {"E": 72e9, "Sy": 503e6, "Sut": 572e6, "Se_rot": 160e6},
}

# --- Helper functions ---
def stresses_for_diameter(d, M, T):
    r = d / 2
    I = np.pi * d**4 / 64
    J = np.pi * d**4 / 32
    sigma_b = np.abs(M) * r / I
    tau_t = np.abs(T) * r / J
    sigma_vm = np.sqrt(sigma_b**2 + 3 * tau_t**2)
    return sigma_b, tau_t, sigma_vm

def deflection_for_diameter(d, M, E, x):
    I = np.pi * d**4 / 64
    EI = E * I
    dx = x[1] - x[0]
    theta = np.cumsum(M / EI) * dx
    y = np.cumsum(theta) * dx
    y -= np.linspace(0, y[-1], len(y))  # support correction
    return y

# --- Streamlit app ---
st.set_page_config(page_title="Shaft Design Project", layout="wide")
st.title("⚙️ Shaft Design & Failure Analysis")

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(
    ["Manual Input", "Visualization", "Fatigue Analysis", "Export Results", "3D Visualization", "AI Assistant (demo)"]
)

with tab1:
    st.header("Enter Shaft Parameters")

    # --- User inputs ---
    L = st.number_input("Shaft length (m)", 0.1, 10.0, 1.0, 0.1)
    F = st.number_input("Point load (N)", 0.0, 5000.0, 1200.0, 100.0)
    pos = st.slider("Load position (m)", 0.0, float(L), 0.4)
    Tval = st.number_input("Applied torque (N·m)", 0.0, 1000.0, 200.0, 10.0)
    mat_choice = st.selectbox("Material", list(materials.keys()))
    safety_factor = st.slider("Safety factor (static)", 1.0, 4.0, 2.0, 0.1)

    if st.button("Run analysis"):
        st.subheader("Step-by-Step Calculations")

        # --- Step 1: Reactions ---
        x = np.linspace(0, L, 300)
        R2 = F * pos / L
        R1 = F - R2
        st.write(f"**1. Reaction Forces:**")
        st.write(f"R1 = {R1:.2f} N (at support A)")
        st.write(f"R2 = {R2:.2f} N (at support B)")

        # --- Step 2: Shear & Bending Moment ---
        V = np.where(x < pos, R1, R1 - F)
        M = np.where(x < pos, R1 * x, R1 * x - F * (x - pos))
        st.write("**2. Bending Moment Distribution:**")
        st.write(f"At load position x = {pos:.2f} m, M = {max(M)/1e3:.2f} kN·m (max).")

        # --- Step 3: Torsional Load ---
        T = np.ones_like(x) * Tval
        st.write("**3. Applied Torque:**")
        st.write(f"T = {Tval:.2f} N·m (constant along shaft).")

        # --- Step 4: Iterative Diameter Check ---
        mat = materials[mat_choice]
        d_candidates = np.linspace(0.01, 0.1, 100)
        safe_d = None

        for d in d_candidates:
            sigma_b, tau_t, sigma_vm = stresses_for_diameter(d, M, T)
            if sigma_vm.max() < mat["Sy"] / safety_factor:
                safe_d = d
                break

        if safe_d is None:
            st.error("❌ No safe diameter found in range 10–100 mm")
        else:
            # --- Step 5: Deflection ---
            y = deflection_for_diameter(safe_d, M, mat["E"], x)

            # --- Results ---
            st.success("✅ Results Found")
            st.write("**4. Stress Analysis:**")
            st.write(f"- Max bending stress σb = {sigma_b.max()/1e6:.2f} MPa")
            st.write(f"- Max torsional shear stress τ = {tau_t.max()/1e6:.2f} MPa")
            st.write(f"- Max von Mises stress σvm = {sigma_vm.max()/1e6:.2f} MPa")

            st.write("**5. Suggested Shaft Diameter:**")
            st.write(f"d = {safe_d*1000:.1f} mm (meets safety factor = {safety_factor})")

            st.write("**6. Deflection Analysis:**")
            st.write(f"Max deflection = {y.max()*1000:.3f} mm")

            # --- Interpretation ---
            st.subheader("Interpretation of Results")
            st.write(f"""
            - The chosen diameter of **{safe_d*1000:.1f} mm** ensures stresses remain below
              the material yield strength divided by the safety factor.  
            - The von Mises stress of **{sigma_vm.max()/1e6:.2f} MPa** shows combined
              bending and torsional loading.  
            - Maximum deflection of **{y.max()*1000:.3f} mm** occurs at the midspan near the load,
              which should be checked against design limits (e.g., L/250).  
            """)

            # ✅ Save results in session_state
            st.session_state["x"] = x
            st.session_state["M"] = M
            st.session_state["T"] = T
            st.session_state["sigma_b"] = sigma_b
            st.session_state["tau_t"] = tau_t
            st.session_state["sigma_vm"] = sigma_vm
            st.session_state["y"] = y
            st.session_state["d"] = safe_d
            st.session_state["mat_choice"] = mat_choice



# --- Visualization ---
with tab2:
    st.header("Visualization")

    if "x" in st.session_state:
        x = st.session_state["x"]
        M = st.session_state["M"]
        T = st.session_state["T"]
        sigma_b = st.session_state["sigma_b"]
        tau_t = st.session_state["tau_t"]
        sigma_vm = st.session_state["sigma_vm"]
        y = st.session_state["y"]

        # --- Moment Diagram ---
        fig1, ax1 = plt.subplots()
        ax1.plot(x, M / 1e3, label="Bending Moment (kN·m)", color="blue")
        ax1.plot(x, T / 1e3, "--", label="Torque (kN·m)", color="orange")
        ax1.set_xlabel("Shaft length (m)")
        ax1.set_ylabel("Moment (kN·m)")
        ax1.legend()
        ax1.grid(True)
        ax1.set_title("Bending Moment and Torque Distribution")
        st.pyplot(fig1)

        st.subheader("Interpretation of Moment Diagram")
        st.write(f"""
        - The **blue curve** shows the bending moment along the shaft due to the applied load.  
        - The **orange dashed line** is the applied torque, which is constant along the shaft.  
        - The maximum bending moment occurs near the load application point at **x ≈ {np.argmax(np.abs(M))* (x[1]-x[0]):.2f} m**.  
        - This plot is critical because high bending moments are regions of maximum normal stress.  
        """)

        # --- Stress Plot ---
        fig2, ax2 = plt.subplots()
        ax2.plot(x, sigma_vm / 1e6, label="von Mises Stress", color="red")
        ax2.plot(x, sigma_b / 1e6, label="Bending Stress", color="green")
        ax2.plot(x, tau_t / 1e6, label="Shear Stress (torsion)", color="purple")
        ax2.set_xlabel("Shaft length (m)")
        ax2.set_ylabel("Stress (MPa)")
        ax2.legend()
        ax2.grid(True)
        ax2.set_title("Stress Distribution Along Shaft")
        st.pyplot(fig2)

        st.subheader("Interpretation of Stress Distribution")
        st.write(f"""
        - **Green curve**: Bending stress (normal stress) varies with shaft section, maximum near high bending moment regions.  
        - **Purple curve**: Shear stress from torsion is almost constant because torque is constant along shaft.  
        - **Red curve**: Von Mises stress combines bending and shear into one equivalent stress.  
        - The maximum von Mises stress is **{sigma_vm.max()/1e6:.2f} MPa**, which is compared against material yield strength to check safety.  
        """)

        # --- Deflection Plot ---
        fig3, ax3 = plt.subplots()
        ax3.plot(x, y * 1000, color="brown")
        ax3.set_xlabel("Shaft length (m)")
        ax3.set_ylabel("Deflection (mm)")
        ax3.grid(True)
        ax3.set_title("Deflection Curve")
        st.pyplot(fig3)

        st.subheader("Interpretation of Deflection Curve")
        st.write(f"""
        - The curve shows how the shaft bends under load.  
        - Maximum deflection is **{y.max()*1000:.3f} mm** at the free span near the load.  
        - Excessive deflection can cause misalignment, vibration, or even fatigue issues, even if stresses are safe.  
        - Design standards often limit deflection (e.g., **L/250** rule for shafts).  
        """)

    else:
        st.info("ℹ️ Run analysis first in the Manual Input tab.")



# --- Fatigue Analysis ---
with tab3:
    st.header("Fatigue & Stress Concentration (SCF) Analysis")

    if "sigma_b" in st.session_state:
        # --- Inputs ---
        Kt = st.number_input("Stress concentration factor (Kt)", 1.0, 3.0, 1.5, 0.1)
        Kts = st.number_input("Torsional SCF (Kts)", 1.0, 3.0, 1.2, 0.1)
        surface_factor = st.slider("Surface finish factor (ka)", 0.5, 1.0, 0.8, 0.01)
        size_factor = st.slider("Size factor (kb)", 0.5, 1.0, 0.85, 0.01)
        reliability_factor = st.slider("Reliability factor (kc)", 0.7, 1.0, 0.9, 0.01)

        mat_choice = st.session_state.get("mat_choice", "AISI_1045")
        mat = materials[mat_choice]
        Sut = mat["Sut"]

        # --- Step 1: Base endurance limit ---
        Se_prime = 0.5 * Sut
        st.write(f"Base endurance limit (Se'): {Se_prime/1e6:.2f} MPa")

        # --- Step 2: Apply modifying factors ---
        Se = Se_prime * surface_factor * size_factor * reliability_factor
        st.write(f"Modified endurance limit (Se): {Se/1e6:.2f} MPa")

        # --- Step 3: Apply stress concentrations ---
        sigma_b = st.session_state["sigma_b"] * Kt
        tau_t = st.session_state["tau_t"] * Kts
        st.write(f"Max bending stress (with Kt): {sigma_b.max()/1e6:.2f} MPa")
        st.write(f"Max torsional shear stress (with Kts): {tau_t.max()/1e6:.2f} MPa")

        # --- Step 4: Alternating and mean stresses ---
        sigma_a = np.max(sigma_b)  # assuming fully reversed load
        sigma_m = 0.0  # mean stress ~ 0 for reversed
        tau_a = np.max(tau_t)

        st.write(f"Alternating bending stress σa: {sigma_a/1e6:.2f} MPa")
        st.write(f"Mean stress σm: {sigma_m/1e6:.2f} MPa")
        st.write(f"Alternating shear stress τa: {tau_a/1e6:.2f} MPa")

        # --- Step 5: Equivalent fatigue stress ---
        sigma_eq = np.sqrt(sigma_a**2 + 3*tau_a**2)
        st.write(f"Equivalent fatigue stress (σeq): {sigma_eq/1e6:.2f} MPa")

        # --- Step 6: Goodman criterion ---
        n_f = 1 / (sigma_a/Se + sigma_m/Sut)
        st.success(f"Fatigue Safety Factor (Goodman): {n_f:.2f}")

        # --- Plot Goodman Diagram ---
        fig, ax = plt.subplots()
        σm_vals = np.linspace(0, Sut, 100)
        σa_vals = Se * (1 - σm_vals/Sut)  # Goodman line
        ax.plot(σm_vals/1e6, σa_vals/1e6, label="Goodman Line", color="red")
        ax.scatter(sigma_m/1e6, sigma_a/1e6, color="blue", s=100, label="Design Point")
        ax.set_xlabel("Mean Stress σm (MPa)")
        ax.set_ylabel("Alternating Stress σa (MPa)")
        ax.set_title("Goodman Fatigue Diagram")
        ax.legend()
        ax.grid(True)
        st.pyplot(fig)

        # --- Interpretation ---
        st.subheader("Interpretation:")
        st.write(f"""
        - The red line is the **Goodman failure boundary**. Points **below the line** are safe.  
        - The blue point represents your **design stress state** (σa = {sigma_a/1e6:.2f} MPa, σm = {sigma_m/1e6:.2f} MPa).  
        - Since your safety factor is **n = {n_f:.2f}**, the design is {"safe ✅" if n_f>1 else "unsafe ❌"}.  
        - Increasing shaft diameter or improving surface finish would **reduce stresses** and move the design point downward, increasing fatigue life.  
        """)
    else:
        st.info("ℹ️ Run static analysis first in Manual Input tab.")

        # --- Export Results ---
with tab4:
    st.header("Export Results")

    if "d" in st.session_state:
        if st.button("Download PDF Report"):
            from fpdf import FPDF

            pdf = FPDF()
            pdf.add_page()
            pdf.set_font("Arial", size=12)
            pdf.cell(200, 10, txt="Shaft Design Report", ln=1, align="C")
            pdf.cell(200, 10, txt=f"Safe Diameter: {st.session_state['d']*1000:.1f} mm", ln=1)
            pdf.cell(200, 10, txt=f"Max Stress: {st.session_state['sigma_vm'].max()/1e6:.2f} MPa", ln=1)
            pdf.cell(200, 10, txt=f"Max Deflection: {st.session_state['y'].max()*1000:.3f} mm", ln=1)

            file_path = "shaft_report.pdf"
            pdf.output(file_path)
            with open(file_path, "rb") as f:
                st.download_button("Download PDF", f, file_name="shaft_report.pdf")
    else:
        st.info("ℹ️ Please run analysis first in Manual Input tab.")


        # --- 3D Visualization ---
with tab5: 
    st.header("3D Shaft Visualization")
    uploaded_file = st.file_uploader("Upload STL file of shaft", type=["stl"])

    if uploaded_file is not None:
        from stl import mesh
        import plotly.graph_objects as go

        shaft_mesh = mesh.Mesh.from_file(uploaded_file)

        fig = go.Figure(data=[go.Mesh3d(
            x=shaft_mesh.x.flatten(),
            y=shaft_mesh.y.flatten(),
            z=shaft_mesh.z.flatten(),
            opacity=0.5,
            color='lightblue'
        )])
        fig.update_layout(scene=dict(
            xaxis=dict(visible=False), yaxis=dict(visible=False), zaxis=dict(visible=False)
        ))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("ℹ️ Upload an STL shaft model to view in 3D.")


# --- AI Assistant (Demo Mode) ---
with tab6:
    st.header("AI Assistant 🤖")
    st.write("Ask me about shaft design, safety factors, or formulas.")

    question = st.text_area("Enter your question:")

    if st.button("Ask AI (Demo)"):
        if "goodman" in question.lower():
            st.info("The Goodman criterion is a fatigue failure theory that uses mean and alternating stresses to predict safe design.")
        elif "safety factor" in question.lower():
            st.info("The safety factor is the ratio between the material's strength and the actual working stress. A value of 2 means the design is twice as strong as required.")
        elif "von mises" in question.lower():
            st.info("Von Mises stress is used in ductile materials to combine stresses from different directions into one equivalent value for comparison with yield strength.")
        else:
            st.warning("This is a demo mode. Normally, an AI assistant would give a detailed explanation using OpenAI API.")



# --- About ---
with tab4:
    st.header("About this project")
    st.markdown("""
    - **Course**: Major Project — Shaft Design with Failure Analysis  
    - **Features**: Simulation, Visualization, AI Assistant (demo)  
    - **Built with**: Python, Streamlit, Matplotlib
    - **By**: MARITO MARIO 92301701003  
    """)
