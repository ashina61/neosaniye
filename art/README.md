# NeoSaniye çizim atölyesi

Depo kökünde çalıştırın.

```bash
bash art/preview.sh art/gyro build/gyro
bash art/check.sh build/gyro/preview.mp4 96
```

Blender, Inkscape, DejaVu Sans ve FFmpeg gerekir. İşlem CPU üzerinde çalışır.
Yalnızca güvendiğiniz sahneleri çalıştırın. model.py Blender içinde kod yürütür.

Yeni sahne için gyro klasörünü yeni adla kopyalayın. Inkscape ile plate.svg
zeminini ve metinleri değiştirin. model.py içinde kamera, geometri ve hareketi
tasarlayın. Saydam kareler 1’den başlar, saniyede 24 kare hızında 1080 piksel
kare alana yerleşir. Her sahne için ayrı bir çıktı dizini kullanın.
Çıktıdaki model.blend düzenlenebilir. Yeniden üretim kaynak olarak model.py
kullanır ve aynı adlı çıktıları değiştirir.

GitHub Actions içinde NeoSaniye çizim önizlemesi örnek sahneyi elle veya art
değişiklikli PR üzerinden sınar. MP4 sessiz bir hareket testidir. CineCode
projesinin assets klasörüne seçilen görseli alın. Film kurgusu, ses ve son
kontroller CineCode içinde yapılır. Çizim işi yayın kuyruğunu değiştirmez.
Onaylı film için tekil Publish a production iş akışında önce upload=none
ile denetleyin. Kuyrukta başka içerik varsa main dalına gönderimin mevcut
yayın işini tetikleyebileceğini hesaba katın.

Yeni çizimli filmler için productions/art-<ad> kullanın ve QUEUE.yaml içine
eklemeyin. Son MP4 dosyasını kullanıcıya gösterin. Açık yayın onayından sonra
upload=none denetimindeki SHA256 değerini approved_sha256 alanına girin ve
upload=youtube seçin. Dosya değişirse yeniden onay alın. Özet değeri dosyayı
doğrular, onayı veren kişinin kimliğini doğrulamaz.
