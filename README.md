# Odoo Emlak Modülü

Emlak ilanlarını, mülk tiplerini ve satın alma tekliflerini yöneten Odoo 18 modülü.

2025 yaz stajımda Odoo öğrenirken başladım, sonradan tamamlandı. Odoo'nun resmî [Server framework 101](https://www.odoo.com/documentation/18.0/developer/tutorials/server_framework_101.html) eğitimi temel alınarak geliştirildi.

![İlan formu](docs/property-form.png)

## Özellikler

- İlan, mülk tipi ve teklif kayıtları
- Toplam alan, metrekare fiyatı ve en iyi teklifin otomatik hesaplanması
- Her teklifin beklenen fiyata oranı
- Teklif kabul ve ret düğmeleri, ilan durumu takibi
- Duruma ve mülk tipine göre filtreleme ve gruplama

## İş kuralları

- Satış fiyatı, beklenen fiyatın %90'ından düşük olamaz.
- Bir teklif kabul edilince diğerleri otomatik reddedilir.
- Kabul edilmiş teklifi olmayan ilan satıldı olarak işaretlenemez.
- Kabul edilen teklif reddedilirse alıcı ve satış fiyatı temizlenir.
- Kabul edilmiş teklifi olan, satılmış veya iptal edilmiş ilana yeni teklif verilemez.
- Yalnızca yeni veya iptal edilmiş ilanlar silinebilir.

## Kurulum

Çalışan bir Odoo 18 kurulumu gerekir.

1. `estate` klasörünü Odoo'nun `addons_path` ayarındaki bir klasöre kopyalayın.
2. Modülü kurun:

   ```bash
   ./odoo-bin -d veritabani_adi -i estate
   ```

3. Uygulamalar menüsünden **Real Estate**'i açın.

## Testler

```bash
./odoo-bin -d test_db -i estate --test-tags /estate --stop-after-init
```

## Yapı

```
estate
├── models     Veri modelleri ve iş kuralları
├── views      Liste, form ve arama ekranları, menüler
├── security   Erişim izinleri
├── demo       Örnek kayıtlar
└── tests      Otomatik testler
```
