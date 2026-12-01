from fractions import Fraction as F

TARGET = F(3)

def sizer(birth, rate):
    return (TARGET - birth) / rate, TARGET

def timer(birth, rate, scheduled_time):
    return scheduled_time, birth + rate * scheduled_time

cohort = [(F(i, 4), F(j, 2)) for i in range(4, 9) for j in range(2, 5)]
max_time_error = F(0)
max_size_error = F(0)
sizer_sizes, timer_sizes, time_ratios = [], [], []
for birth, scheduled_time in cohort:
    rate = (TARGET - birth) / scheduled_time
    ts, ds = sizer(birth, rate)
    tt, dt = timer(birth, rate, scheduled_time)
    max_time_error = max(max_time_error, abs(ts - tt))
    max_size_error = max(max_size_error, abs(ds - dt))
    # Both trajectories are birth + rate * t until division.
    assert birth + rate * ts == ds and birth + rate * tt == dt
    ts, ds = sizer(birth, rate / 2)
    tt, dt = timer(birth, rate / 2, scheduled_time)
    sizer_sizes.append(ds)
    timer_sizes.append(dt)
    time_ratios.append(ts / tt)

mean_sizer = sum(sizer_sizes) / len(cohort)
mean_timer = sum(timer_sizes) / len(cohort)
assert max_time_error == max_size_error == 0
assert set(time_ratios) == {F(2)}
assert set(sizer_sizes) == {TARGET}
assert mean_timer == F(9, 4)
print(f'Baseline ({len(cohort)} cases): maximum division-time difference = {max_time_error}; maximum division-size difference = {max_size_error}. Full linear trajectories coincide.')
print(f'Half growth rate: mean division sizes are {float(mean_sizer):.2f} (sizer) and {float(mean_timer):.2f} (timer), a gap of {float(mean_sizer - mean_timer):.2f}.')
print(f'Half growth rate: sizer/timer division-time ratio = {time_ratios[0]} in every case.')