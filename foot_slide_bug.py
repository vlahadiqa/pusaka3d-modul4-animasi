"""Diagnose-and-fix: root-motion / animation-speed mismatch ("foot sliding").

A walk-cycle clip is *authored* to move the character forward by
STRIDE_PER_CYCLE metres over one full cycle (this is baked into the
animation -- e.g. read from the clip's root-motion curve, or, as here,
computed from the foot's forward excursion). The game code separately
drives the character's root node forward at SCRIPTED_SPEED m/s while the
animation plays at CYCLE_RATE cycles/s.

If SCRIPTED_SPEED != STRIDE_PER_CYCLE * CYCLE_RATE, the root moves faster
(or slower) than the legs are actually covering ground in the animation --
visually the feet slip against the floor ("foot sliding" / "ice skating").
We compute the two displacement curves (root vs. authored-animation) over
time and report the growing gap -- that gap, not a screenshot, is the
"evidence" a marker/automated test can check.
"""
from __future__ import annotations


STRIDE_PER_CYCLE = 1.0   # metres of forward travel the animation clip authored per cycle
CYCLE_RATE = 1.0         # cycles per second the AnimationPlayer plays the clip at


def root_motion_distance(scripted_speed: float, t: float) -> float:
    """Distance the root node has moved by time t, driven by a constant
    scripted speed (what a naive controller does)."""
    return scripted_speed * t


def animation_authored_distance(t: float, stride=STRIDE_PER_CYCLE, rate=CYCLE_RATE) -> float:
    """Distance the *feet* have actually walked by time t, according to the
    animation clip itself (stride length x number of cycles elapsed)."""
    return stride * rate * t


def foot_slide_at(t: float, scripted_speed: float) -> float:
    """The gap between where the root has moved to and where the animation's
    own foot contact says the character should be -- this gap is the visible
    sliding distance."""
    return root_motion_distance(scripted_speed, t) - animation_authored_distance(t)


def diagnose(scripted_speed: float, t_end: float = 5.0, dt: float = 1.0):
    """Report the foot-slide distance at each second up to t_end."""
    samples = []
    t = 0.0
    while t <= t_end + 1e-9:
        samples.append((t, foot_slide_at(t, scripted_speed)))
        t += dt
    return samples


def variable_stride_rate(t: float) -> float:
    """Animation curve whose stride changes mid-walk: 1.0 m/cycle for t < 2.5 s,
    then 1.6 m/cycle for t >= 2.5 s (at CYCLE_RATE = 1.0).
    """
    return 1.0 if t < 2.5 else 1.6


def simulate_variable_stride(use_curve_speed: bool, t_end: float = 5.0, dt: float = 0.5):
    """Integrate root position and animation foot travel across variable stride.

    When use_curve_speed=True, root velocity is read directly from the animation
    curve at each step, keeping the foot-slide gap = 0.0 at every sample.
    """
    root_x = 0.0
    anim_x = 0.0
    samples = [(0.0, 0.0)]
    t = 0.0
    steps = round(t_end / dt)
    for _ in range(steps):
        anim_v = variable_stride_rate(t) * CYCLE_RATE
        root_v = anim_v if use_curve_speed else 1.0
        root_x += root_v * dt
        anim_x += anim_v * dt
        t += dt
        samples.append((t, root_x - anim_x))
    return samples


if __name__ == "__main__":
    BUGGY_SPEED = 1.5   # scripted speed does not match the animation's own stride rate
    FIXED_SPEED = STRIDE_PER_CYCLE * CYCLE_RATE  # = 1.0 m/s: matches the animation exactly

    print("-- buggy: scripted_speed = 1.5 m/s, animation authors 1.0 m/s of travel --")
    for t, slide in diagnose(BUGGY_SPEED):
        print(f"  t={t:.0f}s  root={root_motion_distance(BUGGY_SPEED, t):.2f} m"
              f"  animation={animation_authored_distance(t):.2f} m"
              f"  foot-slide={slide:+.2f} m")

    print("\n-- fixed: scripted_speed set to STRIDE_PER_CYCLE * CYCLE_RATE = 1.0 m/s --")
    for t, slide in diagnose(FIXED_SPEED):
        print(f"  t={t:.0f}s  root={root_motion_distance(FIXED_SPEED, t):.2f} m"
              f"  animation={animation_authored_distance(t):.2f} m"
              f"  foot-slide={slide:+.2f} m")

    buggy_final = foot_slide_at(5.0, BUGGY_SPEED)
    fixed_final = foot_slide_at(5.0, FIXED_SPEED)
    print(f"\nfoot-slide after 5 s: buggy = {buggy_final:.2f} m, fixed = {fixed_final:.2f} m")
    assert abs(fixed_final) < 1e-9, "fix should zero the foot-slide gap"
    assert abs(buggy_final) > 2.0, "buggy case should show a large, visible gap"

    var_fixed = simulate_variable_stride(use_curve_speed=True)
    var_const = simulate_variable_stride(use_curve_speed=False)
    print("\n-- variable-stride curve (1.0 -> 1.6 m/s at t=2.5 s) --")
    for (t, g_fix), (_, g_con) in zip(var_fixed, var_const):
        print(f"  t={t:.1f}s  curve-driven gap={g_fix:+.3f} m  const-1.0 gap={g_con:+.3f} m")
