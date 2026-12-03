# ROS 2 ve Gazebo ile Patinaj Deneyi

Bu projede, normal ve kaygan zeminlerde robotun tekerlek
odometrisinden hesaplanan mesafe ile simülasyondaki gerçek
yer değiştirmesi karşılaştırılmıştır.

## Amaç

Tekerlekler döndüğü hâlde robotun aynı miktarda ilerleyemediği
patinaj durumunun, odometri ölçümüne etkisini incelemek.

## Kullanılan Araçlar

- ROS 2
- Gazebo
- Python

## Deney Sonuçları

8 saniyelik kayıtların sonundaki değerler:

| Zemin | Tekerlek odometrisi | Gerçek yer değiştirme |
|---|---:|---:|
| Normal | 0,500 m | 0,500 m |
| Kaygan | 0,500 m | 0,0148 m |

Normal zeminde iki değer birbirine yakınken kaygan zeminde
belirgin bir fark oluşmuştur. Bu, patinaj sırasında yalnızca
tekerlek odometrisine dayalı mesafe tahmininin hatalı
olabileceğini göstermektedir.

Bu sonuçlar simülasyona aittir; fiziksel araç testi değildir.

## IMU ve EKF Çalışması

IMU eklenen çalışmaya ait karşılaştırma görseli aşağıdadır.
Bu aşamanın kod ve yapılandırma dosyaları henüz bu depoda
sunulmamıştır.

![EKF patinaj karşılaştırması](EKF_patinaj.png)

## Dosyalar

- `.py`: Python deney betikleri
- `.world`: Gazebo deney ortamı
- `.sdf`: Robot modelleri
- `.csv`: Deney kayıtları
- `.png`: Sonuç görseli

## Projenin Durumu

Bu depo deney kodlarını, modelleri ve sonuçları bir araya
getirmektedir. Kurulum ve çalıştırma yönergeleri henüz
tamamlanmamıştır.
