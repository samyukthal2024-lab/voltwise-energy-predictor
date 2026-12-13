PRESETS = {
    "Custom / Empty": [],
    "1 BHK Essential": [
        {"Appliance": "LED Bulbs (x4)", "Room": "Living Room", "Watts": 36, "Hours": 6.0, "Qty": 1, "Standby": False},
        {"Appliance": "Ceiling Fan (x2)", "Room": "Bedroom", "Watts": 150, "Hours": 12.0, "Qty": 1, "Standby": False},
        {"Appliance": "Single Door Fridge", "Room": "Kitchen", "Watts": 120, "Hours": 10.0, "Qty": 1, "Standby": False},
        {"Appliance": "Smartphone Chargers", "Room": "Bedroom", "Watts": 20, "Hours": 3.0, "Qty": 2, "Standby": True},
        {"Appliance": "Wi-Fi Router", "Room": "Living Room", "Watts": 12, "Hours": 24.0, "Qty": 1, "Standby": False},
    ],
    "2 BHK Standard": [
        {"Appliance": "LED Lights (x6)", "Room": "Living Room", "Watts": 54, "Hours": 6.0, "Qty": 1, "Standby": False},
        {"Appliance": "Ceiling Fans (x3)", "Room": "Bedroom", "Watts": 225, "Hours": 12.0, "Qty": 1, "Standby": False},
        {"Appliance": "Double Door Fridge", "Room": "Kitchen", "Watts": 200, "Hours": 10.0, "Qty": 1, "Standby": False},
        {"Appliance": "Smart TV (43-inch)", "Room": "Living Room", "Watts": 80, "Hours": 4.0, "Qty": 1, "Standby": True},
        {"Appliance": "Washing Machine", "Room": "Utility", "Watts": 500, "Hours": 1.0, "Qty": 1, "Standby": True},
        {"Appliance": "Water Geyser", "Room": "Bathroom", "Watts": 2000, "Hours": 0.5, "Qty": 1, "Standby": False},
        {"Appliance": "Wi-Fi Router", "Room": "Living Room", "Watts": 12, "Hours": 24.0, "Qty": 1, "Standby": False},
    ],
    "3 BHK + AC Heavy": [
        {"Appliance": "LED Lights (x10)", "Room": "Living Room", "Watts": 90, "Hours": 7.0, "Qty": 1, "Standby": False},
        {"Appliance": "Ceiling Fans (x4)", "Room": "Bedroom", "Watts": 300, "Hours": 14.0, "Qty": 1, "Standby": False},
        {"Appliance": "Split AC (1.5 Ton)", "Room": "Bedroom", "Watts": 1500, "Hours": 8.0, "Qty": 1, "Standby": True},
        {"Appliance": "Double Door Fridge", "Room": "Kitchen", "Watts": 250, "Hours": 12.0, "Qty": 1, "Standby": False},
        {"Appliance": "Microwave Oven", "Room": "Kitchen", "Watts": 1200, "Hours": 0.5, "Qty": 1, "Standby": True},
        {"Appliance": "Water Geyser (x2)", "Room": "Bathroom", "Watts": 2000, "Hours": 1.0, "Qty": 1, "Standby": False},
        {"Appliance": "Smart TV + Soundbar", "Room": "Living Room", "Watts": 150, "Hours": 5.0, "Qty": 1, "Standby": True},
        {"Appliance": "Desktop PC / Laptop", "Room": "Study", "Watts": 150, "Hours": 8.0, "Qty": 1, "Standby": True},
    ]
}

def calculate_bill(units, gruha_jyothi=False, fixed_charge=110.0):
    if gruha_jyothi and units <= 200:
        return 0.0, 0.0, 0.0
    if units <= 100:
        energy_charge = units * 4.75
    elif units <= 200:
        energy_charge = (100 * 4.75) + ((units - 100) * 6.75)
    else:
        energy_charge = (100 * 4.75) + (100 * 6.75) + ((units - 200) * 7.80)
    tax = energy_charge * 0.09
    return energy_charge, tax, energy_charge + fixed_charge + tax
  
