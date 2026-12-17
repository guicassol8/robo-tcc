# 0017 · Placa ESP32-S3-DevKitC-1 N8R8 e bateria 18650

- Data: 2026-12-17
- Status: aceita

## Contexto

O roadmap deixava em aberto a placa (DevKitC-1 com módulos ou a placa do mdd32 modificada no KiCad) e a bateria (18650 ou LiPo plana). Pinagem, CAD e firmware já assumiam a DevKitC-1 N8R8 e 1× 18650. Issue #2.

## Decisão

ESP32-S3-DevKitC-1 N8R8 (8 MB de flash, 8 MB de PSRAM octal) com módulos: DRV8833, carregador 1S com proteção e regulador buck-boost 3,3 V ≥ 1 A. Bateria 1× 18650 em suporte. A revisão da placa (LED RGB no GPIO48 ou no GPIO38) é conferida no anúncio antes da compra.

## Consequências

Nenhuma placa fabricada. O firmware precisa declarar 8 MB de flash e a PSRAM octal (#6). Os GPIO 26 a 37 ficam proibidos, como o validador de pinagem já faz. A placa do mdd32 vira trabalho futuro.
