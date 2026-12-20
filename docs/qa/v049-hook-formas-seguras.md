---
tipo: qa
contrato: 1
pedido: v049
branch: melhoria/v049-hook-formas-seguras
commit: b0c31b3171c56acf06093a6511092fcefd7b56d4
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-20
---
# QA: v049 (crase ou cifrão só citados no nível 0 não são destino opaco no hook conformidade, PR 1606)

Etapa E1.3007, brief v049-qa-engineer-708, head b0c31b31 (1.ª rodada, diff inteiro desde a base 5c7addc9). Os commits depois dele são só pareceres de outros portões (04fc1953 review, 2ff96600 segurança).

- ci: b0c31b3171c56acf06093a6511092fcefd7b56d4 verde

`gh api .../commits/b0c31b31.../check-runs`: suíte 1/10 a 10/10, passos, pareceres, verificações longas, instalação, teto de pulados, árvore já provada, catraca (conferência) e as duas specs de mutação do diff, todos `success` (run 50580497689). Fora isso, só `bateria (espera parecer)` pendente. Não rerrodei a suíte.

## Achados

## Critério → teste → resultado
Obrigação: o cartão HOOK-CONFORMIDADE-FALSO-POSITIVO, opção A do dono de 15/12 (E1.2975), e o custo do corpus (E1.2989). Não há especificação de UX.

| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Palavra com crase ou `$` só entre aspas simples ou escapada, no nível 0, passa | `test_crase_so_citada_nao_e_destino_opaco` (6 formas seguras, incluindo `sed -i '`' …`, `'src/a$b'` e Write com `$` no nome) | quase vazio (crase sozinha), escapado, depois de `cd … &&` | passou |
| Crase ou variável de verdade, mesma palavra também fora de aspas ou entre aspas duplas, `$(…)`, segue recusada | mesmo teste (ramos opaco) | citada e repetida fora de aspas | passou |
| Texto de `bash -c` e `eval` (nível maior que 0) não libera | mesmo teste | nível 1 | passou |
| Caminho protegido (`.git/config`, `docs/security/`, hooks do git) e heredoc com ação crítica seguem barrados com a crase citada | mesmo teste | permissão | passou |
| Destino sem `$` nem crase não relê a linha; com crase relê uma vez | `test_destino_sem_cifrao_nem_crase_nao_rele_a_linha` | 0 e 1 chamada | passou |

## Cenários e resultado real
- **Verde no head** (b0c31b31, `cd tests; python3 -m unittest test_hooks.Hooks.test_crase_so_citada_nao_e_destino_opaco test_hooks.Hooks.test_destino_sem_cifrao_nem_crase_nao_rele_a_linha`): `Ran 2 tests in 4.655s`, `OK`.
- **Vermelho na base:** `bin/forge-testes --vermelho 5c7addc9 --modulos test_hooks` estourou o prazo de 560 s com a máquina sob carga (exit 143, sem veredito; não vale como vermelho). Refiz à mão: o `hooks/conformidade.py` da base (5c7addc9) com o teste do head. Resultado: `ERROR: test_destino_sem_cifrao_nem_crase_nao_rele_a_linha` e `FAIL: test_crase_so_citada_nao_e_destino_opaco` em 6 subcasos das formas seguras (`AssertionError: 2 != 0 : R-CONFORMIDADE: destino de $(…), crase ou variável`), por exemplo `sed -i 's/a/`b`/' src/app.js` e `sed -i 's/a/b/' 'src/a$b'`. Restaurei o arquivo do head depois; árvore limpa.
- **Mutação:** `bin/forge-mutante tests/mutantes/v049-hook-formas-seguras-2.json` recusou por carga: `o semáforo da máquina saiu 3 e a máquina está acima do teto: load1/nproc 1.00 no teto 0.75`. Nada foi executado. Vale a mutação do CI no mesmo sha, jobs `mutação (specs do diff)` das duas specs (9 mutantes), ambos `success`. Cobertura (`bin/forge-mutante --cobertura --base 5c7addc9`, base=5c7addc9 rev=b0c31b31): as guardas :2384, :2386 e :2394 saem `coberta`, com mutante declarado; nenhuma condição sem mutante. Linha :2819 é atribuição do nível, também com mutante declarado na spec, conforme o review.
- **Afrouxamento é real**, e o rótulo `afrouxa-regra: R-CONFORMIDADE` do título está certo: a palavra literal com `$` ou crase deixa de passar pela conferência do destino opaco. É estreito (só nível 0, só texto que a leitura reproduz e que não aparece fora de aspas simples; as regras do caminho já o conferiram). A decisão do rótulo é do dono. A catraca está vermelha só por isso, e `catraca (conferência)` está verde.
- **Janela de carga:** o cgroup não tem `cpu.pressure`; `cpu.stat` no início: usage_usec 109756768782, nr_throttled 192330, throttled_usec 19374763680; o `forge-mutante` leu load1/nproc 1.00. A máquina está sob carga, por isso só rodei os testes afetados e li a suíte e a mutação no CI. O resultado de teste não depende de tempo.
- **Acessibilidade e E2E:** não se aplicam (hook de linha de comando, sem interface).
- **Observação sem achado:** a descrição do PR ficou na 1.ª rodada (já anotada pelo review); atualizar antes do `gh pr ready`.
