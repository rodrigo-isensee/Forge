---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-suite-sem-base-do-ci
commit: 5c998fe55eabf1bdf10785c1bf19c0ffdb20b263
parecer: aprovado
afrouxa: não
revisor: forge:security-engineer
data: 2026-12-23
---
# Review de segurança: v049, suíte sem a base do CI (E1.3514, PR 1687)

**Há afrouxamento real: não.** Nenhuma trava que barra o PR da main lê a variável de dentro da suíte. A catraca real roda em outro job, que este PR não toca.

Gatilhos: nenhum item da lista da `R-SEGURANCA` no diff; classe C pelo `forge-check classe` (`scripts/suite-paralela.py` é sensível da catraca).

- ci: 5c998fe55eabf1bdf10785c1bf19c0ffdb20b263 verde

## Achados

## Sondas

## O que foi conferido
- **Quem lê a variável.** Fora dos testes, só `tests/catraca.py:2045` (`conferir_lista_da_main`), como reserva quando a API não devolve o PR atual. A busca cobriu `tests/`, `scripts/`, `bin/`, `hooks/`, `.githooks/`, `.github/` e `templates/`.
- **A catraca real continua recebendo a base.** Ela é chamada direto em `.github/workflows/catraca.yml:67`, sem passar pelo executor da suíte. Com a API fora do ar no PR para a main, segue a falha fechada.
- **As outras guardas de base no CI não mudam.** O degrau e os pareceres recebem a base de `github.base_ref`, por `--base-ref`, em passos próprios de `.github/workflows/ci.yml` (linhas 592 e 755).
- **Dentro da suíte.** Os testes que exercitam o ramo da main definem a variável por conta própria: `test_api_sem_o_pr_atual_decide_pela_base_do_actions` (`tests/test_catraca.py`) exige rc 1 com `main`. Rodei `ListaDaMain` e `RotuladosDaLeva` com a variável em `main` e ausente: 27 testes, `OK` nos dois casos.
- **Alcance da retirada.** `scripts/suite-paralela.py:533` tira só essa variável, na cópia do ambiente dada aos filhos; o ambiente do processo pai fica igual. `scripts/suite-partes.py:335` usa a mesma função. Os três testes novos passaram aqui, e o job de mutação do CI está verde com a spec do PR.

## Limites
- Não houve PR real para a main com esta mudança. O efeito lá foi conferido pela leitura dos workflows e pela variável simulada.
- Um teste futuro que queira barrar só no PR da main, lendo a variável herdada, ficaria sem efeito. Hoje não existe nenhum; a trava desse tipo deve ficar em passo próprio do CI, como a catraca.

## Riscos aceitos e ferramentas
Nenhum risco aceito. Usados: leitura do diff, da catraca e dos workflows, os testes citados e o CI (runs 51418816992 e 51418816990). O varredor de segredos não está no PATH desta estação: não rodei varredura; pela leitura, o diff não traz credencial nem dependência.
