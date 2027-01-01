# Changelog

## 2026-12-30
- Adicionado relatório de auditoria inicial (documentation/relatorio-auditoria.md). Nenhum recurso convertido ou testado.
- Auditoria do ZIP do mod: hashes conferidos (28/28) e conteúdo dos 8 .upk inventariado.
- Comparação com pacotes de personagem do Xbox 360; adicionados scripts de leitura (inventario_upk.py, lzx.py).
- Adicionado scripts/comparar_addcontent.py e a comparação do registro de personagem.
- Comparação da definição de personagem (Batman no 360 x Coringa); leitor passa a decodificar nomes.
- Prova de conceito de conversão de textura DXT para o formato do Xbox 360 (scripts/textura360.py).
- Projeto reorganizado; plano com prioridade em fidelidade ao mod; teste de textura e .gitignore.
- Teste 01 preparado: scripts/regravar.py (pacote do 360 sem compressão). Não testado no console.
- Teste 01: relatado como bem-sucedido; confirmação da troca do arquivo pendente.
- Analisados Bio_Joker e Bio_Joker1: sem modelo 3D.
- Pesquisa de repositórios públicos (documentation/referencias.md).
- Localizado o modelo do Coringa do console (CV_Clayface_Joker) e comparado com o mod.
- Teste 02 preparado (scripts/trocar_malha.py); leitor aceita pacotes sem compressão. Não testado no console.
- Adicionado scripts/rodar_teste2.py (gera o teste 02 pelo celular).
- Teste 02: sem mudança visível; falta confirmar qual arquivo o jogo lê.
- Diagnóstico: sem o arquivo na pasta, a Mulher-Gato aparece normal; o jogo lê outra cópia (os testes 01 e 02 não foram efetivos).
- Confirmado: a Mulher-Gato é lida de um pacote de DLC. Adicionado scripts/listar_dlc.py (somente leitura; testado só com pacote sintético).
- DLC: 21 arquivos da Mulher-Gato listados (sem Playable_Catwoman_Std_SF); adicionado scripts/extrair_dlc.py.
- Adicionado scripts/analisar.py: resumo em texto para analisar sem enviar o arquivo do jogo.
- Teste 04 preparado (scripts/recomprimir.py).
- Teste 05: compactador LZX próprio; pacote regravado no tamanho original.
- Teste 07 carregou no console. Preparado o teste 08 (Coringa) com scripts/comprimir_pacote.py.
- Teste 08: sem reversão para a Mulher-Gato; chicote rígido.
- Estudo inicial das animações (documentation/animacoes.md).
- 01/01/2027: conversor de animações (scripts/animzip.py, scripts/converter_movimentos.py), validado byte a byte contra o Xbox 360; comprimir_pacote.py reaproveita os blocos não alterados. Teste 10 preparado, não testado no console.
- 01/01/2027: teste 10 travou; teste 11 preparado sem alterar cabeçalho, nomes nem tamanho do pacote (não testado no console).
- 01/01/2027: teste 11 travou; teste 12 (controle) preparado com scripts/teste_controle.py.
