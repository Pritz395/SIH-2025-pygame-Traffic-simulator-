import sys, pygame
from road import draw_road
from traffic_light import TrafficLight
import random
import threading
from vehicles import *
from variables import *
from time import sleep, time
import math
import pickle

pygame.init()

speed = [0, 0]
black = 0, 0, 0

screen = pygame.display.set_mode(size)

ball = pygame.image.load("img.jpg")
# ball =
pygame.draw.rect(screen, pygame.Color(255, 0, 0), (0, 10, 10, 10))

ballrect = ball.get_rect()

traffic_lights = [
    TrafficLight(HEIGHT / 2 - ROAD_WIDTH / 2 * 1.4,
                 WIDTH / 2 - ROAD_WIDTH / 2 * 1.4, 'L','red'),
    TrafficLight(HEIGHT / 2 - ROAD_WIDTH / 2 * 1.4,
                 WIDTH / 2 + ROAD_WIDTH / 2 * 1.4, 'B','red'),
    TrafficLight(HEIGHT / 2 + ROAD_WIDTH / 2 * 1.4,
                 WIDTH / 2 + ROAD_WIDTH / 2 * 1.4, 'R','red'),
    TrafficLight(HEIGHT / 2 + ROAD_WIDTH / 2 * 1.4,
                 WIDTH / 2 - ROAD_WIDTH / 2 * 1.4, 'T','red'),
]

vehicles_list100 = []
# for i in range(200):
#     lane = Lane(random.randint(1, 2))
#     direction = Direction(random.randint(1, 4))
#     lst = list(range(1, 5))
#     del lst[direction.value - 1]
#     dest_direction = Direction(random.choice(lst))
#     vehicle = Vehicle(0.17, ROAD_WIDTH / 6, ROAD_WIDTH / 6, lane, direction, dest_direction)
#     vehicles_list100.append(vehicle)

# with open("data.dat","wb") as f:
#     pickle.dump(vehicles_list100,f)

with open('data.dat',"rb") as f:
    vehicles_list99 = pickle.load(f)

# print(vehicles_list99)

# v1 = Vehicle(0.1, ROAD_WIDTH / 6, ROAD_WIDTH / 6, Lane.left, Direction.left, 
#              Direction.left)
# v2 = Vehicle(0.1, ROAD_WIDTH / 6, ROAD_WIDTH / 6, Lane.right, Direction.left,
#              Direction.right)
# v3 = Vehicle(0.1, ROAD_WIDTH / 6, ROAD_WIDTH / 6, Lane.left, Direction.right,
#              Direction.right)
# v4 = Vehicle(0.1, ROAD_WIDTH / 6, ROAD_WIDTH / 6, Lane.right, Direction.right,
#              Direction.up)
# v5 = Vehicle(0.1, ROAD_WIDTH / 6, ROAD_WIDTH / 6, Lane.left, Direction.up,
#              Direction.up)
# v6 = Vehicle(0.1, ROAD_WIDTH / 6, ROAD_WIDTH / 6, Lane.right, Direction.up,
#              Direction.down)
# v7 = Vehicle(0.1, ROAD_WIDTH / 6, ROAD_WIDTH / 6, Lane.left, Direction.down,
#              Direction.down)
# v8 = Vehicle(0.1, ROAD_WIDTH / 6, ROAD_WIDTH / 6, Lane.right, Direction.down,
#              Direction.right)
vehicles_stopped = {
    Direction.left : [],
    Direction.down : [],
    Direction.right : [],
    Direction.up : [],
}

# Track waiting times for each direction (anti-starvation system)
waiting_times = {
    Direction.left: 0,
    Direction.down: 0,
    Direction.right: 0,
    Direction.up: 0
}
vehicles = []
vehicles_dict = {
    Direction.left: {
        # Direction.right: [],
        # Direction.up: [],
        # Direction.down: []
        Lane.left: [],
        Lane.right: []
    },
    Direction.down: {
        # Direction.left: [],
        # Direction.right: [],
        # Direction.up: []
        Lane.left: [],
        Lane.right: []
    },
    Direction.right: {
        # Direction.left: [],
        # Direction.up: [],
        # Direction.down: []
        Lane.left: [],
        Lane.right: []
    },
    Direction.up: {
        # Direction.left: [],
        # Direction.right: [],
        # Direction.down: []
        Lane.left: [],
        Lane.right: []
    },
}

def find_associate_light(vehicle):
    if vehicle.direction == Direction.left:
        return traffic_lights[0]
    elif vehicle.direction == Direction.down:
        return traffic_lights[1]
    elif vehicle.direction == Direction.right:
        return traffic_lights[2]
    return traffic_lights[3]

generate_completed = False
def generate_vehicle():
    # while True: 
        # lane = Lane(random.randint(1, 2))
        # direction = Direction(random.randint(1, 4))
        # lst = list(range(1, 5))
        # del lst[direction.value - 1]
        # dest_direciton = Direction(random.choice(lst))
        # vehicle = Vehicle(0.17, ROAD_WIDTH / 6, ROAD_WIDTH / 6, lane, direction, dest_direciton)
        # vehicles.append(vehicle)
    for vehicle in vehicles_list99:
        vehicles_dict[vehicle.direction][vehicle.lane].append(vehicle)
        vehicles.append(vehicle)
        # print(vehicles_dict)
        sleep(0.5)
    global generate_completed
    generate_completed = True

def initialize_lights(indexs):
    while True:
        if indexs == 10:
            for index, traffic in enumerate(traffic_lights):
                # print(traffic)
                traffic.changeLights(index)
        else:
            traffic_lights[indexs].changeLights(indexs)


traffic_light_thread = threading.Thread(name="initialization", target=initialize_lights, args=(10,))
traffic_light_thread.daemon = True
traffic_light_thread.start()

def lightsChange1():
    traffic_light_thread1 = threading.Thread(name="initialization1", target=initialize_lights, args=(0,))
    traffic_light_thread1.daemon = True
    traffic_light_thread1.start()

    traffic_light_thread2 = threading.Thread(name="initialization2", target=initialize_lights, args=(1,))
    traffic_light_thread2.daemon = True
    traffic_light_thread2.start()

    traffic_light_thread3 = threading.Thread(name="initialization3", target=initialize_lights, args=(2,))
    traffic_light_thread3.daemon = True
    traffic_light_thread3.start()

    traffic_light_thread4 = threading.Thread(name="initialization4", target=initialize_lights, args=(3,))
    traffic_light_thread4.daemon = True
    traffic_light_thread4.start()

traffic_lights[1].change_green_light_time(3)

def get_greenlight_time(no_of_vehicles, total_vehicles):
    # Base minimum time for any direction
    base_time = 3
    max_time = 8  # Maximum green time
    
    if no_of_vehicles == 0:
        return base_time  # Still give some time even if no vehicles
    
    # Calculate relative traffic density
    if total_vehicles == 0:
        return base_time
    
    density_ratio = no_of_vehicles / total_vehicles
    
    # More balanced approach - don't give too much time to any single direction
    if density_ratio > 0.6:  # If this direction has >60% of traffic
        time = base_time + (no_of_vehicles - 1) * 0.1  # Reduced multiplier
    elif density_ratio > 0.4:  # If this direction has 40-60% of traffic
        time = base_time + (no_of_vehicles - 1) * 0.08
    else:  # Light traffic
        time = base_time + (no_of_vehicles - 1) * 0.05
    
    return min(time, max_time)  # Cap the maximum time

def get_yellowlight_time(no_of_vehicles):
    time = 1.5
    if no_of_vehicles == 0:
        return 1.0  # Minimum yellow time for safety
    elif no_of_vehicles == 1:
        return time
    else:
        time += float(no_of_vehicles-1)*0.1
    return time

def calculate_balanced_timing(vehicles_stopped):
    """
    Simple Priority Logic: A>B → reduce A until A≤B, then switch to B
    Clean, predictable, and effective traffic management
    """
    directions = list(vehicles_stopped.keys())
    vehicle_counts = [len(vehicles_stopped[direction]) for direction in directions]
    
    # Reduced timing constants for faster flow
    MIN_GREEN_TIME = 1.5    # Minimum green time
    BASE_GREEN_TIME = 2.0   # Base green time  
    PRIORITY_GREEN_TIME = 2.5  # Priority green time
    VEHICLES_PER_SECOND = 2.0
    
    total_vehicles = sum(vehicle_counts)
    
    # If no traffic, give equal minimal time
    if total_vehicles == 0:
        return [MIN_GREEN_TIME] * 4
    
    # SIMPLE LOGIC: Find highest count and give it priority
    max_count = max(vehicle_counts)
    max_index = vehicle_counts.index(max_count)
    
    # Initialize with base time for all
    timing = [BASE_GREEN_TIME] * 4
    
    # Give priority to the lane with most vehicles
    if max_count > 0:
        timing[max_index] = PRIORITY_GREEN_TIME
        
        # Check if any other lane is close to becoming highest
        sorted_counts = sorted(vehicle_counts, reverse=True)
        if len(sorted_counts) > 1 and sorted_counts[1] > 0:
            second_highest = sorted_counts[1]
            
            # If second highest is within 1 vehicle of highest, give it priority too
            if max_count - second_highest <= 1:
                second_index = vehicle_counts.index(second_highest)
                timing[second_index] = PRIORITY_GREEN_TIME - 0.3  # Slightly less
        
        # Give minimum time to empty lanes
        for i, count in enumerate(vehicle_counts):
            if count == 0:
                timing[i] = MIN_GREEN_TIME
    
    # Round all timings
    timing = [round(t, 1) for t in timing]
    
    # Debug output for monitoring simple logic
    if total_vehicles > 0 and pygame.time.get_ticks() % 500 == 0:
        print(f"Simple Logic - Counts: {vehicle_counts}")
        print(f"Priority Lane: Index {max_index} with {max_count} vehicles")
        
        # Show status for each lane
        for i, (count, time_given) in enumerate(zip(vehicle_counts, timing)):
            if count == max_count and count > 0:
                status = "🎯 PRIORITY"
            elif count > 0:
                status = "🟢 NORMAL"
            else:
                status = "🔵 MINIMAL"
            
            print(f"L{i}: {count}v → {time_given}s ({status})")
        
        print(f"Timing Decision: {timing}")
        
        # Show the simple rule being applied
        if max_count > 0:
            print(f"Rule: Lane {max_index} has {max_count} vehicles (highest) → gets priority green")
    
    return timing

# lightsChange1()

# def lightsChange2():
#     traffic_light_thread1 = threading.Thread(name="initialization1", target=initialize_lights, args=(0,))
#     traffic_light_thread1.daemon = True
#     traffic_light_thread1.start()

#     traffic_light_thread2 = threading.Thread(name="initialization2", target=initialize_lights, args=(1,))
#     traffic_light_thread2.daemon = True
#     traffic_light_thread2.start()

#     traffic_light_thread3 = threading.Thread(name="initialization3", target=initialize_lights, args=(2,))
#     traffic_light_thread3.daemon = True
#     traffic_light_thread3.start()

#     traffic_light_thread4 = threading.Thread(name="initialization4", target=initialize_lights, args=(3,))
#     traffic_light_thread4.daemon = True
#     traffic_light_thread4.start()




# lightsChange2()
def truncate(number, decimals=0):
    """
    Returns a value truncated to a specific number of decimal places.
    """
    if not isinstance(decimals, int):
        raise TypeError("decimal places must be an integer.")
    elif decimals < 0:
        raise ValueError("decimal places has to be 0 or more.")
    elif decimals == 0:
        return math.trunc(number)

    factor = 10.0 ** decimals
    return math.trunc(number * factor) / factor

generate_vehicle_thread = threading.Thread(name="Initialization", target=generate_vehicle, args=())
generate_vehicle_thread.daemon = True
generate_vehicle_thread.start()

start_time = time()
pygame.font.get_init()
font = pygame.font.SysFont('freesanbold.ttf', 30)

top_left = pygame.transform.scale(pygame.image.load('images/top_left.jpg'), ( WIDTH/2 - ROAD_WIDTH / 2 - 5, HEIGHT/2 - ROAD_WIDTH/2-5))
top_right = pygame.transform.scale(pygame.image.load('images/top_right.jpg'), ( WIDTH/2 - ROAD_WIDTH / 2 - 5, HEIGHT/2 - ROAD_WIDTH/2-5))
bottom_left = pygame.transform.scale(pygame.image.load('images/bottom_left.jpg'), ( WIDTH/2 - ROAD_WIDTH / 2 - 5, HEIGHT/2 - ROAD_WIDTH/2-5))
bottom_right = pygame.transform.scale(pygame.image.load('images/bottom_right.jpg'), ( WIDTH/2 - ROAD_WIDTH / 2 - 5, HEIGHT/2 - ROAD_WIDTH/2-5))

# Simulation state
paused = False
simulation_speed = 0.5  # Slower speed for explanation

while 1:
    pygame.draw.rect(screen, pygame.Color(255, 0, 0), (0, 10, 10, 10))

    for event in pygame.event.get():
        if event.type == pygame.QUIT: 
            sys.exit()
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:  # Space bar to pause/unpause
                paused = not paused
                print(f"Simulation {'PAUSED' if paused else 'RESUMED'}")
            elif event.key == pygame.K_r:  # R key to reset
                vehicles.clear()
                vehicles_stopped = {Direction.left: [], Direction.down: [], Direction.right: [], Direction.up: []}
                waiting_times = {Direction.left: 0, Direction.down: 0, Direction.right: 0, Direction.up: 0}
                print("Simulation RESET")
            elif event.key == pygame.K_s:  # S key to slow down
                simulation_speed = max(0.1, simulation_speed - 0.1)
                print(f"Speed decreased to {simulation_speed:.1f}x")
            elif event.key == pygame.K_f:  # F key to speed up
                simulation_speed = min(2.0, simulation_speed + 0.1)
                print(f"Speed increased to {simulation_speed:.1f}x")
    
    # Skip simulation update if paused
    if paused:
        # Still draw the current state
        pass
    else:
        # Continue with normal simulation

    # ballrect = ballrect.move(speed)


    screen.fill('brown')

    
    # print(vehicles_stopped[list(vehicles_stopped.keys())[0]])
    
    # print(f'left light status: {traffic_lights[0].get_status()}')
    # print(f'right light status: {traffic_lights[1].get_status()}')
    # print(f'top light status: {traffic_lights[2].get_status()}')
    # print(f'bottom light status: {traffic_lights[3].get_status()}')

    draw_road(screen, WIDTH, HEIGHT, ROAD_WIDTH)
    txt = font.render("Adaptive Chowk", True, (255, 255, 255))
    txt_rect = txt.get_rect()
    txt_rect.center = (WIDTH_CENTRE, HEIGHT_CENTRE) 
    screen.blit(txt, txt_rect)
    
    # houses
    screen.blit(top_left, (0, 0))
    screen.blit(top_right, (WIDTH/2+ROAD_WIDTH/2+5, 0))
    screen.blit(bottom_left, (0, HEIGHT/2+ROAD_WIDTH/2+5))
    screen.blit(bottom_right, (WIDTH/2+ROAD_WIDTH/2+5, HEIGHT/2+ROAD_WIDTH/2+5))
    
    # traffic lights
    for i, traffic in enumerate(traffic_lights):
        count = len(vehicles_stopped[list(vehicles_stopped.keys())[i]])
        traffic.draw(screen, count)
    # v1.draw(screen)
    # v2.draw(screen)
    # v3.draw(screen)
    # v4.draw(screen)
    # v5.draw(screen)
    # v6.draw(screen)
    # v7.draw(screen)
    # v8.draw(screen)
    # Only update simulation if not paused
    if not paused:
        temp_vechiles = vehicles

        for vehicle in vehicles:
            vehicle.draw(screen)
            light = find_associate_light(vehicle)
            # Apply speed multiplier to vehicle movement
            original_speed = vehicle.speed
            vehicle.speed = original_speed * simulation_speed
            isMoving = vehicle.move(vehicles_dict, light)
            vehicle.speed = original_speed  # Restore original speed
            if not isMoving:
                if vehicle not in vehicles_stopped[vehicle.direction]:
                    vehicles_stopped[vehicle.direction].append(vehicle)
            else:
                if vehicle in vehicles_stopped[vehicle.direction]: vehicles_stopped[vehicle.direction].remove(vehicle)

            if vehicle.pos[0] <= - 40 or vehicle.pos[0] >= WIDTH + 40 or vehicle.pos[1] <= -40 or vehicle.pos[1] >= WIDTH + 40:
                temp_vechiles.remove(vehicle)
                vehicles_dict[vehicle.direction][vehicle.lane].remove(vehicle)

        vehicles = temp_vechiles
        
        # Use balanced timing approach for more realistic AI behavior
        balanced_timing = calculate_balanced_timing(vehicles_stopped)
        
        # UPDATE WAITING TIMES (Anti-starvation tracking)
        # Increment waiting time for all directions
        for direction in waiting_times:
            waiting_times[direction] += 0.1  # Increment by 0.1 seconds per frame
        
        # Reset waiting time for direction that gets green light
        # (We'll reset this after determining which light is actually green)
        
        # Log traffic state for monitoring (every 100 frames)
        if pygame.time.get_ticks() % 100 == 0:
            vehicle_counts = [len(vehicles_stopped[d]) for d in vehicles_stopped]
            current_wait_times = [waiting_times[d] for d in vehicles_stopped.keys()]
            if sum(vehicle_counts) > 0:  # Only log when there's traffic
                print(f"Traffic State - L:{vehicle_counts[0]} D:{vehicle_counts[1]} R:{vehicle_counts[2]} U:{vehicle_counts[3]}")
                print(f"Wait Times   - L:{current_wait_times[0]:.1f}s D:{current_wait_times[1]:.1f}s R:{current_wait_times[2]:.1f}s U:{current_wait_times[3]:.1f}s")
                print(f"Green Times  - L:{balanced_timing[0]:.1f}s D:{balanced_timing[1]:.1f}s R:{balanced_timing[2]:.1f}s U:{balanced_timing[3]:.1f}s")
                
                # Check if any lane is getting too full
                for i, count in enumerate(vehicle_counts):
                    if count >= 8:
                        print(f"⚠️  CRITICAL: Direction {list(vehicles_stopped.keys())[i]} has {count} vehicles waiting!")
        
        for i, light in enumerate(traffic_lights):
            no_of_vehicles = len(vehicles_stopped[list(vehicles_stopped.keys())[i]])
            greentime = balanced_timing[i]  # Use balanced timing instead of individual calculation
            light.change_green_light_time(greentime)
            yellowtime = get_yellowlight_time(no_of_vehicles)
            
            # Reset waiting time for this direction when it gets green light
            direction = list(vehicles_stopped.keys())[i]
            if greentime >= 2.0:  # If this direction gets significant green time
                waiting_times[direction] = 0  # Reset waiting time
    else:
        # When paused, still draw vehicles but don't update them
        for vehicle in vehicles:
            vehicle.draw(screen)
    
    if generate_completed == True and len(vehicles) == 0: 
        print('Simulation Complete')
        print(f'Simulation Time: {(time() - start_time)/60} min')
        sys.exit(0)
        # print(greentime)
        # light.change_yelow_light_time(yellowtime)

    # v1.move()
    # v2.move()
    # v3.move()
    # v4.move()
    # v5.move()
    # v6.move()
    # v7.move()
    # v8.move()
    end_time = time()

    time_lapsed = truncate(end_time - start_time, 2)

    txt = font.render("Time Elapsed: ", True, (0, 0, 0), (255, 255, 255))
    txt_rect = txt.get_rect()
    txt_rect.center = (72, 20) 
    screen.blit(txt, txt_rect)

    txt = font.render(str(time_lapsed), True, (0, 0, 0), (255, 255, 255))
    txt_rect = txt.get_rect()
    txt_rect.center = (162, 20) 
    screen.blit(txt, txt_rect)

    # Draw status information
    status_font = pygame.font.Font(None, 24)
    
    # Pause status
    if paused:
        pause_text = status_font.render("PAUSED - Press SPACE to resume", True, (255, 0, 0))
        screen.blit(pause_text, (10, 50))
    else:
        status_text = status_font.render("RUNNING - Press SPACE to pause", True, (0, 255, 0))
        screen.blit(status_text, (10, 50))
    
    # Speed indicator
    speed_text = status_font.render(f"Speed: {simulation_speed:.1f}x (S/F to adjust)", True, (255, 255, 255))
    screen.blit(speed_text, (10, 75))
    
    # Controls help
    controls_text = status_font.render("Controls: SPACE=Pause, R=Reset, S=Slower, F=Faster", True, (200, 200, 200))
    screen.blit(controls_text, (10, 100))

    pygame.display.flip()
