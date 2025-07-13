from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime
import math


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# HVAC Models
class BuildingParameters(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    surface: float  # m²
    volume: float  # m³
    occupancy: int
    climate_zone: str
    insulation_level: str  # "faible", "moyenne", "bonne", "excellente"
    building_type: str  # "résidentiel", "bureau", "commercial", "industriel"
    orientation: str  # "nord", "sud", "est", "ouest"
    window_area: float  # m²
    ceiling_height: float  # m
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class BuildingCreate(BaseModel):
    name: str
    surface: float
    volume: float
    occupancy: int
    climate_zone: str
    insulation_level: str
    building_type: str
    orientation: str
    window_area: float
    ceiling_height: float

class HVACResults(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    building_id: str
    heating_load: float  # W
    cooling_load: float  # W
    heating_power: float  # kW
    cooling_power: float  # kW
    ventilation_flow: float  # m³/h
    energy_consumption: float  # kWh/an
    equipment_recommendations: List[str]
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class HVACCalculator:
    """Moteur de calculs CVC selon normes standard"""
    
    @staticmethod
    def get_climate_factors(zone: str) -> dict:
        """Facteurs climatiques par zone"""
        climate_data = {
            "H1": {"temp_ext_hiver": -9, "temp_ext_ete": 32, "factor": 1.2},
            "H2": {"temp_ext_hiver": -6, "temp_ext_ete": 30, "factor": 1.1},
            "H3": {"temp_ext_hiver": -3, "temp_ext_ete": 28, "factor": 1.0},
            "paris": {"temp_ext_hiver": -7, "temp_ext_ete": 32, "factor": 1.15},
            "lyon": {"temp_ext_hiver": -8, "temp_ext_ete": 33, "factor": 1.18},
            "marseille": {"temp_ext_hiver": -2, "temp_ext_ete": 34, "factor": 1.05},
            "lille": {"temp_ext_hiver": -8, "temp_ext_ete": 28, "factor": 1.2},
        }
        return climate_data.get(zone.lower(), climate_data["H2"])
    
    @staticmethod
    def get_insulation_coefficient(level: str) -> float:
        """Coefficient d'isolation"""
        coeffs = {
            "faible": 2.5,
            "moyenne": 1.8,
            "bonne": 1.2,
            "excellente": 0.8
        }
        return coeffs.get(level.lower(), 1.8)
    
    @staticmethod
    def calculate_heating_load(params: BuildingParameters) -> float:
        """Calcul de la charge de chauffage (W)"""
        climate = HVACCalculator.get_climate_factors(params.climate_zone)
        insulation_coeff = HVACCalculator.get_insulation_coefficient(params.insulation_level)
        
        # Température intérieure standard
        temp_int = 20
        delta_t = temp_int - climate["temp_ext_hiver"]
        
        # Calcul des déperditions
        # Déperditions par transmission
        U_wall = insulation_coeff  # W/m²K
        U_window = 2.8  # W/m²K (double vitrage standard)
        
        wall_area = params.surface * params.ceiling_height - params.window_area
        transmission_loss = (wall_area * U_wall + params.window_area * U_window) * delta_t
        
        # Déperditions par renouvellement d'air
        air_changes = 0.6  # renouvellement/h standard
        air_density = 1.2  # kg/m³
        cp_air = 1000  # J/kg.K
        
        ventilation_loss = (params.volume * air_changes * air_density * cp_air * delta_t) / 3600
        
        # Facteur de majoration
        total_loss = (transmission_loss + ventilation_loss) * climate["factor"]
        
        return total_loss
    
    @staticmethod
    def calculate_cooling_load(params: BuildingParameters) -> float:
        """Calcul de la charge de refroidissement (W)"""
        climate = HVACCalculator.get_climate_factors(params.climate_zone)
        
        # Température intérieure de consigne été
        temp_int = 26
        delta_t = climate["temp_ext_ete"] - temp_int
        
        # Gains solaires
        solar_factor = 200  # W/m² (valeur standard)
        orientation_factor = {
            "sud": 1.0,
            "est": 0.8,
            "ouest": 0.9,
            "nord": 0.3
        }
        
        solar_gains = params.window_area * solar_factor * orientation_factor.get(params.orientation.lower(), 0.7)
        
        # Gains internes
        occupancy_gain = params.occupancy * 100  # 100W par personne
        equipment_gain = params.surface * 15  # 15W/m² équipements
        
        # Gains par transmission
        U_wall = HVACCalculator.get_insulation_coefficient(params.insulation_level)
        wall_area = params.surface * params.ceiling_height - params.window_area
        transmission_gain = (wall_area * U_wall + params.window_area * 2.8) * delta_t
        
        total_cooling_load = solar_gains + occupancy_gain + equipment_gain + transmission_gain
        
        return total_cooling_load
    
    @staticmethod
    def calculate_ventilation_flow(params: BuildingParameters) -> float:
        """Calcul du débit de ventilation (m³/h)"""
        # Débit par personne selon usage
        flow_per_person = {
            "résidentiel": 30,
            "bureau": 25,
            "commercial": 20,
            "industriel": 35
        }
        
        base_flow = flow_per_person.get(params.building_type.lower(), 25)
        occupancy_flow = params.occupancy * base_flow
        
        # Débit minimum par surface
        min_flow_rate = 0.5  # m³/h/m²
        surface_flow = params.surface * min_flow_rate
        
        return max(occupancy_flow, surface_flow)
    
    @staticmethod
    def calculate_energy_consumption(heating_load: float, cooling_load: float, surface: float) -> float:
        """Estimation consommation énergétique annuelle (kWh/an)"""
        # Heures de fonctionnement estimées
        heating_hours = 1800  # heures/an
        cooling_hours = 800   # heures/an
        
        # Rendement des systèmes
        heating_efficiency = 0.85
        cooling_efficiency = 3.0  # COP
        
        heating_consumption = (heating_load * heating_hours) / (1000 * heating_efficiency)
        cooling_consumption = (cooling_load * cooling_hours) / (1000 * cooling_efficiency)
        
        return heating_consumption + cooling_consumption
    
    @staticmethod
    def get_equipment_recommendations(params: BuildingParameters, heating_power: float, cooling_power: float) -> List[str]:
        """Recommandations d'équipements"""
        recommendations = []
        
        # Chauffage
        if heating_power < 10:
            recommendations.append(f"Chauffage: Radiateurs électriques ou PAC air/air ({heating_power:.1f} kW)")
        elif heating_power < 30:
            recommendations.append(f"Chauffage: Pompe à chaleur air/eau ({heating_power:.1f} kW)")
        else:
            recommendations.append(f"Chauffage: Chaudière gaz ou PAC géothermique ({heating_power:.1f} kW)")
        
        # Refroidissement
        if cooling_power < 8:
            recommendations.append(f"Refroidissement: Climatisation split ({cooling_power:.1f} kW)")
        elif cooling_power < 25:
            recommendations.append(f"Refroidissement: Système multi-split ({cooling_power:.1f} kW)")
        else:
            recommendations.append(f"Refroidissement: Refroidisseur d'eau ou VRV ({cooling_power:.1f} kW)")
        
        # Ventilation
        ventilation_flow = HVACCalculator.calculate_ventilation_flow(params)
        if ventilation_flow < 500:
            recommendations.append(f"Ventilation: VMC simple flux ({ventilation_flow:.0f} m³/h)")
        else:
            recommendations.append(f"Ventilation: VMC double flux ({ventilation_flow:.0f} m³/h)")
        
        # Recommandations spécifiques
        if params.insulation_level == "faible":
            recommendations.append("⚠️ Amélioration isolation recommandée pour optimiser les performances")
        
        if params.building_type == "bureau" and params.occupancy > 50:
            recommendations.append("💡 Système de gestion centralisée recommandé")
        
        return recommendations

# API Routes
@api_router.get("/")
async def root():
    return {"message": "API CVC - Logiciel d'étude des bâtiments"}

@api_router.post("/buildings", response_model=BuildingParameters)
async def create_building(input: BuildingCreate):
    building_dict = input.dict()
    building_obj = BuildingParameters(**building_dict)
    await db.buildings.insert_one(building_obj.dict())
    return building_obj

@api_router.get("/buildings", response_model=List[BuildingParameters])
async def get_buildings():
    buildings = await db.buildings.find().to_list(1000)
    return [BuildingParameters(**building) for building in buildings]

@api_router.get("/buildings/{building_id}", response_model=BuildingParameters)
async def get_building(building_id: str):
    building = await db.buildings.find_one({"id": building_id})
    if not building:
        raise HTTPException(status_code=404, detail="Bâtiment non trouvé")
    return BuildingParameters(**building)

@api_router.post("/calculate/{building_id}", response_model=HVACResults)
async def calculate_hvac(building_id: str):
    # Récupérer les paramètres du bâtiment
    building = await db.buildings.find_one({"id": building_id})
    if not building:
        raise HTTPException(status_code=404, detail="Bâtiment non trouvé")
    
    params = BuildingParameters(**building)
    
    # Effectuer les calculs CVC
    heating_load = HVACCalculator.calculate_heating_load(params)
    cooling_load = HVACCalculator.calculate_cooling_load(params)
    heating_power = heating_load / 1000  # Conversion en kW
    cooling_power = cooling_load / 1000  # Conversion en kW
    ventilation_flow = HVACCalculator.calculate_ventilation_flow(params)
    energy_consumption = HVACCalculator.calculate_energy_consumption(heating_load, cooling_load, params.surface)
    equipment_recommendations = HVACCalculator.get_equipment_recommendations(params, heating_power, cooling_power)
    
    # Créer les résultats
    results = HVACResults(
        building_id=building_id,
        heating_load=heating_load,
        cooling_load=cooling_load,
        heating_power=heating_power,
        cooling_power=cooling_power,
        ventilation_flow=ventilation_flow,
        energy_consumption=energy_consumption,
        equipment_recommendations=equipment_recommendations
    )
    
    # Sauvegarder les résultats
    await db.hvac_results.insert_one(results.dict())
    
    return results

@api_router.get("/results/{building_id}", response_model=List[HVACResults])
async def get_hvac_results(building_id: str):
    results = await db.hvac_results.find({"building_id": building_id}).to_list(1000)
    return [HVACResults(**result) for result in results]

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()