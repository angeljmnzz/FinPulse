# FinPulse: Plataforma de Analitica Financiera y Simulador de Proyecciones para SaaS

FinPulse es una herramienta de analisis financiero y simulacion de proyecciones optimizada para empresas con modelo de negocio de suscripcion (SaaS). El objetivo del proyecto es integrar la logica de negocio y el analisis cuantitativo de inversiones con una arquitectura full-stack moderna y contenerizada.

## Funcionalidades Principales

* **Cuadro de Mando de Metricas SaaS**: Calculo y visualizacion de indicadores clave de rendimiento (KPIs) a partir de datos historicos transaccionales:
  * **MRR / ARR**: Ingresos recurrentes mensuales y anuales.
  * **Churn Rate**: Tasa mensual de cancelacion de clientes.
  * **CAC**: Coste de adquisicion por cliente.
  * **LTV**: Valor de vida util estimado del cliente.
  * **Ratio LTV:CAC**: Indicador de eficiencia comercial y viabilidad del modelo.
  * **Punto de Equilibrio (Break-Even)**: Volumen de clientes minimo para cubrir costes fijos y variables.
* **Analisis de Cohortes**: Matriz dinamica (heatmap) de retencion mensual de clientes organizada segun el mes de registro, util para evaluar la estabilidad del negocio (Product-Market Fit).
* **Simulador Financiero y Evaluacion de Inversiones (VAN/TIR)**:
  * Simulacion interactiva de escenarios de expansion (ej. campañas de marketing).
  * Evaluacion de viabilidad mediante el analisis del Valor Actual Neto (VAN) y la Tasa Interna de Retorno (TIR).
  * Calculo del periodo de recuperacion de la inversion (Payback Period).
  * Graficos interactivos de flujo de caja neto mensual y caja acumulada proyectada a 12 meses.

## Arquitectura y Tecnologias

* **Backend**: Python 3.10, FastAPI, SQLAlchemy, Pydantic.
* **Base de Datos**: SQLite (almacenamiento relacional ligero para entorno local).
* **Frontend**: HTML5, CSS3 (Vanilla CSS con diseño adaptivo y tema oscuro nativo), JavaScript ES6 (manipulacion del DOM nativa y consumo de API mediante Fetch API), Chart.js (graficos en canvas).
* **DevOps**: Docker y Docker Compose para el despliegue del entorno de produccion en un solo contenedor.
* **Control de Calidad**: Pytest para pruebas unitarias de los algoritmos financieros.

## Estructura de Archivos

```text
├── Dockerfile                  # Configuracion del contenedor Docker
├── docker-compose.yml          # Orquestacion del entorno
├── requirements.txt            # Dependencias de Python
├── main.py                     # Servidor FastAPI, endpoints REST y servicio de archivos estaticos
├── database.py                 # Conexion y sesion de base de datos relacional
├── models.py                   # Modelos de base de datos (Customer, MonthlyFinance)
├── schemas.py                  # Modelos Pydantic para validacion de datos
├── calculator.py               # Lógica matematica y algoritmos financieros
├── test_calculator.py          # Tests unitarios del motor financiero
├── populate_db.py              # Script para la generacion de datos historicos ficticios
└── static/                     # Archivos de frontend
    ├── index.html              # Estructura de la Single Page Application (SPA)
    ├── css/
    │   └── styles.css          # Estilos premium, animaciones y diseño adaptable
    └── js/
        ├── app.js              # Controlador del frontend y eventos reactivos
        └── charts.js           # Configuracion y renderizado de graficos con Chart.js
```

## Algoritmos y Metodologia Financiera

### Metricas SaaS
* **Ingreso Recurrente Mensual (MRR)**: Suma de la suscripcion mensual de todos los clientes activos durante un mes determinado. Un cliente se considera activo en el mes $m$ si su fecha de alta es anterior o igual a $m$ y su fecha de cancelacion es nula o posterior a $m$.
* **Tasa de Cancelacion (Churn Rate)**:
  $$\text{Churn Rate}_m = \frac{\text{Clientes cancelados en } m}{\text{Clientes activos en el mes } m-1}$$
* **LTV (Lifetime Value)**:
  $$\text{LTV} = \frac{\text{ARPU (Ingreso medio por usuario)}}{\text{Churn Rate}}$$

### Logica de Evaluacion de Inversiones
* **Valor Actual Neto (VAN)**: Descuenta los flujos netos de caja mensuales ($CF_t$) proyectados a lo largo del año de simulacion usando la tasa de descuento mensual equivalente ($r$) derivada de la tasa de coste de oportunidad anual (WACC):
  $$\text{VAN} = -I_0 + \sum_{t=1}^{12} \frac{CF_t}{(1 + r)^t}$$
* **Tasa Interna de Retorno (TIR)**: Tasa $r$ que reduce el VAN a cero:
  $$-I_0 + \sum_{t=1}^{12} \frac{CF_t}{(1 + \text{TIR})^t} = 0$$
  *Este valor se resuelve en el backend mediante un metodo de busqueda numerica iterativa (Biseccion) desarrollado de forma nativa.*

## Instrucciones de Despliegue

### Requisitos Previos
* Python 3.10 o superior (para ejecucion local).
* Docker y Docker Compose (para despliegue contenerizado).

### Ejecucion Local
1. Crear e instalar dependencias en un entorno virtual:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. Ejecutar la aplicacion:
   ```bash
   python3 main.py
   ```
3. Acceder a `http://localhost:8000`. La base de datos SQLite se inicializara y poblara automaticamente en el primer arranque.

### Ejecucion con Docker
1. Compilar y levantar la imagen:
   ```bash
   docker-compose up --build
   ```
2. Acceder a `http://localhost:8000`.

### Pruebas Unitarias
Para ejecutar las pruebas de validacion de las formulas financieras:
```bash
pytest
```
