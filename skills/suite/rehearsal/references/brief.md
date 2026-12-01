# Brief

Write a brief before changing a surface: `.flow/briefs/<surface>.md`, where `<surface>` is the name the journey stages. `flow.py run` reads its States and Sizes and prints `state unshot:` or `size unshot:` for any it has no frame of.

```markdown
# Brief: settings

## Job
Let the user sync now and see when the last sync happened.

## Primary action
Sync now.

## States
- idle: never synced
- syncing: in progress
- synced: after a sync
- error: the sync failed
- long text: the longest localized label

## Sizes
- 420x200 default
- 360x200 minimum

## Reject
- A spinner that stays after the sync finishes
- Status shown by color alone
```

- **Job and primary action** decide hierarchy: one thing is the most prominent, or nothing is (settings that apply on change).
- **States** are every condition a user can meet, not only the happy path. Typical: empty, loading, content, error, permission denied, disabled, long text. In the journey, label each shot with `state <name>` right after it.
- **Sizes** are `WxH` in points: at least the default and the minimum the window allows.
- **Reject** lists the patterns this surface must not have; read them back when you look at the frames.
