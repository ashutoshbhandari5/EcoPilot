from typing import Optional, Dict

def calculate_energy_consumption( distance: float,
    elevation_gain: float,
    elevation_loss: float,
    cargo_weight: float,
    time_window_start: Optional[int] = None,
    route_type: str = "city",
    vehicle_weight_kg: float = 1500,
    temperature_c: float = 20,
    wind_speed_ms: float = 0) -> Dict[str, int]:

    total_weight_in_kg = vehicle_weight_kg + cargo_weight

    if time_window_start:
        if 8 <= time_window_start <=10:
            speed_factor = 0.6
        elif 16 <= time_window_start >= 19:
            speed_factor = 0.65
        else:
            speed_factor = 1.0
    else:
        speed_factor = 1.0


    if route_type == 'city':
        base_speed_kmp = 40
    elif route_type == 'highway':
        base_speed_kmp = 70
    else:
        base_speed_kmp = 60

    avg_speed_kmh = base_speed_kmp * speed_factor
    avg_speed_ms = avg_speed_kmh / 3.6

    #Converting avg speed in kelvin

    #Formula: p = po * (To/T)
    T0_Kelvin = 288.15
    T_Kelvin = temperature_c + 273.15
    air_density = 1.225 * (T0_Kelvin / T_Kelvin)

    #Now finding rolling coefficient of the vehicle(keeping it simple for now)
    if route_type == 'city' :
        rolling_coef = 0.012 # more frequency in city area with lot of stops and acceleration
    else:
        rolling_coef = 0.010


    #Static property of the algorithm 
    #Some might be dyanmic when I decide the algo to be more efficient and scalable

    GRAVITY = 9.81
    MOTOR_EFFICIENCY = 0.85
    REGEN_EFFICIENCY = 0.70
    DRAG_COEF = 0.3
    FRONTAL_AREA = 2.5

    #Now it's time for calculating energy with all the value we have above 

    #converting distance into m 

    distance_m = distance * 1000

    # 1. Rolling Resistence 
    rolloing_force = rolling_coef * total_weight_in_kg * GRAVITY
    rolling_energy_j = rolloing_force * distance_m

    # 2. Air Drage(with wind)
    effective_speed = avg_speed_ms + wind_speed_ms
    drag_force = (0.5 * air_density * DRAG_COEF * FRONTAL_AREA * (effective_speed ** 2))

    time_seconds = distance_m / avg_speed_ms
    drag_energy_j = drag_force * avg_speed_ms * time_seconds

    # Climbing the elevation
    climbing_energy_j = total_weight_in_kg * GRAVITY * elevation_gain

    regan_energy_j = (total_weight_in_kg * GRAVITY * elevation_loss * REGEN_EFFICIENCY)

    #Acceleration Energy
    #Cities have many stops = energy wasted accelerating

    if route_type == "city":
        #Estimating 1 stop per KM
        nump_stops = int(distance)

        acc_energy_per_stop = 0.5 * total_weight_in_kg * (avg_speed_ms ** 2)

        acc_energy_j = nump_stops * acc_energy_per_stop * 0.3
    else:
        acc_energy_j = 0

    #finally calculting the total energy consumption

    total_energy_j = (rolling_energy_j + drag_energy_j + climbing_energy_j + acc_energy_j - regan_energy_j)

    energy_kwh = (total_energy_j / 3_600_000) / MOTOR_EFFICIENCY

    return {
        'energy_kwh' : energy_kwh,
        'rolling_kwh' : rolling_energy_j / 3_600_000,
        'drag_kwh' : drag_energy_j / 3_600_000,
        'climbing_kwh' : climbing_energy_j / 3_600_000,
        'accel_kwh' : acc_energy_j / 3_600_000,
        'regan_kwh' : regan_energy_j / 3_600_000,
        'total_weight_kg': total_weight_in_kg,
        'avg_speed_kmh' : avg_speed_kmh,
        'air_density' : air_density
    }

def calculate_energy_percent(
    distance: float,
    elevation_gain_m: float,
    elevation_loss_m: float,
    cargo_weight_kg: float,
    battery_capacity_kwh: float = 75.0,
    **kwargs
) -> float:
    
    result = calculate_energy_consumption(
        distance=distance,
        elevation_gain=elevation_gain_m,
        elevation_loss=elevation_loss_m,
        cargo_weight=cargo_weight_kg,
        **kwargs
    )
    
    energy_kwh = result['energy_kwh']
    energy_percent = (energy_kwh / battery_capacity_kwh) * 100
    
    return energy_percent

if __name__ == "__main__":
    print("Testing Energy Calculation...")
    
    # Test case 1: Flat city route
   
    print("TEST 1: Flat City Route")
    result = calculate_energy_consumption(
        distance=10.0,
        elevation_gain=0,
        elevation_loss=0,
        cargo_weight=300,
        route_type='city'
    )
    print(f"Distance: 10 km (flat)")
    print(f"Cargo: 300 kg")
    print(f"Energy: {result['energy_kwh']:.2f} kWh")
    print(f"  Rolling: {result['rolling_kwh']:.2f} kWh")
    print(f"  Drag: {result['drag_kwh']:.2f} kWh")
    
    # Test case 2: Hilly route
   
    print("TEST 2: Hilly Route")
    result = calculate_energy_consumption(
        distance=10.0,
        elevation_gain=100,
        elevation_loss=50,
        cargo_weight=300,
        route_type='city'
    )
    print(result)
    print(f"Distance: 10 km")
    print(f"Climb: 100 m, Descent: 50 m")
    print(f"Energy: {result['energy_kwh']:.2f} kWh")
    print(f"  Climbing: {result['climbing_kwh']:.2f} kWh")
    print(f"  Regen: {result['regan_kwh']:.2f} kWh (saved)")
    
    # Test case 3: Rush hour vs off-peak
    print("TEST 3: Rush Hour vs Off-Peak")
    
    result_rush = calculate_energy_consumption(
        distance=10.0,
        elevation_gain=20,
        elevation_loss=10,
        cargo_weight=300,
        time_window_start=8  # Rush hour
    )
    
    result_offpeak = calculate_energy_consumption(
        distance=10.0,
        elevation_gain=20,
        elevation_loss=10,
        cargo_weight=300,
        time_window_start=14  # Off-peak
    )
    
    print(f"Rush hour (8 AM): {result_rush['energy_kwh']:.2f} kWh "
          f"@ {result_rush['avg_speed_kmh']:.0f} km/h")
    print(f"Off-peak (2 PM):  {result_offpeak['energy_kwh']:.2f} kWh "
          f"@ {result_offpeak['avg_speed_kmh']:.0f} km/h")
    print(f"Difference: {result_rush['energy_kwh'] - result_offpeak['energy_kwh']:.2f} kWh")
    
    # Test case 4: Battery percentage
    print("TEST 4: Battery Percentage")
    energy_pct = calculate_energy_percent(
        distance=10.0,
        elevation_gain_m=50,
        elevation_loss_m=20,
        cargo_weight_kg=300,
        battery_capacity_kwh=75.0
    )
    print(f"10 km route uses {energy_pct:.1f}% of 75 kWh battery")
    