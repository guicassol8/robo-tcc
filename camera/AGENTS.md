# camera/

Módulo de câmera em **XIAO ESP32S3 Sense** (OV2640 ou OV3660), separado do ESP32 do robô. Fase 7, ainda não iniciada.

## Escopo

- Projeto ESP-IDF v6.0 com o componente `esp32-camera` do registro da Espressif.
- Wi-Fi na mesma rede do middleware, um endpoint: `GET /capture` → JPEG 640×480 (VGA), qualidade que dê ~30–60 kB.
- Sem vídeo, sem processamento de imagem, sem comandos para o robô.

## Regras

- A câmera nunca fala com o ESP32 do robô. O epoch da foto é anotado pelo middleware.
- Meça e registre a latência de captura + transferência (métrica do cenário 5).
- Pico de corrente com Wi-Fi + câmera: alimentação por regulador de ≥ 1 A.
