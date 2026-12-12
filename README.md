# TPI Organización Empresarial — Chatbot de gestión de licencias

Trabajo Práctico Integrador de la materia Organización Empresarial (UTN, Tecnicatura
Universitaria en Programación). Automatiza la gestión de licencias de **Proveeduría Piaf
S.R.L.** mediante un chatbot cuya lógica respeta un modelo BPMN 2.0.

El informe (PDF, con los diagramas BPMN y la documentación completa) se entrega por
separado en el aula virtual, según lo pedido por la consigna.

## Estructura

```
core/               Motor conversacional, independiente de la plataforma
  estados.py         Máquina de estados: el motor solo cambia de estado a través de esta tabla
  validaciones.py     Validación de entradas (camino infeliz)
  persistencia.py     Lectura/escritura sobre planillas Excel (empleados/solicitudes)
  motor.py            Orquesta todo lo anterior; lo usan ambos front-ends
simulador.py         Front-end de consola (sin credenciales, para probar offline)
bot_telegram.py      Front-end de Telegram (requiere TELEGRAM_BOT_TOKEN)
scripts/generar_datos_demo.py   Genera datos/empleados.xlsx y solicitudes.xlsx de ejemplo
tests/               pytest: camino feliz, camino infeliz, validaciones, planillas y tabla de estados
```

## Instalación

```bash
python -m venv .venv
.venv/Scripts/activate        # en Windows; en Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python scripts/generar_datos_demo.py
```

## Ejecutar el simulador de consola (no requiere token ni internet)

```bash
python simulador.py
```

Legajos de ejemplo: `1001` a `1005` (ver `scripts/generar_datos_demo.py`).

## Ejecutar el bot de Telegram

1. Creá un bot con [@BotFather](https://t.me/BotFather) y copiá el token.
2. Copiá `.env.example` a `.env` y completá `TELEGRAM_BOT_TOKEN`.
3. Corré el bot (lee el `.env` solo):

```bash
python bot_telegram.py
```

El token **nunca** se sube al repositorio: `.env` está en `.gitignore`.

## Cómo funciona

El flujo sigue el BPMN To-Be del informe: legajo → fecha de inicio → cantidad de días →
confirmación. En cada paso se valida la entrada y, si es incorrecta, se vuelve a pedir
(camino infeliz). `/cancelar` sale desde cualquier paso.

| Regla | Qué pasa |
|---|---|
| Legajo inexistente o no numérico | Se vuelve a pedir |
| Empleado con saldo 0 | Se le avisa apenas ingresa el legajo y termina |
| Fecha mal escrita o anterior a hoy | Se vuelve a pedir |
| Más días que el saldo | Se vuelve a pedir |
| Hasta 10 días | Se aprueba sola y se descuenta del saldo |
| Más de 10 días | Queda pendiente de Gerencia y **no** se descuenta todavía |

Las planillas toleran los errores típicos de carga manual: legajos guardados como
texto, columnas agregadas a la derecha y filas vacías con formato.

## Correr los tests

```bash
python -m pytest -v
```

27 tests, sin conexión ni token. También corren en GitHub Actions con cada push.
