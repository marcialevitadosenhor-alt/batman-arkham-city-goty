# Relatório de auditoria — Play As Joker para Xbox 360 RGH (30/12/2026)

## Alcance e limites
- Analisado em 30/12/2026: o ZIP do mod (Nexus 846, V2). Os 28 arquivos têm SHA-256 idêntico ao manifesto **[V]**.
- Os 8 `.upk` foram descompactados e suas tabelas de objetos lidas. Os modelos e texturas não foram abertos visualmente.
- Nenhum arquivo foi convertido e nada foi testado em console.

Marcação: **[V]** verificado · **[G]** conhecimento geral da Unreal Engine 3 / Xbox 360 · **[H]** hipótese.

## Conteúdo dos pacotes [V]
Formato PC, little-endian, versão 805, licensee 101. Compressão: LZO (TGPipe, TGStun) e zlib (os outros 6).

| Pacote | SkeletalMesh | Texture2D | AnimSequence | Material |
|---|---:|---:|---:|---:|
| Playable_Joker | 21 | 208 | 2173 | 60 |
| Playable_Joker_Sick | 1 | 31 | 6 | 4 |
| Playable_Joker_Std | 2 | 31 | 6 | 4 |
| FEChar_Joker | 1 | 32 | 9 | 4 |
| FEChar_Joker_Sick | 1 | 32 | 9 | 4 |
| Anim_TG | 0 | 11 | 221 | 12 |
| Anim_TGStun | 0 | 0 | 4 | 1 |
| Anim_TGPipe | 0 | 0 | 32 | 0 |
| **Total** | **26** | **345** | **2460** | **89** |

Há também 7 StaticMesh, sons Wwise (AkBank/AkEvent) e objetos de script (classes e funções). As contagens incluem itens que podem se repetir entre pacotes.

## O que há no mod
| Grupo | Qtde / bytes | Situação para o Xbox 360 |
|---|---|---|
| Pacotes `.upk` (personagem, tela de seleção, animações) | 8 / 50.707.337 [V] | Converter ou reconstruir [G] |
| `.PackagePatch` sobre pacotes do jogo | 10 / 37.887 [V] | Não aplicáveis; refazer contra os pacotes do 360 [G] |
| Localização `.int` e `.IniPatch` | 4 [V] | Texto; aproveitável como referência, talvez diretamente [H] |
| XMLs/descritores do TFC Installer | 5 [V] | Exclusivos do fluxo de PC [H] |
| Read Me | 1 [V] | Referência de instalação |

## Comparação com o Xbox 360 (Mulher-Gato, 3 pacotes) [V]
| Item | Mod (PC) | Jogo (Xbox 360) |
|---|---|---|
| Extensão | `.upk` | `.xxx` |
| Ordem dos bytes | little-endian | big-endian |
| Versão / licensee | 805 / 101 | 805 / 101 |
| Compressão | zlib / LZO | LZX |
| Objetos `ShaderCache` nos pacotes analisados | 0 (nos 3 `Playable_Joker*`) | presentes |
| `RAddContentPlayerCharacterMesh` | em `Joker_Std` e `Joker_Sick` | presente |

- A mesma versão de pacote é um bom sinal: a estrutura das tabelas é igual. Os dados internos (texturas, malhas, scripts) ainda precisam ser convertidos [G].
- O Coringa usa o mesmo mecanismo de conteúdo adicional de personagem (`RAddContent...`) da Mulher-Gato. Isso apoia a ideia de DLC, mas não prova que o console aceite um personagem novo [H].
- Shaders são o principal obstáculo: os materiais do Coringa precisarão de shaders para a GPU do console [H].
- Não testado: conversão de texturas, malhas, animações e áudio; nada foi executado em console.
- Ferramentas: `scripts/inventario_upk.py` e `scripts/lzx.py` (somente leitura).

## Registro do personagem: Mulher-Gato (360) x Coringa (PC)
Obtido com `scripts/comparar_addcontent.py`.

| Campo (posição PC / 360) | Mulher-Gato | Coringa Std |
|---|---|---|
| 0x30 / 0x2c [H: mesma função] | Catwoman_Whip_Skin | Joker_Head_Skin |
| 0x34 / não visto | — | Joker_Body_Skin |
| 0x3c / 0x38 | Catwoman_Ragdoll (PhysicsAsset) | Joker_Ragdoll (PhysicsAsset) |

- [V] Os dois lados usam o mesmo formato compacto; as posições dos campos diferem entre PC e 360 nos objetos vistos.
- [H] Um conversor precisa remapear essas posições, não apenas inverter a ordem dos bytes. A correspondência entre os campos ainda precisa de confirmação.
- [V] `Playable_Joker` define `RAddContentPlayerCharacter` ligado à classe `RPawnPlayerChallengeJoker`, mais HUD e imagens. Falta o objeto equivalente da Mulher-Gato no console para comparar.

## Definição do personagem: Batman (360) x Coringa (PC)
| Item | `Playable_Batman` (360) | `Playable_Joker` (PC) |
|---|---|---|
| Objeto `RAddContentPlayerCharacter` | 334 bytes | 161 bytes |
| Classe do personagem | RPawnPlayerBm | RPawnPlayerChallengeJoker |
| Equipamentos citados | arpéu, batarangues, spray de gel etc. | cartas, arma, bomba remota, caixa-surpresa etc. |
| Telas/imagens | HUD e 2 SwfMovie | HUD e 3 SwfMovie |

- [V] O jogo do console usa a mesma estrutura de definição de personagem que o mod.
- [V] `Playable_Joker` traz as próprias classes (entre elas RPawnPlayerChallengeJoker e equipamentos do Coringa).
- [H] Esses scripts teriam de ser convertidos para big-endian, e ainda podem depender de outras partes que o mod altera nos pacotes do jogo.
- Um tipo de campo (0xd) do objeto do Coringa ainda não foi decodificado.

## Prova de conceito: textura (30/12/2026)
- [V] Uma textura DXT1 128x128 do console (logotipo, `Playable_Batman`) aparece correta depois de desfazer a organização do 360 (`scripts/textura360.py`).
- [V] `Joker_Body_D` 128x128 foi convertida para o formato do 360 e de volta, com resultado idêntico ao original.
- Limites: só o nível 128x128; mips maiores (arquivos de textura externos), mips menores e DXT5 no console não foram testados. A textura não foi inserida em pacote nem testada no console.

## Arquivos do Coringa já presentes no console
- [V] `Bio_Joker_SF.xxx` e `Bio_Joker1_SF.xxx` têm 1 textura e objetos ShaderCache; não têm modelo, materiais nem animações.
- Modelo 3D localizado em `CV_Clayface_Joker.xxx` (ver seção abaixo).
- Pendente: confirmar pelo tamanho do arquivo que o Teste 01 usou o pacote regravado.

## Modelo do Coringa no console (31/12/2026)
`CV_Clayface_Joker.xxx` comparado com `Playable_Joker_Std_SF.upk` [V]:

| Item | Console | Mod | Nomes em comum |
|---|---:|---:|---:|
| SkeletalMesh (Joker_Head_Skin, Joker_Body_Skin) | 3 | 2 | 2 |
| Texture2D | 31 | 31 | 31 |
| MaterialInstanceConstant | 9 | 9 | 9 |
| Material | 4 | 4 | 4 |
| Nomes de ossos (filtro aproximado) | 95 | 98 | 95 |
| PhysicsAsset (Joker_Ragdoll) | 0 | 1 | 0 |

- O console tem, além disso, `Joker_Sick_Body_Skin`.
- [H] Estes recursos podem servir de base fiel, sem converter malha, textura e material de PC. Nomes iguais não provam conteúdo igual; falta comparar malhas e imagens.
- [V] O objeto ShaderCache deste pacote tem só 23 bytes; onde ficam os shaders destes materiais ainda não foi determinado.
- Arquivos `Dlg-*` são de diálogo e não têm modelo. `Death_Joker*.xxx` não foram lidos pelo script.

## Dependências de PC
- TFC Installer para aplicar o mod [V].
- Edição de `PCGame.ini`, seção `[BmGame.RPlayerController]`, com entradas `PlayableCharactersV2` para `Joker` e `Joker_Sick` [V]. No console, a configuração costuma ser empacotada; o equivalente precisa ser localizado [G/H].

## Obstáculos no Xbox 360
1. **Formato dos pacotes:** 360 usa big-endian, compressão própria e texturas reorganizadas (tiling) [G]. Copiar os `.upk` de PC não deve funcionar.
2. **Shaders e materiais:** shaders de PC não rodam na GPU do console. É o maior risco técnico [G].
3. **Patches em pacotes base:** o mod altera 10 pacotes do jogo [V]. Um DLC em geral adiciona conteúdo, não altera pacotes base [G]. Um DLC "puro" provavelmente não basta.
4. **Registro do personagem:** não se sabe se o jogo aceita um personagem novo declarado por DLC [H].
5. **Ferramentas:** há ferramentas públicas para descompactar/ler pacotes (Gildor) e uma para editar textos em PC e console; não confirmei nenhuma que reconstrua personagens para Arkham City no 360.
6. **GOTY x original:** diferenças de arquivos, IDs e atualização não verificadas.

## RGH
Um console RGH permite carregar pacotes não assinados pela Microsoft [G]. Isso não torna o conteúdo compatível com o jogo.

## Licença
O Read Me traz só instruções de instalação, sem licença nem autorização. Confirmar na página do mod ou com o autor antes de publicar qualquer recurso convertido. Recursos derivados do jogo não vão para o repositório.

## Viabilidade e alternativa
Viabilidade **não demonstrada**. Ordem proposta:
1. ~~Ler os cabeçalhos dos 8 `.upk` e listar os objetos.~~ Feito.
2. ~~Comparar com um pacote de personagem do console.~~ Feito (cabeçalhos e tipos de objeto).
3. Prova de conceito pequena: uma textura ou um modelo, antes do personagem inteiro.
4. Se o DLC não for viável: modificar uma **cópia** extraída do jogo (com backup), em vez de criar DLC.

## Plano de testes (nenhum executado)
| # | Teste | Critério |
|---|---|---|
| 1 | Console reconhece o pacote | Aparece no gerenciador de conteúdo |
| 2 | GOTY reconhece | Jogo inicia e lista o conteúdo |
| 3 | Carregamento | Coringa selecionável e carrega 3 vezes seguidas |
| 4 | Texturas | Sem cores trocadas, blocos ou partes invisíveis |
| 5 | Animações | Parado, andar, correr, pular sem pose travada |
| 6 | Combate | Golpes, contra-ataque e dano funcionam |
| 7 | Estabilidade | 30 minutos sem travar |

## Referências
- https://github.com/ahmet-celik/UPKTool-Batman-Arkham-City
- https://www.gildor.org/projects/umodel/readme
- https://www.se7ensins.com/forums/threads/does-anyone-know-if-there%E2%80%99s-a-mod-for-playing-as-the-joker-in-arkham-city-or-even-if-i-could-get-a-mesh-mod-to-work-on-a-rgh-jtag-xbox-360-iso-file.1835862/
