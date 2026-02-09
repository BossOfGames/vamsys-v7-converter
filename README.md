# phpVMS to vAMSYS Route Converter

This Python script converts phpVMS flight exports to vAMSYS Route import format and extracts airports for vAMSYS airport import.

## Usage

```bash
python convert_phpvms_to_vamsys.py <command> <input_file> [options]
```

### Commands:

- **`routes`** - Convert flights to vAMSYS routes format
- **`airports`** - Extract airports to vAMSYS airports format  
- **`both`** - Convert both routes and airports

### Examples:

```bash
# Convert routes only
python convert_phpvms_to_vamsys.py routes delivery-598-asset-633-phpVMSv7_flights.csv vamsys_routes.csv

# Extract airports only
python convert_phpvms_to_vamsys.py airports delivery-598-asset-633-phpVMSv7_flights.csv vamsys_airports.csv

# Convert both routes and airports
python convert_phpvms_to_vamsys.py both delivery-598-asset-633-phpVMSv7_flights.csv output_prefix
```

## Features

### Route Conversion
- **Day Conversion**: Converts phpVMS day numbers (1-7) to vAMSYS day names (monday-sunday)
- **Time Format**: Converts HH:MM to HHMM format
- **Flight Duration**: Converts flight time in minutes to HH:MM format
- **Flight Type Mapping**: Maps phpVMS flight types to vAMSYS types
- **Callsign Generation**: Creates callsigns from airline code + flight number
- **Complete Field Mapping**: Maps all available phpVMS fields to vAMSYS format

### Airport Extraction
- **Unique Airport Collection**: Extracts all unique airports from departure, arrival, and alternate airports
- **Airport Name Lookup**: Uses airport_db.csv to provide proper airport names
- **vAMSYS Format**: Creates CSV with ICAO/IATA, Name, Base, and Suitable Alternate columns
- **Default Values**: Sets Base and Suitable Alternate to 'false' as required

## Input Format (phpVMS)

The script expects a CSV file with the following key columns:
- `airline` - Airline ICAO code
- `flight_number` - Flight number
- `dpt_airport` - Departure airport ICAO code
- `arr_airport` - Arrival airport ICAO code
- `alt_airport` - Alternate airport ICAO code (optional)
- `days` - Day numbers (1-7) as string or concatenated digits
- `dpt_time` - Departure time (HH:MM)
- `arr_time` - Arrival time (HH:MM)
- `flight_time` - Flight duration in minutes
- `distance` - Flight distance in nautical miles
- `route` - Route waypoints
- `notes` - Route notes

## Output Formats

### vAMSYS Routes (routes command)
The script generates a CSV file compatible with vAMSYS Route import with all required fields:
- Proper day name conversion
- Formatted times and durations
- Default values for vAMSYS-specific fields
- All required boolean fields set appropriately

### vAMSYS Airports (airports command)
Creates a CSV file for vAMSYS airport import with:
- **ICAO/IATA**: Airport code from the flights data
- **Name**: Airport name looked up from airport_db.csv
- **Base**: Set to 'false' for all airports
- **Suitable Alternate**: Set to 'false' for all airports

## Airport Database

The script uses `airport_db.csv` to lookup airport names. This file should contain:
- `icao_code` - ICAO airport codes
- `iata_code` - IATA airport codes  
- `ident` - Airport identifier
- `name` - Full airport name

If the airport database file is not found, airport names will be empty in the output.

## Day Mapping

| phpVMS | vAMSYS    |
|--------|-----------|
| 1      | monday    |
| 2      | tuesday   |
| 3      | wednesday |
| 4      | thursday  |
| 5      | friday    |
| 6      | saturday  |
| 7      | sunday    |

## Flight Type Mapping

| phpVMS | vAMSYS        |
|--------|---------------|
| J      | scheduled     |
| C      | cargo         |
| H      | charter       |
| T      | training      |
| P      | repositioning |
| V      | vfr           |

## Requirements

- Python 3.x
- No additional dependencies required (uses standard library only)
- Optional: `airport_db.csv` file for airport name lookup

## Error Handling

The script will:
- Skip rows missing essential data (airline, flight_number, airports)
- Handle missing or malformed time formats
- Provide informative error messages
- Report the number of rows successfully converted
- Handle missing airport database gracefully (names will be empty)

## Example Conversions

### Routes Conversion
Input (phpVMS):
```csv
airline,flight_number,dpt_airport,arr_airport,days,dpt_time,arr_time,flight_time,distance
ITY,50,LIML,LEPA,3,07:20,09:00,100,456.8
```

Output (vAMSYS):
```csv
ID,Departure Airport (ICAO/IATA),Arrival Airport (ICAO/IATA),Type,Departure Time (HHMM),Arrival Time (HHMM),Callsign,Flight Number,Flight Length (HHMM),Flight Distance (NM),Service Days,Is Hidden,Allow Callsign Change,CS Defaults Username Opt1,CS Defaults Username Opt2,CS Defaults Aircraft Reg,_delete
,LIML,LEPA,scheduled,0720,0900,ITY50,ITY50,01:40,456.8,wednesday,FALSE,TRUE,FALSE,FALSE,FALSE,FALSE
```

### Airports Extraction
Input: Routes containing LIML, LEPA, LIRF airports

Output (vAMSYS):
```csv
ICAO/IATA,Name,Base,Suitable Alternate
LEPA,Palma de Mallorca Airport,false,false
LIML,Milano Linate Airport,false,false
LIRF,Leonardo da Vinci Rome Fiumicino Airport,false,false
```