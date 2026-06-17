# Opis projektu:
## System trzech usług kominukujących się między sobą przez brokera MQTT:
## Sensor - generuje dane o prędkości pojazdów i publikuje je do MQTT
## Worker - odbiera dane z MQTT i zapisuje je do Volume
## Dashboard - odczytuje dane z Volume i prezentuje je w logach (miary statystyczne: prędkość maksymalna, minimalna, itp.)
## Struktura projektu
```
Projekt/
│
├── dashboard/
│   ├── dashboard.py
│   ├── requirements.txt
│   └── Dockerfile
├── k8s/
│   ├── app-configmap.yaml
│   ├── mosquitto-deployment.yaml
│   ├── mosquitto-service.yaml
│   ├── sensor-deployment.yaml
│   ├── worker-deployment.yaml
│   └── dashboard-deployment.yaml
├── sensor/
│   ├── sensor.py
│   ├── requirements.txt
│   └── Dockerfile
│
└── worker/
    ├── worker.py
    ├── requirements.txt
    └── Dockerfile
```

# Sensor ---> MQTT Broker ---> Worker ---> Volume ---> Dashboard


# Instrukcja uruchomienia:
# 1. Przejdz do folderu Projekt
    cd /sciezka/do/Projekt
# 2. Uruchomienie Minikube
## Docker Desktop musi być włączony. Sprawdź to przed przejściem dalej
## Jeżeli Docker Desktop jest uruchomiony użyj poniższej komendy, aby uruchomić Minikube
    minikube start --driver=docker
## Sprawdź status Minikube, aby upewnić się, że został poprawnie uruchomiony
    minikube status

# 3. Budowanie obrazów w Minikube
## Obraz sensora
    minikube image build -t sensor-app:latest ./sensor
## Obraz Workera
    minikube image build -t worker-app:latest ./worker
## Obraz dashboardu
    minikube image build -t dashboard-app:latest ./dashboard
## Sprawdź czy wszystkie obrazy zostały zbudowane
    minikube image ls

# 4. Configmap
## Zastosuj config map używając poniższej komendy
    kubectl apply -f k8s/app-configmap.yaml
## Sprawdź config map, aby upewnić się, że wszystko jest okej
    kubectl describe configmap app-config

# 5. Uruchomienia brokera MQTT
## Aby uruchomić brokera MQTT, użyj poniższych komend
    kubectl apply -f k8s/mosquitto-deployment.yaml
    kubectl apply -f k8s/mosquitto-service.yaml
## Sprawdź czy serwisy zostały poprawnie uruchomione
    kubectl get services

# 6. Uruchom usługi
## Sensor
    kubectl apply -f k8s/sensor-deployment.yaml
## Worker
    kubectl apply -f k8s/worker-deployment.yaml
## Dashboard
    kubectl apply -f k8s/dashboard-deployment.yaml
## Sprawdź czy usługi zostały uruchomione
    kubectl get pods

# 7. Skalowanie usług
## Skalowanie workera
    kubectl scale deployment worker --replicas=3
## Sprawdź czy worker został wyskalowany
    kubectl get pods

# 8. Sprawdzenie logów usług
## Sensor
    kubectl logs -l app=sensor -f
## Worker
    kubectl logs -l app=worker -f
## Dashboard
    kubectl logs -l app=dashboard -f

# 9. Sprawdzenie Volume
## Wejdź do klastra używając poniższej komendy
    minikube ssh
## Sprawdź czy plik worker_log.txt istnieje, a następnie go odczytaj
    ls /tmp/worker
    cat /tmp/worker/worker_log.txt



