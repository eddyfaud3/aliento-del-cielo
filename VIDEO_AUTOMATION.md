# Automatización gratuita de Reels — Aliento del Cielo

Este flujo crea un MP4 vertical 9:16 en GitHub Actions con FFmpeg y escenas ilustradas generadas localmente con Python/Pillow. No usa Runway, Railway ni publica en redes.

## Cómo ejecutar

1. Abre Actions en el repositorio.
2. Selecciona “Crear Reel cristiano gratis”.
3. Pulsa Run workflow.
4. Escribe el título, la referencia bíblica y la narración en español.
5. Deja free_espeak para no consumir créditos externos.
6. Ejecuta y descarga el artefacto aliento-del-cielo-reel.

## Voces

- free_espeak: voz sintética genérica incluida en el runner de GitHub; no es Alberto Rodríguez.
- elevenlabs_alberto: utiliza los secretos existentes ELEVENLABS_API_KEY y ELEVENLABS_VOICE_ID para intentar mantener la voz Alberto Rodríguez. Puede consumir cuota/créditos de ElevenLabs; selecciónala solo si aceptas ese posible consumo y tu plan lo permite.

No se publicará nada automáticamente. El video se revisa y publica manualmente en Facebook.

## Diseño y límites

- Video 720×1280, 25 fps, MP4 H.264/AAC.
- Seis escenas ilustradas con rasgos y colores básicos repetidos para Mateo, Don Elías y Sara.
- Movimiento suave de zoom.
- Es ilustración programática, no animación 3D ni video generativo realista. La consistencia visual es gráfica, no fotorrealismo.
- La referencia bíblica aparece como texto; el guion debe distinguir relato ilustrativo y texto bíblico.
- GitHub Actions tiene límites de uso según el plan de la cuenta. No se inicia ningún trabajo hasta pulsar Run workflow.
