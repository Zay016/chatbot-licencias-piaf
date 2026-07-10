# TPI Organización Empresarial — Chatbot de gestión de licencias

Trabajo Práctico Integrador de la materia Organización Empresarial (UTN, Tecnicatura
Universitaria en Programación). Automatiza la gestión de licencias de **Proveeduría Piaf
S.R.L.** mediante un chatbot cuya lógica respeta un modelo BPMN 2.0.

El informe (PDF, con los diagramas BPMN y la documentación completa) se entrega por
separado en el aula virtual, según lo pedido por la consigna.

## Estructura

```
core/               Motor conversacional, independiente de la plataforma
  estados.py         Máquina de estados (fuente de verdad de las transiciones)
  validaciones.py     Validación de entradas (camino infeliz)
  persistencia.py     Lectura/escritura sobre planillas Excel (empleados/solicitudes)
  motor.py            Orquesta todo lo anterior; lo usan ambos front-ends
simulador.py         Front-end de consola (sin credenciales, para probar offline)
bot_telegram.py      Front-end de Telegram (requiere TELEGRAM_BOT_TOKEN)
scripts/generar_datos_demo.py   Genera datos/empleados.xlsx y solicitudes.xlsx de ejemplo
tests/               Suite de pytest (camino feliz + 8 casos de camino infeliz)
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
3. Cargá la variable de entorno y corré el bot:

```bash
pip install python-dotenv   # ya incluido en requirements.txt
python -c "from dotenv import load_dotenv; load_dotenv()" # o exportar la variable manualmente
python bot_telegram.py
```

El token **nunca** se sube al repositorio: `.env` está en `.gitignore`.

## Correr los tests

```bash
pip install pytest
python -m pytest -v
```
