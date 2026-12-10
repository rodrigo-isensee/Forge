---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-atualizar-comando-curto-path
commit: d20c1f83eb170b9bfd9198102608cada592426c8
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-07
---
# Review de segurança: v049 (E1.864, PR 1299)

Gatilhos: controle do Forge (`bin/forge-atualizar`, comando sugerido ao terminal da pessoa)

## Escopo lido
Diff `399f3d81..d20c1f83`: `bin/forge-atualizar:40-55` (`pasta_no_path` e a guarda de `comando_forge`), `tests/test_atualizar_tropecos.py` (classe `ComandoCurto` e `ForaDoPath`), os dois arquivos de `tests/mutantes/` tocados e o fragmento de changelog. O head da branch (452c3a8e) só soma o parecer de QA sobre d20c1f83.

## Análise
- A saída de `comando_forge` é texto mostrado à pessoa (`bin/forge-atualizar:82,84,108,306`), não executado pelo script. O caminho completo segue com `shlex.quote` (linha 54), sem mudança.
- Entrada vazia, `.` ou relativa do PATH não conta (`bin/forge-atualizar:44`, `os.path.isabs`): um `.` ou uma entrada relativa plantada no PATH do processo não faz o comando curto aparecer a partir da pasta do atalho. Provado por `ComandoCurto.test_entrada_vazia_ponto_ou_relativa_nao_conta` e pela guarda de `isabs` em `tests/mutantes/v049-atualizar-comando-curto-path.json`.
- O comando curto exige o atalho executável e a pasta no PATH (linha 52); atalho sem execução ou link quebrado dá o caminho completo (`test_atalho_sem_execucao_ou_link_quebrado_da_o_caminho_completo`). A guarda reescrita de `tests/mutantes/v048-atualizar-tropecos.json` aponta para a linha nova.
- Sondas locais com HOME e PATH controlados: `.:/usr/bin` dá o caminho completo; `<link>/../bin`, `<pasta>/../bin` e `<pasta>/x/..` dão o comando curto.

## O que não é achado
- O PATH lido é o do processo, não o do terminal da pessoa; a função é uma estimativa. Um `forge` de outra ferramenta antes de `~/.local/bin` no terminal pode ganhar a resolução. Isso não é escalada: quem escreve numa pasta do PATH da pessoa já executa como ela.
- `<pasta>/x/..` com `x` inexistente passa no `realpath` e o terminal não resolve: o pior caso é "comando não encontrado", sem binário trocado.

## Verificações
- ci: d20c1f83eb170b9bfd9198102608cada592426c8 verde (check-runs do commit: suíte 1 a 10/10, baterias, instalação, teto de pulados, `catraca` e `árvore já provada na develop` em `success`; os de push na develop, `skipped`). No head 452c3a8e (só o parecer de QA), as rodadas estavam pendentes na hora deste parecer.
- `python3 -m unittest tests.test_atualizar_tropecos.ComandoCurto`: 6 testes, OK. `tests.test_atualizar_tropecos.ForaDoPath`: 2 testes, OK.
- Ordem do brief: o PR só entra na develop depois da promoção da 0.49.2 (não é condição deste parecer, é do merge).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Sem varredura de segredos no PATH (lacuna; o diff não traz credencial nem configuração).
