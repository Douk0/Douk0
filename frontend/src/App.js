import React, { useState, useEffect } from "react";
import "./App.css";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [buildings, setBuildings] = useState([]);
  const [selectedBuilding, setSelectedBuilding] = useState(null);
  const [hvacResults, setHvacResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('create');

  const [buildingForm, setBuildingForm] = useState({
    name: '',
    surface: '',
    volume: '',
    occupancy: '',
    climate_zone: 'H2',
    insulation_level: 'moyenne',
    building_type: 'bureau',
    orientation: 'sud',
    window_area: '',
    ceiling_height: '2.7'
  });

  useEffect(() => {
    fetchBuildings();
  }, []);

  const fetchBuildings = async () => {
    try {
      const response = await axios.get(`${API}/buildings`);
      setBuildings(response.data);
    } catch (error) {
      console.error('Erreur lors du chargement des bâtiments:', error);
    }
  };

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setBuildingForm(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const formData = {
        ...buildingForm,
        surface: parseFloat(buildingForm.surface),
        volume: parseFloat(buildingForm.volume),
        occupancy: parseInt(buildingForm.occupancy),
        window_area: parseFloat(buildingForm.window_area),
        ceiling_height: parseFloat(buildingForm.ceiling_height)
      };

      const response = await axios.post(`${API}/buildings`, formData);
      await fetchBuildings();
      setBuildingForm({
        name: '',
        surface: '',
        volume: '',
        occupancy: '',
        climate_zone: 'H2',
        insulation_level: 'moyenne',
        building_type: 'bureau',
        orientation: 'sud',
        window_area: '',
        ceiling_height: '2.7'
      });
      setActiveTab('list');
    } catch (error) {
      console.error('Erreur lors de la création du bâtiment:', error);
    } finally {
      setLoading(false);
    }
  };

  const calculateHVAC = async (buildingId) => {
    setLoading(true);
    try {
      const response = await axios.post(`${API}/calculate/${buildingId}`);
      setHvacResults(response.data);
      setActiveTab('results');
    } catch (error) {
      console.error('Erreur lors du calcul CVC:', error);
    } finally {
      setLoading(false);
    }
  };

  const selectBuilding = (building) => {
    setSelectedBuilding(building);
    setHvacResults(null);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-blue-600 text-white shadow-lg">
        <div className="container mx-auto px-4 py-6">
          <h1 className="text-3xl font-bold">Logiciel CVC</h1>
          <p className="text-blue-100 mt-2">Étude des systèmes de chauffage, ventilation et climatisation</p>
        </div>
      </header>

      {/* Navigation */}
      <nav className="bg-white shadow-md">
        <div className="container mx-auto px-4">
          <div className="flex space-x-8">
            <button
              onClick={() => setActiveTab('create')}
              className={`py-4 px-6 border-b-2 font-medium text-sm ${
                activeTab === 'create'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              Nouveau Bâtiment
            </button>
            <button
              onClick={() => setActiveTab('list')}
              className={`py-4 px-6 border-b-2 font-medium text-sm ${
                activeTab === 'list'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700'
              }`}
            >
              Mes Bâtiments
            </button>
            {hvacResults && (
              <button
                onClick={() => setActiveTab('results')}
                className={`py-4 px-6 border-b-2 font-medium text-sm ${
                  activeTab === 'results'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }`}
              >
                Résultats CVC
              </button>
            )}
          </div>
        </div>
      </nav>

      <div className="container mx-auto px-4 py-8">
        {/* Create Building Form */}
        {activeTab === 'create' && (
          <div className="max-w-4xl mx-auto">
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-2xl font-bold text-gray-800 mb-6">Paramètres du Bâtiment</h2>
              
              <form onSubmit={handleSubmit} className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Nom du projet
                    </label>
                    <input
                      type="text"
                      name="name"
                      value={buildingForm.name}
                      onChange={handleInputChange}
                      required
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      placeholder="Ex: Bureau Paris 15e"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Surface (m²)
                    </label>
                    <input
                      type="number"
                      name="surface"
                      value={buildingForm.surface}
                      onChange={handleInputChange}
                      required
                      step="0.1"
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      placeholder="120"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Volume (m³)
                    </label>
                    <input
                      type="number"
                      name="volume"
                      value={buildingForm.volume}
                      onChange={handleInputChange}
                      required
                      step="0.1"
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      placeholder="324"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Nombre d'occupants
                    </label>
                    <input
                      type="number"
                      name="occupancy"
                      value={buildingForm.occupancy}
                      onChange={handleInputChange}
                      required
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      placeholder="15"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Zone climatique
                    </label>
                    <select
                      name="climate_zone"
                      value={buildingForm.climate_zone}
                      onChange={handleInputChange}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                      <option value="H1">H1 - Climat rigoureux</option>
                      <option value="H2">H2 - Climat tempéré</option>
                      <option value="H3">H3 - Climat chaud</option>
                      <option value="paris">Paris</option>
                      <option value="lyon">Lyon</option>
                      <option value="marseille">Marseille</option>
                      <option value="lille">Lille</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Niveau d'isolation
                    </label>
                    <select
                      name="insulation_level"
                      value={buildingForm.insulation_level}
                      onChange={handleInputChange}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                      <option value="faible">Faible</option>
                      <option value="moyenne">Moyenne</option>
                      <option value="bonne">Bonne</option>
                      <option value="excellente">Excellente</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Type de bâtiment
                    </label>
                    <select
                      name="building_type"
                      value={buildingForm.building_type}
                      onChange={handleInputChange}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                      <option value="résidentiel">Résidentiel</option>
                      <option value="bureau">Bureau</option>
                      <option value="commercial">Commercial</option>
                      <option value="industriel">Industriel</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Orientation principale
                    </label>
                    <select
                      name="orientation"
                      value={buildingForm.orientation}
                      onChange={handleInputChange}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    >
                      <option value="nord">Nord</option>
                      <option value="sud">Sud</option>
                      <option value="est">Est</option>
                      <option value="ouest">Ouest</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Surface vitrée (m²)
                    </label>
                    <input
                      type="number"
                      name="window_area"
                      value={buildingForm.window_area}
                      onChange={handleInputChange}
                      required
                      step="0.1"
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      placeholder="24"
                    />
                  </div>

                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Hauteur sous plafond (m)
                    </label>
                    <input
                      type="number"
                      name="ceiling_height"
                      value={buildingForm.ceiling_height}
                      onChange={handleInputChange}
                      required
                      step="0.1"
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      placeholder="2.7"
                    />
                  </div>
                </div>

                <button
                  type="submit"
                  disabled={loading}
                  className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
                >
                  {loading ? 'Création...' : 'Créer le Bâtiment'}
                </button>
              </form>
            </div>
          </div>
        )}

        {/* Buildings List */}
        {activeTab === 'list' && (
          <div className="max-w-6xl mx-auto">
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-2xl font-bold text-gray-800 mb-6">Mes Bâtiments</h2>
              
              {buildings.length === 0 ? (
                <p className="text-gray-500 text-center py-8">Aucun bâtiment créé. Commencez par créer un nouveau projet.</p>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {buildings.map((building) => (
                    <div
                      key={building.id}
                      className="border rounded-lg p-4 hover:shadow-md transition-shadow cursor-pointer"
                      onClick={() => selectBuilding(building)}
                    >
                      <h3 className="text-lg font-semibold text-gray-800 mb-2">{building.name}</h3>
                      <div className="space-y-1 text-sm text-gray-600">
                        <p>Surface: {building.surface} m²</p>
                        <p>Occupants: {building.occupancy}</p>
                        <p>Type: {building.building_type}</p>
                        <p>Zone: {building.climate_zone}</p>
                      </div>
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          calculateHVAC(building.id);
                        }}
                        disabled={loading}
                        className="mt-4 w-full bg-green-600 text-white py-2 px-4 rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500 disabled:opacity-50"
                      >
                        {loading ? 'Calcul...' : 'Calculer CVC'}
                      </button>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        {/* HVAC Results */}
        {activeTab === 'results' && hvacResults && (
          <div className="max-w-6xl mx-auto">
            <div className="bg-white rounded-lg shadow-md p-6">
              <h2 className="text-2xl font-bold text-gray-800 mb-6">Résultats de l'Étude CVC</h2>
              
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
                <div className="bg-red-50 rounded-lg p-4">
                  <h3 className="text-lg font-semibold text-red-800 mb-2">Chauffage</h3>
                  <p className="text-2xl font-bold text-red-600">{hvacResults.heating_power.toFixed(1)} kW</p>
                  <p className="text-sm text-red-600">Charge: {hvacResults.heating_load.toFixed(0)} W</p>
                </div>
                
                <div className="bg-blue-50 rounded-lg p-4">
                  <h3 className="text-lg font-semibold text-blue-800 mb-2">Refroidissement</h3>
                  <p className="text-2xl font-bold text-blue-600">{hvacResults.cooling_power.toFixed(1)} kW</p>
                  <p className="text-sm text-blue-600">Charge: {hvacResults.cooling_load.toFixed(0)} W</p>
                </div>
                
                <div className="bg-green-50 rounded-lg p-4">
                  <h3 className="text-lg font-semibold text-green-800 mb-2">Ventilation</h3>
                  <p className="text-2xl font-bold text-green-600">{hvacResults.ventilation_flow.toFixed(0)} m³/h</p>
                  <p className="text-sm text-green-600">Débit d'air requis</p>
                </div>
              </div>

              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div className="bg-yellow-50 rounded-lg p-4">
                  <h3 className="text-lg font-semibold text-yellow-800 mb-2">Consommation Énergétique</h3>
                  <p className="text-2xl font-bold text-yellow-600">{hvacResults.energy_consumption.toFixed(0)} kWh/an</p>
                  <p className="text-sm text-yellow-600">Estimation annuelle</p>
                </div>
                
                <div className="bg-purple-50 rounded-lg p-4">
                  <h3 className="text-lg font-semibold text-purple-800 mb-4">Recommandations Équipements</h3>
                  <ul className="space-y-2">
                    {hvacResults.equipment_recommendations.map((rec, index) => (
                      <li key={index} className="text-sm text-purple-700 flex items-start">
                        <span className="text-purple-500 mr-2">•</span>
                        {rec}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>

              <div className="mt-8 p-4 bg-gray-50 rounded-lg">
                <h3 className="text-lg font-semibold text-gray-800 mb-2">Informations Techniques</h3>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 text-sm">
                  <div>
                    <span className="font-medium text-gray-600">Charge chauffage:</span>
                    <p className="text-gray-800">{hvacResults.heating_load.toFixed(0)} W</p>
                  </div>
                  <div>
                    <span className="font-medium text-gray-600">Charge refroidissement:</span>
                    <p className="text-gray-800">{hvacResults.cooling_load.toFixed(0)} W</p>
                  </div>
                  <div>
                    <span className="font-medium text-gray-600">Débit ventilation:</span>
                    <p className="text-gray-800">{hvacResults.ventilation_flow.toFixed(0)} m³/h</p>
                  </div>
                  <div>
                    <span className="font-medium text-gray-600">Consommation:</span>
                    <p className="text-gray-800">{hvacResults.energy_consumption.toFixed(0)} kWh/an</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default App;