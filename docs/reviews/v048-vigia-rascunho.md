---
tipo: review
contrato: 1
pedido: v048
branch: melhoria/v048-vigia-rascunho
commit: bedadfcf6cb1cc846a8e5ceae046b4b6409d829f
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-03
---
# Review: v048, o vigia por comando (revalidação, E14.1540)

Escopo: só o delta da volta 1, lido em `forge-check parecer delta docs/reviews/v048-vigia-rascunho.md` (intervalo `9d02425e..bedadfcf`, sem o que veio da `develop`): `bin/forge-vigia`, `tests/test_forge_vigia.py`, `tests/mutantes/v048-vigia-rascunho.json` (M1), `tests/mutantes/v048-vigia-rascunho-3.json` (novo) e a linha de `docs/indice-forge.md` (derivado do merge da base, `hooks/medir-maquina.py`). Instância diferente da autora.

- ci: bedadfcf6cb1cc846a8e5ceae046b4b6409d829f verde

`gh pr checks 1152` no head `bedadfcf`: as 10 partes da suíte, instalação, passos, verificações longas, teto de pulados e `catraca (conferência)` em `pass`; só `bateria (espera parecer)` pendente, à espera deste parecer.

## Delta lido
- A1 da volta 1 (C2, fork no teto): resolvido. `TETO_PRS` sobe para 1000 (`bin/forge-vigia:28`), a correção que a segurança deu como alternativa no A1 dela; a lista cheia segue `fim=erro` sem escrita (`:92`). Testes: `test_c2_fixture_da_spec_300_prs_250_de_fork_volta_o_reprovado_do_time` (a fixture da spec: uma escrita, `fim=ok`, menos de 20 chamadas) e `test_c2_99_prs_de_fork_nao_travam_o_vigia` (a sonda S1 da segurança); o caso "lista cheia" do B4 passou a 1000 PRs.
- A2 da volta 1 (docstring da releitura): resolvido em `:9-11`, que diz que a releitura de cada candidato vem depois da escrita do anterior e que erro nela dá `fim=erro` com escritas feitas.
- A2 da segurança (`-R` do `origin`): `alvo(raiz)` (`:40-42`) dá `<host>/<dono>/<repo>` de `fp.repositorio_do_remoto`; vai como `-R` na escrita (`:48`), na lista (`:91`) e na releitura (`:84`); as leituras de `forge_pareceres` seguem pelo `GH_REPO` fixo no mesmo alvo (`:132`), sem mexer no módulo compartilhado, e o `GH_REPO` do ambiente volta como estava (`:138-140`). A escrita segue sem `GH_REPO` no ambiente, com o `-R` explícito. O teste `test_a2_toda_chamada_ao_gh_mira_o_repositorio_do_origin_mesmo_com_gh_repo_de_fora` confere o `-R` em toda chamada do vigia, o `GH_REPO` visto pelo `gh` falso em toda chamada e a restauração; o falso passou a achar o `commits` em qualquer posição do argv (o `-R` deixou de ser o último).
- Tamanho: `bin/forge-vigia` com 146 linhas no total; o delta de código fica em poucas linhas, dentro do H1.

## Parecer
Aprovado. Os dois achados da volta 1 e o A2 da segurança foram fechados com teste de comportamento e mutante declarado por guarda mudada.

Verificações rodadas por mim (carga < 8 conferida antes de cada uma): `bin/forge-mutante --cobertura --base 9d02425e`: rc=0, `bin/forge-vigia:139` coberta pelo M35. `--conferir --base 9d02425e`: trechos no lugar. `bin/forge-mutante --processos 1 tests/mutantes/v048-vigia-rascunho-3.json`: M30, M31, M32, M33, M34 e M35 morreram. `--ids M1 tests/mutantes/v048-vigia-rascunho.json` (trecho editado): morreu. Não rodei a suíte inteira, que fica com o CI acima.
