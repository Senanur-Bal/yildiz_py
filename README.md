# yildiz_py — Kaplumbağayla Yıldız Çizme

ROS 2 Humble ve `turtlesim` kullanarak kaplumbağanın 5 köşeli bir yıldız çizmesini sağlayan Python paketi.

## Ödev Özeti

Node şu adımları yapar:

1. Başlangıçta `go_to_goal` ile kaplumbağayı **(3.0, 3.0)** noktasına götürür ve yönünü **0°** yapar.
2. Çizime başlamadan önce `/clear` servisini çağırarak ekranı temizler (**bonus**).
3. **5 kez 4 birim ileri gidip 144° sola dönerek** 5 köşeli yıldızı çizer.
4. Kenar uzunluğu `kenar` parametresiyle ayarlanabilir (varsayılan: `4.0`).

## Gereksinimler

- Ubuntu 22.04
- ROS 2 Humble
- Python 3
- Bağımlılıklar: `rclpy`, `geometry_msgs`, `turtlesim`, `std_srvs`

## Kurulum

```bash
cd ~/ros2_ws/src
git clone https://github.com/KULLANICI_ADI/yildiz_py.git
cd ~/ros2_ws
colcon build --packages-select yildiz_py
source install/setup.bash
```

## Çalıştırma

**Terminal 1** — turtlesim'i başlatın:

```bash
source /opt/ros/humble/setup.bash
ros2 run turtlesim turtlesim_node
```

**Terminal 2** — yıldız çizen node'u çalıştırın:

```bash
cd ~/ros2_ws
source install/setup.bash
ros2 run yildiz_py yildiz_ciz
```

### Kenar uzunluğunu değiştirme

```bash
ros2 run yildiz_py yildiz_ciz --ros-args -p kenar:=2.5
```

Parametre belirtilmezse varsayılan değer `4.0` kullanılır.

## Paket Yapısı

```
yildiz_py/
├── package.xml
├── setup.py
├── setup.cfg
├── resource/
│   └── yildiz_py
├── yildiz_py/
│   ├── __init__.py
│   └── yildiz_ciz.py
├── yildiz.jpeg
├── .gitignore
└── README.md
```

## Nasıl Çalışır?

| Adım | Açıklama |
|------|----------|
| `go_to_goal` | Kaplumbağa (3.0, 3.0) noktasına gider, yön 0° olur |
| `/clear` servisi | Çizime başlamadan önce ekran temizlenir |
| İleri hareket | `geometry_msgs/Twist` ile `/turtle1/cmd_vel` topic'ine hız komutu gönderilir |
| Dönüş | Her kenardan sonra 144° (≈ 2.513 rad) sola dönülür |
| Tekrar | Bu işlem 5 kez yapılır ve yıldız tamamlanır |

5 köşeli yıldızda her köşedeki dış dönüş açısı 144°'dir (5 × 144° = 720°, yani kaplumbağa iki tam tur döner).

## Ekran Görüntüsü

Kaplumbağanın çizdiği 5 köşeli yıldızın Turtlesim ekran görüntüsü:

![Turtlesim yıldız](yildiz.jpeg)

## Teslim Edilenler

- [x] `yildiz_py` paketi
- [x] `README.md` (komutlar)
- [x] Turtlesim ekran görüntüsü
- [x] GitHub deposu bağlantısı

