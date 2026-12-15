---
tipo: review
contrato: 1
pedido: v049
branch: melhoria/v049-diario-sobreviventes-2
commit: a94cb1589c9b4b968d0d91e0abd6ce591f8177a8
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-14
---
# Review: v049 (E1.2192, PR 1489, CI diário corte 2: testes que matam os sobreviventes fora do forge-check)

- ci: a94cb1589c9b4b968d0d91e0abd6ce591f8177a8 verde

## Escopo lido
Diff `47d59984..a94cb158` (merge-base com a develop igual ao Base-sha), dois commits: o da E1.2182 (seis testes novos e o teste novo declarado em duas specs) e o da volta E1.2187 (o `git init` do teste de recusas com `env=sem_manutencao()`, como os outros testes do módulo). Arquivos: `tests/test_governanca.py` (+35), `tests/evals/test_placar.py` (+8), `tests/test_testes_tocados.py` (+7), `tests/test_vigiar_ci.py` (+9), `tests/mutantes/v0457-testes-mapa.json` e `tests/mutantes/v049-verde-conta-vigia-3.json` (+1 teste cada no campo `testes`) e o fragmento `changelog.d/v049-diario-sobreviventes-2.md`. Nenhum arquivo de produção mudou; `bin/forge-check` e `tests/mutantes/v046-ci-lote-e1.json` ficaram fora, como a etapa pede.

## Os seis mutantes contra os testes novos
Rodei à mão cada troca declarada (o `de`/`para` da spec) e só o teste novo dela, com cache de bytecode novo a cada rodada; o `bin/forge-mutante --ids` recusou por carga da máquina (load1/nproc 1.00 no teto 0.75), então a prova é a troca literal. Os seis morrem:
- `bin/forge-placar:322`, o papel só entra pela entrega (negada), de `tests/mutantes/v0433-integracao-7.json`: morto por `test_papel_do_brief_so_entra_pela_entrega`.
- `bin/forge_governanca.py:405`, o log do diretório comum do git (negada), de `tests/mutantes/v0433-integracao-8.json`: morto por `test_recusas_log_do_git_comum_e_o_da_copia_entram_na_lista`.
- `bin/forge_governanca.py:522`, a pasta de transcritos só se existe (negada), de `tests/mutantes/v0433-integracao-9.json`: morto por `test_transcritos_da_raiz_so_existe_com_a_pasta_na_casa_do_usuario`.
- `bin/forge_governanca.py:626`, tokens None sem item medido (negada), da mesma spec: morto por `test_tokens_do_resumo_somam_os_itens_medidos_e_sem_nenhum_sao_none`.
- `bin/forge-testes:641`, spec sem nenhum teste segue na completa, de `tests/mutantes/v0457-testes-mapa.json`: morto por `test_spec_sem_nenhum_teste_declarado_nao_tem_modulo_nenhum`; o CI também a roda no job "mutação (specs do diff)", verde.
- `bin/forge-vigiar-ci:180`, o nome de espera pendente não segura a espera, de `tests/mutantes/v049-verde-conta-vigia-3.json`: morto por `test_nome_de_espera_em_andamento_dele_mesmo_ja_e_fim_espera`; idem no CI.

As três specs da governança e a do placar citam o módulo inteiro no `testes`, então não precisavam de mudança; as duas que citam o teste pelo nome ganharam o novo.

## Checklist
1. Faz o que a E1.2182 pede: os seis sobreviventes morrem com teste de comportamento, sem equivalente declarado e sem tocar a produção.
2. Regras: `R-QA` (teste do ramo de falha, nunca leitura da fonte), `R-CUSTO` (nada pago), `R-NEUTRO` (nada de projeto); fragmento do changelog no lugar, sem editar o `CHANGELOG.md`.
3. Legível: docstrings dizem o que o teste prova e a etapa; um teste por guarda. Uma condição morta no teste de recusas (A1).
4. Isolamento: o teste dos transcritos troca a casa pelo `mock` de `Path.home`, sem ler a casa real; o de recusas usa a pasta temporária do próprio teste como repositório e uma segunda pasta fora do git com `G.git` falso; o subprocesso de `git init` passa o ambiente sem manutenção.
7. Testes: os seis passam no head (rodei só eles); a suíte inteira, no CI do head.
9. Commits: Conventional Commits em português, um por etapa.
11. Sem teste de ausência. 12. O falso de `git` devolve o código de falha que a guarda lê (128), sem afrouxar o nome. 13. Sem flag.

Tamanho (H1): 0 linhas de código, só testes, specs e changelog.

## Achados
- A1 (recomendado) tests/test_governanca.py:428 · o `if comum != copia else [comum]` nunca cai no else: um log fica em `.git/forge/run/` e o outro em `.forge/run/`, sempre distintos; afirmar `[comum, copia]` direto deixa o teste mais claro.

## Parecer
Aprovado. Os seis testes novos matam cada um a sua troca, verificada pela troca literal da spec, e o diff fica nos testes, nas duas specs e no fragmento. CI do head `a94cb158` verde (run 49387448175) em todos os checks concluídos, fora `bateria (espera parecer)`, que aguarda os pareceres. O A1 é só de clareza e não devolve.
