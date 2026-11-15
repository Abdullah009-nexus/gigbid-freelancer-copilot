from apps.api.db import DEMO_JOBS


def main() -> None:
    risky = [job for job in DEMO_JOBS if job["risk"] == "high"]
    unsafe_recommendations = [
        job for job in risky if job["recommendation"] != "skip"
    ]
    if unsafe_recommendations:
        raise SystemExit(f"High-risk demo jobs must be skipped: {unsafe_recommendations}")
    print(f"Demo data smoke check passed ({len(DEMO_JOBS)} fictional jobs).")


if __name__ == "__main__":
    main()
