---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-entrega-escopo-lote
commit: 55392f8f888bbee88269a40ebc8c1b574340f593
parecer: reprovado
revisor: forge:security-engineer
data: 2026-12-05
---
# Review de segurança: v049 (PR 1204, I-212 e ENTREGA-ANEXO-ARQUIVOS-DO-PORTAO)

Etapa E1.335. Revisei o diff de código `9f84baaa..55392f8f` sem o merge da develop (commits 123ec22d e 07e2e457): `bin/forge-check`, dois testes, 5 specs e o fragmento. As sondas rodaram com o `bin/forge-check` da cópia, sobre o arnês `AnexoDoBriefDoPortao` (scratch, fora da branch), uma por vez.

- ci: 55392f8f888bbee88269a40ebc8c1b574340f593 verde

Todos os check-runs do head 55392f8f terminaram em success: suíte 10/10, instalação, bateria, catraca e teto de pulados. Os 4 skipped são os jobs que só rodam no push na develop.

Gatilhos: controle do Forge (bin/forge-check, conferência da entrega), escopo declarado da entrega, prova de mutação.

Afrouxa: sim. Do jeito que está, o anexo do portão deixa passar dois casos que hoje dão rc=1: o código citado no Entregar de um brief de portão (S1) e o oráculo reescrito pelo autor (S2 contra o controle S3).

## Achados
- A1 (bloqueante) bin/forge-check:3853 · o declarado do portão vem de escopo_declarado, que sem a linha `- arquivos:` usa os caminhos citados no Entregar. Brief de portão que cita bin/outro torna anexo o código do autor fora do escopo (S1; confirma o A1 do review 3ea2fd2b)
- A2 (bloqueante) bin/forge-check:3840 · o anexo exclui só o aceite e a raiz das pastas de parecer. tests/test_oraculo_* declarado no brief de segurança (EXT-1) passa como anexo quando o autor o reescreve num commit só dele (S2). Sem o anexo, o mesmo commit sai fora do declarado (S3)
- A3 (recomendado) bin/forge-check:3862 · so_o_declarado aceita o commit que muda só o anexo, sem o parecer do portão. O autor que reescreve docs/security/ameacas/ num commit só dele sai anexo (S4); hoje só o hook conformidade segura

## Sondas
- S1 · brief seguranca selado sem `- arquivos:`, Entregar `revisar bin/outro`; commit do autor só de bin/outro; forge-check entrega --etapa codigo · espera: rc=1, fora do declarado · obtido: rc=0, `escopo: ok (declarado no brief: bin/outro (arquivos: do brief selado do portão de security-engineer))`
- S2 · brief seguranca selado, `- arquivos: docs/security/x.md, tests/test_oraculo_exemplo.py`; commit do autor só do oráculo (corpo `pass`); forge-check entrega · espera: rc=1, fora do declarado · obtido: rc=0, `escopo: ok (declarado no brief: tests/test_oraculo_exemplo.py ...)`
- S3 · controle de S2 sem o brief de portão: o mesmo commit do autor no oráculo; forge-check entrega · espera: rc=1 · obtido: rc=1, `escopo: fora do declarado no brief "tests/test_oraculo_exemplo.py"`

## Detalhe dos achados
**A1** (alta; esforço P; dono: autor do PR). Evidência: `bin/forge-check:3853` chama `escopo_declarado(brief, branch)`, e `bin/forge-check:11624-11626` cai em `CAMINHO_NO_PQ` sobre o Entregar quando falta a linha `- arquivos:`. Caminho de ataque: o Jarvis sela um brief de portão sem a linha (forma comum, ver os números do review) e o Entregar cita o código revisado. O autor então commita esse código sozinho, fora do próprio escopo, e a conferência dá `escopo: ok`. Correção mínima: o declarado do portão sai só dos itens da linha `- arquivos:` do Entregar. Ficam fora os caminhos do texto, os módulos dos PQ e o fragmento, que o declarado do autor já cobre. Brief de portão sem a linha não ancora nada. Na volta, um teste com S1 (rc=1) e o mutante dessa guarda.

**A2** (alta; esforço P; dono: autor do PR). Evidência: `bin/forge-check:3838-3841` exclui só `ACEITES_DO_USUARIO` e a raiz de `PASTAS_DE_PARECER`. Já `NUNCA_PATCH_DO_DONO` (`bin/forge-check:2611`) e o `realinhado_do_declarado` (`bin/forge-check:11648`) tiram o oráculo e outros arquivos que têm prova própria. Caminho de ataque: o brief de segurança de um pedido com EXT-1 declara o oráculo no `arquivos:`. O autor enfraquece o oráculo (o hook conformidade não modela toda escrita por Bash) num commit só desse arquivo, que atende o `so_o_declarado`. A conferência, que antes reprovava (S3), passa (S2). Correção mínima, a preferida: o anexo vale só em subpasta da pasta do tipo do portão (`docs/security/<sub>/` para a segurança, ex.: `docs/security/ameacas/`, que é o caso do PR 1159), fora dos aceites. Alternativa: além do que já sai, excluir a lista inteira de prova própria, que é `tests/test_oraculo_`, `docs/pedidos/`, `.forge/run/autoria.jsonl` e `docs/qa/bugs/` (o registro de bug tem a regra E62.1, que o anexo pularia com o qa-engineer como autor). Na volta, um teste com S2 (rc=1) e o mutante dessa guarda.

**A3** (média; esforço P; dono: autor do PR). Evidência: `bin/forge-check:3862-3866` não pede que o commit traga o parecer do portão. Caminho de ataque: o autor remove uma mitigação de `docs/security/ameacas/m.md` num commit só desse arquivo. Isso dá S4 · `escopo: ok (declarado no brief: docs/security/ameacas/m.md ...)`, rc=0 na sonda. Hoje só o hook conformidade impede o autor de escrever em `docs/security/`; a conferência é a segunda camada e não segura. Correção mínima: cada commit que muda o anexo precisa mudar também o parecer do portão na pasta do tipo, que é como o portão grava (parecer e modelo de ameaças juntos, como em `gravar_portao` do teste). Alternativa: ancorar no blob, como o E50.6.

**I-212** (`specs_da_branch`, `bin/forge-check:4191-4200`): sem achado. A spec herdada sai só pelo `vindos_do_remoto_da_base`, que usa o `git ls-remote`, exige blob igual ao do merge-base e falha fechada sem rede, merge-base múltiplo ou fora da 1.a linha de pais. A spec que o autor mudou por cima continua cobrada (`test_spec_herdada_mudada_por_cima_segue_cobrada`, EL-M2). O autor que volta a própria spec ao blob da develop não esconde nada dele, porque a spec deixa de ser dele.

Outros caminhos que tentei e que estão fechados: o pedido plantado na branch (`caminho_do_pedido` lê a cópia principal, A1 antigo); o brief de outro papel ou de outro pedido (EA-M3 e EA-M4); o commit de merge ou com código junto (`so_o_declarado`, EA-M6 e EA-M7); o git que falha (EA-M9).

## Riscos aceitos e ferramentas
Nenhum risco aceito. Ferramentas: revisão estática, mais as sondas S1 a S4 com o arnês de testes do repositório (biblioteca padrão). As ferramentas de varredura de segredos, SAST e workflows não se aplicam a este diff (nenhum segredo, workflow nem dependência).
