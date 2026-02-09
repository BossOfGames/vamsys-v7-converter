---
mode: agent
---
We are making a python script that converts the phpVMS Flights CSV file to the vAMSYS Route import format.

The vAMSYS Route import format is a CSV file with the following columns:

| Column                        | Description                                                                                     | Required | Example                         |
|-------------------------------|-------------------------------------------------------------------------------------------------|----------|---------------------------------|
| ID                            | vAMSYS Record ID, must be empty when creating a record. Is set by vAMSYS, never created by VAs. | Yes      | 989                             |
| Departure Airport (ICAO/IATA) |                                                                                                 | Yes      | EGSS                            |
| Arrival Airport (ICAO/IATA)   |                                                                                                 | Yes      | EYKA                            |
| Type                          |                                                                                                 | Yes      | scheduled                       |
| Start Date                    | In format yyyy-mm-dd hh:mm:ss                                                                   |          | 2025-04-01 00:00:00             |
| End Date                      | In format yyyy-mm-dd hh:mm:ss                                                                   |          | 2026-04-01 00:00:00             |
| Departure Time (HHMM)         | In format hh:mm                                                                                 |          | 08:00                           |
| Arrival Time (HHMM)           | In format hh:mm                                                                                 |          | 10:30                           |
| Callsign                      |                                                                                                 | Yes      | VTA4LJ                          |
| Flight Number                 |                                                                                                 | Yes      | VT421                           |
| Altitude                      | Altitude/Flight Level in feet                                                                   |          | 36000                           |
| Cost Index                    | Can be left empty for inheritance from Aircraft and Fleet, a number between 0 and 999 or AUTO   |          | AUTO                            |
| Flight Length (HHMM)          | In format hh:mm                                                                                 |          | 02:30                           |
| Flight Distance (NM)          |                                                                                                 |          |                                 |
| Service Days                  | Comma separated list of weekday names                                                           |          | monday, tuesday, friday, sunday |
| Routing                       | Routing (waypoints and airways)                                                                 |          |                                 |
| Remarks                       | Route Remarks for Pilots to see                                                                 |          |                                 |
| Internal Remarks              | Internal Remarks for You to see                                                                 |          |                                 |
| Tags                          | Comma separated list of tags                                                                    |          | Summer, Boeing                  |
| Is Hidden                     | Boolean TRUE/FALSE                                                                              | Yes      | FALSE                           |
| Flight Rules                  | SimBrief Integration Field                                                                      |          | i                               |
| Flight Type                   | SimBrief Integration Field                                                                      |          | s                               |
| Allow Callsign Change         | Boolean TRUE/FALSE                                                                              | Yes      | TRUE                            |
| CS Defaults Username Opt1     | Boolean TRUE/FALSE                                                                              | Yes      | FALSE                           |
| CS Defaults Username Opt2     | Boolean TRUE/FALSE                                                                              | Yes      | FALSE                           |
| CS Defaults Aircraft Reg      | Boolean TRUE/FALSE                                                                              | Yes      | FALSE                           |
| Callsign Generator Str        |                                                                                                 |          | [A-Z][A-Z][0-9][0-9]            |
| Pax LF ID                     | Loadfactor ID                                                                                   |          |                                 |
| Pax Luggage LF ID             | Loadfactor ID                                                                                   |          |                                 |
| Cargo LF ID                   | Loadfactor ID                                                                                   |          |                                 |
| Cargo Volume LF ID            | Loadfactor ID                                                                                   |          |                                 |
| Container IDs                 | Comma Separated Container IDs                                                                   |          | 558, 559, 610                   |
| Fleet IDs                     | Comma Separated Fleet IDs                                                                       | Yes      | 16, 18                          |
| SB MEL Fuel                   | SimBrief Integration Field                                                                      |          |                                 |
| SB MEL Fuel Units             | SimBrief Integration Field                                                                      |          |                                 |
| SB ATC Fuel                   | SimBrief Integration Field                                                                      |          |                                 |
| SB ATC Fuel Units             | SimBrief Integration Field                                                                      |          |                                 |
| SB WXX Fuel                   | SimBrief Integration Field                                                                      |          |                                 |
| SB WXX Fuel Units             | SimBrief Integration Field                                                                      |          |                                 |
| SB Extra Fuel                 | SimBrief Integration Field                                                                      |          |                                 |
| SB Extra Fuel Units           | SimBrief Integration Field                                                                      |          |                                 |
| SB Tankering Fuel             | SimBrief Integration Field                                                                      |          |                                 |
| SB Tankering Fuel Units       | SimBrief Integration Field                                                                      |          |                                 |
| SB Min FOB                    | SimBrief Integration Field                                                                      |          |                                 |
| SB Min FOB Units              | SimBrief Integration Field                                                                      |          |                                 |
| SB Min FOD                    | SimBrief Integration Field                                                                      |          |                                 |
| SB Min FOD Units              | SimBrief Integration Field                                                                      |          |                                 |
| SB Pax Wgt                    | SimBrief Integration Field                                                                      |          |                                 |
| SB Bag Wgt                    | SimBrief Integration Field                                                                      |          |                                 |
| SB Enroute Altn               | SimBrief Integration Field                                                                      |          |                                 |
| _delete                       | Whether to Delete Entry                                                                         | Yes      | FALSE                           |



Departure/Arrival ICAO/IATA is self explanatory;
Type - scheduled, cargo, charter, training, repositioning, vfr
Start/End Date - in format yyyy-mm-dd hh:mm:ss
Departure/Arrival time - in format hh:mm
Callsign/Flight Number/Altitude/Cost Index - When converting from the phpVMS format, this will be a combination of the ICAO airline code and the flight number, e.g. VT421 for a flight with the airline code VT and flight number 421.
Flight Length - in hh:mm - the duration of the flight
Flight Distance - in nautical miles, the distance covered by the flight
Service Days -  comma separated list of weekday names like monday, tuesday, wednesday. Empty value means 'Daily'
Routing - the route
Remarks - route remarks for pilots to see
Internal Remarks - remarks for VA to see
Tags - comma separated list of tags
Is Hidden - TRUE/FALSE - whether the route is hidden
Flight Rules - SimBrief integration field
Flight Type - SimBrief integration field
Allow Callsign Change - VA Preference, TRUE/FALSE
CS Defaults Username Opt1 -  VA Preference, TRUE/FALSE
CS Defaults Username Opt2  -  VA Preference, TRUE/FALSE
CS Defaults Aircraft Reg - VA Preference, TRUE/FALSE
Callsign Generator Str -  [A-Z][A-Z][0-9][0-9] for example
Pax LF ID - Loadfactor ID for the Pax loadfactor VA wishes to use
Pax Luggage LF ID -  Loadfactor ID for the Pax loadfactor VA wishes to use
Cargo LF ID -  Loadfactor ID for the Pax loadfactor VA wishes to use
Cargo Volume LF ID -  Loadfactor ID for the Pax loadfactor VA wishes to use
Container IDs - comma separated list of IDs of the cargo containers VA wishes to be used on the route
Fleet IDs - comma separated list of Fleet IDs which can be used on this route

The input file will be in the phpVMS export format. The biggest change of note is that phpVMS uses integers for the days of the week, whereas vAMSYS uses the names of the days. The mapping is as follows:

| phpVMS | vAMSYS  |
|--------|---------|
| 1      | monday  |
| 2      | tuesday |
| 3      | wednesday|
| 4      | thursday|
| 5      | friday  |
| 6      | saturday|
| 7      | sunday  |

