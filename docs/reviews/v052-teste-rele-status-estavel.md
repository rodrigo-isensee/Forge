---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-teste-rele-status-estavel
commit: 32c5be2ed42fdb2a08b81e9aec49d74c4ba87d1a
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-29
---
# Review: v052-teste-rele-status-estavel

Etapa E900.634, PR 1934. Diff lido: `a6db72eb6..32c5be2ed`, só em `tests/` e `changelog.d/`; `bin/forge-copia` não muda.

## Parecer
Aprovado, sem achados.

- **Só o erro de caminho longo muda, e só no `/proc`.** Em `tests/proc_legivel.py`, `sem_negar` troca `ENAMETOOLONG` pelo erro do processo que sumiu apenas quando o caminho começa por `/proc/`. A leitura negada segue como antes; outro erro, ou o mesmo erro fora do `/proc`, sobe como veio. `test_so_o_caminho_longo_do_proc_vira_processo_que_sumiu` confere os três casos.
- **Nenhum teste que espera a cópia segurada passa a aprovar por causa do apoio.** O apoio só tira motivo para segurar: se escondesse quem segura, o teste que espera a cópia ficar cairia, não passaria. Nos módulos que usam o apoio, os testes de cópia ou arquivo segurado têm um processo de verdade em caminho curto, que segue visível, ou um erro fingido por cima do apoio, que ele não alcança.
- **O comportamento da ferramenta ganhou teste próprio.** `test_caminho_longo_demais_segura_e_diz_qual` cobre `fd/4`, `cwd` e `root` e confere que a cópia fica e que a mensagem diz qual leitura falhou.
- **O caso do vizinho é exercitado de verdade.** `test_vizinho_de_caminho_fundo_nao_para_a_limpeza` usa um processo real em caminho acima de 4096 bytes e confere a causa do erro antes de esperar a limpeza, então não aprova sem o caso presente.
- **Mutantes:** os quatro declarados em `tests/mutantes/v052-teste-rele-status-estavel.json` cobrem as duas partes da condição nova, o repasse dos outros erros e a guarda da ferramenta. O check de mutação das specs do diff está verde no CI.

afrouxamento real: não. A ferramenta não muda e nenhuma asserção, teste ou mutante saiu; o apoio só isola os testes de um processo alheio, e o caso isolado passou a ter teste e mutante próprios.

## Provas
- `python3 -m unittest tests.test_forge_copia_em_uso`: 12 testes, OK.
- `python3 -m unittest tests.test_forge_copia_rele_status`: 14 testes, OK.
- A suíte inteira e a mutação são as do CI do PR, lidas por `gh pr checks 1934`.

- ci: 32c5be2ed42fdb2a08b81e9aec49d74c4ba87d1a verde
