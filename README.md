# Sistema de Votaciones - API REST

API RESTful para gestionar votantes, candidatos y votos, con estadísticas de los resultados.
Desarrollada con **FastAPI**, **SQLAlchemy** y **MySQL**, con autenticación **JWT**.

## Requisitos

- Python 3.10 o superior
- MySQL 8 (instalado o con Docker)
- Git

## Ejecutar el proyecto localmente

1. Clonar el repositorio y entrar a la carpeta:
   ```bash
   git clone https://github.com/SamuelLP2005/SistemaVotaciones.git
   cd SistemaVotaciones
   ```

2. Crear y activar el entorno virtual:
   ```bash
   python -m venv .venv
   source .venv/bin/activate        # En Windows: .venv\Scripts\activate
   ```

3. Instalar las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

4. Levantar MySQL. Con Docker:
   ```bash
   docker run --name mysql -e MYSQL_ROOT_PASSWORD=tu_clave -e MYSQL_DATABASE=Votaciones -p 3306:3306 -d mysql:8
   ```
   Si ya tienes MySQL instalado, crea la base de datos manualmente:
   ```sql
   CREATE DATABASE Votaciones;
   ```

5. Crear las tablas con el script incluido:
   ```bash
   mysql -u root -p Votaciones < Schema.sql
   ```
   Con Docker:
   ```bash
   docker exec -i mysql sh -c 'mysql -u root -p"$MYSQL_ROOT_PASSWORD" Votaciones' < Schema.sql
   ```

6. Copiar `.env.example` a `.env` y completar los valores con tus datos:
   ```bash
   cp .env.example .env
   ```

7. Iniciar el servidor:
   ```bash
   uvicorn main:app --reload
   ```

La API queda disponible en `http://127.0.0.1:8000` y la documentación interactiva (Swagger) en `http://127.0.0.1:8000/docs`.

## Variables de entorno

| Variable | Descripción |
|---|---|
| `DB_USER` | Usuario de MySQL |
| `DB_PASSWORD` | Clave de MySQL |
| `DB_HOST` | Dirección del servidor de base de datos (`127.0.0.1`) |
| `DB_PORT` | Puerto de MySQL (`3306`) |
| `DB_NAME` | Nombre de la base de datos (`Votaciones`) |
| `ADMIN_USER` | Usuario para iniciar sesión en la API (`admin`) |
| `ADMIN_PASSWORD` | Clave del usuario de la API (`admin`) |
| `JWT_SECRET` | Secreto con el que se firman los tokens JWT |

## Autenticación (JWT)

Todos los endpoints, excepto `/auth/login`, requieren un token. Usuario por defecto: `admin` / `admin` (configurable en `.env`).

1. Obtener el token:
   ```bash
   curl -X POST http://127.0.0.1:8000/auth/login -d "username=admin&password=admin"
   ```
   Respuesta:
   ```json
   {"access_token": "eyJhbGciOi...", "token_type": "bearer"}
   ```

2. Usarlo en las peticiones:
   ```bash
   curl http://127.0.0.1:8000/voters -H "Authorization: Bearer TU_TOKEN"
   ```

En Swagger (`/docs`), usa el botón **Authorize** con `admin` y `admin` (deja `client_id` y `client_secret` vacíos).
El token vence a los 60 minutos. Sin token, o con uno inválido, la API responde `401`.

## Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| POST | `/auth/login` | Iniciar sesión y obtener el token JWT |
| POST | `/voters` | Registrar un votante |
| GET | `/voters` | Listar votantes (`skip`, `limit`, `has_voted`) |
| GET | `/voters/{id}` | Detalle de un votante |
| DELETE | `/voters/{id}` | Eliminar un votante |
| POST | `/candidates` | Registrar un candidato |
| GET | `/candidates` | Listar candidatos (`skip`, `limit`, `party`) |
| GET | `/candidates/{id}` | Detalle de un candidato |
| DELETE | `/candidates/{id}` | Eliminar un candidato |
| POST | `/votes` | Emitir un voto |
| GET | `/votes` | Listar todos los votos |
| GET | `/votes/statistics` | Estadísticas de la votación |

## Ejemplos de uso (curl)

Los ejemplos usan una variable `TOKEN` con el token obtenido al iniciar sesión:

```bash
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/auth/login -d "username=admin&password=admin" | python -c "import sys,json; print(json.load(sys.stdin)['access_token'])")
```

Registrar un votante:
```bash
curl -X POST http://127.0.0.1:8000/voters \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Ana", "email": "ana@correo.com"}'
```

Registrar un candidato:
```bash
curl -X POST http://127.0.0.1:8000/candidates \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name": "Carlos", "party": "Partido Verde"}'
```

Emitir un voto:
```bash
curl -X POST http://127.0.0.1:8000/votes \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"voter_id": 1, "candidate_id": 1}'
```

Listar votantes con paginación y filtro:
```bash
curl "http://127.0.0.1:8000/voters?skip=0&limit=10&has_voted=true" \
  -H "Authorization: Bearer $TOKEN"
```

Obtener las estadísticas:
```bash
curl http://127.0.0.1:8000/votes/statistics -H "Authorization: Bearer $TOKEN"
```

Ejemplo de respuesta de las estadísticas:
```json
{
  "total_votes": 3,
  "total_voters_who_voted": 3,
  "candidates": [
    {"candidate_id": 1, "name": "Carlos", "party": "Partido Verde", "votes": 2, "percentage": 66.67},
    {"candidate_id": 7, "name": "Lucia", "party": "Partido Azul", "votes": 1, "percentage": 33.33}
  ]
}
```

## Capturas

### Estadísticas generadas

![Estadísticas](capturas/estadisticas.png)

### Estadísticas (petición completa)

![Estadísticas completas](capturas/estadisticas_completas.png)

### Documentación Swagger con autenticación

![Swagger](capturas/swagger.png)

## Reglas y validaciones

- **Correo único:** si ya existe, responde `409`. Si el formato no es válido, responde `422`.
- **Votante vs. candidato:** un votante no puede ser candidato y viceversa. Como no comparten otro dato, se comparan los **nombres** sin distinguir mayúsculas ni espacios sobrantes (`409`).
- **Voto único:** se revisa `has_voted` y además `voter_id` es `UNIQUE` en la tabla `votes`, por lo que la base de datos también lo impide (`409`).
- **Datos válidos:** `voter_id` y `candidate_id` deben existir (`404`).
- **Integridad:** al votar, en **una sola transacción**, se crea el voto, se marca `has_voted` del votante y se suma 1 al candidato. Si algo falla, no se guarda nada.
- **Estadísticas:** sin votos, los porcentajes son 0 (no hay división por cero).
- **Protección de resultados:** no se puede eliminar un votante que ya votó ni un candidato que tiene votos (`409`).
- **Listados:** paginación con `skip` y `limit`, y filtros por `has_voted` y `party`.
- **Autenticación:** sin token válido, las rutas protegidas responden `401`.

## Extras opcionales

- Filtrado y paginación en los listados de votantes y candidatos (implementado).
- Autenticación con JWT (implementada).

## Supuestos

- La guía no define cómo identificar a una misma persona como votante y candidato. Se asumió la comparación por **nombre**, lo que podría fallar con homónimos.
- La autenticación usa un único usuario administrador, configurado en el `.env`.

## Estructura del proyecto

```
main.py          Aplicación y registro de rutas
auth.py          Login y verificación del token JWT
database.py      Conexión y sesión de SQLAlchemy
models.py        Modelos (tablas)
schemas.py       Esquemas de validación (Pydantic)
routers/
    voters.py
    candidates.py
    votes.py
Schema.sql       Script de creación de tablas
.env.example     Ejemplo de variables de entorno
capturas/        Capturas de las estadísticas y de Swagger
```