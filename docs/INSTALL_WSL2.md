# Windows + WSL2 Kurulum Rehberi

## 1) WSL2 etkinlestirme (PowerShell - Admin)

```powershell
wsl --install
```

Kurulumdan sonra Ubuntu acilir. Kullanici olustur.

## 2) Ubuntu paketleri

```bash
sudo apt update
sudo apt install -y build-essential git curl ca-certificates openjdk-17-jdk
```

## 3) uv kurulumu

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env
uv --version
```

Kalici PATH icin (gerekirse):

```bash
echo 'source $HOME/.local/bin/env' >> ~/.bashrc
source ~/.bashrc
```

## 4) Projeyi calistirma

```bash
cd /mnt/c/Users/Yau/Documents/robotik
uv sync
bash scripts/run_pipeline.sh
```

## 5) Cooja (istege bagli)

Contiki-NG simulatorde gercek log uretmek icin Java gerekir:

```bash
java -version
```

Contiki-NG resmi dokumani takip ederek Cooja kurulumu yap:
- https://docs.contiki-ng.org/en/master/doc/tutorials/Running-Contiki-NG-in-Cooja.html
