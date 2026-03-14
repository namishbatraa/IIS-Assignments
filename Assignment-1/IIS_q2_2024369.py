# Importing important libraries
import pandas as pd
from pyDatalog import pyDatalog

# Clearing pyDatalog
pyDatalog.clear()
# Creating terms 
pyDatalog.create_terms(
'RouteHasStop, TripFare, DirectRoute, Transfer1Route, '
'Transfer2Route, AvoidStopRoute, X, Y, Z, Z1, Z2, R, R1, R2, R3, P, P1, P2, P3, AvoidStop'
)

# Function to create mappings
def create_mappings():
    """
    Task 1: Data Preparation (3 Marks)
    Create route-to-stops and fares mappings from GTFS data
    
    Returns:
    - route_to_stops: Dictionary mapping route_id to ordered list of stop_ids
    - fares: Dictionary mapping (route_id, origin_id, dest_id) to price
    """

    # TODO: Read and merge trip data (stop_times.txt and trips.txt)
    df_trips = pd.merge(
        pd.read_csv('stop_times.txt'),  
        pd.read_csv('trips.txt'),
        on='trip_id'
    )[['trip_id', 'route_id', 'stop_id', 'stop_sequence']]
    
    # Converting the data type of route id and stop id to integer
    df_trips['route_id']=df_trips['route_id'].astype(int)
    df_trips['stop_id']=df_trips['stop_id'].astype(int)
    
    # TODO: Create route_to_stops dictionary with ordered stops by using groupby
    # Sorting according to the stop sequence and route id
    df_trips = df_trips.sort_values(by=['route_id', 'stop_sequence']) 
    route_to_stops = df_trips.groupby('route_id')['stop_id'].apply(list).to_dict()
    
    # TODO: Read and merge fare data (fare_rules.txt and fare_attributes.txt)
    df_fare = pd.merge(
        pd.read_csv('fare_rules.txt'),
        pd.read_csv('fare_attributes.txt'),
        on='fare_id'
    )[['fare_id', 'route_id', 'origin_id', 'destination_id', 'price']]

    # Converting the data types of id to integer and price to float
    df_fare['route_id']=df_fare['route_id'].astype(int)
    df_fare['origin_id']=df_fare['origin_id'].astype(int)
    df_fare['destination_id']=df_fare['destination_id'].astype(int)
    df_fare['price']=df_fare['price'].astype(float)
    
    # TODO: Create fares dictionary by using zip
    fares = dict(zip(zip(df_fare['route_id'], df_fare['origin_id'], df_fare['destination_id']), df_fare['price']))
    
    # Returning both the dictionaries
    return route_to_stops, fares

# Function to setup datalog (set up the pyDatalog knowlegde base setup)
def setup_datalog(route_to_stops, fares):
    """
    Task 2: pyDatalog Knowledge Base Setup (2 Marks)
    Setup pyDatalog knowledge base with terms and facts
    """
    # TODO: Add facts for routes and stops
    for route, stops in route_to_stops.items():
        # Fetching route id as integer
        route=int(route)
        for stop in stops: 
            # Fetching stop id as integer
            stop=int(stop)
            # Adding to the knowlede base setup
            + RouteHasStop(route,stop)
    
    # TODO: Add facts for fares
    for (route, origin, dest), price in fares.items():
        # Converting the data types of ids to integer and fare to float
        route=int(route)
        origin=int(origin)
        dest=int(dest)
        price=float(price)
        # Adding to the knowledge base setup
        + TripFare(route,origin,dest,price)

# Function to define rules
def define_rules():
    """
    Task 3: Rule Implementation (4 Marks)
    Define pyDatalog rules for route finding
    
    Required Rules:
    1. DirectRoute(X, Y, R, P): Direct route R from X to Y with fare P
    2. Transfer1Route(X, Y, R1, Z, R2, P): 1-transfer route via Z using R1, R2 with fare P
    3. Transfer2Route(X, Y, R1, Z1, R2, Z2, R3, P): 2-transfer route via Z1, Z2 with fare P
    4. AvoidStopRoute(X, Y, AvoidStop, R, P): Direct route avoiding specific stop
    """
    
    # TODO: Implement DirectRoute rule 
    DirectRoute(X, Y, R, P) <= (
        RouteHasStop(R,X) & RouteHasStop(R,Y) & TripFare(R,X,Y,P) & (X!=Y)
    )

    # TODO: Implement Transfer1Route rule
    Transfer1Route(X, Y, R1, Z, R2, P) <= (
       DirectRoute(X,Z,R1,P1) & DirectRoute(Z,Y,R2,P2) & (R1!=R2) & (P==P1+P2)
    )
    
    # TODO: Implement Transfer2Route rule
    Transfer2Route(X, Y, R1, Z1, R2, Z2, R3, P) <= (
        DirectRoute(X,Z1,R1,P1) & DirectRoute(Z1,Z2,R2,P2) & DirectRoute(Z2,Y,R3,P3) & (R1!=R2) & (R2!=R3) & (R1!=R3) & (P==P1+P2+P3)
    )
    
    # TODO: Implement AvoidStopRoute rule
    AvoidStopRoute(X, Y, AvoidStop, R, P) <= (
        DirectRoute(X, Y, R, P) & ~RouteHasStop(R, AvoidStop) 
    )

# Function to return the final results
def query_routes(start_stop, end_stop, avoid_stop=None):
    results = {
        'direct_routes': [],
        'one_transfer': [],
        'two_transfer': [],
        'avoid_stop': []
    }
        
    # Get direct routes 
    results['direct_routes']+=DirectRoute(start_stop, end_stop, R, P).data

    # Get 1-transfer routes                                                                                               
    results['one_transfer']+=Transfer1Route(start_stop, end_stop, R1, Z, R2, P).data

    # Get 2-transfer routes 
    results['two_transfer']+=Transfer2Route(start_stop, end_stop, R1, Z1, R2, Z2, R3, P).data 

    # Get avoid stop routes 
    if avoid_stop:
        results['avoid_stop']+=AvoidStopRoute(start_stop, end_stop, avoid_stop, R, P).data

    return results

# Main Function
def main():
    # Create data mappings
    route_to_stops, fares = create_mappings()

    # Setup pyDatalog
    setup_datalog(route_to_stops, fares)
    
    # Define rules
    define_rules()
    
    # Example usage 
    results = query_routes(231, 488, avoid_stop=233)
    
    # Print results
    print("Direct routes:", results['direct_routes'])
    print("1-transfer:", results['one_transfer'])
    print("2-transfer:", results['two_transfer'])
    print("Avoid Stop:", results['avoid_stop'])

if __name__ == "__main__":
    # Calling main function
    main()


# ################### PUBLIC TEST CASES ###########################

# Test Case 1: query_routes(146, 148, avoid_stop=233)

# Direct routes: [(2044, 5.0), (1319, 5.0), (10595, 5.0), (1180, 5.0), (687, 5.0)]
# 1-transfer: [(2044, 488, 955, 10.0), (2044, 488, 1700, 10.0), (2044, 488, 10601, 10.0), (2044, 488, 10634, 10.0), (2044, 488, 1401, 10.0)]
# 2-transfer: [(10486, 2032, 10643, 488, 955, 15.0), (10486, 2032, 10643, 488, 1700, 15.0), (10486, 2032, 10643, 488, 10601, 15.0), (10486, 2032, 10643, 488, 10634, 15.0), (10486, 2032, 10643, 488, 1401, 15.0)]
# Avoid Stop: [(2044, 5.0), (1319, 5.0), (10595, 5.0), (1180, 5.0), (687, 5.0)]

# Test Case 2: query_routes(2161, 3569, avoid_stop=2162)

# Direct routes: [(149, 5.0), (10596, 5.0), (1249, 5.0), (456, 5.0), (10016, 5.0)]
# 1-transfer: [(149, 2162, 10006, 10.0), (149, 2162, 10643, 10.0), (149, 2162, 456, 10.0), (149, 2162, 10016, 10.0), (149, 2162, 320, 10.0)]
# 2-transfer: [(142, 2171, 674, 148, 1851, 30.0), (142, 2171, 674, 149, 1851, 30.0), (1851, 2171, 674, 149, 10006, 35.0), (1851, 2171, 674, 149, 456, 35.0), (1851, 2171, 674, 149, 10526, 35.0)]
# Avoid Stop: []

# #################################################################