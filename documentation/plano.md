# Plano do projeto — prioridade: fidelidade ao mod

**Referência:** o mod Play As The Joker (modelo, texturas, animações, equipamentos).

## Rota principal: converter o mod
| Fase | Entrega | Como saber se passou | Estado |
|---|---|---|---|
| 1 | Auditoria e leitura dos pacotes | Pacotes PC e 360 lidos | Concluída |
| 2 | Texturas | Conversão correta em todos os tamanhos e formatos | Parcial (DXT, 128x128) |
| 3 | Reescrever um pacote do 360 sem mudanças | Jogo carrega o pacote regravado no console | A fazer |
| 4 | Trocar uma textura em uma cópia do jogo | Visível no console | A fazer |
| 5 | Modelo e materiais | Coringa aparece com aparência correta | A fazer |
| 6 | Animações, scripts e equipamentos | Movimento e combate funcionam | A fazer |
| 7 | Sons, menu de seleção e pacote DLC | Plano de testes completo | A fazer |

A fase 3 vem cedo porque, se o console não aceitar um pacote regravado, as seguintes não adiantam.

## Shaders (maior risco)
Hipótese: usar materiais que já existem no jogo do console como base e aplicar neles as texturas do mod. Preserva o visual sem compilar shaders novos, mas não está testado e pode haver diferenças de aparência.

## Plano B
Se a conversão do modelo falhar: usar o Coringa que já existe no jogo. Fica menos fiel ao mod.
