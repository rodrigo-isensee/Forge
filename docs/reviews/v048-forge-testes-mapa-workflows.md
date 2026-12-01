---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-forge-testes-mapa-workflows
commit: 8a2d81c005aa224c11bdd519f11d7f99470bb88c
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-01
---
# Review: v048 (E14.929, PR 1070, volta 2 no head 8a2d81c0)

Revalidação delta (H3): li só `forge-check parecer delta docs/reviews/v048-forge-testes-mapa-workflows.md`, intervalo `4d3ac7c9..8a2d81c0`, no domínio `bin/forge-testes`, `changelog.d/v048-forge-testes-mapa-workflows.md`, `tests/mutantes/v048-forge-testes-mapa-workflows.json` e `tests/test_testes_tocados.py`. A 1.ª rodada (reprovada, commit 71005ce9, head 4d3ac7c9) segue valendo para o resto.

## Verificação
- ci: 8a2d81c005aa224c11bdd519f11d7f99470bb88c verde
- Fonte do CI: `gh pr checks 1070` e `gh run view 46566567381` (headSha 8a2d81c0, completed/success): suíte 1/5 a 5/5, bateria (passos, python 3.14, verificações longas), instalação, teto de pulados, árvore já provada, catraca (conferência) em `pass`.
- Testes do diff, à mão: `python3 -m unittest tests.test_testes_tocados.Mapa` · 20 testes, OK.
- Mutantes declarados: `bin/forge-mutante --processos 1 tests/mutantes/v048-forge-testes-mapa-workflows.json` · M1 a M11 morreram; o M11 (novo) tira `LEEM_POR_SCRIPT` da linha 450 e cai.
- Cobertura: `bin/forge-mutante --cobertura --base 71005ce9` · `spec editada`, sem guarda descoberta.
- Tamanho (H1): +2/-1 de código no delta; dentro do teto.

## Delta lido
- A1 (resolvido): `bin/forge-testes:436` cria `LEEM_POR_SCRIPT = ("test_validar_yaml_workflow",)` e a linha 450 a soma a `LEEM_OS_JOBS`, mantendo o `if lidos else None` (falha fechada intacta). Docstring atualizada. Teste: `test_workflow_roda_so_os_testes_que_o_leem` afirma o módulo no plano de `ci.yml` no repositório real; a fixture de `test_workflow_novo_sem_leitor_cai_na_completa` ganhou o leitor por script e as listas esperadas (ordenadas) o incluem. Sonda S1 repetida: `bin/forge-testes --listar .github/workflows/ci.yml | grep -c validar_yaml` · obtido 1.
- A2 (resolvido): `changelog.d/v048-forge-testes-mapa-workflows.md:2` cita agora os que citam o workflow, os que varrem a pasta, os dois dos nomes de job e o validador por script.
- Mutantes M1, M3 e M7 tiveram o `de` atualizado para a linha nova, sem mudar o que trocam; M11 cobre a linha nova.

## Parecer
Aprovado. A1 e A2 resolvidos no head 8a2d81c0, com teste, mutante e CI verde; nada novo no delta.
