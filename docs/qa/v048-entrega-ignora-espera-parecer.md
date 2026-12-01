---
tipo: qa
contrato: 1
pedido: v048
branch: melhoria/v048-entrega-ignora-espera-parecer
commit: b4e23a20b1a058d7c6a937a700c4515271032f3f
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-11-30
---
# QA: v048 entrega ignora a espera de parecer (E14.827, PR 1076)

- ci: b4e23a20b1a058d7c6a937a700c4515271032f3f verde (`gh pr checks 1076`: tudo pass ou skipping, fora `bateria (espera parecer)` pendente por desenho, `bateria` e `catraca (espera rótulo)`)

## Achados
- A1 (recomendado) bin/forge-check:11214 · FORA_DA_ENTREGA filtra por nome, em qualquer workflow: um `bateria (espera parecer)` do CI que falhe (não só o status pendente) também some da entrega. O merge o pega (checks_do_head); filtrar por bucket pending do status sem workflow fecharia.

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| E14.827: espera pendente não barra a entrega | `ProvaDoCi.test_status_de_espera_do_parecer_pendente_nao_barra_a_entrega` (1ª parte) | status pendente sem workflow + check do CI verde de mesmo nome | passou |
| E14.827: o merge segue exigindo o check | mesmo teste (2ª parte, checks_ruins sem `fora`) | checks_do_head não usa FORA_DA_ENTREGA | passou |
| G3 mantido (jobs do agregador exigidos) | `test_job_do_agregador_ausente_ou_pulado_reprova` e demais da ProvaDoCi | job ausente ou pulado | passou |

## Execução
- vermelho: `bin/forge-testes --vermelho e83f64032cd9abe99dbdc84648a92a3b41ecf99a --modulos tests.test_forge_pronto` → `base=e83f64032cd9 head=b4e23a20b1a0`; `test_status_de_espera_do_parecer_pendente_nao_barra_a_entrega · H=ok · B=falha · prova (asserção)`; contagem: não prova=39, prova=1; nenhum cai no head.
- mutantes: `bin/forge-mutante tests/mutantes/v048-entrega-ignora-espera-parecer.json` → M1 morreu (bin/forge-check:11214), M2 morreu (bin/forge-check:11236); rc 0.
- spec editada `tests/mutantes/v0481-g3-parte2.json` (só o de/para renomeado): M1 a M8 morreram, rc 0 (a --cobertura só avisa "spec editada").
- Cobertura: a linha de guarda mudada (11236) e a constante nova (11214) têm mutante.
- Suíte inteira: não rerrodada; CI do mesmo sha (suíte 1/5 a 5/5, bateria passos e verificações longas, teto de pulados, instalação, python 3.14) verde.
