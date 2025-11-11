# 🚀 Flight Roster System

Bu repository, **Flight Roster Management System** projesi için hazırlanmıştır. Projede farklı modüller ayrı branch’lerde geliştirilmekte olup, **main branch** yalnızca **stable ve test edilmiş kod** içermelidir.

<br>


## 🌿 Branch Yapısı

- **main**: ✅ Sadece stabil ve test edilmiş kod buraya merge edilir. Direkt push yapmak yasaktır.  
- **backend-fastapi**: ⚡ FastAPI tabanlı backend geliştirmeleri için.  
- **backend-django**: 🐍 Django tabanlı backend geliştirmeleri için.  
- **frontend**: 🎨 React + Vite + Tailwind CSS tabanlı frontend geliştirmeleri için.  
- **test**: 🧪 Deneme veya geçici kodlar için. Main branch’e merge edilmeden önce buradan geçmelidir.

<br>

## 🛠️ Kullanım Talimatları

1. **Branch Seçimi**: Geliştirme yaparken ilgili branch’i checkout edin:
   ```bash
   git checkout backend-fastapi   # veya backend-django, frontend
   ```

2. **Kod Ekleme ve Commit**:  
   - Kodlarınıza mutlaka **yorum satırları ekleyin** 📝. Bu, ekip arkadaşlarının kodu anlamasını kolaylaştırır.  
   - Commit mesajlarınız açıklayıcı olsun ✍️.

3. **Main Branch’e Push**:
   - Main branch’e push yapmak yasaktır (korumalı branch). ❌  
   - Merge işlemleri yalnızca pull request üzerinden, **review ve test sonrası** yapılmalıdır.

4. **Pull Request (PR) Süreci**:
   - Kodlarınızı main branch’e merge etmeden önce PR açın.  
   - PR’da yapılan değişiklikleri açıklayın ve gerekli reviewer’ların onayını alın. ✅

5. **Sorun Çıkarsa**:  
   - Kod veya branch ile ilgili herhangi bir sorun yaşarsanız, repo üzerinde **issue açabilirsiniz** 🐞.

<br>


## 🌟 Katkı Kuralları

- Kodlara açıklama (comment) eklemek zorunludur.  
- Yalnızca test edilmiş ve stabil kodlar main’e merge edilmelidir.  
- Branch’leri temiz tutun; geçici veya deneme kodları test branch’inde olmalıdır.  
