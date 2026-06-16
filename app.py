from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

kullanicilar = {
    "ogrenci1": {"sifre": "123", "rol": "ogrenci", "ad": "Ahmet Yılmaz", "no": "202601001", "bolum": "Web Tasarım ve Kodlama", "gno": "3.45"},
    "ogrenci2": {"sifre": "123", "rol": "ogrenci", "ad": "Ayşe Demir", "no": "202601002", "bolum": "Web Tasarım ve Kodlama", "gno": "3.80"},
    "ogrenci3": {"sifre": "123", "rol": "ogrenci", "ad": "Mehmet Can", "no": "202601003", "bolum": "Web Tasarım ve Kodlama", "gno": "1.85"},
    "hoca": {"sifre": "123", "rol": "hoca", "ad": "Prof. Dr. Ayşe Kaya", "bolum": "Bilgisayar Teknolojileri"},
    "admin": {"sifre": "123", "rol": "admin", "ad": "Anıl Kölsün", "unvan": "Sistem Yöneticisi"}
}

tum_notlar = [
    {"ogrenci_no": "202601001", "ogrenci_ad": "Ahmet Yılmaz", "kodu": "WTP202", "ders": "İleri Programlama", "vize": 85, "final": 90, "proje": 95, "sunum": 100, "devamsizlik": 2, "harf": "AA", "durum": "Geçti"},
    {"ogrenci_no": "202601002", "ogrenci_ad": "Ayşe Demir", "kodu": "WTP202", "ders": "İleri Programlama", "vize": 95, "final": 100, "proje": 100, "sunum": 95, "devamsizlik": 0, "harf": "AA", "durum": "Geçti"},
    {"ogrenci_no": "202601003", "ogrenci_ad": "Mehmet Can", "kodu": "WTP202", "ders": "İleri Programlama", "vize": 30, "final": 40, "proje": 50, "sunum": 60, "devamsizlik": 8, "harf": "FF", "durum": "Kaldı"},
    {"ogrenci_no": "202601001", "ogrenci_ad": "Ahmet Yılmaz", "kodu": "WTP204", "ders": "Veritabanı Yön. Sis.", "vize": 60, "final": 75, "proje": 80, "sunum": 85, "devamsizlik": 4, "harf": "BB", "durum": "Geçti"},
    {"ogrenci_no": "202601002", "ogrenci_ad": "Ayşe Demir", "kodu": "WTP204", "ders": "Veritabanı Yön. Sis.", "vize": 0, "final": 0, "proje": 0, "sunum": 0, "devamsizlik": 0, "harf": "-", "durum": "Devam Ediyor"}
]

@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        kullanici = request.form.get('username')
        sifre = request.form.get('password')
        
        if kullanici in kullanicilar and kullanicilar[kullanici]["sifre"] == sifre:
            rol = kullanicilar[kullanici]["rol"]
            if rol == "ogrenci":
                return redirect(url_for('ogrenci_paneli', username=kullanici))
            elif rol == "hoca":
                return redirect(url_for('hoca_paneli'))
            elif rol == "admin":
                return redirect(url_for('admin_paneli'))
        else:
            return "<h3 style='text-align:center; color:#7b1113; margin-top:50px;'>Hatalı giriş! <a href='/'>Geri Dön</a></h3>"
    return render_template('login.html')

@app.route('/ogrenci/<username>')
def ogrenci_paneli(username):
    aktif_ogrenci = kullanicilar.get(username)
    ogrencinin_notlari = [not_kaydi for not_kaydi in tum_notlar if not_kaydi["ogrenci_no"] == aktif_ogrenci["no"]]
    return render_template('ogrenci.html', notlar=ogrencinin_notlari, ogrenci=aktif_ogrenci)

@app.route('/hoca')
def hoca_paneli():
    ders_gruplari = {}
    for kayit in tum_notlar:
        ders_adi = f"{kayit['kodu']} - {kayit['ders']}"
        if ders_adi not in ders_gruplari:
            ders_gruplari[ders_adi] = []
        ders_gruplari[ders_adi].append(kayit)
    return render_template('hoca.html', ders_gruplari=ders_gruplari, hoca=kullanicilar["hoca"])

# YENİ EKLENEN KISIM: Notları Kaydetme ve Hesaplama Motoru
@app.route('/not_guncelle', methods=['POST'])
def not_guncelle():
    ogrenci_no = request.form.get('ogrenci_no')
    ders_kodu = request.form.get('ders_kodu')
    
    # 1. Not Kaydını Güncelle
    for kayit in tum_notlar:
        if kayit['ogrenci_no'] == ogrenci_no and kayit['kodu'] == ders_kodu:
            try:
                kayit['vize'] = int(request.form.get('vize') or 0)
                kayit['final'] = int(request.form.get('final') or 0)
                kayit['proje'] = int(request.form.get('proje') or 0)
                kayit['sunum'] = int(request.form.get('sunum') or 0)
                kayit['devamsizlik'] = int(request.form.get('devamsizlik') or 0)

                ortalama = (kayit['vize'] * 0.3) + (kayit['final'] * 0.4) + (kayit['proje'] * 0.15) + (kayit['sunum'] * 0.15)
                if ortalama >= 85: kayit['harf'] = 'AA'; kayit['durum'] = 'Geçti'
                elif ortalama >= 70: kayit['harf'] = 'BB'; kayit['durum'] = 'Geçti'
                elif ortalama >= 50: kayit['harf'] = 'CC'; kayit['durum'] = 'Geçti'
                else: kayit['harf'] = 'FF'; kayit['durum'] = 'Kaldı'
            except ValueError:
                pass
            break

    # 2. GNO (Genel Not Ortalaması) Hesapla ve Güncelle
    ogrencinin_dersleri = [n for n in tum_notlar if n['ogrenci_no'] == ogrenci_no and n['harf'] != '-']
    
    if ogrencinin_dersleri:
        # Basit bir ortalama mantığı (harf notuna göre katsayı sistemi profesyoneldir ama burada geçici olarak sayısal ortalama alıyoruz)
        toplam_not = sum(((n['vize']*0.3) + (n['final']*0.4) + (n['proje']*0.15) + (n['sunum']*0.15)) for n in ogrencinin_dersleri)
        yeni_gno = round(toplam_not / (len(ogrencinin_dersleri) * 25), 2) # Basit ölçekleme
        
        # Kullanıcı verisini bul ve güncelle
        for username, data in kullanicilar.items():
            if data['no'] == ogrenci_no:
                data['gno'] = str(yeni_gno)
                break
            
    return redirect(url_for('hoca_paneli'))
    
    # Listedeki ilgili kaydı bulup formdan gelen yeni verileri üstüne yazıyoruz
    for kayit in tum_notlar:
        if kayit['ogrenci_no'] == ogrenci_no and kayit['kodu'] == ders_kodu:
            try:
                kayit['vize'] = int(request.form.get('vize') or 0)
                kayit['final'] = int(request.form.get('final') or 0)
                kayit['proje'] = int(request.form.get('proje') or 0)
                kayit['sunum'] = int(request.form.get('sunum') or 0)
                kayit['devamsizlik'] = int(request.form.get('devamsizlik') or 0)

                # Harf notu ve geçme durumunu otomatik hesaplama
                ortalama = (kayit['vize'] * 0.3) + (kayit['final'] * 0.4) + (kayit['proje'] * 0.15) + (kayit['sunum'] * 0.15)
                if ortalama >= 85: kayit['harf'] = 'AA'; kayit['durum'] = 'Geçti'
                elif ortalama >= 70: kayit['harf'] = 'BB'; kayit['durum'] = 'Geçti'
                elif ortalama >= 50: kayit['harf'] = 'CC'; kayit['durum'] = 'Geçti'
                else: kayit['harf'] = 'FF'; kayit['durum'] = 'Kaldı'
            except ValueError:
                pass
            break
            
    return redirect(url_for('hoca_paneli'))

@app.route('/admin')
def admin_paneli():
    return render_template('admin.html', admin=kullanicilar["admin"])

if __name__ == '__main__':
    app.run(debug=True)