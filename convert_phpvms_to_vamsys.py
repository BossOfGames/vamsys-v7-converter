#!/usr/bin/env python3
"""
phpVMS to vAMSYS Route Converter
Converts phpVMS flights CSV export to vAMSYS Route import format
"""

import csv
import sys
import os
import json
from typing import Dict, List, Optional, Set
from datetime import datetime


class OperatorLoader:
    """Loads operator information from operators.json file"""
    
    def __init__(self, operators_file: str = "operators.json"):
        self.operators_file = operators_file
        self.operators_db = {}
        self.load_operators()
    
    def load_operators(self):
        """Load operators database from JSON file"""
        if not os.path.exists(self.operators_file):
            print(f"Warning: Operators file '{self.operators_file}' not found.")
            print("IATA codes will not be available for flight numbers.")
            return
        
        try:
            with open(self.operators_file, 'r', encoding='utf-8') as f:
                operators_data = json.load(f)
                
            for operator in operators_data:
                icao_code = operator.get('icao_code')
                iata_code = operator.get('iata_code')
                
                # Only process if both codes exist and are strings
                if icao_code and iata_code and isinstance(icao_code, str) and isinstance(iata_code, str):
                    icao_clean = icao_code.strip()
                    iata_clean = iata_code.strip()
                    
                    # Store mapping from ICAO to IATA
                    if icao_clean and iata_clean:
                        self.operators_db[icao_clean] = iata_clean
            
            print(f"Loaded {len(self.operators_db)} operator ICAO to IATA mappings")
        except Exception as e:
            print(f"Error loading operators database: {e}")
    
    def get_iata_code(self, icao_code: str) -> str:
        """Get IATA code from ICAO code, fallback to ICAO if not found"""
        if not icao_code:
            return ""
        
        # Return IATA if found, otherwise return original ICAO
        return self.operators_db.get(icao_code.upper(), icao_code)


class AirportExtractor:
    """Extracts unique airports from phpVMS data and creates vAMSYS airport import CSV"""
    
    def __init__(self, airport_db_file: str = "airport_db.csv"):
        self.airport_db_file = airport_db_file
        self.airport_db = {}
        self.load_airport_db()
    
    def load_airport_db(self):
        """Load airport database from CSV file"""
        if not os.path.exists(self.airport_db_file):
            print(f"Warning: Airport database file '{self.airport_db_file}' not found.")
            print("Airport names will be empty in the output.")
            return
        
        try:
            with open(self.airport_db_file, 'r', encoding='utf-8', newline='') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    icao = row.get('icao_code', '').strip()
                    iata = row.get('iata_code', '').strip()
                    ident = row.get('ident', '').strip()
                    name = row.get('name', '').strip()
                    
                    # Store by ICAO code if available
                    if icao:
                        self.airport_db[icao] = name
                    # Also store by IATA code if available
                    if iata:
                        self.airport_db[iata] = name
                    # Store by ident as fallback
                    if ident:
                        self.airport_db[ident] = name
            
            print(f"Loaded {len(self.airport_db)} airports from database")
        except Exception as e:
            print(f"Error loading airport database: {e}")
    
    def get_airport_name(self, code: str) -> str:
        """Get airport name from code (ICAO or IATA)"""
        if not code:
            return ""
        return self.airport_db.get(code.upper(), "")
    
    def extract_airports_from_flights(self, input_file: str) -> Set[str]:
        """Extract unique airport codes from phpVMS flights CSV"""
        airports = set()
        
        if not os.path.exists(input_file):
            raise FileNotFoundError(f"Input file not found: {input_file}")
        
        try:
            with open(input_file, 'r', encoding='utf-8', newline='') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    dpt_airport = row.get('dpt_airport', '').strip()
                    arr_airport = row.get('arr_airport', '').strip()
                    alt_airport = row.get('alt_airport', '').strip()
                    
                    if dpt_airport:
                        airports.add(dpt_airport.upper())
                    if arr_airport:
                        airports.add(arr_airport.upper())
                    if alt_airport:
                        airports.add(alt_airport.upper())
        
        except Exception as e:
            raise Exception(f"Error reading flights file: {str(e)}")
        
        return airports
    
    def create_vamsys_airports_csv(self, airports: Set[str], output_file: str) -> None:
        """Create vAMSYS airport import CSV"""
        headers = ['ICAO/IATA', 'Name', 'Base', 'Suitable Alternate']
        
        try:
            with open(output_file, 'w', encoding='utf-8', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=headers)
                writer.writeheader()
                
                for airport_code in sorted(airports):
                    airport_name = self.get_airport_name(airport_code)
                    
                    row = {
                        'ICAO/IATA': airport_code,
                        'Name': airport_name,
                        'Base': 'false',
                        'Suitable Alternate': 'false'
                    }
                    writer.writerow(row)
            
            print(f"Created airport CSV with {len(airports)} airports: {output_file}")
        
        except Exception as e:
            raise Exception(f"Error creating airport CSV: {str(e)}")


class PhpVMSToVAMSYSConverter:
    """Converter class for phpVMS to vAMSYS route format conversion"""
    
    # Day mapping from phpVMS integers to vAMSYS day names
    DAY_MAPPING = {
        '1': 'monday',
        '2': 'tuesday', 
        '3': 'wednesday',
        '4': 'thursday',
        '5': 'friday',
        '6': 'saturday',
        '7': 'sunday'
    }
    
    # Flight type mapping
    FLIGHT_TYPE_MAPPING = {
        'J': 'scheduled',  # Passenger
        'C': 'cargo',      # Cargo
        'H': 'charter',    # Charter
        'T': 'training',   # Training
        'P': 'repositioning', # Positioning
        'V': 'vfr'         # VFR
    }
    
    def __init__(self):
        self.output_headers = [
            'ID', 'Departure Airport (ICAO/IATA)', 'Arrival Airport (ICAO/IATA)',
            'Type', 'Start Date', 'End Date', 'Departure Time (HHMM)', 
            'Arrival Time (HHMM)', 'Callsign', 'Flight Number', 'Altitude',
            'Cost Index', 'Flight Length (HHMM)', 'Flight Distance (NM)',
            'Service Days', 'Routing', 'Remarks', 'Internal Remarks', 'Tags',
            'Is Hidden', 'Flight Rules', 'Flight Type', 'Allow Callsign Change',
            'CS Defaults Username Opt1', 'CS Defaults Username Opt2',
            'CS Defaults Aircraft Reg', 'Callsign Generator Str', 'Pax LF ID',
            'Pax Luggage LF ID', 'Cargo LF ID', 'Cargo Volume LF ID',
            'Container IDs', 'Fleet IDs', 'SB MEL Fuel', 'SB MEL Fuel Units',
            'SB ATC Fuel', 'SB ATC Fuel Units', 'SB WXX Fuel', 'SB WXX Fuel Units',
            'SB Extra Fuel', 'SB Extra Fuel Units', 'SB Tankering Fuel',
            'SB Tankering Fuel Units', 'SB Min FOB', 'SB Min FOB Units',
            'SB Min FOD', 'SB Min FOD Units', 'SB Pax Wgt', 'SB Bag Wgt',
            'SB Enroute Altn', '_delete'
        ]
        self.operator_loader = OperatorLoader()
    
    def convert_days(self, days_str: str) -> str:
        """Convert phpVMS days format to vAMSYS format"""
        if not days_str or days_str.strip() == '':
            return ''  # Empty means daily
        
        # Handle multiple day combinations like "1234567"
        day_names = []
        for digit in str(days_str):
            if digit in self.DAY_MAPPING:
                day_names.append(self.DAY_MAPPING[digit])
        
        return ', '.join(day_names) if day_names else ''
    
    def convert_time_format(self, time_str: str) -> str:
        """Convert time from HH:MM to HHMM format"""
        if not time_str or time_str.strip() == '':
            return ''
        
        # Remove colons and ensure 4 digits
        time_clean = time_str.replace(':', '')
        if len(time_clean) == 4:
            return time_clean
        elif len(time_clean) == 3:
            return '0' + time_clean
        elif len(time_clean) == 2:
            return time_clean + '00'
        else:
            return time_str  # Return as-is if format is unexpected
    
    def convert_flight_time_to_duration(self, flight_time_minutes: str) -> str:
        """Convert flight time in minutes to HH:MM format"""
        if not flight_time_minutes or flight_time_minutes.strip() == '':
            return ''
        
        try:
            minutes = int(float(flight_time_minutes))
            hours = minutes // 60
            mins = minutes % 60
            return f"{hours:02d}:{mins:02d}"
        except (ValueError, TypeError):
            return ''
    
    def get_flight_type(self, phpvms_type: str) -> str:
        """Convert phpVMS flight type to vAMSYS type"""
        return self.FLIGHT_TYPE_MAPPING.get(phpvms_type, 'scheduled')
    
    def create_callsign(self, airline: str, flight_number: str) -> str:
        """Create callsign from airline code and flight number (uses ICAO)"""
        if not airline or not flight_number:
            return ''
        return f"{airline}{flight_number}"
    
    def create_flight_number(self, airline: str, flight_number: str) -> str:
        """Create flight number using IATA code from airline ICAO code"""
        if not airline or not flight_number:
            return ''
        
        # Get IATA code from ICAO code, fallback to ICAO if not found
        iata_code = self.operator_loader.get_iata_code(airline)
        return f"{iata_code}{flight_number}"
    
    def convert_row(self, phpvms_row: Dict[str, str]) -> Dict[str, str]:
        """Convert a single phpVMS row to vAMSYS format"""
        vamsys_row = {}
        
        # Initialize all columns with empty values
        for header in self.output_headers:
            vamsys_row[header] = ''
        
        # Map the fields
        vamsys_row['ID'] = ''  # Always empty for new records
        vamsys_row['Departure Airport (ICAO/IATA)'] = phpvms_row.get('dpt_airport', '')
        vamsys_row['Arrival Airport (ICAO/IATA)'] = phpvms_row.get('arr_airport', '')
        vamsys_row['Type'] = self.get_flight_type(phpvms_row.get('flight_type', ''))
        vamsys_row['Start Date'] = phpvms_row.get('start_date', '')
        vamsys_row['End Date'] = phpvms_row.get('end_date', '')
        vamsys_row['Departure Time (HHMM)'] = self.convert_time_format(phpvms_row.get('dpt_time', ''))
        vamsys_row['Arrival Time (HHMM)'] = self.convert_time_format(phpvms_row.get('arr_time', ''))
        vamsys_row['Callsign'] = self.create_callsign(phpvms_row.get('airline', ''), phpvms_row.get('flight_number', ''))
        vamsys_row['Flight Number'] = self.create_flight_number(phpvms_row.get('airline', ''), phpvms_row.get('flight_number', ''))
        vamsys_row['Altitude'] = phpvms_row.get('level', '')
        vamsys_row['Cost Index'] = ''  # Not available in phpVMS format
        vamsys_row['Flight Length (HHMM)'] = self.convert_flight_time_to_duration(phpvms_row.get('flight_time', ''))
        # Convert distance to integer if possible
        distance_str = phpvms_row.get('distance', '')
        try:
            distance_int = int(float(distance_str)) if distance_str else ''
        except ValueError:
            distance_int = ''
        vamsys_row['Flight Distance (NM)'] = str(distance_int) if distance_int != '' else ''
        vamsys_row['Service Days'] = self.convert_days(phpvms_row.get('days', ''))
        vamsys_row['Routing'] = phpvms_row.get('route', '')
        vamsys_row['Remarks'] = phpvms_row.get('notes', '')
        vamsys_row['Internal Remarks'] = ''
        vamsys_row['Tags'] = ''
        vamsys_row['Is Hidden'] = 'FALSE'
        vamsys_row['Flight Rules'] = ''
        vamsys_row['Flight Type'] = ''
        vamsys_row['Allow Callsign Change'] = 'TRUE'
        vamsys_row['CS Defaults Username Opt1'] = 'FALSE'
        vamsys_row['CS Defaults Username Opt2'] = 'FALSE'
        vamsys_row['CS Defaults Aircraft Reg'] = 'FALSE'
        vamsys_row['Callsign Generator Str'] = ''
        vamsys_row['Pax LF ID'] = ''
        vamsys_row['Pax Luggage LF ID'] = ''
        vamsys_row['Cargo LF ID'] = ''
        vamsys_row['Cargo Volume LF ID'] = ''
        vamsys_row['Container IDs'] = ''
        #vamsys_row['Fleet IDs'] = phpvms_row.get('subfleets', '')
        # SimBrief fields all empty
        for sb_field in ['SB MEL Fuel', 'SB MEL Fuel Units', 'SB ATC Fuel', 'SB ATC Fuel Units',
                        'SB WXX Fuel', 'SB WXX Fuel Units', 'SB Extra Fuel', 'SB Extra Fuel Units',
                        'SB Tankering Fuel', 'SB Tankering Fuel Units', 'SB Min FOB', 'SB Min FOB Units',
                        'SB Min FOD', 'SB Min FOD Units', 'SB Pax Wgt', 'SB Bag Wgt', 'SB Enroute Altn']:
            vamsys_row[sb_field] = ''
        
        vamsys_row['_delete'] = 'FALSE'
        
        return vamsys_row
    
    def convert_file(self, input_file: str, output_file: str) -> None:
        """Convert the entire CSV file"""
        if not os.path.exists(input_file):
            raise FileNotFoundError(f"Input file not found: {input_file}")
        
        rows_converted = 0
        
        try:
            with open(input_file, 'r', encoding='utf-8', newline='') as infile:
                reader = csv.DictReader(infile)
                
                with open(output_file, 'w', encoding='utf-8', newline='') as outfile:
                    writer = csv.DictWriter(outfile, fieldnames=self.output_headers)
                    writer.writeheader()
                    
                    for row in reader:
                        # Skip rows that don't have essential data
                        if not row.get('airline') or not row.get('flight_number') or not row.get('dpt_airport') or not row.get('arr_airport'):
                            continue
                        
                        converted_row = self.convert_row(row)
                        writer.writerow(converted_row)
                        rows_converted += 1
        
        except Exception as e:
            raise Exception(f"Error processing file: {str(e)}")
        
        print(f"Conversion completed successfully!")
        print(f"Rows converted: {rows_converted}")
        print(f"Output file: {output_file}")


def main():
    """Main function to run the converter"""
    if len(sys.argv) < 2:
        print("Usage: python convert_phpvms_to_vamsys.py <command> <input_file> [options]")
        print("\nCommands:")
        print("  routes <input_file> [output_file]     - Convert flights to vAMSYS routes format")
        print("  airports <input_file> [output_file]   - Extract airports to vAMSYS airports format")
        print("  both <input_file> [base_name]         - Convert both routes and airports")
        print("\nExamples:")
        print("  python convert_phpvms_to_vamsys.py routes flights.csv vamsys_routes.csv")
        print("  python convert_phpvms_to_vamsys.py airports flights.csv vamsys_airports.csv")
        print("  python convert_phpvms_to_vamsys.py both flights.csv output_prefix")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command not in ['routes', 'airports', 'both']:
        print(f"Unknown command: {command}")
        print("Valid commands: routes, airports, both")
        sys.exit(1)
    
    if len(sys.argv) < 3:
        print(f"Missing input file for command '{command}'")
        sys.exit(1)
    
    input_file = sys.argv[2]
    
    try:
        if command == 'routes':
            # Generate output filename if not provided
            if len(sys.argv) >= 4:
                output_file = sys.argv[3]
            else:
                base_name = os.path.splitext(os.path.basename(input_file))[0]
                output_file = f"{base_name}_vamsys_routes.csv"
            
            converter = PhpVMSToVAMSYSConverter()
            converter.convert_file(input_file, output_file)
            
        elif command == 'airports':
            # Generate output filename if not provided
            if len(sys.argv) >= 4:
                output_file = sys.argv[3]
            else:
                base_name = os.path.splitext(os.path.basename(input_file))[0]
                output_file = f"{base_name}_vamsys_airports.csv"
            
            extractor = AirportExtractor()
            airports = extractor.extract_airports_from_flights(input_file)
            extractor.create_vamsys_airports_csv(airports, output_file)
            
        elif command == 'both':
            # Generate base name for output files
            if len(sys.argv) >= 4:
                base_name = sys.argv[3]
            else:
                base_name = os.path.splitext(os.path.basename(input_file))[0]
            
            routes_file = f"{base_name}_vamsys_routes.csv"
            airports_file = f"{base_name}_vamsys_airports.csv"
            
            print("Converting routes...")
            converter = PhpVMSToVAMSYSConverter()
            converter.convert_file(input_file, routes_file)
            
            print("\nExtracting airports...")
            extractor = AirportExtractor()
            airports = extractor.extract_airports_from_flights(input_file)
            extractor.create_vamsys_airports_csv(airports, airports_file)
            
            print(f"\nBoth files created:")
            print(f"  Routes: {routes_file}")
            print(f"  Airports: {airports_file}")
            
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()