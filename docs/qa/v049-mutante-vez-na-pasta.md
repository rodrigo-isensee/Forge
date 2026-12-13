---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-mutante-vez-na-pasta
commit: 44e031b5f21db53f901ffdafbd811cca7e652b9b
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-10
---
# QA: v049 PR-2a, guardas do forge-mutante (hook e medida do plugin, nunca da pasta da rodada)

- ci: 44e031b5f21db53f901ffdafbd811cca7e652b9b verde

`gh api .../commits/44e031b5/check-runs`: todos os checks do head em `success` (suíte partes 1 a 10, bateria passos, pareceres, verificações longas, python 3.14, instalação, teto de pulados, catraca, catraca (conferência), árvore já provada na develop); os de push na develop `skipped`. Fora do escopo desta linha, como manda o brief: `bateria`, `bateria (espera parecer)` e `catraca` esperam o parecer.

## Achados

## Escopo conferido
Diff do head contra a base (`ecbe080f`): `bin/forge-mutante` (3 linhas, só docstring de `esperar_a_vez`), `bin/forge-testes` (mapa: `test_mutante_vez_na_pasta` nas linhas de `bin/forge-mutante` e `hooks/pesado.py`), `tests/test_mutante_vez_na_pasta.py` (novo, 3 guardas), `tests/test_testes_tocados.py` (expectativas do mapa, E1.1471), `tests/mutantes/v049-mutante-vez-na-pasta.json` (4 mutantes), fragmento do changelog. Entre `81784196` e `44e031b5` o `bin/` não mudou (diff vazio) e as 3 guardas e a spec ficaram iguais; só saíram os 3 testes do PR-2b (E1.1463) e entrou o mapa (E1.1471).

## Ponto obrigatório: o código já lia hook e medida do plugin
Provado por duas vias, sem suíte:
1. `git diff ecbe080f 44e031b5 -- bin/forge-mutante` muda só o texto da docstring de `esperar_a_vez`; nenhuma linha executável. `hook = Path(raiz) / "hooks" / "pesado.py"`, os dois `teto_sem_vez(raiz, ...)` e o `sys.path.insert(0, str(Path(raiz) / "hooks"))` são os da develop.
2. Copiei o `bin/forge-mutante` da develop (`ecbe080f`) para a cópia de revisão, mantive o teste do head e rodei `python3 -m unittest tests.test_mutante_vez_na_pasta -v`: `Ran 3 tests ... OK` (as 3 guardas verdes contra o código da develop). A cópia foi restaurada depois (árvore limpa).

Logo as guardas do PR-2a são verdes por desenho na develop (controle de não regressão), e o vermelho delas vem dos mutantes abaixo, não da base.

## Vermelho antes do verde
Os 3 testes são guardas de comportamento que já existe: sem vermelho contra a base por natureza (ponto 2 acima os mostra verdes na develop). A prova de que não são vácuos é a mutação: cada guarda cai com o código trocado para o cwd. Os 3 testes do PR-2b, que exigem código novo, saíram do PR (E1.1463) e voltam com o código.

## Mutação (rodada pelo Controlador fora do sandbox; só li os logs)
Logs: `/root/.forge-contrib/mutante-1392-a.log` e `-b.log`, ambos com `rev=817841962722`. Como o `bin/` e as guardas são idênticos entre `81784196` e `44e031b5`, a prova vale para o head. Nenhuma linha com `(erro)`, `sobreviveu` ou `sem veredito`; os testes que matam são os declarados na spec (morte por asserção, o controle verde).
- Spec do PR (`tests/mutantes/v049-mutante-vez-na-pasta.json`, 4 mutantes), todos mortos (`morreu`):
  - `bin/forge-mutante:1751` (hook do semáforo lido do cwd): morreu, por `test_forge_mutante_nao_roda_o_hook_do_projeto`.
  - `bin/forge-mutante:1759` (medida do `teto_sem_vez` com rc diferente de 0, lida do cwd): morreu, por `test_teto_sem_vez_vem_do_plugin_e_nao_do_projeto`.
  - `bin/forge-mutante:1758` (medida do ramo de prazo ou falha, lida do cwd): morreu, por `test_teto_do_prazo_ou_falha_vem_do_plugin_e_nao_do_projeto`.
  - `bin/forge-mutante:1797` (`sys.path` da medida lido do cwd): morreu, pelas duas guardas do teto.
- Spec do teto sem a vez (`tests/mutantes/v049-mutante-teto-sem-vez.json`, não alterada pelo PR): 7 mutantes, todos `morreu`, nas linhas 1759, 1758, 1807, 1814 (três) e 1916 de `bin/forge-mutante`.
- Cobertura da lista contra o diff: o diff não muda linha de guarda executável (só docstring); os 4 mutantes cobrem cada ponto em que `raiz` poderia virar o cwd (hook, os dois `teto_sem_vez` e o `sys.path`). Nota sem bloqueio: `cwd=raiz` do `subprocess.run` do hook (linha 1755) não tem mutante nem guarda aqui; é justamente o que o PR-2b muda e testa, com o código.

## Critério → teste → resultado
O pedido não traz `CA-n`; a obrigação é a regra de que o hook e a medida sem a vez vêm do plugin (E1.1457).
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| O hook da pasta da rodada nunca roda | `test_forge_mutante_nao_roda_o_hook_do_projeto` | hook do projeto presente, plugin com hook válido | passou (verde na develop; mutante `:1751` morre) |
| Sem a vez (rc 3), medida e teto vêm do plugin | `test_teto_sem_vez_vem_do_plugin_e_nao_do_projeto` | projeto com `agentes.py` e `pesado.py` dando folga | passou (mutantes `:1759` e `:1797` morrem) |
| Prazo ou falha do semáforo mede pelo plugin | `test_teto_do_prazo_ou_falha_vem_do_plugin_e_nao_do_projeto` | `FORGE_SEMAFORO_ESPERA_S` ilegível, ramo do `ValueError` | passou (mutantes `:1758` e `:1797` morrem) |
| Mapa de testes tocados inclui o módulo novo | `test_forge_mutante_tem_regra_no_mapa_e_nao_cai_na_suite_completa` e `test_arquivo_mapeado_renomeado_inclui_os_modulos_do_caminho_antigo` | `bin/forge-mutante` e `hooks/pesado.py` | passou no CI do head (partes da suíte verdes) |

Guarda contra suíte vazia: os testes não percorrem pasta; cada um afirma o `returncode` e a mensagem. Higiene: ambiente por lista positiva e sem `GIT_*`/`FORGE_*` herdados.

## Janela de carga
Não se aplica: sem rodada de velocidade ou E2E; só leitura de logs, 3 testes de 1,6 s e conferência de diff.

## Resultado
Aprovado. Sem achado, bug nem cartão novo.
