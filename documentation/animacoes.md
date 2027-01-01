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

## Conversor e teste 10 (01/01/2027)

### Verificado
- O formato do bloco de movimento (AnimZip) é o documentado no [UE Viewer](https://github.com/gildor2/UEViewer) (Konstantin Nosov, licença MIT). `scripts/animzip.py` troca a ordem dos bytes a partir dele.
- 626 blocos de PC convertidos ficaram idênticos, byte a byte, aos do Xbox 360 (pares de mesmo conjunto, nome e tamanho).
- `tests/test_animzip.py`: as 44 animações `BM_Movement` do mod, convertidas por `scripts/converter_movimentos.py`, ficaram idênticas às do Xbox 360.
- As posições das propriedades não diferem sempre em 4 entre PC e 360 (correção do estudo inicial); a tabela está no script.

### Teste 10
- 31 sequências de `JK_Movement` têm o mesmo nome no `BM_Movement`; dessas, 18 têm dados diferentes: andar para frente e para trás, correr, começar a andar/correr, virar, cair e aterrissar. Parado e andar devagar são iguais aos do Batman.
- Os 10 ossos do casaco (`Flap_Bone07` a `16`) foram acrescentados ao fim da lista de ossos.
- Eventos (sons, passos) e opções de colisão continuam os do Batman.
- `Playable_Batman_SF.xxx`: 12255232 bytes (original 12124160), com `Xbox360TOC.txt` que também mantém o tamanho do teste 08. Blocos conferidos com libmspack.
- Não testado no console. Não se sabe se o modo história usa este arquivo.
- O restante de `JK_Movement` (11 sequências) e os golpes não foram convertidos.
