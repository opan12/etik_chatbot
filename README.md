# 🛡️ Etik Danışman Chatbot (RAG)

## 📌 Proje Hakkında

Etik Danışman Chatbot, etik ilkeler ve kurumsal etik kuralları hakkında kullanıcıların sorularını yanıtlamak amacıyla geliştirilmiş yapay zekâ destekli bir danışmanlık uygulamasıdır.

Proje, **RAG (Retrieval-Augmented Generation)** mimarisini kullanarak yanıtlarını `etik_ilkeler.txt` dokümanındaki bilgilerle sınırlandırır.

Google Gemini API aracılığıyla yanıt oluşturulur. Böylece chatbot, genel bilgiler üretmek yerine kendisine sağlanan etik ilkeler dokümanını temel alarak cevap verir.

## 🚀 Kullanılan Teknolojiler

- **Python:** Uygulama geliştirme dili
- **Streamlit:** Kullanıcı arayüzü
- **Google Gemini 2.5 Flash:** Yapay zekâ dil modeli
- **LangChain:** RAG zinciri ve doküman yönetimi
- **FAISS:** Vektör veritabanı ve benzerlik araması
- **HuggingFace Embeddings:** Metinlerin vektörlere dönüştürülmesi
- **Google Generative AI:** Alternatif embedding modeli
- **python-dotenv:** API anahtarlarının ortam değişkenlerinden okunması

## ⚙️ Sistem Mimarisi

Proje aşağıdaki RAG işlem adımlarından oluşmaktadır:

1. **Doküman Yükleme:** `etik_ilkeler.txt` dosyası sisteme yüklenir.
2. **Metin Parçalama:** Doküman, 1000 karakterlik parçalara ayrılır. Parçalar arasında 200 karakter örtüşme bırakılır.
3. **Embedding İşlemi:** Metin parçaları HuggingFace embedding modeli kullanılarak vektörlere dönüştürülür.
4. **Vektör İndeksleme:** Oluşturulan vektörler FAISS üzerinde indekslenir.
5. **Benzerlik Araması:** Kullanıcının sorusuyla ilişkili doküman parçaları getirilir.
6. **Yanıt Üretimi:** Gemini 2.5 Flash, getirilen içerikleri kullanarak yanıt oluşturur.

## 📁 Proje Dosya Yapısı

```text
Etik-Danisman-Chatbot/
│
├── app.py
├── etik_ilkeler.txt
├── .env
├── .gitignore
└── requirements.txt
```

## 🔑 Kurulum

### 1. Projeyi klonlayın

```bash
git clone REPOSITORY_URL
cd Etik-Danisman-Chatbot
```

### 2. Sanal ortam oluşturun

```bash
python -m venv venv
```

Windows için sanal ortamı etkinleştirin:

```bash
venv\Scripts\activate
```

### 3. Gerekli kütüphaneleri yükleyin

```bash
pip install -r requirements.txt
```

### 4. Gemini API anahtarını tanımlayın

Proje ana dizininde `.env` dosyası oluşturun:

```env
GEMINI_API_KEY=YOUR_GEMINI_API_KEY
```

Google AI Studio üzerinden Gemini API anahtarı alabilirsiniz:

https://aistudio.google.com/

### 5. Uygulamayı çalıştırın

```bash
streamlit run app.py
```

Uygulama varsayılan olarak tarayıcıda açılır:

```text
http://localhost:8501
```

## 💬 Kullanım

1. Uygulama başlatıldığında Gemini API bağlantısı kontrol edilir.
2. Etik ilkeler dokümanı yüklenir ve vektör indeksleme işlemi gerçekleştirilir.
3. Kullanıcı, sohbet ekranından etik ilkeler hakkında sorularını iletir.
4. Sistem, soruyla ilişkili doküman içeriklerini getirir.
5. Gemini modeli, getirilen bilgilere dayanarak yanıt oluşturur.

**Önemli:** Chatbot, yalnızca kendisine sağlanan doküman içeriğine dayanarak cevap vermek üzere yapılandırılmıştır. Yeterli bilgi bulunmadığında cevap veremediğini belirtir.

## 🔒 Güvenlik

- Gemini API anahtarı `.env` dosyasında tutulur.
- API anahtarı kaynak kod içerisinde sabit olarak tanımlanmaz.
- `.env` dosyası GitHub üzerinde paylaşılmamalıdır.

## 📌 Geliştirme Notları

- RAG sistemi Streamlit `cache_resource` mekanizmasıyla önbelleğe alınır.
- HuggingFace embedding modeli kullanılamadığında Google Generative AI embedding modeline geçiş yapılır.
- FAISS, doküman parçaları arasında anlamsal benzerlik araması gerçekleştirir.
- Sohbet geçmişi Streamlit Session State üzerinden yönetilir.



