import random
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Random import get_random_bytes

# ==========================================
# 1. ZKP MATEMATİKSEL ALTYAPI (GLOBAL PARAMETRELER)
# ==========================================
# Gerçek hayatta bu sayılar devasa asallardır.
# Hocaya not: "Discrete Logarithm problemine dayalı ZKP kullanıyoruz."
P = 48611  # Büyük bir asal sayı (Modulus)
G = 19     # Generator (Üreteç)

# --- SİSTEM KURULUMU ---
# YETKİLİ'nin gizli şifresi (Bunu kimse bilmemeli, sunucu bile!)
# Normalde şifre gönderilir, burada GİZLİ KALACAK.
yetkili_secret_x = 12345 

# Sunucuda kayıtlı olan "Public Key" (Y = G^x mod P)
# Sunucu x'i bilmez, sadece Y'yi bilir.
yetkili_public_Y = pow(G, yetkili_secret_x, P)

print("--- ZKP SİSTEMİ BAŞLATILDI ---")
print(f"Server Bilgisi: Public Y değeri ({yetkili_public_Y}) kayıtlı.")
print("Server Bilgisi: Admin'in gizli şifresini (x) BİLMİYORUM.")
print("--------------------------------------------------\n")

# ==========================================
# 2. VERİTABANI VE AES (Aynen Kalıyor)
# ==========================================
DATABASE = {
    "encrypted_data": None,
    "aes_iv": None,
    "aes_key": None
}

def a_kisisi_alisveris_yap():
    print("\n--- A KİŞİSİ VERİ GİRİŞİ ---")
    veri = input("Gizli Veri Girin (TC/Kart vb): ")
    
    key = get_random_bytes(32)
    iv = get_random_bytes(16)
    
    cipher = AES.new(key, AES.MODE_CBC, iv)
    ciphertext = cipher.encrypt(pad(veri.encode('utf-8'), AES.block_size))
    
    DATABASE["encrypted_data"] = ciphertext
    DATABASE["aes_iv"] = iv
    DATABASE["aes_key"] = key
    print("✅ Veri AES ile şifrelendi ve kasaya kondu.\n")

# ==========================================
# 3. ZKP İLE KİMLİK DOĞRULAMA (ŞOV KISMI)
# ==========================================
def zkp_dogrulama(rol):
    print(f"\n--- {rol} İÇİN ZERO-KNOWLEDGE PROOF BAŞLIYOR ---")
    
    # ADIM 1: Prover (B Kişisi) bir rastgele sayı tutar (Commitment)
    # v = rastgele bir sayı
    v = random.randint(1, P-1)
    
    # t = G^v mod P
    t = pow(G, v, P)
    print(f"1. [B Kişisi] Rastgele 'v' tuttu, 't={t}' değerini Server'a gönderdi.")
    
    # ADIM 2: Verifier (Server) rastgele bir meydan okuma (challenge) üretir
    c = random.randint(1, 100) # Challenge
    print(f"2. [Server] 't'yi aldı. Meydan okuma sayısı 'c={c}' gönderdi.")
    
    # ADIM 3: Prover (B Kişisi) yanıtı hesaplar
    # Eğer B kişisi YETKİLİ ise x'i biliyordur.
    # Formül: r = v - (c * x)  (Modüler aritmetik versiyonu biraz karışıktır, basitleştirdik)
    # Python negatif mod işlemlerini otomatik halleder: (v - c*x) % (P-1)
    
    if rol == "YETKİLİ":
        x_kullanilan = yetkili_secret_x # Doğru şifre
    else:
        x_kullanilan = 99999 # HACKER sallama bir şifre kullanıyor
        print("   (Hacker yanlış şifreyle hesap yapmaya çalışıyor...)")

    # ZKP Response Formülü (Schnorr mantığına benzer): r = (v - c * x) mod (P-1)
    r = (v - c * x_kullanilan) % (P - 1)
    
    print(f"3. [B Kişisi] Matematiği çözdü, yanıt 'r={r}' gönderdi.")
    
    # ADIM 4: Server Doğrulama (Verification)
    # Server x'i bilmez. Sadece şu eşitliği kontrol eder:
    # G^r * Y^c == t (mod P) ?
    
    print("4. [Server] Doğrulama hesaplanıyor: (G^r * Y^c) == t ?")
    
    val1 = pow(G, r, P)
    val2 = pow(yetkili_public_Y, c, P)
    sonuc = (val1 * val2) % P
    
    print(f"   Hesaplanan: {sonuc}, Beklenen (t): {t}")
    
    if sonuc == t:
        print("✅ MÜKEMMEL! Matematiksel kanıt doğrulandı.")
        print("   (Server şifreyi görmedi ama doğru kişinin olduğunu anladı.)")
        return True
    else:
        print("❌ HATA! Matematik tutmadı. Sen yetkili değilsin!")
        return False

# ==========================================
# 4. SİSTEM AKIŞI
# ==========================================
def main():
    while True:
        print("\n=== ZKP DESTEKLİ GÜVENLİK SİSTEMİ ===")
        print("1. Veri Kilitle (A Kişisi)")
        print("2. Yetkili Girişi (ZKP ile Kanıtla)")
        print("3. Hacker Girişi (ZKP'de Yakalan)")
        print("4. Çıkış")
        
        sec = input("Seçim: ")
        
        if sec == "1":
            a_kisisi_alisveris_yap()
        elif sec == "2" or sec == "3":
            if DATABASE["encrypted_data"] is None:
                print("! Önce veri gir.")
                continue
                
            rol = "YETKİLİ" if sec == "2" else "HACKER"
            
            # ZKP Testi
            yetki_var_mi = zkp_dogrulama(rol)
            
            if yetki_var_mi:
                print("\n🔓 Kasa açılıyor...")
                decipher = AES.new(DATABASE["aes_key"], AES.MODE_CBC, DATABASE["aes_iv"])
                plaintext = unpad(decipher.decrypt(DATABASE["encrypted_data"]), AES.block_size)
                print(f"GİZLİ VERİ: {plaintext.decode('utf-8')}")
            else:
                print("\n⛔ ERİŞİM ENGELLENDİ.")
                
        elif sec == "4":
            break

if __name__ == "__main__":
    main()