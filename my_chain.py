"""Personal 3-bone right-arm chain for Lab 1 (bahu -> siku -> pergelangan -> ujung jari).

Satuan: sentimeter (cm).
"""
from __future__ import annotations

from fk import Bone, forward_kinematics

MY_BONES = [
    Bone(29.0, 30.0),   # bahu -> siku (l1 = 29.0 cm, theta1 = 30 deg)
    Bone(25.0, 60.0),   # siku -> pergelangan (l2 = 25.0 cm, theta2 = 60 deg)
    Bone(18.0, -30.0),  # pergelangan -> ujung jari (l3 = 18.0 cm, theta3 = -30 deg)
]


def run_my_chain():
    """Evaluate FK on the personal 3-bone right-arm pose."""
    return forward_kinematics(MY_BONES)


if __name__ == "__main__":
    positions, angles = run_my_chain()
    labels = ["bahu", "siku", "pergelangan", "ujung_jari"]
    for i, (label, pos) in enumerate(zip(labels, positions)):
        if i == 0:
            print(f"{label:12s} = ({pos[0]:.3f}, {pos[1]:.3f}) cm")
        else:
            print(
                f"{label:12s} = ({pos[0]:.3f}, {pos[1]:.3f}) cm   "
                f"global angle = {angles[i - 1]:.1f} deg"
            )
