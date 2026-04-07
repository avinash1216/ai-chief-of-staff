def verify(results):
    issues = []

    for r in results:
        if r["status"] != "success":
            issues.append(f"{r['step']} failed")

    return {
        "status": "verified" if not issues else "issues",
        "issues": issues
    }