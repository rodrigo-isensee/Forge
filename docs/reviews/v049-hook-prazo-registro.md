---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-hook-prazo-registro
commit: 1074daa118bf3555dbd197e2d2c035c6b73046af
parecer: reprovado
revisor: forge:tech-lead
data: 2026-12-05
---
# Review: v049 (PR 1220, E1.518)

Code review do PR 1220 no head `1074daa1`: os testes do registro do prazo vencido (`265e701c`), o fragmento do changelog (`da29e476`) e o trecho do dono em `hooks/_comum.py` (`1074daa1`). 1.ª rodada.

- ci: 1074daa118bf3555dbd197e2d2c035c6b73046af verde
- Detalhe do CI: `gh pr checks 1220` no head: suíte 1 a 10/10, instalação, teto de pulados e as baterias verdes (run 47533336887, `success`). Vermelhos só `catraca (conferência)` e o agregador `catraca` (run 47533336862): o R-CONFORMIDADE é o rótulo do dono; o R-QA é o A1.
- Teste afetado, rodado aqui: `LC_ALL=C.UTF-8 python3 -m unittest tests.test_pr_hook_prazo` → `Ran 36 tests`, `OK`. Mutante: nenhum rodado nesta máquina (brief).

## Achados
- A1 (bloqueante) hooks/_comum.py:2759 · As guardas mudadas em :2759 (recuo `or (raiz_de_estado(declarada) if declarada else None)`) e :2772 (`if self.medir`) não têm mutante declarado: a catraca reprova por R-QA (S1). Declare um mutante por linha em tests/mutantes/v049-hook-prazo-registro.json, fora do arquivo travado.
- A2 (bloqueante) tests/test_pr_hook_prazo.py:492 · As guardas de A1 não têm teste do ramo de falha: nenhum caso prova que a raiz declarada que não é projeto nem clone do Forge fica sem erros.log (a razão do desvio 3), nem que um erro interno comum sai sem `carga=`. Sem eles, os mutantes de A1 não têm quem os mate.
- A3 (recomendado) hooks/_comum.py:2878 · O ramo `=?` de `medida_da_maquina` (leitura que falha) não tem teste; um caso com `os.getloadavg` levantando `OSError` cobre o ramo e o mutante dele.
- A4 (recomendado) hooks/_comum.py:2892 · `passo` fica "carga" durante o `json.loads` e o `estender_prazo` e fica "inicio" quando o alongamento é pulado; para o oráculo de H1 a H3, um passo próprio antes do `estender_prazo` separa melhor as paradas.
- A5 (recomendado) changelog.d/v049-hook-prazo-registro.md:2 · O fragmento diz "vermelhos até o dono aplicar o trecho", que deixou de valer com `1074daa1`; o título do PR também diz "espera o trecho do dono". Reescreva os dois pelo comportamento que entra na develop.

## Sondas
- S1 · catraca (conferência), run 47533336862, head 1074daa1 · espera: nenhuma guarda de hooks/_comum.py sem mutante · obtido: "R-QA: guarda de hooks/_comum.py mudada sem mutante declarado: sem mutante · hooks/_comum.py:2759 ... sem mutante · hooks/_comum.py:2772"

## Parecer
**Reprovado** por A1 e A2. Os dois saem fora do arquivo travado, numa volta só: o teste do ramo de falha das duas guardas em `tests/test_pr_hook_prazo.py` e a spec `tests/mutantes/v049-hook-prazo-registro.json` com um mutante por linha (`bin/forge-mutante --cobertura --base 181afe19ccf3fa8a6369f8677e9b232bb72321d8` lista o que falta). O trecho do dono fica como está.

Conferido:
- **Trecho do dono é o testado.** As linhas `+`/`-` de `git diff 181afe19 1074daa1 -- hooks/_comum.py` são iguais às de `docs/arquitetura/v049-trecho-1220.patch` (o arquivo tirado da cópia testada na E1.471; `diff` vazio). O commit `1074daa1` toca só `hooks/_comum.py`.
- **Desenho contra o código** (`docs/arquitetura/v049-hook-prazo-clone-recem.md`, PR-1): a linha do prazo vencido ganha `carga=`, `nucleos=`, `cpu=` e `passo=`, e a cópia do Forge sem `.forge/` passa a gravar a linha. Os 3 desvios do esboço explicados na E1.471 batem com o código: (1) a linha `registrar_sob_vigia(... "prazo de ...")` fica intacta, e a medida entra no `registrar_erro` pela marca `hook.medir`, lida sob o vigia do registro, sem vigia novo; (2) `hook.passo = "carga"` fica dentro de `alongar_pela_carga`, o que preserva as âncoras M6 e M9 das specs `v049-hook-prazo*.json`; (3) o recuo passa por `raiz_de_estado`, que só aceita projeto ou clone do Forge. A razão do desvio 3 é a guarda que A2 pede testada.
- **Tamanho (H1):** 25 linhas de código (`hooks/_comum.py`, +25 −1), 129 de teste, 2 de fragmento; dentro do teto, um comportamento só.
- **Afrouxa:** não. O prazo vencido continua recusando (o controle `test_controle_o_registro_novo_nao_muda_a_decisao` passa), e nenhuma regra nem invariante sai.
- **Commits:** 3, em Conventional Commits em português, cada um com uma mudança coerente.
