# Select the inventory

For a driver with a small public surface, use an explicit list.

```json
{
  "mode": "module",
  "files": ["src/sensor.c", "src/sensor.h"],
  "rules": ["A disconnected sensor must not block the main loop."],
  "ignore": []
}
```

Resolve names from the firmware root with forward slashes and exact case. Use full with an empty files array for discovery. Full indexes C/C++ files on disk, including untracked files, independently of the build. A Git base narrows either inventory to tracked differences. Update module lists after deletions. Keep a list of removed files for caller review.
