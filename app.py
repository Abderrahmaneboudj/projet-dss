from flask import Flask, render_template, request
import xml.etree.ElementTree as ET
import xml.dom.minidom as minidom

app = Flask(__name__)

# Load XML file ONCE when the app starts
tree = ET.parse('transport.xml')
root = tree.getroot()

# Build a station lookup dictionary for quick name conversion
# This is a helper - NOT required by the project but makes life easier
stations = {}
for station in root.findall('.//station'):
    stations[station.get('id')] = station.get('name')

print(f"Loaded {len(stations)} stations")  # Should print 15





def get_trip_details_dom(trip_code):
    """
    Use DOM API to get COMPLETE information about a trip
    This is REQUIRED by the project specification
    """
    # Parse using DOM (minidom)
    dom_tree = minidom.parse('transport.xml')
    
    # Find the trip by code
    trips = dom_tree.getElementsByTagName('trip')
    for trip in trips:
        if trip.getAttribute('code') == trip_code:
            # Extract station IDs
            line = trip.parentNode.parentNode  # trips -> line
            departure_id = line.getAttribute('departure')
            arrival_id = line.getAttribute('arrival')
            
            # Get station names from stations list
            all_stations = dom_tree.getElementsByTagName('station')
            station_names = {}
            for station in all_stations:
                station_names[station.getAttribute('id')] = station.getAttribute('name')
            
            # Extract schedule
            schedule = trip.getElementsByTagName('schedule')[0]
            departure_time = schedule.getAttribute('departure')
            arrival_time = schedule.getAttribute('arrival')
            
            # Extract classes (there can be multiple!)
            classes = []
            for class_elem in trip.getElementsByTagName('class'):
                classes.append({
                    'type': class_elem.getAttribute('type'),
                    'price': class_elem.getAttribute('price')
                })
            
            # Extract days
            days_elem = trip.getElementsByTagName('days')[0]
            days = days_elem.firstChild.nodeValue if days_elem.firstChild else ""
            
            # Return complete information
            return {
                'code': trip_code,
                'train_type': trip.getAttribute('type'),
                'departure_station': station_names.get(departure_id, departure_id),
                'arrival_station': station_names.get(arrival_id, arrival_id),
                'departure_time': departure_time,
                'arrival_time': arrival_time,
                'classes': classes,
                'days': days,
                'line_code': line.getAttribute('code')
            }
    
    return None  # Trip not found









def get_cheapest_expensive_per_line():
    """
    Using ElementTree to find cheapest and most expensive trip for each line
    REQUIRED by project specification
    """
    result = {}
    
    for line in root.findall('.//line'):
        line_code = line.get('code')
        
        # Get departure and arrival station names
        from_station = stations.get(line.get('departure'), line.get('departure'))
        to_station = stations.get(line.get('arrival'), line.get('arrival'))
        
        cheapest_price = float('inf')
        expensive_price = float('-inf')
        cheapest_info = None
        expensive_info = None
        
        for trip in line.findall('.//trip'):
            trip_code = trip.get('code')
            
            for class_elem in trip.findall('class'):
                price = float(class_elem.get('price'))
                class_type = class_elem.get('type')
                
                if price < cheapest_price:
                    cheapest_price = price
                    cheapest_info = {
                        'trip_code': trip_code,
                        'class': class_type,
                        'price': price
                    }
                
                if price > expensive_price:
                    expensive_price = price
                    expensive_info = {
                        'trip_code': trip_code,
                        'class': class_type,
                        'price': price
                    }
        
        result[line_code] = {
            'from': from_station,
            'to': to_station,
            'cheapest': cheapest_info,
            'expensive': expensive_info
        }
    
    return result






def get_trip_count_by_train_type():
    """
    Count how many trips exist for each train type
    Using ElementTree - REQUIRED by project specification
    """
    train_counts = {}
    
    for trip in root.findall('.//trip'):
        train_type = trip.get('type')
        if train_type in train_counts:
            train_counts[train_type] += 1
        else:
            train_counts[train_type] = 1
    
    return train_counts





def get_all_trips():
    """
    Get list of all trips with basic info (for home page display)
    """
    trips = []
    
    for line in root.findall('.//line'):
        line_code = line.get('code')
        from_station = stations.get(line.get('departure'), line.get('departure'))
        to_station = stations.get(line.get('arrival'), line.get('arrival'))
        
        for trip in line.findall('.//trip'):
            # Find minimum price among all classes
            prices = [float(c.get('price')) for c in trip.findall('class')]
            min_price = min(prices) if prices else 0
            
            schedule = trip.find('schedule')
            
            trips.append({
                'code': trip.get('code'),
                'line_code': line_code,
                'from': from_station,
                'to': to_station,
                'departure_time': schedule.get('departure'),
                'arrival_time': schedule.get('arrival'),
                'train_type': trip.get('type'),
                'min_price': min_price
            })
    
    return trips

def filter_trips(departure=None, arrival=None, train_type=None, max_price=None):
    """
    Filter trips by multiple criteria
    """
    results = []
    
    for line in root.findall('.//line'):
        from_station = stations.get(line.get('departure'), line.get('departure'))
        to_station = stations.get(line.get('arrival'), line.get('arrival'))
        
        # Apply city filters at line level
        if departure and departure.lower() != from_station.lower():
            continue
        if arrival and arrival.lower() != to_station.lower():
            continue
        
        for trip in line.findall('.//trip'):
            # Apply train type filter
            if train_type and train_type.lower() != trip.get('type').lower():
                continue
            
            # Get prices
            prices = [float(c.get('price')) for c in trip.findall('class')]
            min_price = min(prices) if prices else 0
            
            # Apply price filter
            if max_price and min_price > float(max_price):
                continue
            
            schedule = trip.find('schedule')
            
            results.append({
                'code': trip.get('code'),
                'line_code': line.get('code'),
                'from': from_station,
                'to': to_station,
                'departure_time': schedule.get('departure'),
                'arrival_time': schedule.get('arrival'),
                'train_type': trip.get('type'),
                'min_price': min_price
            })
    
    return results
def search_trip_by_code(trip_code):
    """
    Search for a specific trip by its code
    """
    for trip in root.findall('.//trip'):
        if trip.get('code') == trip_code:
            line = trip.find('..').find('..')  # trip -> trips -> line
            schedule = trip.find('schedule')
            
            prices = [float(c.get('price')) for c in trip.findall('class')]
            
            return {
                'code': trip.get('code'),
                'line_code': line.get('code'),
                'from': stations.get(line.get('departure'), line.get('departure')),
                'to': stations.get(line.get('arrival'), line.get('arrival')),
                'departure_time': schedule.get('departure'),
                'arrival_time': schedule.get('arrival'),
                'train_type': trip.get('type'),
                'min_price': min(prices) if prices else 0
            }
    return None



    # ========== FLASK ROUTES ==========

@app.route('/')
def index():
    """Home page - shows all trips and statistics"""
    all_trips = get_all_trips()
    stats = {
        'train_counts': get_trip_count_by_train_type(),
        'price_stats': get_cheapest_expensive_per_line()
    }
    return render_template('index.html', trips=all_trips, stats=stats)

@app.route('/search')
def search_page():
    """Show search form"""
    return render_template('search.html')

@app.route('/trip/<trip_code>')
def trip_detail(trip_code):
    """
    Show complete trip details using DOM API
    This is where we demonstrate DOM usage!
    """
    # Using DOM as required by the project
    trip_details = get_trip_details_dom(trip_code)
    
    if trip_details:
        return render_template('trip_detail.html', trip=trip_details)
    else:
        return render_template('trip_detail.html', trip=None, error="Trip not found")

@app.route('/filter')
def filter_page():
    """Filter trips by criteria"""
    departure = request.args.get('departure', '')
    arrival = request.args.get('arrival', '')
    train_type = request.args.get('train_type', '')
    max_price = request.args.get('max_price', '')
    
    filtered_trips = filter_trips(departure, arrival, train_type, max_price)
    
    return render_template('filter_results.html', 
                          trips=filtered_trips,
                          filters={
                              'departure': departure,
                              'arrival': arrival,
                              'train_type': train_type,
                              'max_price': max_price
                          })

if __name__ == '__main__':
    app.run(debug=True)