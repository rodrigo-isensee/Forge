---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-brief-copia-ja-criada
commit: 0e6da61307e2b41b9ebed6c9b16dc64fda11d62a
parecer: reprovado
escopo: incremental
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 1
bugs_baixos: 0
data: 2026-12-06
---
# QA: v049 BRIEF-COPIA-JA-CRIADA, revalidação da volta 1 (PR 1272, head 0e6da613, E1.698)

- ci: 0e6da61307e2b41b9ebed6c9b16dc64fda11d62a verde

Revalidação só do delta `80fb5492..0e6da613` (`forge-check parecer delta`: `bin/forge-check`, `tests/test_forge_copia.py`, as duas specs de mutante). Parecer novo no head 0e6da613; o parecer anterior julgou o 80fb5492 e não é reaberto. Sem especificação de UX.

## Critério → teste → resultado (só o delta)
| Obrigação | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| A1: atalho simbólico no nome do papel nunca é a cópia do papel | `test_link_no_nome_do_papel_nao_conta`, `test_link_para_a_copia_de_outro_agente_nao_conta` | atalho para worktree limpa na branch | passou; vermelho na base 80fb5492 |
| A2: clone de outro origin, na branch e limpo, não conta | `test_clone_de_outro_origin_nao_conta` | origin diferente | passou; vermelho na base |
| sem origin no repositório do pedido, nada conta (falha fechada) | `test_sem_origin_no_repositorio_do_pedido_nada_conta` | dois origins ausentes não empatam | passou; vermelho na base |
| clone do mesmo origin, URL com barra final, conta | `test_clone_do_mesmo_origin_conta` | normalização da URL | passou (controle, passa na base por natureza) |
| gitfile ou worktree do clone de outro agente (A3 da segurança, S3 e S4) | nenhum | repositório dono do `.git` da candidata | sem teste (A1 abaixo) |

## Provas
- Vermelho antes do verde: `FORGE_SUITE_PROCS=1 bin/forge-testes --vermelho 80fb549287c952b77987224298b4dbc7acdca2cf --modulos test_forge_copia` · `vermelho: base=80fb549287c9 head=0e6da61307e2 módulos=test_forge_copia (restrito por --modulos)`; `prova (asserção)=4`: os dois testes de atalho, o de outro origin e o de sem origin caem na base e passam no head; `contagem: não prova (passa na base)=131` (os demais, controles inclusive, passam na base por natureza), rc=0.
- Mutantes: `FORGE_SUITE_PROCS=1 bin/forge-mutante tests/mutantes/v049-brief-copia-ja-criada.json tests/mutantes/v049-brief-copia-ja-criada-2.json` · `rev=0e6da61307e2`; M1 a M8 `morreu` (a spec antiga só realinhou a assinatura), M9 `morreu` (`bin/forge-check:11190`), M10 e M11 `morreu` (`:11193`), M12 `morreu` (`:11182`), rc=0, nenhum sobrevivente.
- Cobertura: `bin/forge-mutante --cobertura --base 80fb549287c952b77987224298b4dbc7acdca2cf` · as linhas de guarda mudadas (11182, 11190, 11193, 11230, 11322) têm mutante declarado (M12, M9, M10 e M11, M6, M7); nenhuma sem.
- CI do head: o run `CI` do 0e6da613 (47597756919) terminou `success` (suíte 10/10, instalação, teto de pulados) e a `Catraca` conferência passou (47597804224; a `Catraca` vermelha do mesmo head, 47597756901, é a espera do rótulo). O `gh pr checks 1272` de hoje lê o descendente 54204475, que só muda `docs/security/`; nele, `bateria` e `bateria (pareceres)` falham por esperarem pareceres e `catraca (espera rótulo)` pende; o resto passa.
- Suíte inteira não rodada aqui (vale o CI).

## Achados
- A1 (bloqueante) tests/test_forge_copia.py:1181 · Falta teste da borda A3 da segurança (S3: pasta com `.git` em arquivo apontando para o repositório de outro agente; S4: worktree do clone dele): `copia_ja_criada` (bin/forge-check:11195) as aceita. Não reproduzi as sondas; vale a evidência do parecer de segurança. Corrigir sem testes S3 e S4 e mutante no nó novo não fica provado.
