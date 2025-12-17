import axios from 'axios';
import { getCurrentToken } from './auth'; // Token'ı buradan alacağız

// Backend API kök adresi
const API_BASE_URL = 'http://127.0.0.1:8000/api/v1';

// 1. Axios İstemcisi Oluştur (Ayarlar)
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 2. Her İsteğe Token Ekleme (Interceptor)
// Backend'e giden HER isteği yakalar ve içine 'Authorization: Bearer ...' ekler.
apiClient.interceptors.request.use((config) => {
  const token = getCurrentToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
}, (error) => {
  return Promise.reject(error);
});

// --- API Fonksiyonları ---

// Uçuşları Listele (Filtreleme Destekli)
export const getFlights = async (filters = {}) => {
  // Filters objesini query string'e çevirir ve istek yapar
  const params = {};
  
  // Backend filters.py dosyasındaki tanımlara göre eşleştirme:
  if (filters.from) params.source_airport__city__icontains = filters.from;
  if (filters.to) params.destination_airport__city__icontains = filters.to;
  if (filters.date) params.departure_time__date = filters.date;

  const response = await apiClient.get('/flights/', { params });
  return response.data;
};

// Plane View Verisini Çek (Koltuk Haritası)
export const getPlaneView = async (flightNumber) => {
  // GET /api/v1/rosters/{flightNumber}/plane-view/
  const response = await apiClient.get(`/rosters/${flightNumber}/plane-view/`);
  return response.data;
};

// Tabular View Verisini Çek
export const getTabularView = async (flightNumber) => {
  // GET /api/v1/rosters/{flightNumber}/tabular-view/
  const response = await apiClient.get(`/rosters/${flightNumber}/tabular-view/`);
  return response.data;
};

// Extended View Verisini Çek
export const getExtendedView = async (flightNumber) => {
  // GET /api/v1/rosters/{flightNumber}/extended-view/
  const response = await apiClient.get(`/rosters/${flightNumber}/extended-view/`);
  return response.data;
};

// Roster Oluşturma İsteği (POST)
export const createRoster = async (flightNumber) => {
  const response = await apiClient.post('/rosters/', {
    flight_number: flightNumber
  });
  return response.data;
};

// Kullanıcı Bilgilerini Getir (Admin mi değil mi kontrolü için)
export const getUserInfo = async () => {
  const response = await apiClient.get('/auth/me/');
  return response.data; // { is_superuser: true, username: "admin" } döner
};

// Personel Değiştirme İsteği
export const replaceCrewMember = async (data) => {
  // data: { flight_number, old_id, new_id, role }
  const response = await apiClient.post('/rosters/replace-crew/', data);
  return response.data;
};

// Tüm Pilotları Getir (Seçim listesi için)
export const getAllPilots = async () => {
  const response = await apiClient.get('/pilots/');
  return response.data;
};

// Tüm Kabin Ekibini Getir (Seçim listesi için)
export const getAllCabinCrew = async () => {
  const response = await apiClient.get('/cabin-crew/');
  return response.data;
};