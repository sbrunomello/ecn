from .world import micro_schedule

LIMITS = dict(
    learner_rss=2**29,
    supervisor_rss=2**30,
    evidence=2**30,
    learner_wall=1800,
    job_wall=3600,
    supervisor_cpu=1800,
)


def check(**measurements):
    for name, value in measurements.items():
        if not 0 <= value <= LIMITS[name]:
            raise TimeoutError(f"{name} outside budget")


def ledger():
    jobs = {}
    for cohort, worlds in [("pilot", 4), ("confirm", 32)]:
        for w in range(worlds):
            prefix = f"{cohort}/{w}/"
            for method in (
                "ECN",
                "B0",
                "B1",
                "B2",
                "B3",
                "B4",
                "A0",
                "A1",
                "A2",
                "A3",
                "A4",
            ):
                jobs[prefix + method] = prefix + ("B1" if method == "A0" else method)
            if cohort == "pilot":
                jobs[prefix + "rename"] = prefix + "rename"
                for _, size, density, variants in micro_schedule():
                    for variant in variants:
                        job = f"{prefix}micro/{size}/{density}/{variant}"
                        jobs[job] = job
    return jobs
