import random
import csv
import time
from datetime import datetime
import matplotlib.pyplot as plt


class Sensor:
    """Базовый класс датчика"""

    def __init__(self, sensor_id, sensor_type):
        self.sensor_id = sensor_id
        self.sensor_type = sensor_type

    def read(self):
        """Возвращает значение датчика"""
        raise NotImplementedError


class TemperatureSensor(Sensor):
    def __init__(self, sensor_id):
        super().__init__(sensor_id, "temperature")

    def read(self):
        return round(random.uniform(15.0, 35.0), 2)


class HumiditySensor(Sensor):
    def __init__(self, sensor_id):
        super().__init__(sensor_id, "humidity")

    def read(self):
        return round(random.uniform(20.0, 80.0), 2)  # %


class AirQualitySensor(Sensor):
    """Датчик уровня загрязнения PM2.5"""

    def __init__(self, sensor_id):
        super().__init__(sensor_id, "pm2_5")

    def read(self):
        return round(random.uniform(5, 150), 2)  # µg/m3


def collect_data(sensors, filename="air_quality_data.csv", interval_sec=1, n_samples=10):
    """Собирает данные с датчиков и сохраняет в CSV"""
    with open(filename, "w", newline="") as csvfile:
        fieldnames = ["timestamp"] + [f"{s.sensor_type}_{s.sensor_id}" for s in sensors]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()

        for _ in range(n_samples):
            row = {"timestamp": datetime.now().isoformat()}
            for sensor in sensors:
                row[f"{sensor.sensor_type}_{sensor.sensor_id}"] = sensor.read()
            writer.writerow(row)
            print(f"Collected: {row}")
            time.sleep(interval_sec)  # имитация интервала


def analyze_data(filename="air_quality_data.csv"):
    """Читает CSV и вычисляет средние значения и уровень загрязнения"""
    data = {}
    with open(filename, newline="") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            for key, value in row.items():
                if key == "timestamp":
                    continue
                data.setdefault(key, []).append(float(value))

    averages = {k: sum(v) / len(v) for k, v in data.items()}

    pm_values = [v for key, values in data.items() if "pm2_5" in key for v in values]

    if pm_values:
        pm_avg = sum(pm_values) / len(pm_values)
        if pm_avg <= 12:
            level = "Good"
        elif pm_avg <= 35.4:
            level = "Moderate"
        elif pm_avg <= 55.4:
            level = "Unhealthy for Sensitive Groups"
        elif pm_avg <= 150.4:
            level = "Unhealthy"
        else:
            level = "Very Unhealthy"
    else:
        pm_avg = None
        level = "Unknown"

    return averages, pm_avg, level


def visualize_data(filename="air_quality_data.csv"):
    data = {}
    timestamps = []
    with open(filename, newline="") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            timestamps.append(row["timestamp"])
            for key, value in row.items():
                if key == "timestamp":
                    continue
                data.setdefault(key, []).append(float(value))

    for sensor_name, values in data.items():
        plt.plot(timestamps, values, label=sensor_name)

    plt.xticks(rotation=45)
    plt.xlabel("Timestamp")
    plt.ylabel("Sensor Value")
    plt.title("Air Quality Monitoring")
    plt.legend()
    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    sensors = [TemperatureSensor(1), HumiditySensor(1), AirQualitySensor(1), AirQualitySensor(2)]

    collect_data(sensors, interval_sec=0.5, n_samples=20)

    averages, pm_avg, level = analyze_data()
    print("\nСредние значения по датчикам:", averages)
    print(f"Среднее PM2.5: {pm_avg} -> уровень загрязнения: {level}")

    visualize_data()
