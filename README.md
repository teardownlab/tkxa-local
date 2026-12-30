# TKXA A11B_V5.0 · vídeo local por RTSP e ONVIF

**Uma unidade identificada como SRICAM HYW-L20PC0802 entregou vídeo H.264 e áudio G.711 diretamente ao Windows durante o período de teste do ONVIF.** O vídeo continuou disponível quando o aplicativo indicou câmera offline. Ainda não foi possível demonstrar operação sem internet ou após o vencimento da licença.

[Resultados dos testes](#testes-de-bancada) · [Fotos e hardware](#hardware) · [VLC, Home Assistant e Frigate](INTEGRACAO.md) · [Continuidade](AGENTS.md)

## O que a câmera entrega

| Perfil | Rótulo no app | Vídeo recebido | FPS declarado | Limite declarado |
|---|---|---|---|---|
| profile0 | 4K | 1920 × 1080 | 15 | 1536 kb/s |
| profile1 | 1080p | 640 × 360 | 15 | 384 kb/s |

Ambos entregaram áudio G.711 µ-law a 8 kHz. As dimensões foram verificadas em quadros decodificados. Elas descrevem a saída RTSP e não determinam a resolução nativa do sensor.

## Como reproduzir no Windows

Use uma câmera própria com o serviço habilitado e as credenciais fornecidas pelo aplicativo. Confirme o endereço no roteador antes de autenticar. Mantenha os serviços na rede local. O transporte usado aqui não cifra o vídeo.

Para assistir sem instalar Python, abra o [VLC](INTEGRACAO.md#vlc). Para usar os scripts, instale Python 3.11 ou mais recente com o inicializador py, abra o PowerShell na raiz do repositório e execute os comandos abaixo. O último abre a janela de vídeo.

~~~powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe inspect_camera.py
.\.venv\Scripts\python.exe check_streams.py
.\Assistir.cmd
~~~

Cada ferramenta Python solicita o IPv4 privado e a senha ONVIF no terminal. O usuário esperado é admin. A variável de ambiente TKXA_IP permite repetir o endereço durante a sessão. Não coloque a senha na linha de comando. Não compartilhe logs sem revisar possíveis URLs com credenciais.

| Ferramenta | Função |
|---|---|
| [Discover-Onvif.ps1](Discover-Onvif.ps1) | Descoberta opcional via WS-Discovery. Execute `.\Discover-Onvif.ps1 -LocalIP (Read-Host 'IPv4 do PC')`. Use o IP da interface do computador na mesma rede. |
| [inspect_camera.py](inspect_camera.py) | Consulta GetDeviceInformation, GetCapabilities e GetProfiles na porta 6688, com autenticação WS-Security. |
| [check_streams.py](check_streams.py) | Abre cada perfil via RTSP/TCP e conta pacotes por cerca de 10 segundos, sem salvar mídia. |
| [viewer.py](viewer.py) | Exibe o vídeo sem som. Use `.\Assistir.cmd --leve` para o perfil menor. Esc ou Q fecha a janela. |

Os caminhos e portas são específicos da unidade testada. Falha na descoberta pode indicar bloqueio de multicast. Em caso de erro de login, confira o endereço, a hora da câmera e as credenciais locais antes de repetir.

## Testes de bancada

Em 30/12/2026, a interface do aplicativo ofereceu o serviço ONVIF mediante assinatura, com teste de 28 dias informado pelo proprietário. A oferta mostrava renovação automática marcada. A data efetiva do vencimento não foi verificada. A ativação disponibilizou duas URLs RTSP. O USB não foi reconhecido como webcam no teste inicial.

| Etapa | Resultado observado |
|---|---|
| Descoberta | Duas consultas retornaram o mesmo dispositivo HD-IPC. Serviço em `/onvif/device_service` na porta 6688. |
| Primeira reprodução | OpenCV decodificou 51 quadros de cada perfil. |
| Inventário | As três operações ONVIF retornaram HTTP 200. A câmera também anunciou eventos, análise e imagem, ainda sem teste funcional. |
| Alteração no Deco X55 | Novas sessões RTSP e ONVIF funcionaram via Ethernet. Com o app offline no Wi-Fi, foram decodificados mais 45 quadros por perfil. |
| Reinicialização elétrica | Inicialmente inacessível, reapareceu com o mesmo IP e MAC. ONVIF e os dois fluxos voltaram. |
| Reset de fábrica e novo pareamento | O proprietário liberou a internet para reinstalar. ONVIF reapareceu ativo, com as mesmas credenciais, firmware e perfis. Não foi possível distinguir persistência local de restauração pela conta ou pelo servidor. |

Pacotes recebidos por janela de 10 s, no formato vídeo / áudio. O buffer inicial afeta as contagens. Elas não medem FPS nem comprovam a qualidade do som.

| Cenário | profile0 | profile1 |
|---|---:|---:|
| Inicial | 177 / 297 | 178 / 298 |
| Após ajuste no Deco | 177 / 297 | 177 / 296 |
| Após reinicialização | 177 / 296 | 177 / 297 |
| Após novo pareamento | 178 / 297 | 178 / 298 |
| Versão pública dos scripts | 177 / 296 | 178 / 296 |

## Hardware

| Frente | Verso |
|---|---|
| ![Microfone, conector flat, resina preta e módulo Wi-Fi](photos/frente.jpg) | ![Botão, memória GigaDevice e slot microSD](photos/verso.jpg) |

- Placa A11B_V5.0 datada de 2022.10.06. Há um ponto marcado RX. A função elétrica não foi verificada.
- ONVIF informou SRICAM, HYW-L20PC0802, SRA-IPC-FH8626V100 e firmware v260817.1732. O app indicou 30.0.31. A relação entre essas versões é desconhecida.
- A resina cobre o processador. Fullhan FH8626V100 é uma hipótese baseada no identificador ONVIF. Sensor desconhecido.
- Leitura provável das marcações nas fotos: Realtek RTL8188FTV e GigaDevice GD25Q64E. Se correta, a [flash SPI NOR](https://www.gigadevice.com/product/flash/spi-nor-flash/gd25q64e) tem 64 Mbit (8 MiB).

### Firmware e aplicativos

O [OpenIPC](https://openipc.org/supported-hardware/full-list) lista FH8626V100 em desenvolvimento com instalação guiada. Não encontramos validação para esta placa ou modelo. A [lista de sensores](https://github.com/OpenIPC/wiki/blob/master/en/guide-supported-sensors.md) não garante compatibilidade. Mantivemos o firmware original. Antes de considerar uma troca faltam identificação física do SoC, sensor, flash, suporte ao Wi-Fi e recuperação comprovada para a placa.

O nome relatado inicialmente foi AllCam360. O [histórico do Allcam365](https://apps.apple.com/si/app/allcam365/id6745922214) cita a versão 30.0.31 e um [manual de módulo](https://manuals.plus/m/22034305676b8c6a69b6131632bccb3ab72652ab9f1e5e1292e1cffaab09d707) cita o prefixo TKXA. Um [manual de outro produto](https://manuals.plus/ae/3256808669270561) associa Allcam365 a HDlivecam. São indícios de relação entre produtos. A ponte [hdlivecam-ha](https://github.com/rubenups/hdlivecam-ha) foi testada pelo autor com YGT T730. Não há confirmação para esta unidade.
