# Inventário recebido — mod Play As The Joker

**Arquivo de origem:** `BatmanArkhamCity_PlayAsJoker.zip`  
**Tamanho do ZIP:** 50.906.912 bytes  
**Estado:** recebido e inventariado; os binários do mod não foram publicados neste repositório.

## Conteúdo identificado

### Pacotes de conteúdo (.upk) — 8

- `Anim_Joker_TGPipe_Com_SF.upk`
- `Anim_Joker_TGStun_Com_SF.upk`
- `Anim_Joker_TG_Com_SF.upk`
- `FEChar_Joker_SF.upk`
- `FEChar_Joker_Sick_SF.upk`
- `Playable_Joker_SF.upk`
- `Playable_Joker_Sick_SF.upk`
- `Playable_Joker_Std_SF.upk`

### Patches de pacotes (.PackagePatch) — 10

- `BmGame.upk.PackagePatch`
- `FunFair.upk.PackagePatch`
- `IcebergLounge.upk.PackagePatch`
- `MeatPacking_B1_Anim.upk.PackagePatch`
- `Museum_B1_CH0.upk.PackagePatch`
- `OW_D3_CH0.upk.PackagePatch`
- `StreamedWeapon_CombatBat_SF.upk.PackagePatch`
- `StreamedWeapon_CombatStunStick_SF.upk.PackagePatch`
- `Under_B6_Static.upk.PackagePatch`
- `WayneArmory.upk.PackagePatch`

### Localização e configuração

- `BmGame/Localization/int/Joker.int`
- `BmGame/Localization/int/Joker_Sick.int`
- `FRONTEND.int.IniPatch`
- `GFxUI.int.IniPatch`
- `GameProfile.xml`
- `GameProfile.IdRemappings.xml`
- `ObjectDescriptors.descriptor`
- `ObjectDescriptors.xml`
- `PackageExtensions.xml`
- `Read Me.txt`

## Primeira leitura técnica

A estrutura indica que o mod inclui recursos associados a animações do Coringa, pacotes de personagem jogável e elementos de interface/seleção, além de patches para pacotes do jogo. Os nomes de arquivo são indícios de função, não prova de compatibilidade com Xbox 360.

O arquivo README original deve ser consultado para confirmar dependências e instalação na versão de PC. Não presumir que instruções de PC se aplicam ao console.

## Limite de publicação

O ZIP contém pacotes binários e patches de um mod de terceiros e pode incluir conteúdo derivado do jogo. Por isso, este repositório guarda o inventário e a análise, mas não redistribui esses binários. O ZIP original permanece como material de referência fornecido na conversa.

## Próximas verificações

1. Ler e registrar as dependências descritas no README original.
2. Identificar versões/builds do jogo às quais os pacotes se destinam.
3. Comparar os formatos e estruturas com arquivos equivalentes da instalação Xbox 360.
4. Investigar separadamente animações, personagem jogável, interface e remapeamentos.
5. Manter testes em cópia de trabalho e preservar os arquivos originais.

**Compatibilidade Xbox 360: não confirmada.**


## Instruções confirmadas no Read Me original

O README do pacote informa que a instalação para PC exige o **TFC Installer**. O procedimento descrito é aplicar a pasta `BmGame`, selecionar a pasta do jogo como Game folder e a pasta `Joker Patch` como Mod folder no instalador. Depois, o README manda editar `BmGame/Config/PC/PCGame.ini`, na seção `[BmGame.RPlayerController]`, acrescentando duas entradas de seleção:

```ini
+PlayableCharactersV2=(BaseId=4, Id=0, Name="Joker", bBad=false, Mask=0)
+PlayableCharactersV2=(BaseId=4, Id=1, Name="Joker_Sick", bBad=false, Mask=0)
```

Essas instruções são explicitamente voltadas ao fluxo de instalação do mod no **PC**. Não devem ser copiadas para a instalação Xbox 360 sem descobrir primeiro se o console usa a mesma estrutura/configuração. O uso de `CookedPCConsole` nos nomes de diretório, por si só, não comprova compatibilidade com o executável ou os pacotes do Xbox 360.
