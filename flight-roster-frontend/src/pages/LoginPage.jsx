import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { login, register } from '../services/auth'; // register eklendi

export default function LoginPage() {
  // Görünüm Kontrolü (True: Login, False: Sign Up)
  const [isLoginView, setIsLoginView] = useState(true);
  
  // Form Verileri
  const [formData, setFormData] = useState({
    username: '',
    password: '',
    first_name: '',
    last_name: '',
    email: ''
  });

  const [error, setError] = useState('');
  const [successMsg, setSuccessMsg] = useState('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    setSuccessMsg('');
    setLoading(true);

    try {
      if (isLoginView) {
        // --- LOGIN İŞLEMİ ---
        await login(formData.username, formData.password);
        navigate('/');
      } else {
        // --- REGISTER İŞLEMİ ---
        await register(formData);
        setSuccessMsg("Kayıt başarılı! Şimdi giriş yapabilirsiniz.");
        // 2 saniye sonra otomatik login ekranına dön
        setTimeout(() => {
            setIsLoginView(true);
            setSuccessMsg('');
            setFormData({ ...formData, password: '' }); // Şifreyi temizle
        }, 2000);
      }
    } catch (err) {
      if (isLoginView) {
        setError('Giriş başarısız! Kullanıcı adı veya şifre hatalı.');
      } else {
        // Backend'den gelen detaylı hatayı göster (Örn: Bu kullanıcı adı alınmış)
        const msg = err.response?.data?.username ? "Bu kullanıcı adı zaten kullanılıyor." : "Kayıt işlemi başarısız.";
        setError(msg);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-100 bg-[url('https://images.unsplash.com/photo-1436491865332-7a61a109cc05?q=80&w=2074&auto=format&fit=crop')] bg-cover bg-center">
      <div className="absolute inset-0 bg-blue-900 bg-opacity-40"></div>

      <div className="relative z-10 w-full max-w-md bg-white rounded-xl shadow-2xl overflow-hidden transition-all duration-300">
        
        {/* Header */}
        <div className="bg-blue-600 p-8 text-center">
          <h1 className="text-3xl font-bold text-white tracking-wider">T12 Flight Base</h1>
          <p className="text-blue-100 mt-2">
            {isLoginView ? "Welcome Back!" : "Create New Account"}
          </p>
        </div>

        {/* Form */}
        
        <div className="p-8">
          <form onSubmit={handleSubmit} className="space-y-4">
            
            {/* Hata Mesajı */}
            {error && (
              <div className="bg-red-50 text-red-600 p-3 rounded text-sm text-center border border-red-200">
                {error}
              </div>
            )}

            {/* Başarı Mesajı */}
            {successMsg && (
              <div className="bg-green-50 text-green-600 p-3 rounded text-sm text-center border border-green-200">
                {successMsg}
              </div>
            )}

            {/* REGISTER için Ekstra Alanlar */}
            {!isLoginView && (
              <div className="grid grid-cols-2 gap-4 animate-fade-in-up">
                <div>
                  <label className="block text-gray-700 text-sm font-bold mb-2">First Name</label>
                  <input name="first_name" type="text" onChange={handleChange} className="w-full px-4 py-2 rounded-lg border focus:ring-2 focus:ring-blue-200" required />
                </div>
                <div>
                  <label className="block text-gray-700 text-sm font-bold mb-2">Last Name</label>
                  <input name="last_name" type="text" onChange={handleChange} className="w-full px-4 py-2 rounded-lg border focus:ring-2 focus:ring-blue-200" required />
                </div>
                <div className="col-span-2">
                  <label className="block text-gray-700 text-sm font-bold mb-2">Email</label>
                  <input name="email" type="email" onChange={handleChange} className="w-full px-4 py-2 rounded-lg border focus:ring-2 focus:ring-blue-200" required />
                </div>
              </div>
            )}

            {/* ORTAK ALANLAR (Username & Password) */}
            <div>
              <label className="block text-gray-700 text-sm font-bold mb-2">Username</label>
              <input
                name="username"
                type="text"
                value={formData.username}
                onChange={handleChange}
                className="w-full px-4 py-3 rounded-lg border border-gray-300 focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-200 transition"
                placeholder="Username"
                required
              />
            </div>

            <div>
              <label className="block text-gray-700 text-sm font-bold mb-2">Password</label>
              <input
                name="password"
                type="password"
                value={formData.password}
                onChange={handleChange}
                className="w-full px-4 py-3 rounded-lg border border-gray-300 focus:outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-200 transition"
                placeholder="••••••"
                required
              />
            </div>

            {/* Buton */}
            <button
              type="submit"
              disabled={loading}
              className={`w-full bg-blue-600 text-white font-bold py-3 rounded-lg hover:bg-blue-700 transition duration-300 shadow-md transform active:scale-95 ${loading ? 'opacity-70 cursor-not-allowed' : ''}`}
            >
              {loading ? 'Processing...' : (isLoginView ? 'SIGN IN' : 'SIGN UP')}
            </button>
          </form>
        </div>
        
        {/* Alt Footer (Geçiş Linki) */}
        <div className="bg-gray-50 p-4 text-center border-t border-gray-100">
          <p className="text-sm text-gray-600">
            {isLoginView ? "Don't have an account? " : "Already have an account? "}
            <button 
                onClick={() => {
                    setIsLoginView(!isLoginView);
                    setError('');
                    setSuccessMsg('');
                }} 
                className="text-blue-600 font-bold hover:underline focus:outline-none"
            >
              {isLoginView ? "Sign Up" : "Sign In"}
            </button>
          </p>
        </div>
      </div>
    </div>
  );
}