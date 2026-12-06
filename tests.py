"""Module 4 test suite -- every from-scratch example checked against its
hand-worked number. Run: python tests.py -> ALL CHECKS PASSED (N ok)
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from fk import (
    Bone, forward_kinematics,
    running_example as fk_running_example,
    personal_three_bone_example as fk_personal_example,
)
from my_chain import run_my_chain
from ik import solve_two_bone_ik, UnreachableTarget, running_example as ik_running_example
from spline import (
    catmull_rom_point, sample_path, load_camera_path, load_my_camera_path,
    running_example as spline_running_example,
)
from quaternion import (
    quat_from_axis_angle, quat_dot, quat_norm, quat_rotate_vec,
    slerp, quat_to_axis_angle, look_at_quaternion, slerp_path_orientations,
    euler_xyz_to_matrix, gimbal_lock_demo, gimbal_lock_xzy_demo, drift_demo,
    running_example_slerp,
)
from foot_slide_bug import foot_slide_at, diagnose, simulate_variable_stride

_checks = 0


def check(name, got, want, tol=1e-6):
    global _checks
    ok = abs(got - want) <= tol if isinstance(want, (int, float)) else got == want
    status = "ok" if ok else "FAIL"
    print(f"[{status}] {name}: got={got!r} want={want!r}")
    assert ok, f"{name}: got {got!r}, want {want!r}"
    _checks += 1


def check_point(name, got, want, tol=1e-3):
    for g, w in zip(got, want):
        check(f"{name} ({w})", g, w, tol)


def test_fk():
    positions, angles = fk_running_example()
    shoulder, elbow, hand = positions
    check_point("E1 fk shoulder", shoulder, (0.0, 0.0))
    check_point("E1 fk elbow", elbow, (2.598, 1.500))
    check_point("E1 fk hand", hand, (2.598, 3.500))
    check("E1 fk elbow global angle", angles[0], 30.0)
    check("E1 fk hand global angle", angles[1], 90.0)

    # Personal 3-bone right-arm chain (29, 25, 18 cm; local angles 30, 60, -30 deg)
    my_pos, my_ang = run_my_chain()
    bahu, siku, pergelangan, ujung_jari = my_pos
    check_point("my_chain bahu", bahu, (0.0, 0.0), tol=1e-9)
    check_point("my_chain siku", siku, (25.115, 14.500), tol=1e-3)
    check_point("my_chain pergelangan", pergelangan, (25.115, 39.500), tol=1e-3)
    check_point("my_chain ujung_jari", ujung_jari, (34.115, 55.088), tol=1e-3)
    check("my_chain global angles", my_ang, [30.0, 90.0, 60.0])

    # fk.py personal_three_bone_example matches hand-worked values
    p3_pos, p3_ang = fk_personal_example()
    check_point("fk 3-bone fingertip", p3_pos[-1], (27.6401, 62.6703), tol=1e-3)
    check("fk 3-bone angles", p3_ang, [40.0, 90.0, 75.0])


def test_ik():
    theta1, theta2, hand, target = ik_running_example()
    check("E2 ik theta1", theta1, -13.18, tol=0.01)
    check("E2 ik theta2", theta2, 70.53, tol=0.01)
    check_point("E2 ik FK-of-solution", hand, target, tol=1e-9)

    # Elbow-down solution must also land on the exact same target via FK.
    t1_down, t2_down = solve_two_bone_ik(3.0, 2.0, (4.0, 1.0), elbow="down")
    check("E2 ik elbow-down theta2", t2_down, -70.53, tol=0.01)
    down_pos, _ = forward_kinematics([Bone(3.0, t1_down), Bone(2.0, t2_down)])
    check_point("E2 ik elbow-down FK-of-solution", down_pos[-1], (4.0, 1.0), tol=1e-9)

    # Exact reachability boundaries: d = l1 + l2 and d = |l1 - l2|
    for label, b_target in [("outer edge d=l1+l2", (5.0, 0.0)), ("inner edge d=|l1-l2|", (1.0, 0.0))]:
        bt1, bt2 = solve_two_bone_ik(3.0, 2.0, b_target)
        b_pos, _ = forward_kinematics([Bone(3.0, bt1), Bone(2.0, bt2)])
        check_point(f"ik boundary {label}", b_pos[-1], b_target, tol=1e-9)

    # Unreachable target must raise, not silently clamp.
    try:
        solve_two_bone_ik(1.0, 1.0, (10.0, 0.0))
    except UnreachableTarget:
        pass
    else:
        raise AssertionError("expected UnreachableTarget for a target outside [0,2]")
    print("[ok] unreachable target correctly raises UnreachableTarget")
    global _checks
    _checks += 1


def test_spline():
    q = spline_running_example()
    check_point("E3 catmull-rom q(0.5)", q, (3.0, 1.0))

    cps = load_camera_path()
    check("camera_path.json control point count", len(cps), 5)
    root_dir = Path(__file__).resolve().parent
    godot_json = json.loads((root_dir / "godot_project" / "data" / "camera_path.json").read_text(encoding="utf-8"))
    godot_cps = [tuple(float(v) for v in pt) for pt in godot_json["control_points"]]
    check("godot_project/data/camera_path.json matches data/camera_path.json", godot_cps, cps)
    path = sample_path(cps, samples_per_segment=10)
    check_point("camera path starts at first control point", path[0], cps[0], tol=1e-9)
    check_point("camera path ends at last control point", path[-1], cps[-1], tol=1e-9)

    my_cps = load_my_camera_path()
    check("my_camera_path.json has >=4 control points", len(my_cps) >= 4, True)
    godot_my_json = json.loads((root_dir / "godot_project" / "data" / "my_camera_path.json").read_text(encoding="utf-8"))
    godot_my_cps = [tuple(float(v) for v in pt) for pt in godot_my_json["control_points"]]
    check("godot_project/data/my_camera_path.json matches data/my_camera_path.json", godot_my_cps, my_cps)
    my_path = sample_path(my_cps, samples_per_segment=10)
    check_point("my camera path starts at first control point", my_path[0], my_cps[0], tol=1e-9)
    check_point("my camera path ends at last control point", my_path[-1], my_cps[-1], tol=1e-9)


def test_quaternion():
    q = running_example_slerp()
    check_point("E4 slerp(id, yaw90, 0.4)", q, (0.9511, 0.0, 0.3090, 0.0), tol=1e-3)
    axis, angle = quat_to_axis_angle(q)
    check("E4 slerp result angle", angle, 36.0, tol=1e-2)

    # slerp at the endpoints must return the endpoints exactly.
    identity = (1.0, 0.0, 0.0, 0.0)
    yaw90 = quat_from_axis_angle((0, 1, 0), 90.0)
    check_point("slerp t=0 -> q0", slerp(identity, yaw90, 0.0), identity, tol=1e-9)
    check_point("slerp t=1 -> q1", slerp(identity, yaw90, 1.0), yaw90, tol=1e-9)

    d12, d13 = gimbal_lock_demo()
    check("gimbal lock: pitch/roll trade-off invisible (pair 1)", d12, 0.0, tol=1e-9)
    check("gimbal lock: pitch/roll trade-off invisible (pair 2)", d13, 0.0, tol=1e-9)

    xzy_locked, xzy_yaw = gimbal_lock_xzy_demo()
    check("Rx*Rz*Ry locks at roll=90 (pitch-yaw=10)", xzy_locked, 0.0, tol=1e-9)
    check("Rx*Rz*Ry does NOT lock at yaw=90", xzy_yaw > 0.05, True)

    # Search whether any (pitch, roll) at yaw=90 matches Quaternion(normalize(1,1,0), 120 deg)
    q_120 = quat_from_axis_angle((1.0, 1.0, 0.0), 120.0)
    ex = quat_rotate_vec(q_120, (1.0, 0.0, 0.0))
    ey = quat_rotate_vec(q_120, (0.0, 1.0, 0.0))
    ez = quat_rotate_vec(q_120, (0.0, 0.0, 1.0))
    mq_120 = [[ex[i], ey[i], ez[i]] for i in range(3)]
    min_quat_euler_diff = min(
        max(abs(euler_xyz_to_matrix(p, 90.0, r)[i][j] - mq_120[i][j]) for i in range(3) for j in range(3))
        for p in range(-180, 180, 5)
        for r in (0.0, 45.0, 90.0, -45.0)
    )
    check("yaw=90 cannot reach Quaternion((1,1,0), 120 deg) (min diff = 0.75)", min_quat_euler_diff, 0.75, tol=1e-6)

    # However, Euler CAN reach Quaternion((1,1,0), 120 deg) when yaw is free (~37.76 deg).
    yaw_free = math.degrees(math.asin(-mq_120[2][0]))
    pitch_free = math.degrees(math.atan2(mq_120[2][1], mq_120[2][2]))
    roll_free = math.degrees(math.atan2(mq_120[1][0], mq_120[0][0]))
    m_free = euler_xyz_to_matrix(pitch_free, yaw_free, roll_free)
    free_diff = max(abs(m_free[i][j] - mq_120[i][j]) for i in range(3) for j in range(3))
    check("Euler with free yaw (~37.76 deg) matches Quaternion((1,1,0), 120 deg)", free_diff, 0.0, tol=1e-9)

    # look_at_quaternion: unit norm and local -Z points toward target.
    eye = (8.0, 3.0, 0.0)
    target = (0.0, 2.0, 0.0)
    q_look = look_at_quaternion(eye, target)
    check("look_at_quaternion unit norm", quat_norm(q_look), 1.0, tol=1e-9)
    fwd = quat_rotate_vec(q_look, (0.0, 0.0, -1.0))
    dx, dy, dz = target[0] - eye[0], target[1] - eye[1], target[2] - eye[2]
    dlen = math.sqrt(dx * dx + dy * dy + dz * dz)
    want_fwd = (dx / dlen, dy / dlen, dz / dlen)
    dot_fwd = fwd[0] * want_fwd[0] + fwd[1] * want_fwd[1] + fwd[2] * want_fwd[2]
    check("look_at_quaternion -Z points to target", dot_fwd, 1.0, tol=1e-9)

    # slerp_path_orientations: unit norm and uniform angular speed per segment.
    seg_quats = slerp_path_orientations([(8.0, 3.0, 0.0), (0.0, 3.0, 8.0)], target, steps_per_segment=5)
    check("slerp_path_orientations sample count", len(seg_quats), 6)
    max_norm_err = max(abs(quat_norm(sq) - 1.0) for sq in seg_quats)
    check("slerp_path_orientations all unit norm", max_norm_err, 0.0, tol=1e-9)
    step_angles = [
        math.degrees(2.0 * math.acos(max(-1.0, min(1.0, abs(quat_dot(a, b))))))
        for a, b in zip(seg_quats, seg_quats[1:])
    ]
    angle_spread = max(step_angles) - min(step_angles)
    check("slerp_path_orientations uniform angular step", angle_spread, 0.0, tol=1e-6)

    norm_no_renorm, _ = drift_demo(steps=5000, renormalize_every=None)
    norm_renorm, _ = drift_demo(steps=5000, renormalize_every=10)
    check("renormalize_every=10 keeps unit norm", abs(norm_renorm - 1.0), 0.0, tol=1e-12)
    check("no renorm drifts farther than renorm", abs(norm_no_renorm - 1.0) > abs(norm_renorm - 1.0), True)


def test_foot_slide_bug():
    buggy = foot_slide_at(5.0, 1.5)
    fixed = foot_slide_at(5.0, 1.0)
    check("foot-slide bug, buggy speed, t=5s", buggy, 2.5)
    check("foot-slide bug, fixed speed, t=5s", fixed, 0.0, tol=1e-9)
    # the gap must grow monotonically over time in the buggy case
    samples = diagnose(1.5)
    diffs = [b[1] - a[1] for a, b in zip(samples, samples[1:])]
    assert all(d > 0 for d in diffs), "foot-slide gap should grow every second in the buggy case"
    print("[ok] foot-slide gap grows monotonically in the buggy case")
    global _checks
    _checks += 1

    var_fixed = simulate_variable_stride(use_curve_speed=True)
    max_var_gap = max(abs(gap) for _, gap in var_fixed)
    check("variable-stride curve-driven gap stays 0 at all samples", max_var_gap, 0.0, tol=1e-9)
    var_const = simulate_variable_stride(use_curve_speed=False)
    check("variable-stride constant-speed lags behind", abs(var_const[-1][1]) > 1.0, True)


if __name__ == "__main__":
    test_fk()
    test_ik()
    test_spline()
    test_quaternion()
    test_foot_slide_bug()
    print(f"\nALL CHECKS PASSED ({_checks} ok)")
