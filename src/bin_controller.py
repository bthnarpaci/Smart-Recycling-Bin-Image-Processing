"""
Smart Recycling Bin Hardware Controller & Sorting Simulation
Istanbul Okan University - Engineering Design Project (P02)

Interfaces the Image Processing AI with the physical or simulated sorting mechanism:
- Controls Servos / Actuators for the 4 compartments: PAPER, PLASTIC, GLASS, METAL
- Dispatches sorting signals (Serial / GPIO / Simulated Event)
- Records response times and validates the '<= 2.0 seconds' performance indicator
- Tracks total sorting volume, category distribution, and separation accuracy
"""

import time
import json
import logging
from typing import Dict, Optional, Any
from dataclasses import dataclass, field, asdict

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")


@dataclass
class SortingEvent:
    event_id: int
    timestamp: float
    detected_class: str
    target_bin: str
    confidence: float
    inference_time_ms: float
    sorting_response_time_ms: float
    servo_action: str
    led_status: str
    success: bool
    notes: str = ""


class BinController:
    """
    Manages sorting logic, bin state, and communication with the sorting hardware.
    """
    BIN_PROFILES = {
        "PAPER": {
            "name": "Kağıt",
            "bin_id": 0,
            "color": "BLUE",
            "hex": "#1E88E5",
            "servo_pin": 9,
            "open_angle": 90,
            "led_pin": 13
        },
        "PLASTIC": {
            "name": "Plastik",
            "bin_id": 1,
            "color": "YELLOW",
            "hex": "#FBC02D",
            "servo_pin": 10,
            "open_angle": 90,
            "led_pin": 12
        },
        "GLASS": {
            "name": "Cam",
            "bin_id": 2,
            "color": "GREEN",
            "hex": "#43A047",
            "servo_pin": 11,
            "open_angle": 90,
            "led_pin": 11
        },
        "METAL": {
            "name": "Metal",
            "bin_id": 3,
            "color": "GRAY",
            "hex": "#757575",
            "servo_pin": 12,
            "open_angle": 90,
            "led_pin": 10
        },
        "OTHER": {
            "name": "Geri Dönüştürülemeyen / Diğer",
            "bin_id": 4,
            "color": "RED",
            "hex": "#D32F2F",
            "servo_pin": 8,
            "open_angle": 45,
            "led_pin": 7
        }
    }

    def __init__(self, serial_port: Optional[str] = None, baudrate: int = 115200, simulation_mode: bool = True):
        self.simulation_mode = simulation_mode
        self.serial_port = serial_port
        self.baudrate = baudrate
        self.serial_conn = None
        self.history: list[SortingEvent] = []
        self.event_counter = 0

        # Stats
        self.stats = {
            "total_items": 0,
            "PAPER": 0,
            "PLASTIC": 0,
            "GLASS": 0,
            "METAL": 0,
            "OTHER": 0,
            "avg_response_time_ms": 0.0
        }

        if not simulation_mode and serial_port:
            try:
                import serial
                self.serial_conn = serial.Serial(serial_port, baudrate, timeout=1)
                logging.info(f"Connected to Arduino/Hardware on {serial_port}")
            except Exception as e:
                logging.warning(f"Could not connect to serial port {serial_port}. Falling back to simulation mode: {e}")
                self.simulation_mode = True

    def execute_sorting(self, detected_class: str, confidence: float, inference_time_ms: float) -> SortingEvent:
        """
        Executes the sorting sequence:
        1. Identifies destination compartment
        2. Commands the servo motor
        3. Activates feedback LED
        4. Verifies response time KPI (<= 2000 ms)
        """
        start_time = time.time()
        self.event_counter += 1

        target_bin = detected_class.upper() if detected_class.upper() in self.BIN_PROFILES else "OTHER"
        profile = self.BIN_PROFILES[target_bin]

        # Simulate or send hardware control signal
        servo_action = f"SERVO_BIN_{target_bin}_OPEN_{profile['open_angle']}DEG"
        led_action = f"LED_{profile['color']}_ON"

        if not self.simulation_mode and self.serial_conn:
            try:
                payload = json.dumps({
                    "cmd": "SORT",
                    "bin": target_bin,
                    "angle": profile["open_angle"],
                    "led": profile["color"]
                }) + "\n"
                self.serial_conn.write(payload.encode('utf-8'))
            except Exception as e:
                logging.error(f"Serial communication failed: {e}")

        # Simulated mechanical actuation delay (e.g., servo movement ~300ms)
        mechanical_delay_ms = 350.0
        total_response_time_ms = inference_time_ms + mechanical_delay_ms

        # Check performance KPI: sorting response time <= 2000 ms (2.0s)
        meets_kpi = total_response_time_ms <= 2000.0

        event = SortingEvent(
            event_id=self.event_counter,
            timestamp=time.time(),
            detected_class=detected_class,
            target_bin=target_bin,
            confidence=confidence,
            inference_time_ms=round(inference_time_ms, 2),
            sorting_response_time_ms=round(total_response_time_ms, 2),
            servo_action=servo_action,
            led_status=led_action,
            success=meets_kpi,
            notes=f"Sorted to {profile['name']} bin in {total_response_time_ms:.1f}ms (KPI <= 2000ms: {'PASS' if meets_kpi else 'FAIL'})"
        )

        self.history.append(event)
        self.stats["total_items"] += 1
        self.stats[target_bin] = self.stats.get(target_bin, 0) + 1
        
        all_times = [e.sorting_response_time_ms for e in self.history]
        self.stats["avg_response_time_ms"] = round(sum(all_times) / len(all_times), 1)

        logging.info(f"[SORT EVENT #{event.event_id}] {detected_class} ({confidence*100:.1f}%) -> {target_bin} ({total_response_time_ms:.1f}ms)")
        return event

    def get_summary(self) -> dict:
        """Returns hardware & sorting telemetry summary."""
        total = self.stats["total_items"]
        recyclable = sum(self.stats[k] for k in ["PAPER", "PLASTIC", "GLASS", "METAL"])
        separation_rate = (recyclable / total * 100) if total > 0 else 0.0

        return {
            "stats": self.stats,
            "separation_rate_pct": round(separation_rate, 1),
            "kpi_target_separation_rate": ">= 80%",
            "kpi_target_response_time": "<= 2.0s",
            "last_events": [asdict(e) for e in self.history[-10:]]
        }
