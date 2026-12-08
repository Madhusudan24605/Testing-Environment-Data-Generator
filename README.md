# Testing-Environment-Data-Generator

Testing environment data generator for the LAB University EV Powertrain Digital Twin project. A Python tool that generates realistic simulated EV data (battery, charging, powertrain, grid and trip data) so other teams can build and test without needing real hardware.

**Current version:** 2.6.0 · **Last updated:** 6 December 2026

Schematic map (offline):

![EMDT Schematic map](Screenshot.png)

Online map (OpenStreetMap):

![EMDT Online map](Screenshot1.png)

## Group members
1. Yeganeh Maleki: backend code and data checking
2. Madhusudan Regmi: research, data checking, project backlog and README

## Project context
This is Group 1 of the Electric Mobility Digital Twin project, a collaboration between LAB University of Applied Sciences, LUT University, Kempower and Lahtigem. Our assignment is a Python-based testing environment with a data generator for EV powertrain simulation. Other groups (for example visualization and predictive modeling) can use our data to build dashboards and models before real hardware or real vehicle data is available.

## Our contribution
We started from version 2.5.0 of the generator. We tested it, found data that did not make sense, fixed it, and released version 2.6.0.

| | What we did |
|---|---|
| **Yeganeh Maleki** | Wrote and changed the code (backend), and checked the generated data. |
| **Madhusudan Regmi** | Researched the problems and the options (for example the map comparison), checked the data, kept the project backlog and wrote this README. |

Every item in "What we found and fixed" below is also a finished card on our GitHub Project board (Group 1, Testing Environment Data Generator).

| Change | Board card |
|---|---|
| 1. Record limit raised to 10,000 | #11 |
| 2. Duplicate IDs fixed | #12 |
| 3. Trip duration matches distance and speed | #35 |
| 4. Charging station locations are real | #36 |
| Maps stay smooth with large data (see Maps) | #37 |
| 5. Charging and Kempower energy follow the charge change | #38 |
| 6. Battery current matches vehicle status | #39 |
| 7. Polestar 4 specifications | #40 |
| 10. Online map | #41 |
| 8. Invalid numbers blocked in manual entry | #42 |
| 8. Manual entry gets unique IDs | #43 |
| 9. Statistics easier to read | #44 |
| 11. Housekeeping | #45 |
| README added | #46 |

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

The examples below come from real runs of the current code (version 2.6.0).

### 1. Record generation was capped at 1,000

**Problem:** The limit was a hardcoded 1,000 with no reasoning behind it. Other groups, especially predictive modeling, may need larger datasets.

**Fix:** The limit is now 10,000. One setting (`AppConfig.max_records`) controls both the Records box and the check in the generation loop, so the two cannot disagree.

**Verified:** 10,000 records were generated several times with no errors, in about 70 to 200 ms (group test, 11 October 2026). The full window with 10,000 rows has not been tested yet.

### 2. Record IDs could duplicate

**Problem:** Session and trip IDs were random four-digit numbers. There are only 9,000 four-digit numbers (1000 to 9999), so with 10,000 records at least 1,000 IDs must repeat.

**Fix:** IDs now count up and restart at each Generate, so the same seed gives the same IDs.

**Example:** `CHG-0001`, `CHG-0002`, `CHG-0003`, ... then `TRIP-0001` and `KMP-00001` for the other types.

**Verified:** 10,000 records of each of the three types had all-unique IDs.

### 3. Trip duration did not match distance and speed

**Problem:** Distance, average speed and duration were independent random numbers, so a trip could be 600 km in 5 minutes. That would mean a speed of 7,200 km/h.

**Fix:** Duration is now calculated: duration = distance ÷ average speed.

**Example (from a run):** `TRIP-0001` has distance 195.0 km and average speed 91.6 km/h.  
195.0 ÷ 91.6 = 2.13 hours = 127.7 minutes, and the record shows duration 128 min.

**Verified:** 5,000 generated trips matched in every case.

### 4. Named charging stations had random locations

**Problem:** "Lahti" and "Helsinki" charging rows got a random GPS point anywhere in Finland. 459 of 496 Lahti rows were more than 50 km from Lahti.

**Fix:** Each named location has an anchor coordinate and the point is placed within about 1 km of it. "Home Charger" and "Shopping Mall" still use a random point because they are not one specific place.

**Example (from a run):** "Lahti Fast Charger" got latitude 60.9846 and longitude 25.6591, which is inside Lahti. Before the fix, 459 of 496 Lahti rows were more than 50 km away.

**Verified:** 0 of 2,540 Lahti and Helsinki rows were farther than 3 km from their city.

### 5. Charging energy did not match the battery charge change

**Problem:** Energy was an independent random number, so a session from 30% to 60% charge could log 70 kWh. In a 5,000-row sample about 40% of rows were off by more than 20 kWh.

**Fix:** Energy is now calculated from the charge change, for both Charging Session and Kempower Station Session:

> energy (kWh) = (end charge % − start charge %) ÷ 100 × battery capacity (100 kWh)

In Charging Session, duration and cost follow from the energy.

**Example (from a run):** `CHG-0001` starts at 19.7% and ends at 64.5%.  
(64.5 − 19.7) ÷ 100 × 100 kWh = 44.8 kWh, and the record shows 44.8 kWh.  
A simple case: 30% to 60% is 30% of 100 kWh, so 30 kWh, not 70 kWh.

**Verified:** In our check of 5,000 generated charging sessions, the energy matched the charge change in every row (to rounding).

### 6. Battery current did not match the vehicle status

**Problem:** Current and status were chosen separately, so a "Charging" record could have a positive (discharging) current.

**Fix:** The status is chosen first, then a current that fits it:

| Status | Allowed current | Meaning |
|---|---|---|
| Charging | −200 to −5 A | electricity flows into the battery |
| Driving | 5 to 200 A | electricity flows out of the battery |
| Idle or Standby | −2 to 2 A | almost nothing flows |

**Example (one run of 40 battery records):** Charging rows ranged from −168.9 to −5.7 A, Driving rows from 8.9 to 166.5 A, Idle rows from −2.0 to 1.9 A and Standby rows from −1.9 to 1.2 A. No row was outside its range.

Negative current for charging is our convention, not a standard. Some systems use the opposite sign.

### 7. Vehicle specifications

**Problem:** The generator used Tesla Model 3 numbers.

**Fix:** The vehicle is now the Polestar 4. Values taken from the Polestar 4 specifications page on polestar.com (as cited in the code): battery 100 kWh, top speed 200 km/h, maximum torque 686 Nm (dual motor), maximum DC charging 200 kW, AC charging 11 kW, consumption 17.8 to 21.6 kWh/100 km (WLTP). Charging, battery and trip data all use these values.

### 8. Manual entry accepted bad input

**Problem 1:** `nan` ("not a number") and `inf` (infinity) passed validation. The check asks "is the value too small or too big?", and for `nan` both answers are "no", so it was accepted.

**Fix:** The program now first checks that the value is a real, finite number.

**Example (from the code):**

| Typed | Result |
|---|---|
| `45.3` | accepted |
| `nan` | error: must be a finite number |
| `inf` | error: must be a finite number |
| `-inf` | error: must be a finite number |
| `abc` | error: must be a number |

**Problem 2:** The form was pre-filled with the last row, so saving it unchanged created a second record with the same ID (for example two `KMP-00010`).

**Fix:** The form now assigns the next free ID (`KMP-00011`).

### 9. Statistics were hard to read

**Problem:** Values showed as `1.5e+05` and `45` instead of `150,000` and `45.3`.

**Fix:** Simple display rules:

| Size of number | How it is shown | Example |
|---|---|---|
| 1,000 and above | thousands separator, no decimals | 150000 shows as `150,000` |
| 100 to 999 | one decimal | 355.7 shows as `355.7` |
| below 100 | up to two decimals, trailing zeros removed | 45.3 shows as `45.3`, 45.0 shows as `45` |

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
Small cleanup, no new feature. The version number is now defined once (`__version__ = "2.6.0"`) and used in the window title, the footer, the start-up log and the SQL export header. An unused variable was removed and a misleading map comment was corrected.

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

## References
- Polestar 4 specifications: polestar.com, Polestar 4 SUV specifications page (cited in the source code)
- OpenStreetMap: https://www.openstreetmap.org
- OpenStreetMap tile usage policy: https://operations.osmfoundation.org/policies/tiles/
- TkinterMapView (`tkintermapview`): https://github.com/TomSchimansky/TkinterMapView
- Google Maps Platform Terms of Service: https://cloud.google.com/maps-platform/terms
- Python `tkinter`: https://docs.python.org/3/library/tkinter.html
- Python `threading` and `queue` (used for background generation): https://docs.python.org/3/library/threading.html
