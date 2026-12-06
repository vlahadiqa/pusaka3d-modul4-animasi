"""Personal 3-bone right-arm chain for Lab 1 (bahu-siku, siku-pergelangan, pergelangan-ujung jari).

STATUS DATA: ESTIMASI, BELUM DIUKUR (typical adult arm lengths, cm).
TODO_USER: Replace with actual measured lengths and pose angles (see docs/TODO_USER.md).
"""
from __future__ import annotations

from fk import Bone, forward_kinematics

# ESTIMASI, BELUM DIUKUR (satuan: cm)
MY_CHAIN_STATUS = "ESTIMASI, BELUM DIUKUR"
MY_BONES = [
    Bone(30.0, 40.0),   # bahu -> siku (l1 = 30 cm, theta1 = 40 deg)
    Bone(26.0, 50.0),   # siku -> pergelangan (l2 = 26 cm, theta2 = 50 deg)
    Bone(18.0, -15.0),  # pergelangan -> ujung jari (l3 = 18 cm, theta3 = -15 deg)
]


def run_my_chain():
    """Evaluate FK on the personal 3-bone right-arm pose."""
    return forward_kinematics(MY_BONES)


if __name__ == "__main__":
    positions, angles = run_my_chain()
    labels = ["bahu", "siku", "pergelangan", "ujung_jari"]
    print(f"Status data: {MY_CHAIN_STATUS}")
    for i, (label, pos) in enumerate(zip(labels, positions)):
        if i == 0:
            print(f"{label:12s} = ({pos[0]:.3f}, {pos[1]:.3f}) cm")
        else:
            print(
                f"{label:12s} = ({pos[0]:.3f}, {pos[1]:.3f}) cm   "
                f"global angle = {angles[i - 1]:.1f} deg"
            )
