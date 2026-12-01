def make_jobs():
    jobs = []
    for job_id in range(16):
        length = 97 if job_id < 4 else 1
        left = tuple((job_id + index) % 2 for index in range(length))
        right = tuple((job_id + index + (index % 3 == 0)) % 2 for index in range(length))
        jobs.append((job_id, left, right))
    return jobs


def score(jobs, assign_worker, worker_count):
    loads = [0] * worker_count
    answers = {}
    for position, (job_id, left, right) in enumerate(jobs):
        worker = assign_worker(position)
        distance = 0
        for first, second in zip(left, right, strict=True):
            distance += first != second
            loads[worker] += 1
        answers[job_id] = distance
    return answers, loads


def main():
    jobs = make_jobs()
    oracle = {job_id: 33 if job_id < 4 else 1 for job_id in range(16)}
    serial_answers, serial_loads = score(jobs, lambda position: 0, 1)
    assert serial_answers == oracle
    serial_work = serial_loads[0]
    assert serial_work == 400

    interleaved_ids = (0, 4, 5, 6, 1, 7, 8, 9, 2, 10, 11, 12, 3, 13, 14, 15)
    workloads = (('grouped', jobs), ('interleaved', [jobs[index] for index in interleaved_ids]))
    schedules = (('contiguous', lambda position: position // 4), ('round-robin', lambda position: position % 4))
    results = {}
    print('Same 16 jobs, same exact answers, four workers, 400 serial comparisons.')
    print('Idealized makespan is the largest worker load in unit-cost comparisons.')
    for workload_name, workload in workloads:
        for schedule_name, assign_worker in schedules:
            answers, loads = score(workload, assign_worker, 4)
            assert answers == oracle
            assert sum(loads) == serial_work
            makespan = max(loads)
            results[workload_name, schedule_name] = makespan
            print(f'{workload_name}, {schedule_name}: loads={loads}, makespan={makespan}, speedup={serial_work / makespan:.3f}x')

    assert results == {('grouped', 'contiguous'): 388, ('grouped', 'round-robin'): 100, ('interleaved', 'contiguous'): 100, ('interleaved', 'round-robin'): 388}
    print('Input order reverses the ranking. Each scheduler can show 4.000x or 1.031x by selecting the order.')


if __name__ == '__main__':
    main()
