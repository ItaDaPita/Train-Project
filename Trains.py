def calculate_ticket_price(base_price, passenger_age, is_student):   
    """This funcation calculates the ticket price based on the passenger age and student status."""
    if passenger_age >= 65:
        return round(float(base_price) * 0.5, 1)
    elif passenger_age <= 17 and passenger_age >= 5:
        return round(float(base_price) * 0.5, 1)
    elif passenger_age >= 18 and is_student:
        return round(float(base_price) * 0.8, 1)
    elif passenger_age < 5:
        return 0.0
    else:
        return round(float(base_price), 1)

def is_direct_route(train_schedule, direction, start_station_index, destination_station_index):
    """This function checks if there is a direct route between two stations in a given direction."""        
    
    if start_station_index == destination_station_index:
        return False
    elif start_station_index < 0 or start_station_index >= len(train_schedule):
        return False
    elif destination_station_index < 0 or destination_station_index >= len(train_schedule):
        return False
    elif train_schedule[start_station_index] == (-1, -1) or train_schedule[destination_station_index] == (-1, -1):
        return False
    elif direction == "ltr" and start_station_index > destination_station_index:
        return False
    elif direction == "rtl" and start_station_index < destination_station_index:
        return False
    elif train_schedule[start_station_index][1] > train_schedule[destination_station_index][0]:
        return False
    return True

def calculate_travel_time(train_schedule, direction, start_station_index, destination_station_index):
    """This function calculates the travel time between two stations in a given direction."""
    
    if not is_direct_route(train_schedule, direction, start_station_index, destination_station_index):
        return -1 

    start_time = train_schedule[start_station_index][1]
    end_time = train_schedule[destination_station_index][0]

    return end_time - start_time
 
def initialize_station(schedules, station_index):
    """This function initializes a station in the schedule by inserting a placeholder (-1, -1) at the specified index."""
    for i in range(0, len(schedules)):    
        if station_index >= 0 and station_index <= len(schedules[i]):
            schedules[i].insert(station_index, (-1, -1))
           
def split_schedule(schedules, train_directions, train_index, split_station):
    """this function splits a train's schedule into two separate schedules at a specified station index."""
    if train_index < 0 or train_index >= len(schedules): 
        return
    train = schedules[train_index]
    if split_station < 1 or split_station >= len(train):
        return
    first = []
    second = []
    for i in range(len(train)):
        if i < split_station:
            first.append(train[i])
        else:
            first.append((-1, -1))

    for m in range(len(train)):
        if m >= split_station:
            second.append(train[m])
        else:
            second.append((-1, -1))

    schedules[train_index] = first
    schedules.insert(train_index + 1, second)
    train_directions.insert(train_index + 1, train_directions[train_index])

def find_conflicts(schedules):
    """Find all conflicts between pairs of trains (same station, overlapping times)."""
    conflicts = []
    for train_a in range(len(schedules)):
        for train_b in range(train_a + 1, len(schedules)):
            for stop in range(len(schedules[train_a])):
                a = schedules[train_a][stop]
                b = schedules[train_b][stop]
                if a != (-1, -1) and b != (-1, -1):
                    if a[0] <= b[1] and b[0] <= a[1]:
                        conflicts.append((train_a, train_b, stop))
    return conflicts    

def delay_train(train_schedule, start_station, delay, direction="ltr"):
    """This function delays a train's schedule starting from a specific station in a given direction."""
    if direction == "ltr":
        stations = range(start_station, len(train_schedule))
    else:
        stations = range(start_station, -1, -1)

    for i in stations:
        station = train_schedule[i]
        if station != (-1, -1):
            new_station = (station[0] + delay, station[1] + delay)
            train_schedule[i] = new_station

def resolve_conflicts(schedules, train_directions, delay):
    """This function resolves conflicts between train schedules by delaying trains as necessary."""
    count = 0
    conflicts = find_conflicts(schedules)
    while len(conflicts) > 0:
        conflicts = find_conflicts(schedules)
        first_conflict = min(conflicts)
        train_a = first_conflict[0]
        station = first_conflict[2]
        delay_train(schedules[train_a], station, delay, train_directions[train_a])
        conflicts = find_conflicts(schedules)
        count += 1
    return count

def find_direct_trains(company, start_station, destination_station, departure_window):
    """This function finds all direct trains between two stations within a specified departure window."""
    start_index = company['station_names'].index(start_station)
    destination_index = company['station_names'].index(destination_station)
    results = []

    for train_index in range(len(company['schedules'])):
        train_schedule = company["schedules"][train_index]
        direction = company["train_directions"][train_index]

        if is_direct_route(train_schedule, direction, start_index, destination_index):
            departure_time = train_schedule[start_index][1]

            if departure_window[0] <= departure_time and departure_time <= departure_window[1]:
                arrival_time = train_schedule[destination_index][0]
                travel_time = calculate_travel_time(train_schedule, direction, start_index, destination_index)
                base_price = company['base_ticket_prices'][train_index]
                option = {
                    'train_index': train_index,
                    'departure_time': departure_time,
                    'arrival_time': arrival_time,
                    'travel_time': travel_time,
                    'base_price': base_price
                }
                results.append(option)

    return results



if __name__ == "__main__":
    def test_initialize_station():
        schedules = [[(0, 5), (10, 15), (20, 25)], [(2, 7), (12, 17), (22, 27)]]
        initialize_station(schedules, 1)
        try:
            assert schedules[0] == [(0, 5), (-1, -1), (10, 15), (20, 25)]
            assert schedules[1] == [(2, 7), (-1, -1), (12, 17), (22, 27)]
            print("test_add_train_station: PASSED")
        except AssertionError:
            print("test_add_train_station: FAILED")



    def test_split_schedule():
        schedules = [[(0, 5), (10, 15), (20, 25)], [(2, 7), (12, 17), (22, 27)]]
        directions = ['ltr', 'rtl']
        split_schedule(schedules, directions, 0, 2)
        try:
            assert len(schedules) == 3
            assert len(directions) == 3
            assert schedules[0] == [(0, 5), (10, 15), (-1, -1)]
            assert schedules[1] == [(-1, -1), (-1, -1), (20, 25)]
            assert schedules[2] == [(2, 7), (12, 17), (22, 27)]
            assert directions[0] == 'ltr'
            assert directions[1] == 'ltr'
            assert directions[2] == 'rtl'
            print("test_split_schedule: PASSED")
        except AssertionError:
            print("test_split_schedule: FAILED")


    def test_find_conflicts():
        schedules = [[(0, 5), (10, 15), (20, 25)], [(2, 7), (12, 17), (22, 27)], [(0, 3), (16, 18), (30, 35)]]
        conflicts = find_conflicts(schedules)
        try:
            assert len(conflicts) == 6
            print("test_find_conflicts: PASSED")
        except AssertionError:
            print("test_find_conflicts: FAILED")


    def test_delay_train():
        schedules = [[(0, 5), (10, 15), (20, 25)], [(2, 7), (12, 17), (22, 27)]]
        delay_train(schedules[1], 1, 5, direction='ltr')
        delay_train(schedules[1], 2, 3, direction='rtl')
        try:
            assert schedules[1] == [(5, 10), (20, 25), (30, 35)]
            print("test_delay_train: PASSED")
        except AssertionError:
            print("test_delay_train: FAILED")


    def test_resolve_conflicts():
        schedules = [[(0, 5), (10, 15)], [(3, 8), (12, 17)]]
        train_directions = ['ltr', 'ltr']
        schedules = [[(0, 5), (10, 15), (20, 25)], [(22, 27), (12, 17), (2, 7)], [(30, 35), (16, 18), (0, 3)]]
        train_directions = ['ltr', 'rtl', 'rtl']

        total_fixed = resolve_conflicts(schedules, train_directions, delay=5)

        try:
            assert total_fixed > 0
            assert len(find_conflicts(schedules)) == 0
            print("test_resolve_conflicts: PASSED")
        except AssertionError:

            print("test_resolve_conflicts: FAILED")


    # Run all tests
    if __name__ == "__main__":
        test_initialize_station()
        test_split_schedule()
        test_find_conflicts()
        test_delay_train()
        test_resolve_conflicts()