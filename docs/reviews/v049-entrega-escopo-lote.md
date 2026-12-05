---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-escopo-lote
commit: 55392f8f888bbee88269a40ebc8c1b574340f593
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1204, lote I-212 e ENTREGA-ANEXO-ARQUIVOS-DO-PORTAO)

Etapa E1.333. Diff de código revisado: `9f84baaa..55392f8f` sem o merge da develop (commits 123ec22d e 07e2e457): `bin/forge-check`, `tests/test_conferencia_dois_pedidos.py`, `tests/test_meta85_entrega.py`, 5 specs em `tests/mutantes/` e `changelog.d/v049-entrega-escopo-lote.md`. Cerca de 47 linhas de código, dentro do teto H1.

- ci: 55392f8f888bbee88269a40ebc8c1b574340f593 verde

O `gh pr checks 1204` no head 55392f8f está todo verde (suíte 10/10, instalação, catraca (conferência), bateria (passos), python 3.14, verificações longas). Só `bateria (espera parecer)` e `catraca (espera rótulo)` seguem pendentes, e esses dependem do parecer e do rótulo.

## Achados
- A1 (bloqueante) bin/forge-check:3853 · escopo_declarado(brief) sem `- arquivos:` cai nos caminhos citados no Entregar: brief de portão que cita bin/outro torna anexo o código do autor fora do escopo (S1). Cartão, docstring e fragmento dizem `arquivos:`: leia só essa linha, com teste.

## Sondas
- S1 · brief de segurança selado sem `- arquivos:`, Entregar `revisar bin/outro`; commit só de bin/outro, fora do declarado do autor; forge-check entrega da cópia · espera: rc=1, fora do declarado · obtido: rc=0, `escopo: ok (declarado no brief: bin/outro (arquivos: do brief selado do portão ...))`

## Parecer
Reprovado por A1. Correção sugerida para o autor: em `anexo_do_brief_do_portao`, montar o declarado do portão só com os itens da linha `- arquivos:` do Entregar do brief do portão. Ficam de fora os caminhos citados no texto do Entregar, os módulos dos PQ e o fragmento, porque esses o declarado do autor já cobre. Brief do portão sem a linha não ancora nada. Na volta, acrescentar um teste com a sonda S1 (rc=1) e o mutante dessa guarda.

A gravidade tem gatilho real: dos 4175 briefs de portão (review, segurança e QA) sem a linha `arquivos:` em `docs/briefs/`, 674 citam no Entregar caminhos em `bin/`, `scripts/`, `agents/`, `skills/` ou `.github/`. São o tipo de brief que o Jarvis escreve depois de ver o diff, e com este código qualquer arquivo que um deles cite deixa de ser cobrado pela conferência da entrega. Isso afrouxa o escopo declarado e contraria o próprio cartão (o caso do PR 1159 era a linha `arquivos:` do brief de segurança).

O resto está correto:
- I-212 (`specs_da_branch`): a spec que o merge da base trouxe sem mudança do autor sai pelo `vindos_do_remoto_da_base`, a mesma fonte do ENTREGA-MERGE-DA-DEVELOP (`git ls-remote`, falha fechada sem rede). A spec mudada por cima continua cobrada. Os testes `test_spec_de_pr_ja_integrado_pelo_merge_da_develop_nao_e_cobrada` e `test_spec_herdada_mudada_por_cima_segue_cobrada` rodaram verdes aqui, e os mutantes EL-M1 e EL-M2, rodados um por vez, morreram. As specs v048 foram realinhadas à nova assinatura (EP-M1, EP2-M1).
- ENTREGA-ANEXO-ARQUIVOS-DO-PORTAO: a guarda do aceite do usuário, a da raiz das pastas de parecer, o papel, o pedido e o commit só do declarado sem merge (`so_o_declarado`) estão certos e cobertos. A classe `AnexoDoBriefDoPortao` (8 testes) rodou verde. EA-M5 e EA-M8 morreram aqui, e as 9 guardas têm mutante declarado, um por linha. O defeito está só na fonte do declarado (A1).
- Commits em Conventional Commits, um por cartão, e o fragmento do changelog está presente.
