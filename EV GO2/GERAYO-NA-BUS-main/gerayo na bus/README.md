# Rwanda Bus Booking System

Complete working bus booking platform for Rwanda with:

- Search routes and buses
- Online booking + demo payment
- Ticket with **bus plate number**
- My Bookings + cancel
- Live map tracking (demo GPS)
- **Driver dashboard** with date-grouped trip history, passenger list, and shared passenger GPS map
- Admin dashboard with driver application review, bus verification, and government fare controls

## Requirements

- **Python 3.10, 3.11 or 3.12 recommended** (Python 3.14 may work with this version)
- Only one package: Flask

## How to open (Windows)

1. Extract the ZIP folder.
2. Open the folder in VS Code **or** open a terminal inside the folder.
3. Run:

```powershell
py -m pip install -r requirements.txt
py app.py
```

**Or** double-click `run.bat`.

4. Open your browser:

**http://127.0.0.1:5000**

## Demo accounts

| Role      | Email                  | Password  | Notes                          |
|-----------|------------------------|-----------|--------------------------------|
| Admin     | admin@rwandabus.rw     | admin123  | Full admin dashboard           |
| Passenger | passenger@demo.rw      | demo123   | Book tickets, track bus        |
| Driver    | driver1@rwandabus.rw   | driver123 | After login enter plate **RAD 100A** |
| Driver 2  | driver2@rwandabus.rw   | driver123 | Plate example: **RAD 110A**    |

## Driver flow

1. Login as driver.
2. Enter the **bus plate** you are driving (must exist, e.g. RAD 100A).
3. See today’s schedules, paid passengers, seats taken / remaining.
4. Open full passenger list (auto-refreshes).
5. Click **Complete tour** when the trip finishes.

## Notes

- Payments are **demo only** — no real money is taken.
- Bus tracking shows **sample GPS** points (clearly labelled demo).
- Database is created automatically in `instance/bus_booking.db` on first run.
- No React, Node, or npm required.

## If you get errors

- Prefer **Python 3.12**: download from https://www.python.org/downloads/
- Always use: `py -m pip install -r requirements.txt` then `py app.py`
- Do not delete the `instance` folder to fix an error; it contains your saved bookings and users. Back it up before making database changes.


## Updated driver trips and login
- Driver accounts use the shared login page: choose Driver, enter email/phone, personal password, and the individual company access code.
- Demo driver 1: driver1@rwandabus.rw / driver123 / HORIZON-DRV-100
- Demo driver 2: driver2@rwandabus.rw / driver123 / HORIZON-DRV-110
- Demo admin: admin@rwandabus.rw / admin123 (choose Administrator).
- Demo passenger: passenger@demo.rw / demo123 (choose Passenger).
- Drivers can set trips, review them on a confirmation screen, and publish them. Published trips appear in passenger bus search and the admin schedules page.
- On first run, the app safely adds the new workflow columns and tables to an existing SQLite database. Back up your database before using a real production database.
- The homepage hero now uses static/images/ritco-kigali-hero.webp.


## Five new driver and admin improvements

1. **Government route fares:** Admin opens Admin Dashboard → Government Fares. Imported demo fares start as *Unverified*. Check the current official government fare notice, enter the verified amount and source/reference, and only then mark the route Verified. The fare is synchronized to schedules and passenger search/booking. Drivers cannot enter or edit fares. The project does not contain a verified government tariff dataset, so the administrator must supply and check the official figures.
2. **Daily journey archive:** Driver journeys are grouped by travel date. Completing a trip marks it completed and keeps the record visible in the driver's history; there is no driver delete action.
3. **Passenger GPS sharing:** A passenger with a confirmed booking opens My Bus and chooses “Share my current location”. The browser asks for GPS permission. The assigned driver sees shared passenger pins on that trip's dashboard map. Passengers can stop sharing. GPS requires HTTPS on a deployed website (localhost is allowed for local testing).
4. **Driver application:** Use the “Apply for driver registration” link on the login page. Applicants provide identity and driving-licence details, company, requested approved bus plate and password. The application remains pending until the administrator checks the original documents and approves it. The administrator then provides the generated driver access code to the driver.
5. **Bus verification and driver access:** New buses are unverified by default. Admin must verify the bus on Admin → Buses. A driver can only use the verified bus assigned to their account. Admin → Users can suspend or reactivate driver accounts.

### Recommended first-run setup after updating

1. Start the app normally with `py app.py`; the existing database is migrated automatically.
2. Sign in as admin and open **Routes** to add any missing routes (for example Ngororero → Kigali).
3. Open **Government Fares** and confirm each official fare against the latest government tariff publication before marking it Verified.
4. Add new buses and mark each one Verified.
5. Review driver applications and approve only after checking the original identity/licence documents and assigning a verified bus.

The existing demo driver accounts remain available with their original assigned plates and access codes.


## Multi-company administration (GERAYO update)

- Select **Super Administrator** on the login page to manage the platform. The first run creates a Super Admin account and prints its temporary password in the terminal. Save it immediately. If the legacy demo admin exists, it is converted to Super Admin and its old demo password is rotated; the new temporary password is printed once.
- The Super Admin creates a company and its first Company Admin together. The system displays a one-time activation OTP and the company verification password once; share them privately with that administrator. The OTP expires after 48 hours.
- The Company Admin activates the invitation at `/admin/activate`, chooses a personal password, then signs in using email/phone, company name, personal password and company verification password.
- Company Admin pages and database queries are scoped to that admin's company. Companies are deactivated rather than hard-deleted so old bookings and ticket history remain intact.
- Government fare management and route catalogue administration remain platform-level Super Admin functions. Company Admins cannot override government fares.
- For deployment, set a strong `SECRET_KEY`, and optionally set `SUPER_ADMIN_EMAIL`, `SUPER_ADMIN_PHONE`, and `SUPER_ADMIN_PASSWORD` as environment variables before the first database initialization. Do not deploy using development defaults.


## Temporary local demo accounts (testing only)

This ZIP enables local demo accounts by default so the Super Admin and one Company Admin can be tested. Do not deploy with these credentials.

| Role | Login email | Personal password | Extra login information |
|---|---|---|---|
| Super Admin | `superadmin@gerayo.demo.rw` | `GerayoSuper123!` | Select **Super Administrator** |
| Company Admin | `admin@volcano.demo.rw` | `VolcanoAdmin123!` | Full name: `Volcano Demo Admin`; company: `Volcano Express`; company verification password: `VolcanoCompany123!` |

The Company Admin demo account is scoped to Volcano Express. To disable demo account seeding before hosting, set the environment variable `GERAYO_DEMO_ACCOUNTS=0` and remove the demo accounts from the local database. Replace the development secret key with a strong production secret and configure real OTP delivery before deployment.


## Driver password update
Drivers create their personal password when applying. After company administrator approval and verified-bus assignment, the driver signs in using email/phone and that password only. The old individual driver access-code field is no longer required. Drivers can change their password from the **Change Password** navigation link after signing in.
