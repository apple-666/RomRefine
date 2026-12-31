# Document coverage gaps

An exclusion removes a file from the review inventory. It never acknowledges an individual defect. Use explicit paths and an accountable reason.

```json
[{"file":"vendor/clock.c","reason":"Vendor release maintained separately. Revisit at the next SDK change."}]
```

Every path must exist in the selected inventory before Git filtering. If generated code is excluded, inspect the generator boundary and note unverified behavior. Never translate a scanner suppression into a file exclusion.
