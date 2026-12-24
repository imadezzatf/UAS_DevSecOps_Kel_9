# Helpdesk Tiket Kampus (Django + Vue)

## Menjalankan
1. Salin `.env.example` menjadi `.env`, lalu ganti kedua nilainya.
2. `docker compose up --build`
3. Buka http://localhost:8000

## Test
    pip install -r app/requirements.txt
    cd app
    SECRET_KEY=test python manage.py makemigrations --check
    SECRET_KEY=test coverage run --source=config,tickets manage.py test
    coverage report

(Windows PowerShell: jalankan `$env:SECRET_KEY="test"` dulu, lalu perintah tanpa awalan.)

## Membuat akun admin
    docker compose exec web python manage.py createsuperuser

## Kubernetes (minikube)
    minikube start
    minikube image build -t helpdesk-web:1.0.0 -f docker/Dockerfile .
    kubectl create secret generic helpdesk-secret --from-literal=SECRET_KEY=GANTI_ACAK --from-literal=DB_PASSWORD=GANTI_PASSWORD
    kubectl apply -f k8s/
    kubectl rollout status deployment/web
    kubectl port-forward service/web 8000:8000
