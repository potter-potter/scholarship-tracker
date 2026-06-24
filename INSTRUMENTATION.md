
---

# 📊 INSTRUMENTATION.md

```md
# Instrumentation & Observability

## Goal

You only need enough observability to answer:

- Are emails being sent?
- Are reminders firing?
- Are users active?

No full enterprise observability stack.

---

## Logging

Use Python logging:

### Log events:

- scholarship_created
- scholarship_updated
- reminder_triggered
- email_sent
- email_failed

Example:

```python
logger.info("reminder_triggered", extra={
    "user_id": user_id,
    "scholarship_id": scholarship_id,
    "days_left": days_left
})