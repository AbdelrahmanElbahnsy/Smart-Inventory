# Smart Inventory

Smart Inventory is a small full-stack inventory system: a **FastAPI** backend, a static **dashboard** served by Nginx, and **PostgreSQL**. Infrastructure is automated with **Docker Compose**, optional **Terraform** on Azure, **Ansible** deployment, **Kubernetes** manifests, and a **Jenkins** pipeline.

## Ports

| Service | Host port | Container | Notes |
|--------|-----------|-----------|--------|
| API | **9000** | 8000 | FastAPI (`/api`, `/docs`) |
| UI | **5500** | 80 | Dashboard |
| Gateway | **80** | 80 | Nginx reverse proxy (optional unified entry) |
| PostgreSQL | 5432 | 5432 | Dev access; use internal DNS in Compose |

The database is reachable from the API container as **`smart-inventory-db:5432`** on the **`smart-inventory-net`** Docker network (Compose service name matches the container name).

## Quick start (Docker Compose)

From the repository root:

```bash
cd infra/docker
docker compose up -d --build
```

- API: `http://localhost:9000` (Swagger: `http://localhost:9000/docs`)
- UI: `http://localhost:5500`
- Gateway (Nginx on port 80): `http://localhost/` — proxies `/api` to the API and `/` to the UI

Default admin login (see backend startup): username `admin`, password `admin`.

## Project layout

```
services/backend/       # FastAPI application
services/dashboard/     # Static dashboard (HTML/JS)
infra/docker/           # docker-compose.yml
infra/terraform/        # Azure VM + NSG (ports 80, 9000, 5500, 22)
infra/ansible/          # deploy.yml — copy project + docker compose on a VM
infra/k8s/              # Kubernetes manifests (+ kustomization.yaml)
nginx/default.conf      # Used by smart-inventory-gateway in Compose
Jenkinsfile             # CI: docker compose build (+ optional smoke test)
```

## Nginx gateway (port 80)

`nginx/default.conf` defines upstreams to **`smart-inventory-api:8000`** and **`smart-inventory-ui:80`** (Compose service names). The gateway container **`smart-inventory-gateway`** mounts this file and publishes port **80**.

## Terraform (Azure)

`infra/terraform/` provisions a resource group, VNet, subnet, public IP, NSG (inbound **80**, **9000**, **5500**, **22**), NIC, and an Ubuntu 22.04 VM. Configure the Azure provider and SSH key path, then:

```bash
cd infra/terraform
terraform init
terraform apply
```

## Ansible deployment

Copy the project to `/opt/smart-inventory` on the target VM and run Docker Compose.

1. Create `infra/ansible/inventory.ini`:

   ```ini
   [smart_inventory]
   YOUR_VM_IP ansible_user=abdoadmin ansible_ssh_private_key_file=~/.ssh/id_rsa
   ```

2. Run:

   ```bash
   cd infra/ansible
   ansible-playbook -i inventory.ini deploy.yml
   ```

## Kubernetes

Build and load images (or push to a registry and update the image fields in `backend-deployment.yaml` and `frontend-deployment.yaml`), then:

```bash
kubectl apply -k infra/k8s
```

The gateway service is **LoadBalancer** (suitable for cloud); for local clusters, change it to **NodePort** or use port-forward. PostgreSQL uses `emptyDir` for demo purposes — replace with a **PersistentVolumeClaim** for production.

## Jenkins

The root `Jenkinsfile` runs `docker compose build` under `infra/docker`. Enable the **`RUN_SMOKE`** parameter to bring the stack up and hit `http://127.0.0.1:9000/api/health` (Linux agents with Docker expected).

## Configuration

- **Database URL**: Set `DATABASE_URL` on the API container, or rely on the default pointing at `smart-inventory-db`.
- **Dashboard API**: On port **5500**, the UI calls the API at **hostname:9000**. Through the gateway on port **80**, it uses same-origin **`/api`**.

## License

Use and modify according to your team’s policy.
