# Odoo con PostgreSQL, Traefik y Cloudflare Tunnel

Plantilla Docker para ejecutar Odoo 19 Community con PostgreSQL 15 y publicarlo
en `https://odoo.homelabsc.com` mediante Traefik y Cloudflare Tunnel.

No es necesario abrir puertos en el router. Odoo y PostgreSQL tampoco publican
puertos directamente en el servidor.

## Arquitectura

```text
Internet
   |
   | HTTPS
   v
Cloudflare
   |
   | Cloudflare Tunnel
   v
cloudflared --> Traefik --> Odoo:8069 --> PostgreSQL:5432
```

- Cloudflare termina la conexión HTTPS pública.
- `cloudflared` mantiene una conexión saliente con Cloudflare.
- Traefik enruta `odoo.homelabsc.com` hacia Odoo.
- PostgreSQL solo es accesible desde la red interna de Docker.
- Traefik no usa el socket de Docker ni expone su dashboard.

## Requisitos

- Linux con Docker Engine y Docker Compose.
- El dominio `homelabsc.com` administrado desde Cloudflare.
- Un túnel de Cloudflare con una aplicación publicada para:

```text
Hostname: odoo.homelabsc.com
Service URL: http://traefik:80
```

No se necesitan una IP pública fija ni reglas NAT para los puertos `80/443`.

## Estructura

```text
.
├── addons/                          # módulos propios de Odoo
├── config/
│   ├── odoo.conf                    # configuración endurecida de Odoo
│   └── traefik-dynamic.yml          # ruta del dominio hacia Odoo
├── docker/
│   ├── odoo.Dockerfile              # imagen personalizada de Odoo
│   └── odoo-secure-entrypoint.sh    # carga la contraseña maestra
├── secrets/                         # secretos locales, excluidos de Git
├── .dockerignore
├── .gitignore
├── compose.yaml
└── README.md
```

Los volúmenes `postgres_data` y `odoo_data` conservan respectivamente la base de
datos y el filestore de Odoo al recrear los contenedores.

## Secretos locales

Los secretos no se incluyen en Git. Después de clonar el repositorio, crea la
carpeta y los archivos requeridos:

```bash
mkdir -p secrets
openssl rand -hex 32 > secrets/postgresql_password
openssl rand -hex 32 > secrets/odoo_master_password
```

El token del túnel se obtiene desde el panel de Cloudflare. Introdúcelo sin
guardarlo en el historial del shell:

```bash
IFS= read -r -s -p "Token de Cloudflare: " CLOUDFLARE_TUNNEL_TOKEN
printf '\n'
printf '%s\n' "$CLOUDFLARE_TUNNEL_TOKEN" > secrets/cloudflare_tunnel_token
unset CLOUDFLARE_TUNNEL_TOKEN
```

Aplica los permisos que necesitan los usuarios internos de las imágenes:

```bash
sudo chgrp 101 secrets/postgresql_password secrets/odoo_master_password
chmod 640 secrets/postgresql_password secrets/odoo_master_password

sudo chgrp 65532 secrets/cloudflare_tunnel_token
chmod 640 secrets/cloudflare_tunnel_token
```

- `postgresql_password`: contraseña usada entre Odoo y PostgreSQL.
- `odoo_master_password`: permite administrar bases de datos cuando el gestor
  está habilitado temporalmente.
- `cloudflare_tunnel_token`: conecta `cloudflared` con el túnel remoto.

La contraseña del administrador funcional de Odoo se elige al crear la base de
datos y se almacena dentro de PostgreSQL.

## Primera creación de la base

La configuración publicada está endurecida para una base existente llamada
`odoo`:

```ini
list_db = False
dbfilter = ^odoo$
```

En una instalación nueva, antes del primer arranque cambia temporalmente en
`config/odoo.conf`:

```ini
list_db = True
```

Arranca la plataforma, abre `https://odoo.homelabsc.com` y crea una base llamada
exactamente `odoo`. Después vuelve a establecer `list_db = False` y recrea Odoo.

## Arranque

```bash
docker compose up -d --build
```

Los contenedores se llaman:

- `odoo`
- `odoo-db`
- `traefik`
- `cloudflared`

Comprueba su estado y los últimos registros:

```bash
docker compose ps
docker compose logs --tail=100 odoo traefik cloudflared
```

Acceso público:

```text
https://odoo.homelabsc.com
```

El acceso directo `http://IP_DEL_SERVIDOR:8069` está deshabilitado.

## Operación habitual

Arrancar:

```bash
docker compose up -d
```

Parar sin borrar datos:

```bash
docker compose down
```

Reiniciar Odoo:

```bash
docker compose restart odoo
```

Ver registros en tiempo real:

```bash
docker compose logs -f odoo traefik cloudflared
```

No utilices `docker compose down -v` salvo que quieras eliminar definitivamente
la base de datos y el filestore.

## Módulos propios

Copia los módulos dentro de `addons/` y reinicia Odoo:

```bash
docker compose restart odoo
```

La carpeta se monta en el contenedor como `/mnt/extra-addons` en modo de solo
lectura.

## Cambiar el dominio

Para utilizar otro hostname:

1. Cambia la regla `Host(...)` en `config/traefik-dynamic.yml`.
2. Cambia o crea la aplicación publicada en Cloudflare Tunnel.
3. Reinicia Traefik y `cloudflared`.

```bash
docker compose restart traefik cloudflared
```
