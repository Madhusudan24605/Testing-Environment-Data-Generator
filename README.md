# Testing-Environment-Data-Generator

Testing environment data generator for the LAB University EV Powertrain Digital Twin project. A Python tool that generates realistic simulated EV data (battery, charging, powertrain, grid and trip data) so other teams can build and test without needing real hardware.

**Current version:** 2.6.0 · **Last updated:** 6 December 2026

Schematic map (offline):

![EMDT Test Data Generator](Screenshot.png)


Online map (OpenStreetMap):

![EMDT Test Data Generator](Screenshot1.png)

## Group members
1. Yeganeh Maleki (Backend & data checking)
2. Madhusudan Regmi (Research, data checking, handeling backlog & Readme)

## Project context
This is Group 1 of the Electric Mobility Digital Twin project, a collaboration between LAB University of Applied Sciences, LUT University, Kempower and Lahtigem. Our assignment is a Python-based testing environment with a data generator for EV powertrain simulation. Other groups (for example visualization and predictive modeling) can use our data to build dashboards and models before real hardware or real vehicle data is available.

## What it does
The app generates timestamped test data for six categories and shows it in a table, with live statistics and a GPS map:

| Data type | What it simulates |
|---|---|
| Battery Sensor | Battery readings of a Polestar 4 (capacity, current, vehicle status and more) |
| Charging Session | A charging session: location, charger type, start and end charge, energy, duration, cost |
| Powertrain & Motor | Speed, motor RPM, torque, motor and inverter temperature, efficiency, regenerative braking, drive mode |
| Grid & Energy | Regional power grid snapshot for Lahti and Päijät-Häme: load, solar, wind, EV load, renewable share |
| Vehicle Trip | A trip with start and end point, distance, duration, average speed, energy, regenerated energy, CO₂ saved, route type |
| Kempower Station Session | A charging session at one of 12 Kempower sites in Finland: station, charger model, power, charge, energy, duration, cost |

Data can be exported as **CSV, JSON, SQL or SQLite**.

## Getting started

**Requirements**
- Python 3.10 or newer recommended (tested on Python 3.13, Windows)
- Tkinter (included with the normal Python installer)
- Two optional packages:
  - `tkintermapview`: needed for the Online map tab
  - `pillow`: needed to show the banner picture

```
pip install tkintermapview pillow
```

**Run**

Keep `main.py` and `ev_banner.png` in the same folder, open a terminal in that folder and run:

```
python main.py
```

If `tkintermapview` is not installed, the Online tab shows an install hint and everything else still works. If `ev_banner.png` is missing, a plain text bar is shown instead of the banner.

## How to use
1. Choose a **Data Type**.
2. Set **Records** (1 to 10,000) and **Interval(s)**, the number of seconds between timestamps.
3. Optionally enter a **Seed** to repeat the same random values. The timestamps are not fixed by the seed yet (see Known limitations).
4. Click **Generate**. The table, the statistics panel and both maps update.
5. Other buttons: **Manual** (add a record by hand), **Copy Row**, **Delete Row**, **Clear**.
6. Export with **CSV**, **JSON**, **SQL** or **SQLite**.

## Maps
The app has two map tabs under the table. Selecting a table row highlights it on both.

- **Schematic**: an offline, simplified outline of Finland. It always works, needs no internet, and draws a sample of the points (every n-th record) so zooming and panning stay smooth with large datasets.
- **Online**: a real map with OpenStreetMap tiles (library: `tkintermapview`). It needs internet and draws at most 300 points at a time. A **Tiles: Google** button switches to Google tiles. Google does not officially allow its tile addresses outside its own Maps APIs, so use this for a quick demo only. **Open in Google Maps** opens the selected point or trip route in the browser.

The table, the statistics and every export always contain all records. Only the drawing on the maps is sampled.

## What we found and fixed

### 1. Record generation was capped at 1,000
**Problem:** The limit was a hardcoded 1,000 with no reasoning behind it. Other groups, especially predictive modeling, may need larger datasets.
**Fix:** The limit is now 10,000. One setting (`AppConfig.max_records`) controls both the Records box and the check in the generation loop.
**Verified:** 10,000 records were generated several times with no errors, in about 70 to 200 ms (group test, 11 October 2026). The full window with 10,000 rows has not been tested yet.

### 2. Record IDs could duplicate
**Problem:** Session and trip IDs were random four-digit numbers (only 9,000 possible values), so duplicates were certain at 10,000 records.
**Fix:** IDs now count up (`CHG-0001`, `TRIP-0001`, `KMP-00001`). The counters restart at each Generate, so the same seed gives the same IDs.
**Verified:** 10,000 records of each of the three types had all-unique IDs.

### 3. Trip duration did not match distance and speed
**Problem:** Distance, average speed and duration were independent random numbers, so a trip could be 600 km in 5 minutes.
**Fix:** Duration is now distance ÷ average speed.
**Verified:** 5,000 generated trips matched in every case.

### 4. Named charging stations had random locations
**Problem:** "Lahti" and "Helsinki" charging rows got a random GPS point anywhere in Finland. 459 of 496 Lahti rows were more than 50 km from Lahti.
**Fix:** Each named location has an anchor coordinate and the point is placed within about 1 km of it. "Home Charger" and "Shopping Mall" still use a random point because they are not one specific place.
**Verified:** 0 of 2,540 Lahti and Helsinki rows were farther than 3 km from their city.

### 5. Charging energy did not match the battery charge change
**Problem:** Energy was an independent random number, so a session from 30% to 60% charge could log 70 kWh. In a 5,000-row sample about 40% of rows were off by more than 20 kWh.
What it means: When a car charges, the battery goes from some start % to some end %. The energy added (in kWh) must match that change.
The problem: The energy was just a random number, unrelated to the start and end charge.
•	Example: The car starts at 30% and ends at 60%. That is 30% of a 100 kWh battery, so about 30 kWh. But the old generator could write 70 kWh, which is impossible.
•	We tested 5,000 rows. About 40% were off by more than 20 kWh.
The fix: We calculate the energy from the charge change:
energy = (end % − start %) ÷ 100 × battery size (100 kWh)
•	Example: (60 − 30) ÷ 100 × 100 = 30 kWh.
•	This now applies to both Charging Session and Kempower Station Session.
•	In Charging Session, the duration and the cost are also calculated from the energy. More energy means a longer time and a higher cost, which is what you'd expect.
How we checked: We generated 5,000 charging sessions and tested every row. The energy matched the charge change in all of them, apart from rounding.
Note > "Before, energy was random. Now it follows the battery. If the charge goes up by 30%, the energy is 30 kWh."

**Fix:** Energy is now (end charge − start charge) ÷ 100 × battery capacity, for both Charging Session and Kempower Station Session. In Charging Session, duration and cost follow from the energy.
**Verified:** In our check of 5,000 generated charging sessions, the energy matched the charge change in every row (to rounding).

### 6. Battery current did not match the vehicle status
**Problem:** Current and status were chosen separately, so a "Charging" record could have a positive (discharging) current.
What it means: The battery data has two linked fields:
•	Status: what the car is doing (Charging, Driving, Idle, Standby)
•	Current (amps): the flow of electricity in or out of the battery
Status and current were picked separately. So a record could say "Charging" but show a current as if the car were driving. That doesn't make sense.
The fix: We now pick the status first, then choose a current that fits it:
Status	Current range	Meaning
Charging	−200 to −5 A	electricity flows into the battery
Driving	5 to 200 A	electricity flows out of the battery
Idle or Standby	−2 to 2 A	almost nothing flows
Important detail: Charging uses negative numbers. That is our own convention. Some systems do it the other way round, and there is no single standard. Say this if asked, so nobody thinks we claim it's the official rule.

**Fix:** The status is chosen first, then the current: Charging −200 to −5 A, Driving 5 to 200 A, Idle or Standby −2 to 2 A. Negative current for charging is our convention, not a standard.

### 7. Vehicle specifications
**Problem:** The generator used Tesla Model 3 numbers.
**Fix:** The vehicle is now the Polestar 4. Values taken from the Polestar 4 specifications page on polestar.com (as cited in the code): battery 100 kWh, top speed 200 km/h, maximum torque 686 Nm (dual motor), maximum DC charging 200 kW, AC charging 11 kW, consumption 17.8 to 21.6 kWh/100 km (WLTP). Charging, battery and trip data all use these values.

### 8. Manual entry accepted bad input
**Problem:** `nan` and `inf` passed validation (every comparison with `nan` is false), and the form pre-filled from the last row, so saving it unchanged created a duplicate ID.
**Fix:** `nan` and `inf` are rejected with a clear error, and the form assigns the next free ID.

### 9. Statistics were hard to read
**Problem:** Values showed as `1.5e+05` and `45` instead of `150,000` and `45.3`.
The problem: Numbers were shown in raw computer style.
•	Example: 150000 showed as 1.5e+05, and 45.3 showed as 45. A reader has to decode the first one, and the second loses information.
The fix: We made simple display rules:
Size of number	How it is shown	Example
1,000 and above	thousands separator, no decimals	150,000
100 to 999	one decimal	355.7
below 100	up to 2 decimals, no trailing zeros	45.3

**Fix:** 1,000 and above: thousands separator, no decimals. 100 to 999: one decimal. Below 100: up to two decimals, trailing zeros removed.

### 10. Online map (version 2.6.0)
**Problem:** The schematic map is a simplified outline, not a real map.
**What we researched:** We compared Google Maps with a lighter option.

| | Google Maps | tkintermapview with OpenStreetMap |
|---|---|---|
| Looks | Polished and familiar, real roads and terrain | Real map, plain style |
| Internet | Required | Required |
| API key / billing | Key needed, tied to a Google Cloud billing account | None |
| Tkinter support | Not native, needs an embedded browser component | A Tkinter widget, easy to add |
| Risk | An API key in a public repo can be abused | Respect the OpenStreetMap tile usage policy |

**Decision:** We chose `tkintermapview` with OpenStreetMap. It adds a real map without a key or billing and keeps the offline Schematic tab as a fallback.

### 11. Housekeeping
The version number now follows `__version__` everywhere (file header, SQL export header), an unused variable was removed and a misleading map comment was corrected.

## Known limitations
- **Trip energy can exceed the battery.** Distance is random up to 600 km and energy is distance × consumption, so a trip can need up to about 130 kWh. About 15% of trips need more than the 100 kWh battery holds.
- **Trip distance is not tied to the GPS points.** Start and end are independent random points in Finland, so the straight-line distance between them rarely equals `distance_km`.
- **Speed, motor RPM and torque are independent random numbers**, so a record can show a slow car with a motor near maximum RPM. A physics-based version exists separately and is not merged yet (see Future improvements).
- **Random GPS points come from a rectangle around Finland**, so some fall in the sea or in neighbouring countries.
- **A seed does not fix `timestamp`.** It uses the current time, so repeat runs differ in that column.
- **Export and Delete Row stay clickable while data is generating.** Only Generate, Manual and Clear are locked, so clicking them mid-generation could leave the table half updated.
- **Kempower station details are approximate** and have not been checked against official sources.
- **The data is synthetic.** Most fields are random and independent, and records do not form a continuous time series for one vehicle.
- **The Online map needs internet** and the `tkintermapview` package.
- **No automated tests yet.** All checks so far were done by hand.
- **Not yet tested:** the full window with 10,000 records (table fill time, map zoom and pan, all four exports).
## Future improvements
- Merge the physics-based powertrain version: motor RPM from speed using wheel size and gear ratio (RPM = speed ÷ wheel circumference × gear ratio) and torque from a motor torque curve instead of random numbers.
- Limit trip distance so trip energy never exceeds the battery, and tie it to the start and end points.
- Check random GPS points against Finland's real border instead of a rectangle.
- Make the seed also fix timestamps, and lock Export and Delete Row while generating.
- Verify Kempower station details against official sources.
- Test the full app with 10,000 records.
- Add automated tests for the generators and validators.
- Generate per-vehicle time series with continuously changing charge, speed and position.

