# Registro de testes — Xbox 360

## Antes de testar

- [ ] Confirmar a edição e a região/versão do jogo.
- [ ] Registrar como o jogo está instalado.
- [ ] Fazer backup íntegro dos arquivos originais.
- [ ] Separar uma cópia de trabalho para experimentos.
- [ ] Não testar alterações diretamente na única cópia do jogo.

## Registro de cada teste

- **Data:**
- **Versão/build do jogo:**
- **Arquivos examinados:**
- **Alteração experimental:**
- **Resultado observado:**
- **O jogo iniciou normalmente?**
- **Houve travamento ou erro?**
- **Como reverter:**

## Critério de sucesso

Um teste só será considerado bem-sucedido quando o jogo iniciar de forma estável e o comportamento esperado for observado e repetido. Um arquivo apenas presente no diretório não comprova compatibilidade.

## Teste 01 — pacote regravado sem compressão
- **Objetivo:** saber se o console carrega um pacote regravado por nós.
- **Arquivo:** `Playable_Catwoman_Std_SF.xxx` gerado por `scripts/regravar.py` (458.752 bytes originais, 1.719.022 regravado). Dados idênticos; muda só o cabeçalho e a compressão.
- **Passos:** usar uma cópia do jogo; guardar o original; trocar o arquivo; jogar com a Mulher-Gato.
- **Passou se:** o jogo inicia, a Mulher-Gato carrega com aparência normal e não trava.
- **Se falhar:** restaurar o original. Causas possíveis [H]: o jogo exige compressão, ou há um índice de tamanhos (`Xbox360TOC.txt`) que precisa ser atualizado.
- **Resultado:** "A" (funcionou normalmente), relatado pelo responsável em 30/12/2026. Falta confirmar que o jogo leu o arquivo regravado (local da troca e tamanho do arquivo no console).

## Teste 02 — corpo do Coringa no lugar da roupa padrão da Mulher-Gato
- **Arquivo:** `Playable_Catwoman_Std_SF.xxx` gerado por `scripts/trocar_malha.py` a partir de `CV_Clayface_Joker.xxx` (2.086.500 bytes).
- **Condição:** o teste 01 precisa estar confirmado (arquivo de 1.719.022 bytes na pasta usada pelo jogo); isso ainda não foi confirmado.
- **Hipóteses:** campos 0x2c/0x30 = cabeça/corpo; sem ragdoll; ossos compatíveis o bastante com as animações da Mulher-Gato; tabelas no fim do arquivo aceitas pelo console.
- **Riscos:** travar ao carregar, travar ao ser derrotado (sem ragdoll), deformação.
- **Resultado:** nenhuma mudança visível no jogo (relato de 31/12/2026). Hipótese: o jogo não está lendo o arquivo substituído; isso também põe em dúvida o resultado do teste 01. Próximo passo: retirar temporariamente o arquivo da cópia do jogo e observar.

## Análise do DLC (31/12/2026, resumo gerado no celular pelo responsável)
- `Playable_Catwoman_SF.xxx`: 14.800 objetos; define o personagem (`RAddContentPlayerCharacter`, classe `RPawnPlayerCatwoman`, equipamentos).
- Não tem a malha do corpo (só chicote, bolas e estrepes). [H] O corpo vem de `Playable_Catwoman_Std_SF` ou do pacote da roupa selecionada.
- Pendente: roupa selecionada nos testes, limpeza de cache e onde há outras cópias do arquivo `Std`.

## Análise completa de `Playable_Catwoman_SF` (01/01/2027)
- [V] Não contém a malha do corpo; o caminho `Catwoman.Mesh.Catwoman_Whip_Skin` aparece como nome. Essa malha existe como referência no `Playable_Catwoman_Std_SF` analisado.
- [H] A pasta onde o arquivo foi trocado pode não ser a instalação que o console executa.
- Próximo teste: renomear temporariamente a pasta do jogo e ver se ele ainda abre.

## Resultado no modo desafio (01/01/2027)
- Com o arquivo do teste 02 na pasta, o desafio ficou carregando sem parar (relato do responsável). Isso indica que o modo desafio lê o arquivo.
- [H] Causas possíveis: formato sem compressão não aceito; tamanho diferente do registrado em `Xbox360TOC.txt`; erro na montagem do pacote.
- Próximo: testar o arquivo do teste 01 (só regravado) no modo desafio e verificar o `Xbox360TOC.txt`.

## Teste 01 no modo desafio (01/01/2027)
- **Resultado:** travou (relato do responsável), mesmo sem alterar o conteúdo. O resultado "A" anterior do teste 01 não era válido.
- [H] Causa no formato sem compressão ou no tamanho diferente (`Xbox360TOC.txt`). Falta confirmar que o original carrega no mesmo desafio.

## Xbox360TOC.txt
- [V] Registra `Playable_Catwoman_Std_SF.xxx` com 458752 bytes; o arquivo regravado tem 1719022.
- Teste 03: arquivo do teste 01 junto com `Xbox360TOC.txt` com esse tamanho atualizado. Não testado.

## Teste 03 e 04
- Teste 03 (sem compressão, TOC atualizado): travou.
- Teste 04: mesmo conteúdo em LZX com blocos sem compactação (`scripts/recomprimir.py`) e TOC atualizado. Verificado só com nosso descompactador; não testado no console.
- Ainda não confirmado: o arquivo original carrega no mesmo desafio?

## Resultado do teste 04 e teste 05
- Original carrega no desafio; teste 04 (LZX sem compactação, tamanho maior) travou (relato do responsável).
- Teste 05: LZX compactado (`scripts/lzx_compactar.py`), mesmo conteúdo e mesmo tamanho do original (458752 bytes). Usa o `Xbox360TOC.txt` original. Verificado com nosso descompactador; não testado no console.

## Resultado do teste 05 e teste 06
- Teste 05 (mesmo tamanho, LZX próprio) travou (relato do responsável).
- Teste 06: arquivo original com 1 byte alterado na área de preenchimento final. Se travar, há verificação de integridade (ou problema na cópia); se carregar, o problema está no fluxo gerado pelo nosso compactador.

## Conferência independente e teste 07
- Testes 04 e 05 travaram; o teste 06 (1 byte alterado) carregou (relatos do responsável).
- [V] O descompactador libmspack lê os fluxos dos testes 04 e 05 sem erro.
- [V] Os blocos originais analisados terminam com 9 bytes extras; os nossos tinham 5.
- Teste 07: igual ao 05, com 9 bytes no fim de cada bloco [H: pode ser a causa]. Não testado.

## Teste 07 e teste 08
- Teste 07 carregou no modo desafio (relato do responsável): o console aceita pacote comprimido pelo nosso compactador.
- Teste 08: montagem do teste 02 (malha do Coringa no registro da roupa padrão) comprimida com `scripts/comprimir_pacote.py`; 688128 bytes, com `Xbox360TOC.txt` atualizado. Conferido com libmspack; não testado no console.

## Teste 08: detalhes (relato do responsável)
- O Coringa não volta a ser a Mulher-Gato; as versões com dano não precisaram ser trocadas (teste 09 não enviado).
- Único problema observado: o chicote fica rígido.
- [H] O corpo original (`Catwoman_Whip_Skin`) tem partes do chicote que o corpo do Coringa não tem.

## Teste 10: movimentos do Coringa no Batman
- Arquivos: `Playable_Batman_SF.xxx` (12255232 bytes) e `Xbox360TOC.txt`. Guardar cópia dos originais.
- Verificar no modo desafio, com o Batman: andar, correr, virar, cair.
- Resultado: pendente.

### Resultado do teste 10
- Travou em tela preta; foi preciso reiniciar o console (relato do responsável).
- Causa provável (não comprovada): o montador gravou no `TotalHeaderSize` o tamanho do arquivo inteiro (de 1502289 para 21666021).

## Teste 11: movimentos sem mudar o cabeçalho
- Só `Playable_Batman_SF.xxx`, com 12124160 bytes (mesmo do original): usar o `Xbox360TOC.txt` anterior ao teste 10.
- As 18 animações ficam no espaço original; nomes, lista de ossos e `TotalHeaderSize` inalterados. Blocos conferidos com libmspack.
- Resultado: pendente.

### Resultado do teste 11
- Continuou travando; com os arquivos originais o Batman voltou ao normal (relato do responsável).

## Teste 12: controle da compressão
- Conteúdo idêntico ao original; só 3 blocos recomprimidos pelo nosso compactador. 12124160 bytes, com o `Xbox360TOC.txt` anterior ao teste 10.
- Se travar: o problema está na compressão. Se carregar: está nas animações ou no reposicionamento dos objetos.
- Resultado: pendente.

### Resultado do teste 12
- Carregou e o Batman ficou normal (relato do responsável): a recompressão dos blocos não é a causa.

## Teste 13: animações sem mover objetos
- 14 das 18 animações, cada uma no lugar da original (`converter_movimentos.py --sem-mover`). Fora: Land_To_Run, Run_Forward, Turn_Left_180, Walk_Forward.
- Se carregar: o problema do teste 11 estava no reposicionamento ou em uma dessas 4. Se travar: está nos dados das animações.
- Resultado: pendente.

### Resultado do teste 13
- Carregou e nenhum movimento pareceu diferente (relato do responsável).

## Teste 14: o jogo usa este BM_Movement?
- `scripts/teste_pose.py`: pose agachada do próprio Batman em Stand_Idle, Walk_Forward, Walk_Slow e Run_Forward, sem mover objetos.
- Se o Batman ficar agachado em pé: o arquivo é usado. Se ficar normal: o jogo lê essas animações de outro lugar.
- Resultado: pendente.

### Resultado do teste 14
- O Batman ficou agachado (relato do responsável): o jogo usa o `BM_Movement` deste arquivo.

## Teste 15: 18 movimentos do Coringa sem mover objetos
- `converter_movimentos.py --sem-mover --reduzir`: Run_Forward, Walk_Forward, Land_To_Run e Turn_Left_180 com menos quadros-chave (18, 19, 21 e 27) para caber no lugar.
- `reduzir_animacao.py` reconstrói as 1123 animações originais sem diferença quando não há redução.
- Resultado: pendente.

### Resultado do teste 15
- **Funcionou:** andar e correr mudaram e ficaram bons no modo desafio (relato do responsável). É o primeiro movimento do Coringa confirmado no console.
- Não avaliado: modo história e golpes.

## Teste 16: movimentos e golpes corpo a corpo
- Teste 15 mais 14 sequências de `JK_Attack` no `BM_Attack` (`--conjuntos=JK_Movement:BM_Movement,JK_Attack:BM_Attack`). 5 golpes com menos quadros-chave.
- Os momentos de impacto e som continuam os do Batman; podem não coincidir com o gesto do Coringa.
- Não convertidos: 12 golpes sem equivalente, finalizações furtivas, Beatdown, armas e cartas.
- Resultado: pendente.

### Resultado do teste 16
- Os golpes pareceram iguais aos do Batman (relato do responsável). Provável motivo: o jogo alterna entre várias versões de cada golpe e só 14 de 79 tinham sido trocadas.

## Teste 17: todas as versões dos golpes
- `--variantes=JK_Attack:BM_Attack`: 69 animações de ataque do Batman recebem um golpe do Coringa do mesmo tipo, mais os 18 movimentos.
- Resultado: pendente.

### Resultado do teste 17
- **Funcionou:** os golpes do Coringa apareceram e ficaram bons no modo desafio (relato do responsável). O andar e correr continuam incluídos.

## Teste 18: finalizações furtivas
- Teste 17 mais 5 finalizações do Coringa (`JK_PredAttack`) e as 5 reações dos inimigos (`TG_JK_PredAttack`). 97 animações alteradas, nenhum objeto movido.
- Resultado: pendente.

## Aparência no Batman
- `Playable_Batman_SF` não contém o modelo do personagem (só telas e equipamentos). É preciso o pacote da roupa (`Playable_Batman_Std_SF.xxx`), ainda não recebido.

## Teste 19: aparência do Coringa no Batman
- Mesma montagem do teste 08, agora para `Playable_Batman_Std_SF`: cabeça (0x2c) e corpo (0x30) do `CV_Clayface_Joker`, sem capa, sem ragdoll e sem `bUseDamageMeshes`.
- `Xbox360TOC.txt` atualizado só na linha desse arquivo. Blocos conferidos com libmspack.
- Riscos não verificados: ausência da capa (o jogo pode esperar por ela ao planar) e do ragdoll.
- Resultado: pendente.

### Resultado do teste 19
- **Funcionou:** o Coringa apareceu no lugar do Batman e se mexe bem, no modo desafio (relato do responsável).
- Ainda não relatado: comportamento ao tomar dano, ao planar e as finalizações furtivas (teste 18).

### Resultado do teste 18
- As finalizações furtivas pareceram iguais às do Batman (relato do responsável).

## Teste 20: todas as versões das finalizações silenciosas
- `--furtivas`: Silent_Takedown Back_01 a 06 e Front_01/02, normais e rápidas, no Batman e no inimigo, mais os golpes e movimentos.
- Finalizações de parapeito, aéreas, de tubulação e através da parede não têm equivalente no mod.
- Resultado: pendente.

### Resultado do teste 20
- **Funcionou:** as finalizações silenciosas do Coringa apareceram e ficaram boas (relato do responsável).

## Teste 21: fumaça verde
- `scripts/fumaca_verde.py` sobre o teste 20: fumaça do disparo de arpão (`fx_muzzle_Smokeonly_p`) pintada de verde e mais opaca, disparada da mão direita no atordoamento com a capa e nas finalizações silenciosas pela frente.
- É uma substituta: o efeito do mod (`fx_JokerSpray_p`) usa materiais compilados para PC. O mod não tem esse evento no ataque de capa em `JK_Attack`; o momento ali (30% da animação) foi escolhido.
- Efeito colateral: a fumaça do disparo de arpão fica verde.
- Resultado: pendente.

### Resultado do teste 21
- Carregou, sem fumaça (relato do responsável). Causa provável: o ponto `RightHandPunchFX` não foi encontrado nos modelos disponíveis.

## Teste 22: bomba de fumaça verde
- `BMSmokeBomb_P` pintada de verde, disparada sem ponto fixo no corpo, nos mesmos momentos.
- Efeito colateral: a bomba de fumaça do Batman fica verde.
- Resultado: pendente.

### Resultado do teste 22
- A fumaça apareceu, mas não ficou fiel ao mod (relato do responsável). Também: falta uma animação furtiva em que o Coringa pula em cima do inimigo.

## Teste 23: spray com os valores do mod
- `fumaca_verde.py` copia de `Spray_can` (finalização pela frente) e `fx_JokerSpray_p` (capa) a cor, transparência, tamanho, velocidade, duração e crescimento para `fx_muzzle_Smokeonly_p` e `fx_GrabFloorSmoke_p`.
- Diferenças conhecidas: materiais do 360; sem o ponto `FlowerSpray` (o spray sai do centro do corpo); sem as gotículas do segundo emissor; quantidade no efeito da capa segue a rajada do efeito do jogo.
- Efeitos colaterais: a fumaça do disparo de arpão e a poeira da queda com a capa mudam.
- Resultado: pendente.

## Teste 24: esquiva, desvio e atordoamentos
- Teste 23 mais `Evade_Forward_01` (por cima do inimigo) e `Redirect` de `JK_Attack` no `BM_Combat`, `Multi_Stun` de `JK_Combat` e `Super_Stun_01/02` de `JK_SuperStun`.
- Contra-ataques: os conjuntos de counter do mod são iguais aos do Batman; não há animação própria a converter.
- Fora: `StandIdle_AfterCombat_01` a `04` (incompatíveis), arma e cartas.
- O pulo sobre o inimigo ainda não foi identificado.
- Resultado: pendente (teste 23 ainda sem resultado).
