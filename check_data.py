from pathlib import Path

report = Path("reports") / "pytest_report.html"

print("=" * 70)
print("AC-18 : Pytest Report")
print("=" * 70)

if report.exists():
    print("HTML report exists: PASS")
    print("Size (KB):", round(report.stat().st_size / 1024, 2))
else:
    print("HTML report NOT FOUND")

print()

print("Reminder:")
print("Verify that the HTML report shows:")
print("• 60+ tests collected")
print("• 0 failures")