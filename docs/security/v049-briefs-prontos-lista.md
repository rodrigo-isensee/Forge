---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-briefs-prontos-lista
commit: 7bb3f7e8f8b162d8e9528ee01b28f5d089bd3a03
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-10
---
# Review de segurança: v049 E1.1522 (PR 1398, B1 das vagas cheias)

- ci: 7bb3f7e8f8b162d8e9528ee01b28f5d089bd3a03 verde

Escopo lido: `git diff 34899e71..7bb3f7e8` (6 arquivos, +285/-1): `bin/forge_estado.py` (`briefs_prontos`, `lista_de_briefs`,
`gravar_briefs_prontos`, `SELO`, `CONFERIDA`, `TETO_DOS_BRIEFS`), `tests/test_forge_estado_briefs.py` (13 testes, commit
`a881f873` antes do código `ada9ba84`), os dois arquivos de mutantes, a linha do MAPA em `bin/forge-testes` e o fragmento de
changelog. Nada ligado no `bin/forge-check` (sem chamador): a superfície nova só existe para a peça seguinte (H2).

## Gatilhos
Gatilhos: arquivo de estado novo lido por hook (briefs-prontos.json, lido sem rede pelo vigia na peça H2)

## Conferência
- **Seis casos do desenho (B1)** (`software-architect-83/desenho.md:134`, numerados 1-6 nos testes): selado vira item
  (`test_1`), conferida da etapa depois do selo tira e antes não tira (`test_2_*`), disparado sai (`test_3`), nome fora da
  forma segura fica fora (`test_4_*`), ordem do selo entre pedidos e último selo vale (`test_5_*`), gravação atômica 0600 com
  teto 64 (`test_6_*`). Os quatro do desenho estão cobertos; 5 e 6 são o que o desenho pede em prosa (ordem, 0600, atômica).
- **Desvio `historicos` como par (linhas, entregue)** (`bin/forge_estado.py:130-148`): a função não lê o pedido nem o git; a
  decisão "a conferida é da etapa deste brief" fica no chamador. Sem efeito de segurança agora; o chamador (forge-check) é
  quem passa a responder por ela.
- **Nome seguro** (`bin/forge_estado.py:140`): `SELO` captura `\S+\.md` e o nome só entra com
  `NOME_SEGURO_DE_BRIEF.fullmatch`; o caminho é montado como `docs/briefs/<nome>` sem barra possível. Sondas locais:
  `..md`, `...md`, `.x.md`, `xé.md`, `x\x00.md`, `../x.md`, `a/b.md`, `-x.md` ficam fora; `x..md` entra, sem travessia (sem
  `/`). AR-14: a leitura é igual à `BRIEF_SELADO` e à `ENTREGA_CONFERIDA` do forge-check, provada linha a linha em
  `test_4_ar14_*` e `test_ar14_*`.
- **Gravação 0600, atômica, teto 64** (`bin/forge_estado.py:157-161`): passa pelo `gravar_privado` já existente (mesmo
  caminho da `prs-abertos.json`, revisado no F4), provado por `test_6_grava_pelo_gravar_privado` e pelo modo e pela ausência
  de temporário em `test_6_grava_atomica_*`; o teto corta 70 em 64. Conteúdo: caminho e sha256 de briefs, sem dado sensível.
- **Cada guarda tem mutante** (log `forge-mutante` rev 7bb3f7e8f8b1, 9 de 9 mortos): nome seguro (M1, M9), conferida
  (M2, M3), disparado (M4), estado ausente (M5), pasta ausente (M6), `None` (M8), teto (M7). M5 e M8 morrem por erro do teste
  (`AttributeError` em `None`), que é detecção legítima: sem a guarda o código quebra em vez de devolver `None`/não gravar.
  O 0600 e o atômico não têm mutante neste PR porque moram no `gravar_privado` anterior; a troca da chamada é barrada por
  `test_6_grava_pelo_gravar_privado` e pelo `S_IMODE == 0o600`.

## Para a peça H2 (não é achado deste PR)
- O vigia deve revalidar o nome (`NOME_SEGURO_DE_BRIEF`) e o hash (64 hex) ao ler a lista antes de pôr no `reason`, que vai
  ao modelo: a lista é 0600 do próprio usuário, mas a validação na leitura é a fronteira do texto (lista positiva do desenho).
- `briefs_prontos` levanta `TypeError` com `disparados` malformado (valor não hashável em `caminho`/`sha256`, sonda local);
  sem caminho de ataque (a fonte é o `agentes.json` 0600 do hook), mas o chamador deve tratar a falha como "não verificável".

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: leitura do diff, sondas locais em Python isolado (`-I`), `gh pr checks`. Sem suíte nem
mutação nesta etapa (a suíte é do CI verde; a mutação veio pronta no log citado).
