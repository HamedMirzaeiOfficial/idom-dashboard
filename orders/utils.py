import requests
from .data import states_data, cities_data

# ----------------------- states of iran --------------------------
STATES = []

CITIES = {
    
}

# get all states:
for row in states_data:
    STATES.append((row['id'], row['name']))


# get all cities:
for state in STATES: 
    for row in cities_data:
        all_cities = []
        for city in cities_data['cities']:
            all_cities.append((city['id'], city['name']))
        
        CITIES[cities_data['name']] = all_cities


# function for return state name
def get_state(state):
    for state_tuple in STATES:
        if state_tuple[0] == state:
            return state_tuple[1]
    return None  


# function for return list of all cities for a state
def get_cities(state):
    if state in CITIES:
        return CITIES[state]
    else:
        return []  
    

def format_number(value):
    return "{:,.0f}".format(value)