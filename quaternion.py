"""Quaternions from scratch: construction, slerp, and a gimbal-lock
demonstration comparing Euler angles against quaternions.

No library (no scipy.spatial.transform, no numpy-quaternion) -- everything
is a 4-tuple (w, x, y, z) and plain trig/arithmetic, per the from-scratch
rule (MASTER Sec 3.2 item 2).
"""
from __future__ import annotations

import math


def quat_from_axis_angle(axis, angle_deg):
    ax, ay, az = axis
    norm = math.sqrt(ax * ax + ay * ay + az * az)
    ax, ay, az = ax / norm, ay / norm, az / norm
    half = math.radians(angle_deg) / 2.0
    s = math.sin(half)
    return (math.cos(half), ax * s, ay * s, az * s)


def quat_dot(q0, q1):
    return sum(a * b for a, b in zip(q0, q1))


def quat_scale(q, s):
    return tuple(c * s for c in q)


def quat_add(q0, q1):
    return tuple(a + b for a, b in zip(q0, q1))


def quat_negate(q):
    return tuple(-c for c in q)


def quat_norm(q):
    return math.sqrt(sum(c * c for c in q))


def quat_normalize(q):
    n = quat_norm(q)
    return tuple(c / n for c in q)


def quat_mul(q0, q1):
    """Hamilton product of two quaternions (w, x, y, z)."""
    w0, x0, y0, z0 = q0
    w1, x1, y1, z1 = q1
    return (
        w0 * w1 - x0 * x1 - y0 * y1 - z0 * z1,
        w0 * x1 + x0 * w1 + y0 * z1 - z0 * y1,
        w0 * y1 - x0 * z1 + y0 * w1 + z0 * x1,
        w0 * z1 + x0 * y1 - y0 * x1 + z0 * w1,
    )


def drift_demo(steps: int = 5000, renormalize_every: int | None = None):
    """Demonstrate quaternion norm drift across repeated multiplications
    with and without periodic renormalization.
    """
    q = (1.0, 0.0, 0.0, 0.0)
    dq = quat_from_axis_angle((1.0, 2.0, 3.0), 1.37)
    samples = []
    checkpoint = max(1, steps // 5)
    for i in range(1, steps + 1):
        q = quat_mul(q, dq)
        if renormalize_every and i % renormalize_every == 0:
            q = quat_normalize(q)
        if i % checkpoint == 0:
            samples.append((i, quat_norm(q)))
    return quat_norm(q), samples


def quat_rotate_vec(q, v):
    """Rotate 3D vector v by unit quaternion q = (w, x, y, z)."""
    w, qx, qy, qz = q
    vx, vy, vz = v
    # t = 2 * cross(q_vec, v)
    tx = 2.0 * (qy * vz - qz * vy)
    ty = 2.0 * (qz * vx - qx * vz)
    tz = 2.0 * (qx * vy - qy * vx)
    # v' = v + w * t + cross(q_vec, t)
    return (
        vx + w * tx + (qy * tz - qz * ty),
        vy + w * ty + (qz * tx - qx * tz),
        vz + w * tz + (qx * ty - qy * tx),
    )


def _vec_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _vec_cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _vec_normalize(v):
    n = math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2])
    return (v[0] / n, v[1] / n, v[2] / n)


def matrix_to_quat(m):
    """Convert a 3x3 orthonormal rotation matrix to unit quaternion (w, x, y, z)."""
    m00, m01, m02 = m[0]
    m10, m11, m12 = m[1]
    m20, m21, m22 = m[2]
    trace = m00 + m11 + m22
    if trace > 0.0:
        s = 2.0 * math.sqrt(trace + 1.0)
        w = 0.25 * s
        x = (m21 - m12) / s
        y = (m02 - m20) / s
        z = (m10 - m01) / s
    elif m00 > m11 and m00 > m22:
        s = 2.0 * math.sqrt(1.0 + m00 - m11 - m22)
        w = (m21 - m12) / s
        x = 0.25 * s
        y = (m01 + m10) / s
        z = (m02 + m20) / s
    elif m11 > m22:
        s = 2.0 * math.sqrt(1.0 + m11 - m00 - m22)
        w = (m02 - m20) / s
        x = (m01 + m10) / s
        y = 0.25 * s
        z = (m12 + m21) / s
    else:
        s = 2.0 * math.sqrt(1.0 + m22 - m00 - m11)
        w = (m10 - m01) / s
        x = (m02 + m20) / s
        y = (m12 + m21) / s
        z = 0.25 * s
    return quat_normalize((w, x, y, z))


def look_at_quaternion(eye, target, up=(0.0, 1.0, 0.0)):
    """Build a unit quaternion orienting local -Z toward target from eye."""
    forward = _vec_normalize(_vec_sub(target, eye))
    right = _vec_normalize(_vec_cross(forward, up))
    cam_up = _vec_cross(right, forward)
    # Columns are +X (right), +Y (cam_up), +Z (-forward) so -Z faces target.
    basis = [
        [right[0], cam_up[0], -forward[0]],
        [right[1], cam_up[1], -forward[1]],
        [right[2], cam_up[2], -forward[2]],
    ]
    return matrix_to_quat(basis)


def slerp_path_orientations(positions, target, up=(0.0, 1.0, 0.0), steps_per_segment=4):
    """Compute look-at quaternions at positions and slerp smoothly between them."""
    if len(positions) < 2:
        return [look_at_quaternion(p, target, up) for p in positions]
    key_quats = []
    for p in positions:
        q = look_at_quaternion(p, target, up)
        if key_quats and quat_dot(key_quats[-1], q) < 0.0:
            q = quat_negate(q)
        key_quats.append(q)

    orientations = []
    n_seg = len(key_quats) - 1
    for i in range(n_seg):
        q0, q1 = key_quats[i], key_quats[i + 1]
        steps = steps_per_segment if i < n_seg - 1 else steps_per_segment + 1
        for k in range(steps):
            t = k / steps_per_segment
            orientations.append(slerp(q0, q1, t))
    return orientations


def slerp(q0, q1, t: float):
    """Spherical linear interpolation between two unit quaternions."""
    cos_theta = quat_dot(q0, q1)
    if cos_theta < 0.0:  # take the short way round
        q1 = quat_negate(q1)
        cos_theta = -cos_theta
    cos_theta = max(-1.0, min(1.0, cos_theta))
    if cos_theta > 0.9995:  # nearly identical: linear interpolation is safe
        result = quat_add(quat_scale(q0, 1.0 - t), quat_scale(q1, t))
    else:
        theta = math.acos(cos_theta)
        sin_theta = math.sin(theta)
        coeff0 = math.sin((1.0 - t) * theta) / sin_theta
        coeff1 = math.sin(t * theta) / sin_theta
        result = quat_add(quat_scale(q0, coeff0), quat_scale(q1, coeff1))
    n = math.sqrt(sum(c * c for c in result))
    return tuple(c / n for c in result)


def quat_to_axis_angle(q):
    w, x, y, z = q
    w = max(-1.0, min(1.0, w))
    angle = 2.0 * math.degrees(math.acos(w))
    s = math.sqrt(max(0.0, 1.0 - w * w))
    if s < 1e-8:
        return (0.0, 0.0, 1.0), angle
    return (x / s, y / s, z / s), angle


def euler_xyz_to_matrix(pitch_deg, yaw_deg, roll_deg):
    """Intrinsic X (pitch) -> Y (yaw) -> Z (roll), a common engine order."""
    p, y, r = (math.radians(a) for a in (pitch_deg, yaw_deg, roll_deg))
    cx, sx = math.cos(p), math.sin(p)
    cy, sy = math.cos(y), math.sin(y)
    cz, sz = math.cos(r), math.sin(r)
    rx = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]
    ry = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]
    rz = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]

    def matmul(a, b):
        return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]

    return matmul(matmul(rz, ry), rx)


def euler_xzy_to_matrix(pitch_deg, yaw_deg, roll_deg):
    """Alternative order: M = Rx(pitch) @ Rz(roll) @ Ry(yaw).

    Here the *middle* axis is Z (roll), not Y (yaw): at roll = +90 deg,
    Rz(90) maps the inner Y-axis onto -X, so Rx(pitch) @ Rz(90) @ Ry(yaw)
    collapses to Rx(pitch - yaw) @ Rz(90). Only (pitch - yaw) is observable.
    """
    p, y, r = (math.radians(a) for a in (pitch_deg, yaw_deg, roll_deg))
    cx, sx = math.cos(p), math.sin(p)
    cy, sy = math.cos(y), math.sin(y)
    cz, sz = math.cos(r), math.sin(r)
    rx = [[1, 0, 0], [0, cx, -sx], [0, sx, cx]]
    ry = [[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]
    rz = [[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]

    def matmul(a, b):
        return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]

    return matmul(matmul(rx, rz), ry)


def gimbal_lock_xzy_demo():
    """Verify analytically & numerically that Rx*Rz*Ry locks on roll=90 deg,
    NOT on yaw=90 deg.
    """
    m1 = euler_xzy_to_matrix(20.0, 10.0, 90.0)
    m2 = euler_xzy_to_matrix(15.0, 5.0, 90.0)
    locked_diff = max(abs(m1[i][j] - m2[i][j]) for i in range(3) for j in range(3))

    y1 = euler_xzy_to_matrix(20.0, 90.0, 10.0)
    y2 = euler_xzy_to_matrix(15.0, 90.0, 5.0)
    yaw_diff = max(abs(y1[i][j] - y2[i][j]) for i in range(3) for j in range(3))
    return locked_diff, yaw_diff


def running_example_slerp():
    """Module 4 running example: slerp 40% from identity to a 90 deg yaw
    (about +Y) quaternion."""
    identity = (1.0, 0.0, 0.0, 0.0)
    yaw90 = quat_from_axis_angle((0, 1, 0), 90.0)
    return slerp(identity, yaw90, 0.4)


def gimbal_lock_demo():
    """This engine applies intrinsic X(pitch) then Y(yaw) then Z(roll)
    (matrix = Rz(roll) @ Ry(yaw) @ Rx(pitch)) -- for that order, the *middle*
    axis (yaw) is the one that locks: at yaw = +90 deg, the pitch and roll
    axes both end up rotating the model about the same world axis, so only
    their *difference* (pitch - roll) is observable, not each independently.
    We show this by picking three (pitch, roll) pairs that all keep
    pitch - roll = 10 deg fixed while yaw = 90 deg, and confirming the
    resulting matrices are identical even though pitch and roll each change.
    """
    m1 = euler_xyz_to_matrix(20.0, 90.0, 10.0)   # pitch=20, roll=10 -> diff=10
    m2 = euler_xyz_to_matrix(15.0, 90.0, 5.0)    # pitch=15, roll=5  -> diff=10
    m3 = euler_xyz_to_matrix(10.0, 90.0, 0.0)    # pitch=10, roll=0  -> diff=10
    max_diff_12 = max(abs(m1[i][j] - m2[i][j]) for i in range(3) for j in range(3))
    max_diff_13 = max(abs(m1[i][j] - m3[i][j]) for i in range(3) for j in range(3))
    return max_diff_12, max_diff_13


if __name__ == "__main__":
    q = running_example_slerp()
    print(f"slerp(identity, yaw90, t=0.4) = ({q[0]:.4f}, {q[1]:.4f}, {q[2]:.4f}, {q[3]:.4f})")
    axis, angle = quat_to_axis_angle(q)
    print(f"  -> axis {tuple(round(c,3) for c in axis)}, angle {angle:.2f} deg (expect 36.00 deg = 0.4 x 90)")

    d12, d13 = gimbal_lock_demo()
    print(f"gimbal lock: max|M(20,90,10) - M(15,90,5)| = {d12:.2e}")
    print(f"gimbal lock: max|M(20,90,10) - M(10,90,0)| = {d13:.2e}")
    print("  -> both ~0: at yaw=90, only (pitch-roll) matters -- one DOF is lost")

    n_raw, s_raw = drift_demo(steps=5000, renormalize_every=None)
    n_ren, s_ren = drift_demo(steps=5000, renormalize_every=10)
    print("\nquaternion norm drift over 5000 multiplications:")
    print("  step  | no renorm norm     | renorm every 10")
    for (st, nr), (_, rr) in zip(s_raw, s_ren):
        print(f"  {st:5d} | {nr:.15f} | {rr:.15f}")
