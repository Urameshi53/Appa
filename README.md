# Appa 📦

A parcel / courier **delivery app** built with Django (server-rendered
templates). Senders request point-to-point parcel deliveries, couriers claim
and fulfil them from a shared pool, and admins oversee everything.

- **Senders** create delivery requests (pickup → drop-off, recipient, parcel
  size) and track them through a live status timeline.
- **Couriers** browse the available pool, accept a job, then move it through
  picked up → in transit → delivered.
- **Admins** see every delivery with status filters and can cancel any job.

Pricing is by parcel size (small $5 / medium $9 / large $15), computed
server-side.

## Quick start

```bash
python -m venv venv
venv\Scripts\activate            # Windows  (source venv/bin/activate on macOS/Linux)
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo       # demo users + deliveries
python manage.py runserver
```

Open http://127.0.0.1:8000/ and log in.

### Demo accounts

All share the password `appa1234`:

| Username | Role    | Lands on            |
|----------|---------|---------------------|
| `sofia`  | Sender  | My deliveries       |
| `carl`   | Courier | Courier dashboard   |
| `ada`    | Admin   | All deliveries      |

`ada` is also a Django superuser for `/admin/`.

## Delivery lifecycle

```
requested ──▶ accepted ──▶ picked_up ──▶ in_transit ──▶ delivered
    │             │
    └──────┬──────┘
           ▼
       cancelled          (senders/admins may cancel before pickup)
```

A courier claiming a `requested` job uses row-level locking, so two couriers
can't take the same parcel. Transitions are validated against the state
machine on `Delivery.TRANSITIONS`.

## Roles & permissions

- Only **senders** can create deliveries; only **couriers** can accept and
  advance them; only the **assigned courier** can update a job.
- A delivery is visible to its sender, its assigned courier, and admins.
- Admins (role `admin` or Django staff) get the oversight dashboard.

## Project layout

```
appa/          project settings & root urls
accounts/      custom User (sender/courier/admin), auth, registration
deliveries/    Delivery model + state machine, role views, templates
templates/     server-rendered pages (base, auth, sender/courier/admin)
static/css/    the app's design system
```

## Notes

- Custom user model: `accounts.User` with a `role` field.
- Built on Django's session auth and the messages framework; no JavaScript
  framework — plain server-rendered templates.
