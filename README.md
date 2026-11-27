# Neon Subway

Um endless runner de trilhos com visual 3D em perspectiva, feito em Python + Kivy.

## Recursos
- Três pistas e cenário com perspectiva.
- Teclado: **A** esquerda, **S** agachar, **D** direita, **W** pular.
- Botões grandes na tela para controles por toque no celular.
- Trens, barreiras e obstáculos suspensos.
- Pule no momento certo para passar pelos trens e subir neles por um curto período.
- Skins coloridas, configurações simples e cronômetro.
- Sem moedas.

## Executar no computador
1. Instale Python 3.10 ou superior.
2. No terminal, entre na pasta do projeto.
3. Execute:
   ```bash
   pip install -r requirements.txt
   python main.py
   ```

## Android
O jogo usa Kivy, que tem suporte a toque e pode ser empacotado para Android. A forma mais comum é usar Buildozer em um ambiente Linux:
1. Instale Buildozer e as dependências Android conforme a documentação oficial do Kivy.
2. Na pasta do projeto, execute `buildozer init`.
3. No `buildozer.spec`, configure `requirements = python3,kivy` e `source.include_exts = py`.
4. Gere o APK com `buildozer android debug`.

A geração de APK não é feita automaticamente por este projeto; requer o ambiente Android/Buildozer.

## Observação
O cenário usa desenho 2.5D em perspectiva (efeito visual de profundidade), não um motor 3D poligonal completo. O projeto é original e usa formas geométricas, sem copiar recursos ou personagens de Subway Surfers.
