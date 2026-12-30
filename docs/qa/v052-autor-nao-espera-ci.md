---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-autor-nao-espera-ci
commit: b0c3f0323c3d9d64126ee259cba4cec7668aa675
parecer: aprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 1
data: 2026-12-30
---
# QA: v052 (E900.1264, revalidação do PR 2028)

afrouxamento real: não. A conferência da entrega e o merge não mudaram de código e seguem recusando CI pendente, vermelho ou ausente; muda só o que o autor relata e quando entrega. O delta da volta mantém a sonda exigindo exatamente uma ocorrência.

- suíte: b0c3f0323c3d9d64126ee259cba4cec7668aa675 rc=0 módulos=test_brief_prova_possivel,test_forge.TmpdirComRecuo
- ci: b0c3f0323c3d9d64126ee259cba4cec7668aa675 verde

## Delta desde 8443b479d2476d6f1cb739f8795cf9f1da75fd3c
- Um arquivo, `tests/test_forge.py`: `test_sonda_s1_tmpdir_em_prosa` deixa de usar o número da linha e acha a linha do cache do `gh` pelo começo dela, exigindo uma só.
- No head: `python3 -m unittest tests.test_forge.TmpdirComRecuo tests.test_brief_prova_possivel`, 17 testes, OK.
- Com a linha proibida inserida de fato em `skills/esperar-estado/SKILL.md`, depois da linha do cache (cópia local, restaurada em seguida): `TmpdirComRecuo` falha em 2 de 3 testes; `test_formas_do_recuo` lista a linha inserida e a sonda conta 2 ocorrências onde exige 1.

## Achados
- A1 (recomendado) bin/forge-check:12759 · brief de autor sem PR: a mesma linha manda relatar `pendente: CI em curso` e, em seguida, `pendente até o PR`; reproduzido gerando o brief com a branch sem PR.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Brief do autor muda só na prova do CI | CT-01: brief gerado na base e no head | com PR, sem PR, sem gh, volta, fora do Forge | passou |
| Brief de parecer e de junção iguais | CT-01 | review, qa, seguranca, junção | passou |
| Entrega conferida recusa CI pendente ou vermelho | CT-02 e CT-03 | pendente, falha, cancelado, pulado, job ausente, sem check | passou |
| Sonda do `TMPDIR` sem depender do número da linha | CT-04: `TmpdirComRecuo` com e sem a linha proibida | uma ocorrência da linha do cache | passou |
| Acessibilidade e permissões | n/a (sem interface) | n/a | n/a |

## Cenários da primeira rodada (em 8443b479d, código não mudado desde então)
- CT-01: brief gerado em cópia da base `63a5d7b1` e no head, mesmo pedido de teste. Diferem: autor com PR, sem PR, sem gh e volta no Forge, só nas linhas de prova que leem o CI (acréscimo ao fim). Iguais: autor fora do Forge, volta fora do Forge, junção, parecer de review, qa e seguranca.
- CT-02: `prova_do_ci` e `checks_do_head` com o GitHub simulado. Verde: aceita. `pending`, `fail`, `cancel`: a entrega reprova e o merge lista violação. Sem check, job do agregador ausente ou `skipping`: a entrega reprova.
- CT-03: `forge-check entrega ... --etapa codigo --so-leitura` no PR 2028 com o CI em curso: saiu `pendente: CI do PR #2028 no head 8443b479d247 não concluído e verde`.
- Guias: os trechos retirados das regras 1 e 3 de `esperar-estado` seguem na descrição da skill, em `envio-longo.md` e na tabela de saídas.

## Vermelho antes do verde (medido em 8443b479d)
```
vermelho: base=63a5d7b1c455 head=8443b479d247 módulos=test_brief_prova_possivel (restrito por --modulos)
revertidos à base: bin/forge-check, changelog.d/v052-autor-nao-espera-ci.md, skills/briefs-e-conferencia/autor-ate-o-merge.md, skills/esperar-estado/SKILL.md
tests.test_brief_prova_possivel.AutorNaoEsperaOCi.test_no_forge_as_duas_provas_que_leem_o_ci_aceitam_a_pendencia · H=ok · B=falha · prova (asserção)
tests.test_brief_prova_possivel.AutorNaoEsperaOCi.test_os_guias_dizem_quem_acompanha · H=ok · B=falha · prova (asserção)
tests.test_brief_prova_possivel.ProvaDaVolta.test_no_forge_a_volta_nao_pede_logs · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=11; prova (asserção)=3
```
Os dois testes novos que passam na base guardam o que não podia mudar (recusa do CI em curso e textos fora do Forge). O teste do delta é acerto de teste existente, provado pelo CT-04.

## Mutação
- Lista de mutantes: três, um por trecho de texto mudado em `bin/forge-check`; o diff não tem condição Python nova.
- Rodada: não refeita à mão; check-run `mutação (specs do diff) (tests/mutantes/v052-autor-nao-espera-ci.json)` do head b0c3f0323: `pass`.
