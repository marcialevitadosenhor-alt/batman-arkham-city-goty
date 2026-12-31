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
