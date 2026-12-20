# Conteúdo do Wugen

Personagens, cenários e músicas que o [Wugen](https://github.com/WanderlanLima/Wugen-engine)
oferece para baixar dentro do jogo, no menu **Catálogo** e na tela de escolha.

Quem só quer jogar não precisa baixar nada daqui.

## Publicar

1. Abra o release [`conteudo`](https://github.com/WanderlanLima/Wugen-conteudo/releases/tag/conteudo)
   e toque em editar.
2. Anexe os arquivos, sem separar por tipo: `.zip`, `.rar`, `.7z`, `.rgc`,
   `.rgs`, `.mp3`, `.ogg`, `.wav` ou `.flac`.
3. Toque em **Update release**.

O workflow **Catálogo** descobre o que cada arquivo é, converte, testa e publica
a lista. O resumo da execução, em **Actions**, mostra o que não entrou e por quê.

- **Tirar algo do jogo:** apague o arquivo do release `conteudo`.
- **Mais de 1000 arquivos:** crie outro release com a tag `conteudo-2`.
- **Tentar de novo o que falhou:** rode o workflow com a opção *refazer*.

O release `catalogo` é gerado sozinho e é dele que o jogo lê. Não edite.

## Direitos

Cada personagem, cenário e música pertence ao seu autor. Para pedir a remoção de
um arquivo, abra uma [issue](https://github.com/WanderlanLima/Wugen-conteudo/issues).
