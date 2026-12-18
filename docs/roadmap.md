# Roadmap

Fases globais do projeto. O agente trabalha em uma fase por vez, na ordem, e só avança quando o dono confirma o critério de pronto na bancada.

| Fase | Onde | Entrega | Pronto quando |
| --- | --- | --- | --- |
| 0 · Setup | todo o repo | Repo no GitHub, CI verde, componentes comprados, cupons e base de teste impressos | `make check` verde no CI; compensação de furo calibrada em `cad/printer.yaml`; N20 medido em `components.yaml` |
| 1 · Locomoção | firmware | LEDC + DRV8833, PCNT nos encoders, PID de velocidade | Andar 100 cm com erro < 2 cm em 10 tentativas |
| 2 · Percepção | firmware | 3 VL53L0X via XSHUT, bumpers, ADC da bateria | Leituras estáveis a ~30 Hz sem travar o laço |
| 3 · Reflexo | firmware | FSM no core 1, parada local, epoch, evento `stop` | Para antes de bater; tempo detecção → motor desligado registrado |
| 4 · Rede | firmware + middleware | Wi-Fi + WebSocket, `cmd`/`ack`/`nack`, `state` a 20 Hz; ponte no middleware com log JSONL | Robô controlado pelo PC; laço sem jitter extra. **Protótipo mínimo do TCC I** |
| 5 · Log + MCP | firmware + middleware | Todas as mensagens do protocolo; servidor MCP com as tools e `robot://state` | Uma LLM move o robô pela arena via MCP; log analisável por `tools/analyze_log.py` |
| 6 · Sistema 1 | middleware | FastDecider com 4 implementações; coleta, destilação, calibração do kev | Experimento 2 offline rodado |
| 7 · Câmera | camera + middleware + cad | Firmware do XIAO, `capture_image()`, suporte impresso | Foto chega à LLM anotada com epoch; latência medida |
| 8 · Experimentos | experiments | Experimentos 1 e 3 (340 execuções) e análise | Resultados para a monografia |

## Escolhas ainda abertas

| Escolha | Recomendação atual | Alternativa |
| --- | --- | --- |
| Decisor alternativo | kev | Laya (encoder de 421M) |
| Jev comercial | Fora da comparação | Comparar via a mesma interface `/v1/systemone` |
| Onde roda a LLM | API remota | Modelo local via Ollama (plano B) |
| Cenário 5 (câmera) | Opcional, reportado à parte | Obrigatório |

## Ideias descartadas ou adiadas

| Ideia | Situação | Motivo |
| --- | --- | --- |
| MCP como contribuição central | Descartada | Já existem servidores MCP para vários robôs e para ESP32 |
| Visão na camada reativa | Descartada | Mais lenta e menos confiável que ToF onde precisa ser rápida |
| Câmera no mesmo ESP32 do robô | Descartada | ~16 pinos e disputa de memória com o laço de controle |
| JEPA / world model com os sensores atuais | Trabalho futuro | Com ~8 valores de entrada, um MLP faz o mesmo |
| JEPA com câmera + latent safety filter | Trabalho futuro | Vira outro TCC |
| Decisor rodando no ESP32 | Descartada | kev precisa de 0,5–1 GB; ESP32-S3 tem no máximo 8 MB de PSRAM |
| Decisor embarcado (Jetson Orin Nano) | Trabalho futuro | Fora do orçamento |
| Inferência no cluster da universidade | Descartada | Latência de rede; o cluster é só para treino |
| Robô pronto ou kit smart car | Descartada | Sem ESP32 adequado ou sem encoder de resolução útil |
| Chassi gerado por IA de malha 3D | Descartada | Sem precisão de furo e encaixe |
| Placa do mdd32 modificada no KiCad | Trabalho futuro | A DevKitC-1 N8R8 com módulos atende sem fabricar placa (ADR 0017) |
| LiPo plana | Descartada | A 18650 já cabe no chassi e o carregador 1S é comum (ADR 0017) |
