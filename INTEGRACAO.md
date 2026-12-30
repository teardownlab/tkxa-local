# Integração local

Estes exemplos são sugestões de configuração. Os testes deste projeto usaram Python, OpenCV e PyAV. VLC, Home Assistant, Frigate e go2rtc ainda precisam de validação na instalação de destino.

## VLC

Abra Mídia > Abrir fluxo de rede (Ctrl+N). Substitua CAMERA_IP pelo IPv4 confirmado e use a conta ONVIF quando solicitada.

~~~text
rtsp://CAMERA_IP:8554/profile0
rtsp://CAMERA_IP:8554/profile1
~~~

## Home Assistant

Adicione [ONVIF](https://www.home-assistant.io/integrations/onvif/) pelo IP da câmera e porta 6688. Alternativamente, use [Generic Camera](https://www.home-assistant.io/integrations/generic/) com a URL de vídeo acima. Se já houver um servidor go2rtc, use o fluxo redistribuído para evitar conexões duplicadas.

## Frigate com go2rtc integrado

Mescle com a configuração existente. Substitua CAMERA_IP e forneça FRIGATE_TKXA_PASSWORD pelo ambiente do Frigate, com caracteres especiais codificados para URL. Não publique a configuração preenchida. O exemplo usa o fluxo menor para detecção e deixa o maior disponível para visualização.

~~~yaml
go2rtc:
  streams:
    tkxa:
      - "rtsp://admin:{FRIGATE_TKXA_PASSWORD}@CAMERA_IP:8554/profile0"
    tkxa_sub:
      - "rtsp://admin:{FRIGATE_TKXA_PASSWORD}@CAMERA_IP:8554/profile1"

cameras:
  tkxa:
    ffmpeg:
      inputs:
        - path: rtsp://127.0.0.1:8554/tkxa_sub
          input_args: preset-rtsp-restream
          roles: [detect]
~~~

Para o fluxo principal use rtsp://SERVIDOR_IP:8554/tkxa na LAN autorizada. O endereço de loopback pressupõe o [go2rtc integrado ao Frigate](https://docs.frigate.video/configuration/restream/). Em instalação independente do go2rtc, use streams na raiz e configure os segredos conforme o ambiente, sem depender da substituição de variáveis do Frigate. Não encaminhe portas para a internet.

## Como testar sem internet no Deco X55

1. Anote o estado inicial. Confirme o cliente no Deco e faça um teste de referência de ambos os perfis.
2. Se disponível, use Segurança > Segurança da câmera > [Modo Somente Local](https://www.tp-link.com/br/support/faq/3832/) somente para a câmera. O [isolamento de dispositivos](https://www.tp-link.com/br/support/faq/3968/) mantém acesso à internet e pode bloquear a LAN.
3. Confira no roteador se a restrição de internet está aplicada ao dispositivo correto. Sem essa confirmação, marque o teste como inconclusivo. O indicador offline do app é insuficiente.
4. Feche os clientes, abra novas sessões com os scripts e repita após alguns minutos. Se autorizado, repita após reinicialização elétrica. Evite reset de fábrica, que pode exigir novo pareamento online.
5. Restaure o estado anterior e registre os resultados sem identificadores. Avalie separadamente a disponibilidade após expiração natural do período de teste.
