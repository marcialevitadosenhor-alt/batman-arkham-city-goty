# Batman: Arkham City GOTY — Xbox 360

Projeto experimental para pesquisar a viabilidade de adaptar o mod **Play As The Joker**, originalmente feito para a versão de PC de *Batman: Arkham City GOTY*, para a versão de Xbox 360 (console com RGH).

## Objetivo

Investigar se é possível disponibilizar o Coringa como personagem selecionável no Xbox 360, aproveitando como referência os arquivos e o funcionamento da edição GOTY de PC.

## Situação atual
**Não existe DLC nem versão jogável.** Nada foi testado em console.

- [x] Auditoria do mod e comparação com pacotes do Xbox 360.
- [x] Leitura de pacotes PC e 360.
- [x] Prova de conceito de textura (128x128).
- [ ] Demais fases em [documentation/plano.md](documentation/plano.md).

## Organização
- `documentation/` — relatório, plano, testes e anotações.
- `scripts/` — ferramentas próprias.
- `tests/` — testes das ferramentas.
- `original_mod/`, `converted_assets/`, `build/` — somente locais; o conteúdo não é publicado.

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

Antes de implementar uma alteração, documente a hipótese em `documentation/analise-tecnica.md`. Toda mudança deve ser reversível e testada primeiro em uma cópia de trabalho.
