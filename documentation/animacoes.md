# Animações do Coringa — estudo inicial (01/01/2027)

Comparação entre `Playable_Joker_SF` (mod, PC) e `Playable_Batman_SF` (Xbox 360).

## Verificado
- O mod tem conjuntos próprios: `JK_Movement` (42 sequências), `JK_Combat` (23), `JK_Attack` (26), entre outros.
- As animações `BM_*` do mod são, na maioria, cópias das do Batman (599 com mesmo nome e tamanho).
- Em 586 pares (mesmo conjunto e tamanho), cerca de 97% dos bytes se explicam por cópia ou troca de ordem.
- Nas propriedades, as posições no PC são as do 360 mais 4.
- Listas de ossos diferentes: `BM_Movement` tem 126; `JK_Movement`, 84. Não dá para colocar uma sequência do Coringa sozinha no conjunto do Batman.

## Falta
- Decifrar o bloco compactado de cada sequência (campos de 1, 2 e 4 bytes) e validar a conversão PC -> 360 byte a byte nos pares.
- Converter o conjunto `JK_Movement` inteiro, com a sua lista de ossos, e substituir `BM_Movement`.
- Testar no console. Golpes e equipamentos dependem também dos scripts do mod e seguem sem comprovação de viabilidade.
