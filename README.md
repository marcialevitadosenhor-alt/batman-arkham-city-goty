# Batman: Arkham City GOTY — Xbox 360

Projeto experimental para pesquisar a viabilidade de adaptar o mod **Play As The Joker**, originalmente feito para a versão de PC de *Batman: Arkham City GOTY*, para a versão de Xbox 360 (console com RGH).

## Objetivo

Investigar se é possível disponibilizar o Coringa como personagem selecionável no Xbox 360, aproveitando como referência os arquivos e o funcionamento da edição GOTY de PC.

## Situação atual

- [x] Repositório criado.
- [x] Objetivo e escopo documentados.
- [ ] Identificar exatamente a versão/build do jogo no Xbox 360.
- [ ] Inventariar os arquivos do mod de PC, sem redistribuí-los.
- [ ] Comparar formatos e estruturas dos arquivos de PC e Xbox 360.
- [ ] Avaliar quais recursos podem ser adaptados.
- [ ] Preparar um protótipo separado dos arquivos originais.
- [ ] Testar no console e registrar resultados.

**Ainda não existe uma versão funcional ou compatibilidade confirmada.** A adaptação depende da análise técnica dos arquivos e pode não ser possível integralmente.

## Organização

- `docs/` — análises, descobertas e instruções de teste.
- `notes/` — anotações de pesquisa.
- `tools/` — ferramentas e scripts próprios do projeto.

## Regras de segurança do projeto

1. Fazer backup dos arquivos originais antes de qualquer teste.
2. Nunca sobrescrever os arquivos originais durante a fase de pesquisa.
3. Não publicar arquivos extraídos do jogo, DLCs ou pacotes do mod que tenham direitos de terceiros.
4. Publicar apenas documentação, scripts próprios e arquivos de teste que possam ser compartilhados.
5. Registrar cada teste com versão do jogo, alteração feita e resultado observado.

## Equipamento-alvo

- Console: Xbox 360 com RGH.
- Instalação do jogo: HD interno (informado pelo responsável pelo projeto).
- Referência: edição GOTY de PC e mod Play As The Joker.

## Como contribuir

Antes de implementar uma alteração, documente a hipótese em `docs/analise-tecnica.md`. Toda mudança deve ser reversível e testada primeiro em uma cópia de trabalho.
