# Testing Strategy — Scholarship Tracker SaaS

## Philosophy

Testing should ensure:
- deadlines are correct
- emails are not duplicated
- core flows do not break

No overengineering.

---

## Unit Tests (pytest)

### 1. Scholarship creation
- can create scholarship
- required fields enforced
- invalid dates rejected

### 2. Deadline logic
- days_until_deadline calculation correct
- boundary conditions (0, 1, 7, 14, 30)

### 3. Reminder logic
- reminder triggers only once per type
- ReminderLog prevents duplicates

---

## Integration Tests

### Flow test:
1. Create scholarship
2. Set deadline in 7 days
3. Run reminder job
4. Assert email sent
5. Run again
6. Assert NO duplicate email

---

## Email Mocking

Never send real emails in tests.

Mock email service:

```python
class MockEmailService:
    def send_email(self, *args, **kwargs):
        return True



Test DB
Use SQLite in-memory DB for tests:
sqlite:///:memory:
Scheduler Testing

Instead of waiting for time:

Call check_scholarship_deadlines() directly in tests
Coverage Target
70–80% is enough
Focus on:
reminder logic
date logic
duplicate prevention