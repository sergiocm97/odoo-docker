# Odoo con Docker y PostgreSQL

Plantilla basica para ejecutar Odoo 19 Community junto a PostgreSQL 15 mediante
Docker Compose. Odoo queda disponible directamente a traves del puerto `8069`
del servidor.

Esta primera version no incluye proxy inverso, dominio, HTTPS, Traefik ni
Cloudflare.

## Requisitos

- Linux con Docker Engine instalado.
- Plugin Docker Compose.
- Puerto TCP `8069` accesible desde la red local.

Comprobacion:

```bash
docker --version
docker compose version
```

## Estructura

```text
.
├── addons/                         # modulos propios de Odoo
├── config/
│   └── odoo.conf                   # configuracion basica de Odoo
├── docker/
│   ├── odoo.Dockerfile             # imagen personalizada de Odoo
│   └── odoo-secure-entrypoint.sh   # carga la contrasena maestra de forma segura
├── secrets/                        # contrasenas locales; no se sube a Git
├── .dockerignore
├── .gitignore
├── compose.yaml
└── README.md
```

Los datos de PostgreSQL y el filestore de Odoo se guardan en volumenes de
Docker. No se pierden al recrear los contenedores.

## 1. Crear las contrasenas locales

Los secretos no se incluyen en el repositorio. Despues de clonar la plantilla,
crea la carpeta y los dos archivos requeridos:

```bash
mkdir -p secrets
openssl rand -hex 32 > secrets/postgresql_password
openssl rand -hex 32 > secrets/odoo_master_password
```

Odoo se ejecuta dentro del contenedor con el grupo numerico `101`. Dale acceso
de lectura a ese grupo sin exponer las contrasenas al resto de usuarios:

```bash
sudo chgrp 101 secrets/postgresql_password secrets/odoo_master_password
chmod 640 secrets/postgresql_password secrets/odoo_master_password
```

- `postgresql_password`: contrasena usada entre Odoo y PostgreSQL.
- `odoo_master_password`: contrasena maestra para crear, restaurar o eliminar
  bases de datos desde Odoo.

La contrasena del usuario administrador de Odoo no se configura en estos
archivos. Se elige desde el navegador al crear la primera base de datos.

## 2. Arrancar Odoo

Desde la raiz del proyecto:

```bash
docker compose up -d --build
```

La primera ejecucion construye la imagen personalizada y descarga las imagenes
necesarias. Los contenedores se llaman:

- `odoo`
- `odoo-db`

Comprueba su estado con:

```bash
docker compose ps
docker compose logs --tail=100 odoo
```

## 3. Acceder y crear la base de datos

Desde otro equipo de la misma red abre:

```text
http://IP_DEL_SERVIDOR:8069
```

Por ejemplo:

```text
http://192.168.0.228:8069
```

En la pantalla inicial de Odoo:

1. Introduce como contrasena maestra el contenido de
   `secrets/odoo_master_password`.
2. Elige el nombre de la base de datos.
3. Escribe el correo y la contrasena del administrador de Odoo.
4. Decide si quieres cargar datos de demostracion.

Para consultar localmente la contrasena maestra:

```bash
sed -n '1p' secrets/odoo_master_password
```

## Operacion habitual

Arrancar los servicios:

```bash
docker compose up -d
```

Pararlos:

```bash
docker compose down
```

Ver los logs de Odoo:

```bash
docker compose logs -f odoo
```

Reiniciar Odoo:

```bash
docker compose restart odoo
```

No utilices `docker compose down -v` salvo que quieras eliminar definitivamente
la base de datos y el filestore almacenados en los volumenes.

## Modulos propios

Copia tus modulos dentro de `addons/` y reinicia Odoo:

```bash
docker compose restart odoo
```

La carpeta esta montada en el contenedor como `/mnt/extra-addons`.
