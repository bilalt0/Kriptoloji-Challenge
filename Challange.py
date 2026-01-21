import time
from Crypto.PublicKey import RSA
from Crypto.Signature import pkcs1_15
from Crypto.Hash import SHA256
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes

# ==========================================
# 1. ALTYAPI KURULUMU (CA ve ANAHTARLAR)
# ==========================================
print("--- SİSTEM BAŞLATILIYOR: CA ve Yetki Anahtarları Oluşturuluyor ---\n")

# 1.1. Sertifika Otoritesi (CA) oluşturuluyor (Güvenin kaynağı)
ca_key = RSA.generate(2048)
ca_public_key = ca_key.publickey()

# 1.2. "YETKİLİ PERSONEL" (Admin) için anahtar ve sertifika oluşturma
admin_key = RSA.generate(2048)
admin_public_key = admin_key.publickey()

# Admin, CA'dan sertifika alıyor
admin_kimlik_bilgisi = b"YETKILI_PERSONEL_ID_001"
h_admin = SHA256.new(admin_kimlik_bilgisi)
admin_sertifikasi = pkcs1_15.new(ca_key).sign(h_admin) # CA imzaladı

# 1.3. "HACKER / YABANCI" (User B) için anahtar oluşturma (Sertifikası yok veya sahte)
hacker_key = RSA.generate(2048)
# Hacker'ın geçerli bir CA imzası yok!

print("✅ CA Sistemi Hazır.")
print("✅ Yetkili Personel Sertifikası Tanımlandı.")
print("✅ Hacker Profili Oluşturuldu.\n")
time.sleep(1)

# ==========================================
# 2. VERİTABANI VE AES FONKSİYONLARI
# ==========================================

# Veritabanı simülasyonu (Şifreli veri burada duracak)
DATABASE = {
    "encrypted_data": None,
    "aes_iv": None,
    "aes_key": None # Normalde bu anahtar çok güvenli bir donanımda (HSM) saklanır.
}

def a_kisisi_alisveris_yap():
    print("\n--- A KİŞİSİ ALIŞVERİŞ EKRANI ---")
    ad = input("Adınız: ")
    adres = input("Adresiniz: ")
    kart = input("Kredi Kartı No: ")
    
    # Tüm veriyi birleştir
    raw_data = f"Musteri: {ad} | Adres: {adres} | Kart: {kart}"
    data_bytes = raw_data.encode('utf-8')
    
    # AES ile Şifreleme (Senin Code 1 örneğindeki yapı)
    key = get_random_bytes(32) # 256-bit AES Key
    iv = get_random_bytes(16)  # 128-bit IV
    
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(data_bytes, AES.block_size))
    
    # Veritabanına kaydet (Sadece şifreli halini!)
    DATABASE["encrypted_data"] = ciphertext
    DATABASE["aes_iv"] = iv
    DATABASE["aes_key"] = key
    
    print(f"\n✅ Bilgiler AES-256 ile şifrelendi ve veritabanına yazıldı.")
    print(f"🔒 Şifreli Veri (Hex): {ciphertext.hex()[:50]}...")
    print("--------------------------------------------------")

def b_kisisi_erisim_istegi(rol):
    print(f"\n--- B KİŞİSİ ({rol}) ERİŞİM İSTİYOR ---")
    print("Sistem: Veriye erişmek için Yetki Sertifikanızı (Digital Signature) gösterin.")
    time.sleep(1)
    
    # KİMLİK DOĞRULAMA AŞAMASI (RSA)
    if rol == "YETKILI":
        # Yetkili kendi kimliğini ve CA imzasını sunar
        sunulan_kimlik = b"YETKILI_PERSONEL_ID_001"
        sunulan_imza = admin_sertifikasi
    else:
        # Hacker sahte bir kimlik veya imza uydurur
        sunulan_kimlik = b"BEN_YETKILIYIM_INAN_BANA"
        # Rastgele bir imza veya kendi imzasını atar (CA imzası değil!)
        h_fake = SHA256.new(sunulan_kimlik)
        sunulan_imza = pkcs1_15.new(hacker_key).sign(h_fake) 
    
    # SİSTEMİN KONTROLÜ
    try:
        # 1. Adım: Hash hesapla
        h_check = SHA256.new(sunulan_kimlik)
        
        # 2. Adım: Bu imza CA'ya mı ait? (CA Public Key ile doğrulama)
        # Hacker durumunda bu kod hata verecektir çünkü imza CA'nın private keyi ile atılmadı.
        # Yetkili durumunda ise (ancak doğru ID hash'i ile) kontrol edilir.
        
        # NOT: Burada simülasyon gereği, Yetkili doğru imzayı sunuyor.
        # Hacker ise CA anahtarını bilmediği için doğrulama başarısız olacak.
        
        if rol == "YETKILI":
             pkcs1_15.new(ca_public_key).verify(h_check, sunulan_imza)
             print("✅ KİMLİK DOĞRULANDI: CA İmzası Geçerli.")
             access_granted = True
        else:
             # Hacker CA public key ile doğrulanmaya çalışılırsa patlar
             pkcs1_15.new(ca_public_key).verify(h_check, sunulan_imza)
            
    except (ValueError, TypeError):
        print("❌ HATA: Geçersiz Sertifika! CA imzası bulunamadı.")
        access_granted = False

    if access_granted:
        print("\n🔓 Erişim İzni Verildi. Veri deşifre ediliyor...")
        decrypt_data()
    else:
        print("\n⛔ ERİŞİM REDDEDİLDİ! Bu veriyi okuyamazsınız.")

def decrypt_data():
    # AES Çözme İşlemi
    try:
        ciphertext = DATABASE["encrypted_data"]
        iv = DATABASE["aes_iv"]
        key = DATABASE["aes_key"]
        
        decipher = AES.new(key, AES.MODE_CBC, iv)
        plain_text = unpad(decipher.decrypt(ciphertext), AES.block_size)
        
        print(f"📄 OKUNAN VERİ: {plain_text.decode('utf-8')}")
    except Exception as e:
        print("Veri okuma hatası:", e)

# ==========================================
# 3. ANA MENÜ (KONSOL ARAYÜZÜ)
# ==========================================
def main():
    while True:
        print("\n=== HİBRİT GÜVENLİ ALIŞVERİŞ SİSTEMİ ===")
        print("1. A Kişisi: Ürün Al (Veri Gir ve Şifrele)")
        print("2. B Kişisi (YETKİLİ): Veriyi Oku")
        print("3. B Kişisi (HACKER/YABANCI): Veriyi Okumayı Dene")
        print("4. Çıkış")
        
        secim = input("Seçiminiz: ")
        
        if secim == "1":
            a_kisisi_alisveris_yap()
        elif secim == "2":
            if DATABASE["encrypted_data"] is None:
                print("⚠️ Önce veri girişi yapılmalı (Seçenek 1).")
            else:
                b_kisisi_erisim_istegi("YETKILI")
        elif secim == "3":
            if DATABASE["encrypted_data"] is None:
                print("⚠️ Önce veri girişi yapılmalı (Seçenek 1).")
            else:
                b_kisisi_erisim_istegi("HACKER")
        elif secim == "4":
            break
        else:
            print("Geçersiz seçim.")

if __name__ == "__main__":
    main()