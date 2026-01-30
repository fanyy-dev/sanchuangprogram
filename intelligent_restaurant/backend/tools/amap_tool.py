import requests
from dataclasses import dataclass
from typing import Dict, Any, Optional
import os
from dotenv import load_dotenv

load_dotenv()


@dataclass
class AmapConfig:
    api_key: str
    merchant_longitude: float
    merchant_latitude: float
    delivery_radius: int
    default_path_mode: int


class PathMode:
    WALKING = 1
    DRIVING = 3
    RIDING = 2


class DeliveryChecker:
    def __init__(self, config: AmapConfig):
        self.config = config
        self.geocode_url = "https://restapi.amap.com/v3/geocode/geo"
        self.direction_url = "https://restapi.amap.com/v3/direction/driving"

    def geocode(self, address: str) -> Optional[Dict[str, Any]]:
        params = {
            "key": self.config.api_key,
            "address": address,
            "city": "北京"
        }

        try:
            response = requests.get(self.geocode_url, params=params)
            result = response.json()

            if result.get("status") == "1" and result.get("geocodes"):
                geocode = result["geocodes"][0]
                return {
                    "longitude": float(geocode["location"].split(",")[0]),
                    "latitude": float(geocode["location"].split(",")[1]),
                    "formatted_address": geocode["formatted_address"]
                }
            return None
        except Exception as e:
            print(f"地理编码失败: {e}")
            return None

    def get_direction(
        self,
        origin: tuple,
        destination: tuple,
        path_mode: int = PathMode.RIDING
    ) -> Optional[Dict[str, Any]]:
        mode_map = {
            PathMode.WALKING: "walking",
            PathMode.DRIVING: "driving",
            PathMode.RIDING: "bicycling"
        }

        mode = mode_map.get(path_mode, "bicycling")
        url = f"https://restapi.amap.com/v3/direction/{mode}"

        params = {
            "key": self.config.api_key,
            "origin": f"{origin[0]},{origin[1]}",
            "destination": f"{destination[0]},{destination[1]}"
        }

        try:
            response = requests.get(url, params=params)
            result = response.json()

            if result.get("status") == "1" and result.get("route", {}).get("paths"):
                path = result["route"]["paths"][0]
                return {
                    "distance": float(path["distance"]) / 1000,
                    "duration": int(path["duration"]),
                    "steps": path.get("steps", [])
                }
            return None
        except Exception as e:
            print(f"路径规划失败: {e}")
            return None

    def check_delivery_range(
        self,
        address: str,
        path_mode: Optional[int] = None
    ) -> Dict[str, Any]:
        if path_mode is None:
            path_mode = self.config.default_path_mode

        geocode_result = self.geocode(address)

        if not geocode_result:
            return {
                "success": False,
                "in_range": False,
                "message": "无法解析该地址，请检查地址是否正确",
                "distance": 0,
                "duration": 0,
                "formatted_address": ""
            }

        direction_result = self.get_direction(
            origin=(self.config.merchant_longitude, self.config.merchant_latitude),
            destination=(geocode_result["longitude"], geocode_result["latitude"]),
            path_mode=path_mode
        )

        if not direction_result:
            return {
                "success": False,
                "in_range": False,
                "message": "无法规划路径，请稍后重试",
                "distance": 0,
                "duration": 0,
                "formatted_address": geocode_result["formatted_address"]
            }

        distance = direction_result["distance"]
        duration = direction_result["duration"]
        in_range = distance <= (self.config.delivery_radius / 1000)

        return {
            "success": True,
            "in_range": in_range,
            "message": f"该地址{'在' if in_range else '不在'}配送范围内" +
                      f"（配送范围：{self.config.delivery_radius / 1000}公里）",
            "distance": distance,
            "duration": duration,
            "formatted_address": geocode_result["formatted_address"]
        }


def get_delivery_checker() -> DeliveryChecker:
    config = AmapConfig(
        api_key=os.getenv("AMAP_API_KEY", ""),
        merchant_longitude=float(os.getenv("MERCHANT_LONGITUDE", "116.365533")),
        merchant_latitude=float(os.getenv("MERCHANT_LATITUDE", "40.102488")),
        delivery_radius=int(os.getenv("DELIVERY_RADIUS", "2500")),
        default_path_mode=int(os.getenv("DEFAULT_PATH_MODE", "2"))
    )
    return DeliveryChecker(config)
