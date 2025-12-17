import axios from 'axios';

// Backend'inizin çalıştığı adres (Django varsayılanı)
const API_URL = 'http://127.0.0.1:8000/api';

/**
 * Kullanıcı Girişi yapar ve Token alır.
 * @param {string} username - Kullanıcı Adı
 * @param {string} password - Şifre
 */
export const login = async (username, password) => {
  try {
    const response = await axios.post(`${API_URL}/token/`, {
      username,
      password,
    });

    if (response.data.access) {
      // Token'ı LocalStorage'a kaydet (Tarayıcıyı kapatınca silinmez)
      localStorage.setItem('accessToken', response.data.access);
      localStorage.setItem('refreshToken', response.data.refresh);
      return response.data;
    }
  } catch (error) {
    console.error("Login hatası:", error);
    throw error; // Hatayı bileşene fırlat ki ekranda gösterebilelim
  }
};

/**
 * YENİ: Kullanıcı Kaydı (Sign Up)
 * @param {Object} userData - { username, password, first_name, last_name, email }
 */
export const register = async (userData) => {
  try {
    // Backend'deki yeni oluşturduğumuz endpoint'e istek atıyoruz
    // URL: http://127.0.0.1:8000/api/v1/auth/register/
    const response = await axios.post(`${API_URL}/v1/auth/register/`, userData);
    return response.data;
  } catch (error) {
    console.error("Kayıt hatası:", error);
    throw error;
  }
};

/**
 * Çıkış Yapma (Token'ı siler)
 */
export const logout = () => {
  localStorage.removeItem('accessToken');
  localStorage.removeItem('refreshToken');
};

/**
 * Mevcut Token'ı getirir
 */
export const getCurrentToken = () => {
  return localStorage.getItem('accessToken');
};