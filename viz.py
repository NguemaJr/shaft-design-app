# viz.py
import matplotlib.pyplot as plt
import numpy as np
import os

plt.rcParams["figure.figsize"] = (10,5)

def plot_shear_moment(x, V, M, T=None, title=None, savepath=None):
    fig, axs = plt.subplots(2,1,sharex=True, figsize=(10,6))
    axs[0].plot(x, V, label="Shear V(x) [N]")
    axs[0].set_ylabel("Shear (N)")
    axs[0].grid(True); axs[0].legend()
    axs[1].plot(x, M/1e3, label="Bending Moment (kN·m)")
    if T is not None:
        axs[1].plot(x, T/1e3, '--', label="Torque (kN·m)")
    axs[1].set_ylabel("Moment (kN·m)"); axs[1].set_xlabel("x (m)")
    axs[1].grid(True); axs[1].legend()
    if title: plt.suptitle(title)
    plt.tight_layout(rect=[0,0,1,0.96])
    if savepath:
        os.makedirs(os.path.dirname(savepath), exist_ok=True)
        fig.savefig(savepath, dpi=300, bbox_inches='tight')
    return fig

def plot_stresses(x, sigma_b, tau_t, sigma_vm, title=None, savepath=None):
    fig, ax = plt.subplots(figsize=(10,4))
    ax.plot(x, sigma_vm/1e6, label="von Mises (MPa)")
    ax.plot(x, sigma_b/1e6, label="Bending (MPa)")
    ax.plot(x, tau_t/1e6, label="Torsion shear (MPa)")
    ax.set_xlabel("x (m)"); ax.set_ylabel("Stress (MPa)"); ax.grid(True); ax.legend()
    if title: ax.set_title(title)
    if savepath:
        os.makedirs(os.path.dirname(savepath), exist_ok=True)
        fig.savefig(savepath, dpi=300, bbox_inches='tight')
    return fig

def plot_deflection(x, y, title=None, savepath=None):
    fig, ax = plt.subplots(figsize=(10,3))
    ax.plot(x, y*1000, label="Deflection (mm)")
    ax.set_xlabel("x (m)"); ax.set_ylabel("Deflection (mm)"); ax.grid(True)
    if title: ax.set_title(title)
    if savepath:
        os.makedirs(os.path.dirname(savepath), exist_ok=True)
        fig.savefig(savepath, dpi=300, bbox_inches='tight')
    return fig
