"""
- state represent the current position of the vehicle like how much has it travalled  
- state also tells us how many delivery has been covered
- one important thing state tells is that how much is energy is remaining for the vehcile 
- here we also calcuate the next delivery location or charging station
"""

from typing import Set, List, Dict, Optional
from dataclasses import dataclass, field
import copy

@dataclass
class Location:
    """
    This represent the location for delivery, charger and warehouse or we say depot
    """

    id: str
    lat: float
    lon: float
    node_id: int
    type: str

    def __hash__(self) -> int:
        """ Make location hashable so it can be in a set """
        return hash(self.id)
    
    def __eq__(self, other):
        """ If two location have same id then they are equal """
        if not isinstance(other, Location):
            return False
        else:
            return self.id == other.id
        
    def __repr__(self):
        """For readable representation """
        return f"Location(id = ' { self.id }', type='{self.type}')"
    
@dataclass
class State:
    current_location : Location
    current_energy_percent : float
    remaining_deliveries: Set[Location] = field(default_factory=set)
    visited_route: List[Location] = field(default_factory=list)
    total_distance_km: float = 0.0
    total_energy_used_kwh: float = 0.0
    num_charges: int = 0

    def __post_init(self):
        """ Validate state after initialization """

        if not 0 <= self.current_energy_percent <= 100:
            raise ValueError(f"Energy must be between 0 - 100 current enerygy - {self.current_energy_percent}")
        if self.total_energy_used_kwh < 0:
            raise ValueError(f"Energy used can't be negative current energy used - {self.total_energy_used_kwh}")
    
    def is_complete(self) -> bool:
        return len(self.remaining_deliveries) == 0
    
    def copy(self) -> 'State':
        """Keeping a copy of current state for what if situation"""
        return State(
            current_location=self.current_location,
            current_energy_percent=self.current_energy_percent,
            remaining_deliveries=copy.deepcopy(self.remaining_deliveries),
            visited_route=copy.deepcopy(self.visited_route),
            total_distance_km=self.total_distance_km,
            total_energy_used_kwh=self.total_energy_used_kwh,
            num_charges=self.num_charges
        )
    
    def mark_delivery_complete(self, delivery: Location) -> None:
        if delivery not in self.remaining_deliveries:
            raise ValueError(f"Delivey{delivery.id} is not available in remaining location")
        
        self.remaining_deliveries.remove(delivery)
    
    def move_to(self, destination: Location, distance: float, energy_used_percent: float) -> None:
        if energy_used_percent > self.current_energy_percent:
            raise ValueError(f"Not enough energy to reach the destination current energy: {self.current_energy_percent:.1f}%", 
                             f"Required energy: {energy_used_percent:.1f}%")
        
        self.current_location = destination
        self.current_energy_percent -= energy_used_percent
        self.total_distance_km += distance

        BATTERY_CAPACITY_KWH = 75

        energy_kwh = (energy_used_percent / 100) * BATTERY_CAPACITY_KWH
        self.total_energy_used_kwh += energy_kwh

        self.visited_route.append(destination)

    def charge(self, to_percent: float = 100.0) -> None:
        if self.current_location.type != "charger":
            raise ValueError(f"Cannot charge at {self.current_location.id}, it is not a charger")
        
        if to_percent > 100: 
            to_percent = 100

        self.current_energy_percent = to_percent
        self.num_charges += 1
    
    def get_summary(self) -> Dict:
        return {
            'location': self.current_location.id,
            'energy': f"{self.current_energy_percent:.1f}%",
            'deliveries_remaining': f"{len(self.remaining_deliveries)}",
            'deliveries_done': f"{len([loc for loc in self.visited_route if loc.type == 'delivery'])}",
            'distance_traveled': f"{ self.total_distance_km:.1f}km",
            'energy_used': f"{self.total_energy_used_kwh}",
            'charges': self.num_charges,
            'complete': self.is_complete()
        }
    
    def get_route(self) -> str:
        if len(self.visited_route) < 0:
            raise ValueError("Atleast one route must be visited", f"Currently bumber of visted route is: {len(self.visited_route)}")
        
        route_ids = [loc.id for loc in self.visited_route]
        return "-> ".join(route_ids)
    
    def __repr__(self):
        "Readable string representation"
        return (f"State(location={self.current_location.id}, "  
                f"energy={self.current_energy_percent:.1f}%, " 
                f"remaining={len(self.remaining_deliveries)})")
    

## Helper functions:

def create_initial_state(depot: Location, deliveries: Set[Location]) -> State:
    state = State(current_location=depot, current_energy_percent=100.0, 
                  remaining_deliveries=copy.deepcopy(deliveries),
                  visited_route=[depot], 
                  total_distance_km=0.0, num_charges=0)
    
    return state

if __name__ == "__main__":
    # Test the State class
    print("Testing State class...")
    
    # Create test locations
    depot = Location(
        id='DEPOT',
        lat=42.3601,
        lon=-71.0589,
        node_id=123456,
        type='depot'
    )
    
    d01 = Location(
        id='D01',
        lat=42.357154,
        lon=-71.020915,
        node_id=61606853,
        type='delivery'
    )
    
    d02 = Location(
        id='D02',
        lat=42.338862,
        lon=-71.015353,
        node_id=896277838,
        type='delivery'
    )
    
    charger = Location(
        id='CHARGER-1',
        lat=42.356050,
        lon=-71.055500,
        node_id=999999,
        type='charger'
    )
    
    # Create initial state
    deliveries = {d01, d02}
    state = create_initial_state(depot, deliveries)
    
    print(f"\n Initial State:")
    print(f"   {state}")
    print(f"   Summary: {state.get_summary()}")
    print(f"   Route: {state.get_route()}")
    
    # Simulate moves
    print(f"\n Moving to D01...")
    state.move_to(d01, distance=5.7, energy_used_percent=15.2)
    state.mark_delivery_complete(d01)
    print(f"   {state}")
    print(f"   Route: {state.get_route()}")
    
    print(f"\n Going to charger...")
    state.move_to(charger, distance=2.3, energy_used_percent=6.0)
    print(f"   {state}")
    print(f"   Before charge: {state.current_energy_percent:.1f}%")
    
    state.charge(to_percent=100.0)
    print(f"   After charge: {state.current_energy_percent:.1f}%")
    print(f"   Charges used: {state.num_charges}")
    
    print(f"\n Moving to D02...")
    state.move_to(d02, distance=3.2, energy_used_percent=8.5)
    state.mark_delivery_complete(d02)
    print(f"   {state}")
    print(f"   Complete? {state.is_complete()}")
    
    print(f"\n Returning to depot...")
    state.move_to(depot, distance=5.6, energy_used_percent=14.8)
    print(f"   {state}")
    print(f"   Final route: {state.get_route()}")
    print(f"   Final summary: {state.get_summary()}")