---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-i186-selar-wt
commit: 93003026fd70fc667532dd511040d92b12635ed3
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-04
---
# Review: v049 (E1.277, PR 1194, I-186 2.º comportamento, entrega E1.271)

Revisor em instância diferente da do autor. Diff lido: `7a1469ee..93003026`, 1 commit. Mudam `tests/test_forge_dono.py` (+21/-1, só teste) e o fragmento `changelog.d/v049-i186-selar-wt.md`. O diff não toca `bin/`.

- ci: 93003026fd70fc667532dd511040d92b12635ed3 verde

A linha acima saiu de `gh pr checks 1194`. O run 47396602742 tem `headSha` 93003026 e terminou `completed success`. Estão verdes as 10 partes da suíte, a instalação, a bateria (passos, python 3.14, verificações longas), a catraca (conferência) e o teto de pulados. Só `bateria (espera parecer)` está pendente, e ele espera este parecer.

## O que foi conferido
- **Isolamento do caminho da cópia.** `pasta_temporaria_fora_das_copias()` (tests/test_forge_dono.py:582) só desvia a raiz quando `tempfile.gettempdir()` resolvido fica abaixo de `.forge-contrib/wt`. Nesse caso usa `.forge-contrib/tmp-testes`, irmã de `wt/`, com modo 0700. Em qualquer outro caso devolve o mesmo diretório de antes. O `setUp` de `SelarConfere` (:597) aplica a pasta só na criação da raiz, com `mock.patch.object(tempfile, "tempdir")`, que é restaurado na saída. Ele grava a mesma pasta em `self.env["TMPDIR"]`, e `ModeloDeProjeto.rodar` (:679) a repassa ao `forge-check`.
- **Nenhuma asserção afrouxada.** O diff não remove nem muda nenhum `assert*`, nenhum `skip` e nenhuma expectativa. As 15 asserções de `SelarConfere` e `ModeloDeProjeto` continuam as mesmas.
- **No CI o resultado é o mesmo diretório.** Sem TMPDIR e com /tmp gravável, o `gettempdir()` dá /tmp e a função devolve /tmp. Restava saber se passar `TMPDIR=/tmp` de forma explícita mudaria algo no `forge-check`. Não muda. `provas_do_pq` (bin/forge-check:10730) já cai em /tmp quando o TMPDIR está vazio. `tmpdir_da_prova` (:11696) recusa /tmp tanto vazio quanto explícito, porque o dono é root e não o usuário do runner. Os caminhos gerados no brief não mudam.
- **O defeito e a correção, provados nesta máquina** (cópia em wt/, rodando `env -u TMPDIR`, com /tmp só leitura pelo sandbox, de modo que o `gettempdir()` cai na própria cópia):
  - Na base 7a1469ee, rodei a mesma classe a partir de uma cópia temporária do arquivo: 6 falhas em 15. São as 3 de `SelarConfere` e as 3 herdadas por `ModeloDeProjeto` (`test_sem_confere_barra_e_a_antiga_passa`, `test_nao_passa_sem_resposta_barra_e_a_resposta_libera`, `test_decisao_posterior_com_criterio_passa`).
  - No head 93003026: 15 OK em 20 s.
  - Com `TMPDIR` definido: 15 OK.
  - Seguindo a ordem do dono, rodei só essas duas classes de `tests.test_forge_dono`, nada além delas.
- **Escopo.** O diff tem um comportamento só, fica abaixo do teto H1 (só teste) e se limita a `tests/test_forge_dono.py`, como manda a E1.271. O defeito latente do EJ 34 (`WORKTREE_CITADA`, bin/forge-check:10291) fica fora deste PR, conforme o brief. A fixture `pesado` de `tests/test_hooks.py` também fica fora.
- **Entregar da E1.271 contra os commits.** O isolamento e o fragmento estão em 93003026. Não falta nenhum item.
- **Commit.** Conventional Commits em português, com o pedido e o cartão na mensagem.

## Sondas

## Parecer
Aprovado. Quando a raiz temporária cairia dentro de uma cópia em `wt/`, ela sai da cópia. O brief gerado no teste deixa de citar `.forge-contrib/wt/<nome>`, que o EJ 34 lia como worktree de outra branch. Fora desse caso, que inclui o CI, a pasta e o TMPDIR que o `forge-check` vê são os mesmos de antes. Nenhuma asserção mudou. O defeito latente do EJ 34 no `bin/forge-check` segue em cartão próprio, fora deste PR.
